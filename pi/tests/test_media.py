"""Audiobooks, music, videos, English words and games (no speaker, ffmpeg or Piper needed)."""
import asyncio
import json
import math
import struct
import wave

from aiohttp.test_utils import TestClient, TestServer

from lamp_ai import commands
from lamp_ai.english import English
from lamp_ai.media import Library, parse_story, plain, segments
from test_web import AUTH, Brain, make_app, make_cfg


def test_media_commands():
    m = commands.match_command
    assert m("mở nhạc")[1] == {"media": "music"}
    assert m("Lumi ơi nghe truyện đi")[1] == {"media": "books"}
    assert m("xem video")[1] == {"media": "videos"}
    assert m("học từ mới")[1] == {"app": "words"}
    assert m("chơi trò chơi")[1] == {"app": "games"}
    assert m("tạm dừng")[1] == {"media_ctl": "pause"}
    assert m("tắt nhạc")[1] == {"media_ctl": "stop"}
    assert m("to lên")[1] == {"media_vol": 15}
    assert m("bật đèn")[1] == {"lamp": {"power": True}}          # old commands unchanged
    assert m("Kể cho mình nghe một chuyện cười đi") is None     # still goes to chat


def test_story_parsing():
    title, paras = parse_story("# Mèo Mướp\n\nNa đọc: [[Cat]].\n\nHết.\n")
    assert title == "Mèo Mướp" and paras == ["Na đọc: [[Cat]].", "Hết."]
    assert plain(paras[0]) == "Na đọc: Cat."
    assert segments("Táo là [[apple]], chuối là [[banana]].") == [
        ("vi", "Táo là"), ("en", "apple"), ("vi", ", chuối là"), ("en", "banana")]


def _sine_wav(path, rate=22050, sec=0.3):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(i / 8))) for i in range(int(rate * sec))))


class FakeTTS:
    def __init__(self, d):
        self.d, self.calls = d, []

    async def synth(self, text, lang="vi"):
        self.calls.append((lang, text))
        p = self.d / f"{len(self.calls)}.wav"
        _sine_wav(p, 22050 if lang == "en" else 26460)
        return p


def test_library_and_book_render(tmp_path):
    bundled, user, cache = tmp_path / "b", tmp_path / "u", tmp_path / "c"
    (bundled / "books").mkdir(parents=True)
    (bundled / "music").mkdir(parents=True)
    (bundled / "books" / "01-meo.txt").write_text("# Mèo học\n\nCâu một. Câu [[two]].\n\nĐoạn hai.", encoding="utf-8")
    (bundled / "music" / "song.ogg").write_bytes(b"x")
    (bundled / "music" / "catalog.json").write_text(json.dumps({"song.ogg": {"title": "Bài hát", "license": "CC0"}}),
                                                     encoding="utf-8")
    (bundled / "music" / "notes.pdf").write_bytes(b"x")       # not media: ignored
    lib = Library(bundled, user, cache)
    books, music = lib.items("books"), lib.items("music")
    assert [b["title"] for b in books] == ["Mèo học"] and books[0]["story"]
    assert [m["title"] for m in music] == ["Bài hát"] and music[0]["license"] == "CC0"

    tts = FakeTTS(tmp_path)
    split = lambda p: [s.strip() for s in p.replace(". ", ".|").split("|") if s.strip()]
    wav = asyncio.run(lib.render_book(books[0], tts, split))
    assert wav and wav.exists() and lib.book_ready(books[0])
    assert ("en", "two") in tts.calls and ("vi", "Câu") in tts.calls
    book = lib.book_text(books[0])
    assert [m[2] for m in book["marks"]] == ["Câu một.", "Câu two.", "Đoạn hai."]
    assert book["marks"][0][0] == 0 and book["marks"][2][1] == 1          # time, paragraph index
    assert lib.duration(books[0]) > 0.9

    # uploads: only media extensions, only into the parent's folder; bundled items cannot be deleted
    dst = lib.user_path("videos", "../../evil name!.mp4")
    assert dst.parent == user / "videos" and dst.name.endswith(".mp4")
    try:
        lib.user_path("music", "x.exe")
        raise AssertionError("exe accepted")
    except ValueError:
        pass
    dst.write_bytes(b"v")
    vid = lib.items("videos", rescan=True)[0]
    assert not lib.delete(music[0]["id"]) and lib.delete(vid["id"]) and not dst.exists()


def test_english_progress(tmp_path):
    e = English(tmp_path)
    assert len(e.words) >= 100 and {w["topic"] for w in e.words} == {t["id"] for t in e.topics}
    wid = e.words[0]["id"]
    for _ in range(3):
        e.game_result("pick", 7, 10, [wid], [])
    r = e.game_result("pick", 9, 10, [], [e.words[1]["id"]])
    assert r == {"record": True, "best": 9}
    s = e.summary()
    assert s["learned"] == 1 and s["games_today"] == 4 and s["best"]["Nghe và chọn hình"] == 9
    assert e.words[1]["en"] in s["history"][0]["wrong"]
    topic = next(t for t in s["topics"] if t["id"] == e.words[0]["topic"])    # parent page: per-topic bars
    assert topic["learned"] == 1 and sum(t["total"] for t in s["topics"]) == len(e.words)
    assert s["best_by_game"]["pick"] == 9 and s["best_by_game"]["quiz"] is None
    assert English(tmp_path).progress()[wid]["l"]            # saved to disk


async def _run_fun(tmp_path):
    brain = Brain(make_cfg(tmp_path))
    client = TestClient(TestServer(make_app(brain, make_cfg(tmp_path))))
    await client.start_server()
    await brain.start()
    try:
        r = await client.get("/api/english")
        data = await r.json()
        assert len(data["words"]) >= 100
        r = await client.get(f"/static/screen/vocab/{data['words'][0]['img']}")
        assert r.status == 200
        lib = await (await client.get("/api/media")).json()
        assert len(lib["books"]) >= 6 and all(b["story"] for b in lib["books"])
        r = await client.get(f"/api/media/book/{lib['books'][0]['id']}")
        assert (await r.json())["paragraphs"]

        # games are fine outside study time, blocked during it (music still allowed)
        assert brain.fun_block_reason("games") is None
        await brain.set_study(True, announce=False)
        assert brain.fun_block_reason("games") and brain.fun_block_reason("videos")
        assert brain.fun_block_reason("music") is None and brain.fun_block_reason("words") is None
        assert "games" in brain.state()["fun"]["blocked"]
        await brain.set_study(False, announce=False)

        # parent allows it in study time and sets a daily limit
        r = await client.put("/api/parent/settings", json={"fun": {"allow_in_study": True, "daily_limit_min": 20,
                                                                   "volume": 150}}, headers=AUTH)
        f = (await r.json())["fun"]
        assert f == {"allow_in_study": True, "daily_limit_min": 20, "volume": 100}
        brain.engine.stats["fun_s"] = 20 * 60
        assert brain.fun_status()["over_limit"] and brain.fun_block_reason("videos")
        brain.engine.stats["fun_s"] = 0

        # the screen reports a finished game
        await brain.on_ui_message({"type": "app", "app": "games"})
        assert brain.screen_app == "games"
        wid = data["words"][0]["id"]
        await brain.on_ui_message({"type": "game_result", "game": "quiz", "score": 5, "total": 7,
                                   "right": [wid], "wrong": []})
        r = await client.get("/api/parent/fun", headers=AUTH)
        fun = await r.json()
        assert fun["english"]["games_today"] == 1 and fun["english"]["best"]["Đố nhanh tính điểm"] == 5
        assert (await client.get("/api/parent/fun")).status == 401       # parent login needed

        # parent uploads a music file, then deletes it
        form = __import__("aiohttp").FormData()
        form.add_field("file", b"ID3fake", filename="bai hat.mp3", content_type="audio/mpeg")
        r = await client.post("/api/parent/media/music", data=form, headers=AUTH)
        up = await r.json()
        assert up["ok"] and [m["title"] for m in up["library"]["music"] if m["source"] == "user"] == ["Bai hat"]
        item = next(m for m in up["library"]["music"] if m["source"] == "user")
        r = await client.delete(f"/api/parent/media/{item['id']}", headers=AUTH)
        assert (await r.json())["ok"]
        form = __import__("aiohttp").FormData()
        form.add_field("file", b"x", filename="virus.exe")
        assert (await client.post("/api/parent/media/music", data=form, headers=AUTH)).status == 400
    finally:
        await brain.shutdown()
        await client.close()


def test_fun_policy_and_api(tmp_path):
    asyncio.run(_run_fun(tmp_path))
