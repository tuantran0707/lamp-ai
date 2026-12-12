"""Spoken phrases (Vietnamese). Short, warm and positive; several variants each."""
from __future__ import annotations

import datetime as dt
import random

LAMP_FEEDBACK = {
    "on": "Đèn sáng rồi nhé.",
    "off": "Tắt đèn rồi nhé.",
    "already_on": "Đèn đang bật rồi.",
    "already_off": "Đèn đang tắt rồi.",
    "brighter": "Sáng hơn rồi nhé.",
    "dimmer": "Mình giảm sáng rồi.",
    "unchanged": "Độ sáng vẫn giữ nguyên.",
    "study": "Mình đã bật chế độ đèn học.",
    "warm": "Mình đã chỉnh đèn sang màu vàng.",
    "neutral": "Mình đã chỉnh đèn sang màu trung tính.",
    "cool": "Mình đã chỉnh đèn sang màu trắng.",
    "simulated": "Đã cập nhật đèn mô phỏng.",
    "disconnected": "Mình chưa kết nối được với đèn.",
    "unconfirmed": "Mình chưa xác nhận được đèn đã chỉnh đúng.",
    "busy": "Đèn đang chỉnh, bạn đợi một chút nhé.",
    "unclear_power": "Bạn nói tắt bóng đèn hoặc mở đèn nhé.",
    "already_on_try_off": "Đèn đang bật. Nếu muốn tắt, bạn nói tắt bóng đèn nhé.",
}

PHRASES: dict[str, list[str]] = {
    "posture.too_close": [
        "{name} ơi, mặt bạn đang gần trang vở quá rồi. Ngồi lùi ra một chút cho mắt đỡ mỏi nhé!",
        "Ối, bạn cúi sát sách quá. Mình ngồi thẳng lưng lên nào, mắt sẽ cảm ơn bạn đó!",
        "Giữ khoảng cách với trang sách xa hơn một chút nha {name}, như vậy mắt sẽ khỏe hơn.",
    ],
    "posture.head_down": [
        "{name} ơi, lưng bạn đang cong xuống rồi. Ngồi thẳng lưng, vai mở ra một chút cho đỡ mỏi nhé!",
        "Hình như bạn đang gù lưng đó. Mình kéo vai về sau, ngồi thẳng lên nào, cổ và lưng sẽ cảm ơn bạn!",
    ],
    "posture.head_tilt": [
        "Bạn đang nghiêng đầu khá lâu rồi đó. Thẳng đầu lên cho cổ đỡ mỏi nhé!",
        "{name} ơi, giữ đầu thẳng một chút nào, cổ của bạn sẽ thoải mái hơn.",
    ],
    "posture.shoulder_tilt": [
        "Hai vai của bạn đang lệch một bên rồi. Ngồi cân lại cho thẳng lưng nào!",
        "{name} ơi, mình ngồi ngay ngắn lại, hai vai thật cân nhé!",
    ],
    "posture.shoulder_tilt.left": [
        "{name} ơi, vai trái của bạn đang thấp hơn vai phải. Nâng vai trái lên, ngồi cân lại nhé!",
        "Bạn đang nghiêng người sang trái rồi đó. Ngồi thẳng lại cho hai vai cân nào!",
    ],
    "posture.shoulder_tilt.right": [
        "{name} ơi, vai phải của bạn đang thấp hơn vai trái. Nâng vai phải lên, ngồi cân lại nhé!",
        "Bạn đang nghiêng người sang phải rồi đó. Ngồi thẳng lại cho hai vai cân nào!",
    ],
    "posture.chin_rest": [
        "Bạn đang chống cằm à? Bỏ tay xuống, ngồi thẳng lên sẽ tập trung hơn đó!",
        "{name} ơi, chống tay lâu sẽ mỏi lắm. Mình ngồi thẳng lại nhé!",
    ],
    "phone": [
        "{name} ơi, đang giờ học mình cất điện thoại đi nhé. Học xong rồi chơi sau!",
        "Điện thoại đợi được mà. Mình tập trung học thêm một chút nữa nha {name}!",
        "Cất điện thoại ra xa một chút nhé, học xong mình được nghỉ thoải mái luôn!",
    ],
    "break": [
        "Bạn đã học liên tục {minutes} phút rồi, giỏi quá! Đứng dậy vươn vai, nhìn ra xa một chút rồi học tiếp nhé.",
        "{minutes} phút tập trung rồi đó, tuyệt vời! Nghỉ năm phút, uống chút nước cho khỏe nha.",
    ],
    "praise": [
        "Bạn ngồi ngay ngắn được {minutes} phút rồi đấy.",
        "{name} ơi, bạn ngồi học ngay ngắn quá, mình rất tự hào về bạn!",
        "Tư thế chuẩn lắm! Cứ giữ như vậy nhé {name}.",
    ],
    "returned": [
        "Chào mừng bạn quay lại! Mình học tiếp nhé.",
        "{name} về rồi! Mình tiếp tục nào.",
    ],
    "greet.morning": ["Chào buổi sáng {name}! Chúc bạn một ngày thật vui nhé."],
    "greet.afternoon": ["Chào {name}! Buổi chiều của bạn thế nào?", "Chào {name}, hôm nay đi học có gì vui không?"],
    "greet.evening": ["Chào {name}! Tối nay mình cùng học nhé.", "Chào buổi tối {name}! Mình ở đây với bạn nè."],
    "dark": ["Bàn học hơi tối, mình tăng sáng cho bạn nhé.", "Mình bật sáng hơn một chút để bạn nhìn rõ hơn nha."],
    "study_start": [
        "Bắt đầu giờ học nào! Bạn ngồi thẳng lưng vài giây để mình ghi nhớ tư thế chuẩn nhé.",
        "Vào học thôi {name}! Ngồi thẳng lưng giúp mình vài giây nha, mình ghi nhớ tư thế chuẩn.",
    ],
    "calibrate": ["Bạn ngồi thẳng lưng, nhìn về phía trước vài giây nhé, mình ghi nhớ tư thế chuẩn."],
    "calibrated": ["Xong rồi! Mình đã nhớ tư thế chuẩn của bạn. Cố lên nhé!", "Mình nhớ rồi! Học vui nha {name}."],
    "calibration_failed": ["Mình chưa nhìn rõ bạn. Bạn ngồi vào giữa camera rồi nói ghi nhớ tư thế nhé."],
    "calibration_crooked": ["Bạn vẫn đang ngồi lệch nên mình giữ tư thế chuẩn cũ. Khi ngồi thẳng rồi, bạn nói ghi nhớ tư thế nhé."],
    "calibration_retry": ["Bạn đang ngồi hơi lệch. Ngồi thẳng lưng, hai vai cân, nhìn về phía trước nhé, mình ghi nhớ lại."],
    "study_end": [
        "Kết thúc giờ học. Hôm nay bạn đã học {minutes} phút, giỏi lắm!",
        "Xong giờ học rồi! {minutes} phút chăm chỉ, mình tự hào về bạn lắm.",
    ],
    # Spoken when a session ends, chosen by the share of the planned focus time done (study_end_key).
    "study_end.early": [
        "Ơ, mình dừng học sớm thế? Có chuyện gì vậy {name}? Bạn mệt, hay bài khó quá?",
        "Sao {name} kết thúc buổi học sớm vậy? Kể mình nghe với nhé.",
    ],
    "study_end.encourage": [
        "Bạn đã cố gắng rồi đó! Lần sau mình cố thêm một chút nữa nhé, {name} làm được mà!",
        "Khởi đầu tốt lắm {name}! Lần sau mình cùng cố gắng học lâu hơn chút nha.",
    ],
    "study_end.almost": [
        "Giỏi quá {name}! Chỉ còn một chút nữa là đạt mục tiêu rồi, lần sau mình về đích nhé!",
        "Gần chạm mục tiêu luôn rồi đó! Cố thêm chút nữa là trọn vẹn buổi học.",
    ],
    "study_end.praise": [
        "Tuyệt vời {name}! Bạn đã hoàn thành buổi học rồi. Mình tự hào về bạn lắm!",
        "Xuất sắc! Bạn học trọn buổi rồi. Cho bạn một tràng pháo tay nào!",
    ],
    "not_heard": ["Mình chưa nghe rõ, bạn nói lại nhé.", "Bạn nói lại giúp mình được không?"],
    "offline": ["Mình đang bị mất mạng nên chưa trò chuyện được. Nhưng mình vẫn ở đây với bạn nhé!"],
    "no_ai": ["Mình chưa được bật chức năng trò chuyện. Nhờ bố mẹ cài đặt giúp mình nhé!"],
    "limit": ["Hôm nay mình nói chuyện nhiều rồi, để dành mai nói tiếp nhé. Giờ mình tập trung học nào!"],
    "refusal": ["Chuyện đó mình không nói được. Mình nói chuyện khác nhé, bạn đang học môn gì thế?"],
    "lamp_ok": ["Xong rồi!", "Đây nhé!", "Được luôn!"],
    "lamp_study": [
        "Đèn học đây: ánh sáng {light}, sáng {brightness} phần trăm, dịu mắt mà vẫn đủ sáng.",
        "Mình chỉnh đèn sang chế độ học rồi nhé: {light}, {brightness} phần trăm.",
    ],
    "parent_msg": ["Bố mẹ nhắn cho bạn nè: {text}"],
    # entertainment & learning
    "media_music": ["Mình mở nhạc nhé: {title}.", "Nhạc đây: {title}. Chúc bạn nghe vui!"],
    "media_book": ["Mình kể truyện {title} nhé.", "Cùng nghe truyện {title} nào!"],
    "media_book_wait": ["Mình đang chuẩn bị truyện, đợi mình một chút nhé."],
    "media_video": ["Bạn chọn video trên màn hình nhé.", "Video đây, bạn chạm vào video muốn xem nhé."],
    "media_empty": ["Mình chưa có {what} nào. Bố mẹ có thể thêm trong trang phụ huynh nhé."],
    "media_volume": ["Âm lượng {volume} phần trăm."],
    "app_words": ["Cùng học từ mới nào!", "Học từ mới thôi! Bạn chọn chủ đề trên màn hình nhé."],
    "app_games": ["Cùng chơi trò chơi tiếng Anh nào! Bạn chọn trò chơi trên màn hình nhé."],
    "fun_study": ["Đang trong giờ học mà {name}. Học xong mình cùng {what} nhé!",
                  "Mình tập trung học đã nhé, xong giờ học rồi {what} sau."],
    "fun_limit": ["Hôm nay {name} đã xem video và chơi trò chơi {minutes} phút rồi. Mình cho mắt nghỉ ngơi nhé!"],
}


def time_of_day(now: dt.datetime | None = None) -> str:
    h = (now or dt.datetime.now()).hour
    return "morning" if h < 11 else "afternoon" if h < 18 else "evening"


def study_end_key(percent: int) -> str:
    """<30 % asks why the session ended early, 30-60 % encourages, 60-90 % cheers, >=90 % praises."""
    if percent < 30:
        return "study_end.early"
    if percent < 60:
        return "study_end.encourage"
    if percent < 90:
        return "study_end.almost"
    return "study_end.praise"


def pick(key: str, name: str = "", **kw) -> str:
    if key == "greet":
        key = f"greet.{time_of_day()}"
    options = PHRASES.get(key)
    if not options:
        return ""
    text = random.choice(options)
    try:
        text = text.format(name=name or "bạn", **kw)
    except (KeyError, IndexError):
        text = text.replace("{name}", name or "bạn")
    return text
