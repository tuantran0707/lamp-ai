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
