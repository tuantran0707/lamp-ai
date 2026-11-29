#!/usr/bin/env python3
"""Kiểm thử mô phỏng bộ lọc thời gian của LUMI LAMPS 2.0 (không có người thử).

Chương trình đưa các chuỗi điểm mốc TỔNG HỢP (tạo bằng máy tính) vào đúng bộ luật nhắc nhở
của sản phẩm (`pi/lamp_ai/rules.py`, `posture.py`) với đồng hồ giả lập, rồi đếm số lần Lumi nhắc.
Mỗi khung hình có xác suất p bị "nhận diện nhầm" (đảo đúng/sai) để mô phỏng lỗi của mô hình AI.

Kết quả là kết quả MÔ PHỎNG thuật toán, không thay thế thử nghiệm với người thật (TN1, TN2).

Chạy:  python docs/kiem-thu/mo_phong_bo_loc.py            (mặc định 200 lượt mỗi ô, hạt giống 2026)
       python docs/kiem-thu/mo_phong_bo_loc.py --luot 500 --seed 1
"""
from __future__ import annotations

import argparse
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pi"))
from lamp_ai.posture import compute_metrics  # noqa: E402
from lamp_ai.rules import RuleEngine  # noqa: E402

FW, FH = 384, 216
FPS = 8.0
CAU_HINH = (0, 5, 20)          # posture_bad_seconds cần so sánh
NHIEU = (0.05, 0.15)           # xác suất một khung hình bị nhận diện nhầm
NGAN = (1, 2, 3, 5, 8)         # thời gian các chuyển động ngắn (giây)


def khung(cui_dau: bool, rng: random.Random) -> list[list[float]]:
    """17 điểm mốc MoveNet (x, y, độ tin cậy) của người ngồi trước camera."""
    ny = 0.50 if cui_dau else 0.35          # cúi đầu: mũi và mắt hạ xuống gần vai
    j = lambda: rng.gauss(0, 0.004)          # rung nhẹ của điểm mốc
    kp = [[0.5, 0.9, 0.0] for _ in range(17)]
    kp[0] = [0.50 + j(), ny + j(), 0.9]                    # mũi
    kp[1] = [0.47 + j(), ny - 0.03 + j(), 0.9]             # mắt trái
    kp[2] = [0.53 + j(), ny - 0.03 + j(), 0.9]             # mắt phải
    kp[5] = [0.38 + j(), 0.60 + j(), 0.9]                  # vai trái
    kp[6] = [0.62 + j(), 0.60 + j(), 0.9]                  # vai phải
    kp[9] = [0.30, 0.95, 0.1]                              # cổ tay (ngoài khung, độ tin cậy thấp)
    kp[10] = [0.70, 0.95, 0.1]
    return kp


def chay(kich_ban: list[tuple[float, bool]], cau_hinh: int, p: float, rng: random.Random):
    """Trả về danh sách thời điểm Lumi nhắc tư thế (tính từ đầu kịch bản)."""
    base = compute_metrics(khung(False, random.Random(0)), FW, FH)
    eng = RuleEngine({"posture_bad_seconds": cau_hinh, "alert_gap_s": 60, "posture_cooldown_s": 300},
                     baseline={k: base[k] for k in ("eye_dist", "head_height", "head_tilt", "shoulder_tilt", "shoulder_w")})
    eng.set_study(True, 0.0)
    t, nhac = 0.0, []
    for dur, cui in kich_ban:
        end = t + dur
        while t < end:
            sai_that = cui if rng.random() >= p else not cui
            for ev in eng.update({"frame": (FW, FH), "kp": khung(sai_that, rng), "luma": 120}, t):
                if ev.kind == "posture":
                    nhac.append(t)
            t += rng.uniform(0.9, 1.1) / FPS
    return nhac


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--luot", type=int, default=200)
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    n = a.luot
    print(f"Mô phỏng: {n} lượt mỗi ô, {FPS:.0f} khung/giây, hạt giống {a.seed}\n")

    for p in NHIEU:
        print(f"### Xác suất nhận diện nhầm mỗi khung p = {p:.2f}\n")
        print("| T_sai (s) | " + " | ".join(f"Cảnh báo sai, cúi {d} s" for d in NGAN)
              + " | Báo nhầm khi ngồi đúng 5 phút | Bỏ sót (ngồi sai 40 s) | Độ trễ TB ± ĐLC (s) |")
        print("|---|" + "---|" * (len(NGAN) + 3))
        for ch in CAU_HINH:
            o = []
            for d in NGAN:
                sai = sum(bool(chay([(10, False), (d, True), (30, False)], ch, p, rng)) for _ in range(n))
                o.append(f"{100 * sai / n:.1f}%")
            dung = sum(bool(chay([(300, False)], ch, p, rng)) for _ in range(n))
            tre, sot = [], 0
            for _ in range(n):
                al = [x - 10 for x in chay([(10, False), (40, True)], ch, p, rng) if x >= 10]
                if al:
                    tre.append(al[0])
                else:
                    sot += 1
            tb = f"{statistics.mean(tre):.1f} ± {statistics.stdev(tre):.1f}" if len(tre) > 1 else "–"
            print(f"| {ch} | " + " | ".join(o) + f" | {100 * dung / n:.1f}% | {100 * sot / n:.1f}% | {tb} |")
        print()


if __name__ == "__main__":
    main()
