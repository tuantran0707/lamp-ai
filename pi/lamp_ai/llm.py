"""Chat with Claude: persona + child profile + long-term memories + lamp tools.

The model is never fine-tuned. "Getting to know the child" works through memory:
after each conversation session Claude extracts a few short notes, stored on the Pi
(memories.json, editable by parents) and included in the next sessions.
"""
from __future__ import annotations

import datetime as dt
import json
import logging
import os
import re
import time

from . import phrases
from .store import PROFILE_LABELS

log = logging.getLogger("llm")

try:
    import anthropic
except ImportError:  # pragma: no cover
    anthropic = None

FALLBACK_MODELS = {"claude-fable-5-2", "claude-fable-5-1", "claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5"}
WEEKDAYS = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật"]
MODE_VI = {"warm": "vàng", "neutral": "trung tính", "cool": "trắng"}

TOOLS = [
    {
        "name": "set_lamp",
        "description": ("Điều chỉnh đèn học. power: bật/tắt; brightness: độ sáng 1-100; "
                        "mode: màu ánh sáng (warm = vàng, neutral = trung tính, cool = trắng). "
                        "Truyền null cho trường không đổi. Ánh sáng nên dùng khi học: neutral, 60%; "
                        "chỉ đổi khi học sinh muốn khác."),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "power": {"type": ["boolean", "null"]},
                "brightness": {"type": ["integer", "null"]},
                "mode": {"type": ["string", "null"], "enum": ["warm", "neutral", "cool", None]},
            },
            "required": ["power", "brightness", "mode"],
            "additionalProperties": False,
        },
    },
    {
        "name": "set_study_mode",
        "description": "Bắt đầu (on=true) hoặc kết thúc (on=false) giờ học: bật nhắc tư thế, nhắc điện thoại, đếm giờ học.",
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {"on": {"type": "boolean"}},
            "required": ["on"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_study_stats",
        "description": "Lấy thống kê hôm nay: số phút học, số lần được nhắc tư thế, thời gian dùng điện thoại trong giờ học.",
        "strict": True,
        "input_schema": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
]

MEMORY_PROMPT = """Dưới đây là cuộc trò chuyện giữa đèn học {lamp} và một bạn nhỏ.
Hãy rút ra tối đa 4 ghi nhớ ngắn (mỗi ghi nhớ một dòng, bắt đầu bằng "- ") giúp {lamp} hiểu bạn nhỏ hơn ở các lần sau:
sở thích, cảm xúc, chuyện học tập hoặc cuộc sống đáng nhớ, điều bạn ấy mong muốn hay lo lắng.
KHÔNG ghi thông tin riêng tư nhạy cảm (địa chỉ, số điện thoại, tên trường, mật khẩu).
Nếu không có gì đáng nhớ, chỉ trả lời: KHONG

Cuộc trò chuyện:
{transcript}"""

COMPACT_PROMPT = """Đây là các ghi nhớ của đèn học {lamp} về một bạn nhỏ, kèm tóm tắt cũ.
Viết lại thành MỘT đoạn tóm tắt ngắn gọn (tối đa 120 từ) giữ những điều quan trọng và còn đúng
(sở thích, tính cách, chuyện học tập, cảm xúc thường gặp). Chỉ trả về đoạn tóm tắt.

Tóm tắt cũ: {summary}

Ghi nhớ:
{notes}"""


def clean_for_speech(text: str) -> str:
    text = re.sub(r"[*_#`>~|]", "", text)
    text = re.sub(r"^\s*[-•]\s*", "", text, flags=re.M)
    text = re.sub(r"[\U0001F000-\U0001FAFF☀-➿]", "", text)
    return " ".join(text.split())


def guess_expr(text: str) -> str:
    t = text.lower()
    if any(w in t for w in ("buồn", "tiếc", "lo lắng", "thương")):
        return "concerned"
    if any(w in t for w in ("tuyệt", "giỏi", "vui", "hay quá", "thích", "chúc mừng")):
        return "happy"
    return "speaking"


class ChatAgent:
    def __init__(self, cfg: dict, store, brain, lamp_name: str = "Lumi"):
        self.c = cfg
        self.store = store
        self.brain = brain
        self.lamp_name = lamp_name
        self.model = cfg.get("model", "claude-opus-5-5")
        self.client = None
        if anthropic is not None and os.environ.get("ANTHROPIC_API_KEY"):
            self.client = anthropic.AsyncAnthropic()
        self.messages: list[dict] = []
        self.transcript: list[tuple[str, str]] = []
        self.system_static = ""
        self.turns = 0
        self.last_turn = 0.0

    @property
    def available(self) -> bool:
        return self.client is not None

    # ---- prompt building -------------------------------------------------
    def _build_static(self) -> str:
        persona = self.store.persona().replace("{lamp_name}", self.lamp_name)
        prof = self.store.profile()
        lines = [f"- {PROFILE_LABELS[k]}: {v}" for k, v in prof.items() if v and k in PROFILE_LABELS]
        mem = self.store.memories()
        notes = [f"- {n['date']}: {n['text']}" for n in mem["notes"][-25:]]
        parts = [persona.strip(), "\n## Thông tin về bạn nhỏ (do bố mẹ cung cấp)",
                 "\n".join(lines) if lines else "- (chưa có thông tin)"]
        parts.append("Dựa vào cách hỗ trợ do phụ huynh cung cấp. Khi bạn nhỏ nói mình buồn hoặc lo lắng, hãy lắng nghe, "
                     "hỏi nhẹ nhàng và khuyến khích tìm người lớn tin cậy nếu cần. Không suy đoán cảm xúc hay chẩn đoán.")
        if mem["summary"] or notes:
            parts.append(f"\n## Những điều {self.lamp_name} đã biết về bạn nhỏ")
            if mem["summary"]:
                parts.append(f"Tóm tắt: {mem['summary']}")
            parts.extend(notes)
        return "\n".join(parts)

    @staticmethod
    def _context_text(ctx: dict) -> str:
        now = dt.datetime.now()
        lamp = ctx.get("lamp", {})
        s = (f"Bối cảnh hiện tại: bây giờ là {now:%H:%M}, {WEEKDAYS[now.weekday()]} {now:%d/%m/%Y}. "
             f"Hôm nay bạn nhỏ đã học {ctx.get('today_study_min', 0)} phút. ")
        if ctx.get("study"):
            s += f"Đang trong giờ học ({ctx.get('study_min', 0)} phút). "
        else:
            s += "Hiện không trong giờ học. "
        if lamp:
            s += (f"Đèn đang {'bật' if lamp.get('power') else 'tắt'}, độ sáng {lamp.get('brightness')}%, "
                  f"ánh sáng {MODE_VI.get(lamp.get('mode'), lamp.get('mode'))}.")
        return s

    # ---- API calls -------------------------------------------------------
    async def _create(self, system, messages, tools=None, max_tokens=None):
        kwargs = dict(model=self.model, max_tokens=max_tokens or int(self.c.get("max_tokens", 2048)),
                      system=system, messages=messages,
                      output_config={"effort": self.c.get("effort", "low")})
        if tools:
            kwargs["tools"] = tools
        if self.model in FALLBACK_MODELS:
            try:
                return await self.client.beta.messages.create(
                    **kwargs, betas=["server-side-fallback-2026-07-01"], fallbacks="default")
            except TypeError:  # older SDK without the fallbacks parameter
                pass
        return await self.client.messages.create(**kwargs)

    # ---- conversation ----------------------------------------------------
    async def chat(self, text: str, ctx: dict) -> tuple[str, str]:
        name = self.store.child_name()
        if not self.available:
            return phrases.pick("no_ai", name), "concerned"
        now = time.time()
        if self.messages and (now - self.last_turn > float(self.c.get("session_idle_min", 10)) * 60
                              or self.turns >= int(self.c.get("session_max_turns", 20))):
            await self.end_session()
        if ctx.get("chat_turns_today", 0) >= int(self.c.get("daily_turn_limit", 80)):
            return phrases.pick("limit", name), "speaking"
        if not self.messages or not self.system_static:
            self.system_static = self._build_static()
        self.last_turn = now
        self.store.log_chat("child", text)
        self.transcript.append(("Bạn nhỏ", text))
        self.messages.append({"role": "user", "content": text})
        n_before = len(self.messages) - 1
        system = [{"type": "text", "text": self.system_static, "cache_control": {"type": "ephemeral"}},
                  {"type": "text", "text": self._context_text(ctx)}]
        try:
            reply = await self._run(system)
        except Exception as e:
            log.warning("chat failed: %s", e)
            del self.messages[n_before:]  # drop the unanswered turn
            offline = anthropic is not None and isinstance(e, anthropic.APIConnectionError)
            return phrases.pick("offline" if offline else "not_heard", name), "concerned"
        self.turns += 1
        reply = clean_for_speech(reply) or phrases.pick("lamp_ok")
        self.store.log_chat("lumi", reply)
        self.transcript.append((self.lamp_name, reply))
        return reply, guess_expr(reply)

    async def _run(self, system) -> str:
        for _ in range(4):
            resp = await self._create(system, self.messages, tools=TOOLS)
            self.messages.append({"role": "assistant", "content": resp.content})
            if resp.stop_reason == "tool_use":
                results = []
                for b in resp.content:
                    if b.type == "tool_use":
                        try:
                            out = await self.brain.call_tool(b.name, dict(b.input or {}))
                            results.append({"type": "tool_result", "tool_use_id": b.id, "content": out})
                        except Exception as e:
                            results.append({"type": "tool_result", "tool_use_id": b.id,
                                            "content": f"Lỗi: {e}", "is_error": True})
                self.messages.append({"role": "user", "content": results})
                continue
            if resp.stop_reason == "refusal":
                return phrases.pick("refusal")
            return "".join(b.text for b in resp.content if b.type == "text").strip()
        return phrases.pick("lamp_ok")

    async def maybe_end_session(self) -> None:
        if self.messages and time.time() - self.last_turn > float(self.c.get("session_idle_min", 10)) * 60:
            await self.end_session()

    async def end_session(self) -> None:
        transcript, self.transcript = self.transcript, []
        self.messages, self.turns = [], 0
        if not self.available or sum(1 for who, _ in transcript if who == "Bạn nhỏ") < 2:
            return
        text = "\n".join(f"{who}: {msg}" for who, msg in transcript)
        try:
            resp = await self._create(
                "Bạn giúp ghi nhớ ngắn gọn, chính xác, tôn trọng quyền riêng tư của trẻ.",
                [{"role": "user", "content": MEMORY_PROMPT.format(lamp=self.lamp_name, transcript=text)}],
                max_tokens=1024)
            out = "".join(b.text for b in resp.content if b.type == "text")
            notes = [ln[2:].strip() for ln in out.splitlines() if ln.strip().startswith("- ")]
            if notes:
                self.store.add_notes(notes[:4])
                log.info("saved %d memory notes", len(notes[:4]))
            await self._compact_if_needed()
        except Exception as e:
            log.warning("memory extraction failed: %s", e)

    async def _compact_if_needed(self) -> None:
        mem = self.store.memories()
        if len(mem["notes"]) <= 40:
            return
        old, keep = mem["notes"][:-10], mem["notes"][-10:]
        notes = "\n".join(f"- {n['date']}: {n['text']}" for n in old)
        resp = await self._create("Bạn tóm tắt ngắn gọn bằng tiếng Việt.",
                                  [{"role": "user", "content": COMPACT_PROMPT.format(
                                      lamp=self.lamp_name, summary=mem["summary"] or "(chưa có)", notes=notes)}],
                                  max_tokens=1024)
        summary = "".join(b.text for b in resp.content if b.type == "text").strip()
        if summary:
            self.store.save_memories({"summary": summary, "notes": keep})
            log.info("compacted %d memory notes into the summary", len(old))
