"""ChatAgent tool loop + memory extraction with a fake Claude client (no network)."""
import asyncio
from types import SimpleNamespace as NS

from lamp_ai.llm import ChatAgent
from lamp_ai.store import Store


class FakeMessages:
    def __init__(self, script):
        self.script = list(script)
        self.calls = []

    async def create(self, **kw):
        self.calls.append({**kw, "messages": list(kw["messages"])})  # snapshot: the agent keeps appending
        return self.script.pop(0)


class FakeBrain:
    def __init__(self):
        self.tool_calls = []

    async def call_tool(self, name, args):
        self.tool_calls.append((name, args))
        return '{"ok": true}'


def text(t):
    return NS(type="text", text=t)


def test_tool_loop_and_memory(tmp_path):
    store = Store(tmp_path)
    store.save_profile({"name": "Bin", "interests": "khủng long"})
    brain = FakeBrain()
    agent = ChatAgent({"model": "claude-opus-5-5", "effort": "low"}, store, brain, "Lumi")
    fake = FakeMessages([
        NS(stop_reason="tool_use", content=[
            NS(type="tool_use", id="tu1", name="set_lamp", input={"power": True, "brightness": 90, "mode": None})]),
        NS(stop_reason="end_turn", content=[text("Mình tăng sáng rồi nhé! **Chúc bạn học vui**")]),
        NS(stop_reason="end_turn", content=[text("Khủng long T-Rex dài khoảng 12 mét đó!")]),
        NS(stop_reason="end_turn", content=[text("- Bin thích khủng long\n- Bin thấy bàn học tối vào buổi tối")]),
    ])
    agent.client = NS(beta=NS(messages=fake), messages=fake)

    async def run():
        r1, _ = await agent.chat("Tối quá Lumi ơi", {"lamp": {"power": True, "brightness": 50, "mode": "warm"}})
        r2, expr = await agent.chat("T-Rex dài bao nhiêu?", {})
        await agent.end_session()
        return r1, r2

    r1, r2 = asyncio.run(run())
    assert brain.tool_calls == [("set_lamp", {"power": True, "brightness": 90, "mode": None})]
    assert r1 == "Mình tăng sáng rồi nhé! Chúc bạn học vui"       # markdown stripped for speech
    first = fake.calls[0]
    assert first["model"] == "claude-opus-5-5" and first["fallbacks"] == "default"
    assert first["output_config"] == {"effort": "low"}
    assert "Bin" in first["system"][0]["text"] and "khủng long" in first["system"][0]["text"]
    # tool result was sent back in the follow-up request, history kept intact
    roles = [m["role"] for m in fake.calls[1]["messages"]]
    assert roles == ["user", "assistant", "user"]
    assert fake.calls[1]["messages"][2]["content"][0]["tool_use_id"] == "tu1"
    # memory notes extracted at the end of the session
    notes = [n["text"] for n in store.memories()["notes"]]
    assert notes == ["Bin thích khủng long", "Bin thấy bàn học tối vào buổi tối"]
    assert [m["role"] for m in store.read_log("chat")] == ["child", "lumi", "child", "lumi"]


def test_prompt_adapts_to_profile_and_keeps_care_rules(tmp_path):
    from lamp_ai.llm import age_guidance
    from test_web import Brain, make_cfg
    brain = Brain(make_cfg(tmp_path))
    brain.store.save_persona("Bạn là {lamp_name}.")   # a parent rewrote the persona
    brain.store.save_profile({**brain.store.profile(), "age": "15 tuổi", "avoid_topics": "Bạo lực"})
    prompt = brain.agent._build_static()
    assert "Luôn tích cực và an toàn" in prompt and "Lắng nghe trước" in prompt
    assert "thiếu niên" in prompt and "Không dùng giọng trẻ con" in prompt
    assert "Chủ đề cần tránh: Bạo lực" in prompt
    assert prompt.index("Luôn tích cực") < prompt.index("Thông tin về bạn nhỏ")
    assert "câu thật ngắn" in age_guidance("7")
    assert "Chưa rõ tuổi" in age_guidance("")


def test_system_prompt_is_stable_across_turns_and_rejected_thinking_is_retried(tmp_path):
    import anthropic

    store = Store(tmp_path)
    agent = ChatAgent({"model": "claude-sonnet-5-5"}, store, FakeBrain(), "Lumi")
    thinking = NS(type="thinking", thinking="...", signature="sig")
    rejected = anthropic.BadRequestError.__new__(anthropic.BadRequestError)
    Exception.__init__(rejected, "Invalid `signature` in `thinking` block. The block is bound to a different conversation.")

    class Flaky(FakeMessages):
        async def create(self, **kw):
            item = self.script[0]
            if isinstance(item, Exception):
                self.script.pop(0)
                self.calls.append({**kw, "messages": list(kw["messages"])})
                raise item
            return await super().create(**kw)

    fake = Flaky([NS(stop_reason="end_turn", content=[thinking, text("Chào bạn!")]),
                  rejected,
                  NS(stop_reason="end_turn", content=[text("Mình nghe đây.")])])
    agent.client = NS(beta=NS(messages=fake), messages=fake)

    async def run():
        await agent.chat("Chào Lumi", {"study": True, "study_min": 3})
        return await agent.chat("Lumi ơi", {"study": True, "study_min": 9})

    reply, _ = asyncio.run(run())
    assert reply == "Mình nghe đây."
    assert fake.calls[0]["system"] == fake.calls[1]["system"]  # context changed, the system prompt did not
    assert "9 phút" in fake.calls[1]["messages"][2]["content"][0]["text"]
    retried = fake.calls[2]["messages"][1]["content"]
    assert [b.type for b in retried] == ["text"]  # the rejected thinking block was dropped
