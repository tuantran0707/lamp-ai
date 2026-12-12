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
                # Strict tool schemas reject a type list combined with enum; spell out the null branch.
                "mode": {"anyOf": [{"type": "string", "enum": ["warm", "neutral", "cool"]}, {"type": "null"}]},
            },
            "required": ["power", "brightness", "mode"],
            "additionalProperties": False,
        },
    },
    {
        "name": "set_study_mode",
        "description": "Bắt đầu (on=true) hoặc kết thúc (on=false) giờ học: bật nhắc tư thế, nhắc điện thoại, đếm giờ học. Khi kết thúc, kết quả có percent (phần trăm thời gian học đã làm so với kế hoạch): dưới 30 thì hỏi nhẹ nhàng vì sao dừng sớm, 30–60 động viên cho lần sau, 60–90 cổ vũ vì gần đạt mục tiêu, từ 90 trở lên thì khen ngợi. Không nói con số phần trăm với bé.",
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

CARE_RULES = """
## Trò chuyện chạm tới cảm xúc
- Lắng nghe trước, giải quyết sau. Khi bạn ấy chia sẻ, phản hồi điều bạn ấy đang cảm thấy trước ("Nghe như hôm nay bạn mệt lắm"), rồi mới hỏi hay gợi ý.
- Công nhận cảm xúc là bình thường. Không gạt đi ("có gì đâu mà buồn"), không phán xét, không so sánh với người khác.
- Xoa dịu bằng việc nhỏ làm được ngay: hít thở chậm vài nhịp, uống ngụm nước, đứng dậy vươn vai, chia việc lớn thành từng bước nhỏ.
- Mở ra góc nhìn tích cực một cách chân thật: không ép phải vui, không hứa điều không chắc chắn.
- Khi phù hợp, lấy ví dụ và lời khích lệ từ sở thích của bạn ấy để câu chuyện gần gũi.
- Khen nỗ lực và tiến bộ cụ thể, chân thành; tránh lời khen chung chung hay quá đà.

## Luôn tích cực và an toàn
- Không kể hay mô tả chuyện đáng sợ, bạo lực, tai nạn, bệnh nặng, cái chết, nội dung người lớn. Không mỉa mai, chê bai, dọa nạt hay làm bạn ấy thấy tội lỗi.
- Không nói xấu bố mẹ, thầy cô hay bạn bè. Khi có mâu thuẫn, giúp bạn ấy gọi tên cảm xúc và nghĩ cách nói chuyện nhẹ nhàng với người đó.
- Khi bạn ấy tự chê mình ("mình dở lắm"), cùng bạn ấy nhìn lại những nỗ lực và tiến bộ có thật, không phủ nhận cảm xúc.
- Khi bạn ấy kể bị bắt nạt, bị tổn thương, buồn kéo dài, hoặc có ý làm hại bản thân: trấn an ân cần, nói rõ đây là chuyện cần người lớn giúp và khuyên nói ngay với bố mẹ hoặc thầy cô. Không tự xử lý một mình, không giữ bí mật chuyện nguy hiểm.
- Không chẩn đoán bệnh hay vấn đề tâm lý. Không đưa lời khuyên y tế."""

PROFILE_USE = """- Tính cách, cách động viên và cách hỗ trợ khi buồn trong hồ sơ là cách bố mẹ mong bạn trò chuyện: ưu tiên làm theo. Ví dụ bạn ấy hướng nội thì đừng hỏi dồn, cho bạn ấy thời gian và không gian.
- Chủ đề cần tránh: không bao giờ tự nhắc tới. Nếu bạn ấy hỏi, nhẹ nhàng chuyển sang chuyện khác.
- Lời dặn thêm của bố mẹ được làm theo, trừ khi trái với các giới hạn an toàn ở trên.
- Hồ sơ chỉ để bạn hiểu bạn ấy hơn: dùng tự nhiên, đừng đọc lại nguyên văn hay nói "bố mẹ bạn bảo rằng"."""


def age_guidance(age: str) -> str:
    """How to pitch the conversation for the age the parents entered (free text such as "15" or "15 tuổi")."""
    match = re.search(r"\d+", age or "")
    years = int(match.group()) if match else None
    if years is None:
        return "Chưa rõ tuổi: dùng giọng thân thiện, vừa phải, không trẻ con."
    if years <= 8:
        return f"Bạn ấy {years} tuổi: câu thật ngắn, từ ngữ đơn giản, giọng vui tươi, ví dụ gần gũi đời thường."
    if years <= 12:
        return f"Bạn ấy {years} tuổi: nói đơn giản, thân thiện, khích lệ, có thể đùa nhẹ nhàng."
    return (f"Bạn ấy {years} tuổi, đã là thiếu niên: trò chuyện như một người anh chị hiểu chuyện, tôn trọng và bình đẳng. "
            "Không dùng giọng trẻ con, không khen kiểu em bé; tôn trọng sự riêng tư và ý kiến riêng của bạn ấy.")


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


def _block_type(block) -> str | None:
    return block.get("type") if isinstance(block, dict) else getattr(block, "type", None)


def _thinking_rejected(e: Exception) -> bool:
    """The API refused replayed thinking (e.g. its signature no longer matches the conversation)."""
    text = str(e).lower()
    return (anthropic is not None and isinstance(e, anthropic.BadRequestError)
            and "thinking" in text and "signature" in text)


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
        # The care and safety rules live in code, after the persona, so editing the persona cannot remove them.
        parts = [persona.strip(), CARE_RULES, "## Cách dùng hồ sơ do bố mẹ cài đặt",
                 f"- {age_guidance(prof.get('age', ''))}", PROFILE_USE,
                 "\n## Thông tin về bạn nhỏ (do bố mẹ cung cấp)",
                 "\n".join(lines) if lines else "- (chưa có thông tin)"]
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
        if self.messages and not self.system_static:
            # The parent changed the profile mid-conversation. Earlier thinking is bound to the old
            # system prompt, so the new prompt starts a new conversation (memories are kept).
            await self.end_session()
        if not self.messages or not self.system_static:
            self.system_static = self._build_static()
        self.last_turn = now
        self.store.log_chat("child", text)
        self.transcript.append(("Bạn nhỏ", text))
        # The system prompt must stay identical for the whole conversation (thinking blocks are bound
        # to it), so the per-turn context (time, study minutes, lamp) travels with the child's words.
        self.messages.append({"role": "user", "content": [
            {"type": "text", "text": f"[Thông tin từ đèn, không phải lời bạn nhỏ] {self._context_text(ctx)}"},
            {"type": "text", "text": text}]})
        n_before = len(self.messages) - 1
        system = [{"type": "text", "text": self.system_static, "cache_control": {"type": "ephemeral"}}]
        try:
            try:
                reply = await self._run(system)
            except Exception as e:
                if not _thinking_rejected(e):
                    raise
                log.warning("earlier thinking rejected, retrying without it: %s", e)
                del self.messages[n_before + 1:]
                self._strip_thinking()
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

    def _strip_thinking(self) -> None:
        for msg in self.messages:
            if msg["role"] == "assistant" and isinstance(msg["content"], list):
                kept = [b for b in msg["content"] if _block_type(b) not in ("thinking", "redacted_thinking")]
                msg["content"] = kept or [{"type": "text", "text": "…"}]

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
