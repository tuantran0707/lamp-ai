#!/usr/bin/env python3
"""Tính chỉ số đánh giá từ phiếu ghi kiểm thử (CSV) của LUMI LAMPS 2.0.

Chỉ dùng thư viện chuẩn của Python. Chương trình KHÔNG tạo số liệu: mọi kết quả
được tính từ các dòng nhóm đã ghi trong phiếu.

Cách dùng:
  python tinh_chi_so.py nhan-dien phieu-tu-the.csv              # tư thế hoặc điện thoại
  python tinh_chi_so.py nhan-dien phieu-tu-the.csv --theo dieu_kien_sang
  python tinh_chi_so.py loc phieu-bo-loc.csv                    # đối chứng bộ lọc thời gian
  python tinh_chi_so.py giong-noi phieu-giong-noi.csv

Phiếu "nhan-dien" cần các cột: tinh_huong (nhãn thật), he_thong (nhãn hệ thống báo),
tùy chọn thoi_gian_nhac_s và các cột điều kiện (dieu_kien_sang, goc_camera, nguoi_thu).
Phiếu "loc" cần: cau_hinh, kich_ban (ngan | keo_dai), co_nhac (0/1), thoi_gian_nhac_s.
Phiếu "giong-noi" cần: lenh, thuc_hien_dung (0/1), thoi_gian_phan_hoi_s, khoang_cach_m, tieng_on.
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import Counter, defaultdict


def doc_phieu(path: str) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    return [r for r in rows if any(r.values())]


def so(x: str) -> float | None:
    try:
        return float(x.replace(",", "."))
    except (ValueError, AttributeError):
        return None


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:.1f}%" if b else "–"


def thong_ke_thoi_gian(vals: list[float]) -> str:
    if not vals:
        return "không có lượt nào"
    s = f"n = {len(vals)}, trung bình = {statistics.mean(vals):.1f} s, nhỏ nhất = {min(vals):.1f} s, lớn nhất = {max(vals):.1f} s"
    if len(vals) >= 2:
        s += f", độ lệch chuẩn = {statistics.stdev(vals):.1f} s"
    return s


def bang(header: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


# ---------------------------------------------------------------- nhận diện
def nhan_dien(rows: list[dict], tieu_de: str = "") -> None:
    rows = [r for r in rows if r.get("tinh_huong") and r.get("he_thong")]
    if not rows:
        print("Phiếu chưa có dòng nào đủ cột tinh_huong và he_thong.")
        return
    lop = sorted({r["tinh_huong"] for r in rows} | {r["he_thong"] for r in rows})
    m = Counter((r["tinh_huong"], r["he_thong"]) for r in rows)
    n = len(rows)
    dung = sum(m[(c, c)] for c in lop)

    if tieu_de:
        print(f"\n### {tieu_de}\n")
    print(f"Số lượt: {n}\n")
    print("**Ma trận nhầm lẫn** (hàng: tình huống thật, cột: hệ thống báo)\n")
    print(bang(["thật \\ báo"] + lop + ["tổng"],
               [[t] + [str(m[(t, p)]) for p in lop] + [str(sum(m[(t, p)] for p in lop))] for t in lop]))

    print("\n**Chỉ số theo từng loại**\n")
    f1s, out = [], []
    for c in lop:
        tp = m[(c, c)]
        fp = sum(m[(t, c)] for t in lop if t != c)
        fn = sum(m[(c, p)] for p in lop if p != c)
        p = tp / (tp + fp) if tp + fp else None
        rc = tp / (tp + fn) if tp + fn else None
        f1 = 2 * p * rc / (p + rc) if p and rc else (0.0 if p is not None and rc is not None else None)
        if tp + fn:
            f1s.append(f1 or 0.0)
        out.append([c, str(tp + fn), str(tp), str(fp), str(fn),
                    "–" if p is None else f"{p:.2f}", "–" if rc is None else f"{rc:.2f}",
                    "–" if f1 is None else f"{f1:.2f}"])
    print(bang(["loại", "số lượt thật", "TP", "FP", "FN", "Precision", "Recall", "F1"], out))
    print(f"\nAccuracy = {dung}/{n} = {dung / n:.3f}")
    if f1s:
        print(f"F1 trung bình (macro) = {sum(f1s) / len(f1s):.3f}")

    tg = [so(r.get("thoi_gian_nhac_s", "")) for r in rows
          if r["tinh_huong"] == r["he_thong"] and r["tinh_huong"] not in ("dung", "khong_dung")]
    tg = [x for x in tg if x is not None]
    print(f"\nThời gian từ lúc bắt đầu tình huống đến lúc Lumi nhắc (các lượt nhận diện đúng): {thong_ke_thoi_gian(tg)}")


# ---------------------------------------------------------------- bộ lọc thời gian
def loc(rows: list[dict]) -> None:
    nhom = defaultdict(list)
    for r in rows:
        if r.get("cau_hinh") and r.get("kich_ban"):
            nhom[r["cau_hinh"]].append(r)
    if not nhom:
        print("Phiếu chưa có dòng nào đủ cột cau_hinh và kich_ban.")
        return
    out = []
    for ch in sorted(nhom, key=lambda x: so(x) if so(x) is not None else 1e9):
        rs = nhom[ch]
        ngan = [r for r in rs if r["kich_ban"] == "ngan"]
        dai = [r for r in rs if r["kich_ban"] == "keo_dai"]
        sai = sum(r.get("co_nhac") == "1" for r in ngan)
        sot = sum(r.get("co_nhac") != "1" for r in dai)
        tg = [x for x in (so(r.get("thoi_gian_nhac_s", "")) for r in dai if r.get("co_nhac") == "1") if x is not None]
        out.append([ch, f"{sai}/{len(ngan)} ({pct(sai, len(ngan))})", f"{sot}/{len(dai)} ({pct(sot, len(dai))})",
                    f"{statistics.mean(tg):.1f}" if tg else "–"])
    print(bang(["posture_bad_seconds (s)", "Cảnh báo sai (chuyển động ngắn)", "Bỏ sót (ngồi sai kéo dài)",
                "Độ trễ trung bình (s)"], out))


# ---------------------------------------------------------------- giọng nói
def giong_noi(rows: list[dict]) -> None:
    rows = [r for r in rows if r.get("lenh")]
    if not rows:
        print("Phiếu chưa có dòng nào đủ cột lenh.")
        return
    nhom = defaultdict(list)
    for r in rows:
        nhom[(r.get("khoang_cach_m", "?"), r.get("tieng_on", "?"))].append(r)
    out = []
    for (kc, on), rs in sorted(nhom.items()):
        ok = sum(r.get("thuc_hien_dung") == "1" for r in rs)
        tg = [x for x in (so(r.get("thoi_gian_phan_hoi_s", "")) for r in rs if r.get("thuc_hien_dung") == "1") if x is not None]
        out.append([kc, on, str(len(rs)), f"{ok} ({pct(ok, len(rs))})", f"{statistics.mean(tg):.1f}" if tg else "–"])
    print(bang(["khoảng cách (m)", "tiếng ồn", "số lần", "thực hiện đúng", "phản hồi TB (s)"], out))
    theo_lenh = defaultdict(lambda: [0, 0])
    for r in rows:
        theo_lenh[r["lenh"]][0] += 1
        theo_lenh[r["lenh"]][1] += r.get("thuc_hien_dung") == "1"
    print("\n" + bang(["lệnh", "số lần", "đúng"], [[k, str(a), pct(b, a)] for k, (a, b) in sorted(theo_lenh.items())]))


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("loai", choices=["nhan-dien", "loc", "giong-noi"])
    ap.add_argument("phieu")
    ap.add_argument("--theo", help="tách kết quả theo một cột điều kiện, ví dụ dieu_kien_sang")
    a = ap.parse_args()
    rows = doc_phieu(a.phieu)
    if a.loai == "nhan-dien":
        nhan_dien(rows, "Tất cả các lượt")
        if a.theo:
            for k in sorted({r.get(a.theo, "") for r in rows}):
                nhan_dien([r for r in rows if r.get(a.theo, "") == k], f"{a.theo} = {k or '(trống)'}")
    elif a.loai == "loc":
        loc(rows)
    else:
        giong_noi(rows)


if __name__ == "__main__":
    main()
