from lamp_ai import commands, phrases


def test_short_commands_match():
    assert commands.match_command("Bật đèn")[1] == {"lamp": {"power": True}}
    assert commands.match_command("tăng sáng lên chút")[1] == {"lamp_delta": 20}
    assert commands.match_command("ánh sáng vàng nhé")[1]["lamp"]["mode"] == "warm"
    assert commands.match_command("bật đèn học")[1] == {"lamp_preset": "study"}
    assert commands.match_command("tắt đèn học")[1] == {"lamp": {"power": False}}
    assert commands.match_command("đèn học")[1] == {"lamp_preset": "study"}
    assert commands.match_command("bắt đầu học thôi")[1] == {"study": True}


def test_long_sentences_go_to_chat():
    assert commands.match_command("tại sao khi tắt đèn thì phòng lại tối thế") is None
    assert commands.match_command("hôm nay ở lớp có chuyện vui lắm") is None


def test_strip_wake():
    assert commands.strip_wake("Lu mi ơi, bật đèn!", ["lu mi ơi"]) == (True, "bật đèn")
    assert commands.strip_wake("bật đèn", ["lu mi ơi"]) == (False, "bật đèn")


def test_phrases_format():
    for key in phrases.PHRASES:
        for _ in range(10):
            text = phrases.pick(key.split(".")[0] if key.startswith("greet") else key, "Bin",
                                minutes=15, type="x", text="t", brightness=60, light="trung tính",
                                title="X", what="nhạc", volume=70, percent=50)
            assert text and "{" not in text, (key, text)
    assert "{name}" not in phrases.pick("phone", "")


def test_shoulder_phrase_names_the_side():
    assert "trái" in phrases.pick("posture.shoulder_tilt.left", "Giao")
    assert "phải" in phrases.pick("posture.shoulder_tilt.right", "Giao")
