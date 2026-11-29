#!/usr/bin/env python3
"""Kiểm thử phần hiểu lệnh tiếng Việt của LUMI LAMPS 2.0 trên văn bản (không qua micro).

Mỗi câu thử được đưa qua đúng hai hàm của sản phẩm: `strip_wake` (bỏ câu gọi "lu mi ơi"/"đèn ơi")
và `match_command` (nhận ra lệnh hay chuyển sang trò chuyện). So sánh với kết quả mong đợi.

Phép thử này KHÔNG đo nhận dạng giọng nói (micro, khoảng cách, tiếng ồn); phần đó thuộc TN6.

Chạy:  python docs/kiem-thu/kiem_thu_lenh_van_ban.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pi"))
from lamp_ai.commands import match_command, strip_wake  # noqa: E402

WAKES = ["lu mi ơi", "đèn ơi"]          # pi/config/lamp-ai.toml

# (câu thử, nhóm lệnh mong đợi; None = không phải lệnh, chuyển sang trò chuyện)
CAU_THU: list[tuple[str, str | None]] = [
    ("Lu mi ơi, bật đèn", "bat_den"), ("mở đèn", "bat_den"), ("Lu mi ơi bật đèn giúp mình", "bat_den"),
    ("tắt đèn", "tat_den"), ("Đèn ơi, tắt đèn", "tat_den"), ("Lu mi ơi tắt đèn đi", "tat_den"),
    ("tăng sáng", "tang_sang"), ("Lu mi ơi, sáng hơn", "tang_sang"), ("cho đèn sáng lên chút", "tang_sang"),
    ("giảm sáng", "giam_sang"), ("tối hơn", "giam_sang"), ("Lu mi ơi giảm độ sáng đi", "giam_sang"),
    ("sáng nhất", "sang_nhat"), ("Lu mi ơi, sáng tối đa", "sang_nhat"), ("cho mình sáng nhất nhé", "sang_nhat"),
    ("ánh sáng vàng", "den_vang"), ("Lu mi ơi đèn vàng", "den_vang"), ("chuyển sang ánh sáng vàng", "den_vang"),
    ("ánh sáng trắng", "den_trang"), ("đèn trắng", "den_trang"), ("Lu mi ơi chuyển đèn trắng", "den_trang"),
    ("ánh sáng trung tính", "trung_tinh"), ("Đèn ơi, đèn trung tính", "trung_tinh"),
    ("bắt đầu học", "bat_dau_hoc"), ("Lu mi ơi, vào học", "bat_dau_hoc"), ("mình bắt đầu học nhé", "bat_dau_hoc"),
    ("kết thúc học", "ket_thuc_hoc"), ("học xong rồi", "ket_thuc_hoc"), ("Lu mi ơi, nghỉ học", "ket_thuc_hoc"),
    ("mấy giờ rồi", "may_gio"), ("Lu mi ơi, mấy giờ rồi", "may_gio"), ("bây giờ là mấy giờ rồi", "may_gio"),
    ("dừng lại", "dung"), ("im lặng", "dung"), ("Lu mi ơi dừng lại đi", "dung"),
    ("ghi nhớ tư thế", "ghi_nho"), ("Lu mi ơi, ghi nhớ tư thế", "ghi_nho"), ("hãy ghi nhớ tư thế của mình", "ghi_nho"),
    # Câu nói tự nhiên, dài hoặc khác mẫu (khó hơn)
    ("Lumi ơi bật đèn lên giúp mình với", "bat_den"), ("bật cái đèn lên", "bat_den"),
    ("tăng độ sáng lên một chút nữa đi", "tang_sang"), ("tối quá lu mi ơi", "tang_sang"),
    ("đèn chói quá giảm sáng xuống giúp mình", "giam_sang"), ("tắt cái đèn đi", "tat_den"),
    ("Lu mi ơi cho mình bắt đầu học nha", "bat_dau_hoc"), ("lu mi ơi bây giờ mấy giờ rồi vậy", "may_gio"),
    ("thôi lu mi im lặng đi", "dung"), ("đổi sang đèn vàng cho dịu mắt", "den_vang"),
    # Câu trò chuyện: phải chuyển sang trò chuyện, không được hiểu nhầm thành lệnh
    ("hôm nay ở lớp cô giáo khen mình làm bài tốt lắm", None),
    ("bạn ơi mình không hiểu bài toán phân số này", None),
    ("tại sao bầu trời lại có màu xanh vậy", None),
    ("mình mệt quá muốn nghỉ một chút rồi học tiếp", None),
    ("ngày mai mình có bài kiểm tra tiếng anh", None),
    ("kể cho mình nghe một câu chuyện vui đi", None),
    ("hôm qua lúc tắt đèn đi ngủ mình bị mơ thấy ác mộng", None),
    ("bạn có biết vì sao đèn học nên để ánh sáng trắng không", None),
    ("mình học xong rồi nhưng vẫn chưa hiểu bài hình học hôm nay lắm", None),
    ("cảm ơn lu mi nhé", None),
]

NHOM = {
    "bat_den": {"lamp": {"power": True}}, "tat_den": {"lamp": {"power": False}},
    "tang_sang": {"lamp_delta": 20}, "giam_sang": {"lamp_delta": -20},
    "sang_nhat": {"lamp": {"power": True, "brightness": 100}},
    "den_vang": {"lamp": {"power": True, "mode": "warm"}}, "den_trang": {"lamp": {"power": True, "mode": "cool"}},
    "trung_tinh": {"lamp": {"power": True, "mode": "neutral"}},
    "bat_dau_hoc": {"study": True}, "ket_thuc_hoc": {"study": False}, "may_gio": {"time": True},
    "dung": {"stop": True}, "ghi_nho": {"calibrate": True},
}


def nhom_cua(action: dict | None) -> str | None:
    if action is None:
        return None
    return next((k for k, a in NHOM.items() if a == action), "khac")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    dung_lenh = sai_lenh = dung_chat = sai_chat = 0
    loi = []
    for cau, mong in CAU_THU:
        _, phan_con = strip_wake(cau, WAKES)
        m = match_command(phan_con)
        thuc = nhom_cua(m[1] if m else None)
        ok = thuc == mong
        if mong is None:
            dung_chat += ok
            sai_chat += not ok
        else:
            dung_lenh += ok
            sai_lenh += not ok
        if not ok:
            loi.append((cau, mong or "trò chuyện", thuc or "trò chuyện"))
    n_lenh, n_chat = dung_lenh + sai_lenh, dung_chat + sai_chat
    tong = n_lenh + n_chat
    print(f"Số câu thử: {tong} ({n_lenh} câu lệnh thuộc 13 nhóm, {n_chat} câu trò chuyện)")
    print(f"Câu lệnh được hiểu đúng: {dung_lenh}/{n_lenh} = {100 * dung_lenh / n_lenh:.1f}%")
    print(f"Câu trò chuyện không bị hiểu nhầm thành lệnh: {dung_chat}/{n_chat} = {100 * dung_chat / n_chat:.1f}%")
    print(f"Tổng đúng: {dung_lenh + dung_chat}/{tong} = {100 * (dung_lenh + dung_chat) / tong:.1f}%")
    if loi:
        print("\nCác câu sai:")
        print("| Câu thử | Mong đợi | Kết quả |\n|---|---|---|")
        for c, m, t in loi:
            print(f"| {c} | {m} | {t} |")


if __name__ == "__main__":
    main()
