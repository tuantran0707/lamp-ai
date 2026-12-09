"""Prepare the supplied classroom folders for the on-device Lumi library."""
from __future__ import annotations

import argparse
import json
import shutil
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps


SOURCES = {"math": "học liệu toán", "literature": "học liệu văn",
           "skills": "góc kỹ năng mềm", "reading": "góc yêu sách", "science": "khoa hoc tự nhiên",
           "timetable": "thời khóa biểu"}
TITLES = {
    "TKB": "Thời khóa biểu lớp 9/2",
    # Toán
    "Chương I pt và hpt bậc nhất 2 ẩn": "Chương I · Phương trình và hệ phương trình bậc nhất hai ẩn",
    "Chương II pt và bpt bậc nhất 1 ẩn": "Chương II · Phương trình và bất phương trình bậc nhất một ẩn",
    "Chương III căn bậc 2 và căn bậc 3": "Chương III · Căn bậc hai và căn bậc ba",
    "Chương IV Hệ thức lượng trong tam giác vuông": "Chương IV · Hệ thức lượng trong tam giác vuông",
    "Chương V Đường tròn": "Chương V · Đường tròn",
    # Ngữ văn
    "Anh hùng lao động Hồ Quang Cua": "Anh hùng Lao động Hồ Quang Cua",
    "Tổng bí thư Nguyễn Phú Trọng": "Tổng Bí thư Nguyễn Phú Trọng",
    # Kĩ năng sống
    "Semaphore": "Semaphore (cờ truyền tin)",
    "infographic gút dây": "Tổng hợp các nút dây cơ bản",
    "nút chịu kép": "Nút chịu kép", "nút chịu đơn": "Nút chịu đơn", "nút dẹt": "Nút dẹt",
    "nút ghế đơn": "Nút ghế đơn", "nút nối chỉ câu": "Nút nối chỉ câu", "nút sơn ca": "Nút sơn ca",
    "nút số 8": "Nút số 8", "nút thuyền chài": "Nút thuyền chài", "nút thòng lọng": "Nút thòng lọng",
    "nút thợ dệt": "Nút thợ dệt",
    "BLHĐ VÀ NHỮNG ĐIỀU CẦN BIẾT (POKI)": "Bạo lực học đường và những điều cần biết",
    "TRUYỀN THÔNG VỀ PHÒNG, CHỐNG TÁC HẠI CỦA THUỐC LÁ ĐIỆN TỬ - Trung tâm Truyền thông - GDSK Trung ương, Bộ Y tế":
        "Phòng, chống tác hại của thuốc lá điện tử",
    # Góc yêu sách
    "1 PASCAL": "Blaise Pascal", "1.AMPE KHKT": "André-Marie Ampère", "1.NIUTON KHKT": "Isaac Newton",
    "1ARCHIMET": "Archimedes", "1HertzKHKT": "Heinrich Hertz",
    "podcast 1": "Khói bếp trổ hoa", "podcast 2": "Nhắc đến tuổi thơ",
    "podcast 3": "Mọi điều tốt đẹp phải tự mình giành lấy",
    # KHTN
    "Công cơ học PĐ": "Công cơ học", "CÔNG SUẤT": "Công suất", "cƠ NĂNG (PĐ)": "Cơ năng",
    "CO NANG": "Giai điệu Cơ năng", "Công và công suất 2": "Giai điệu Công và công suất",
}
GROUPS = {"KỸ NĂNG TRUYỀN TIN": "Kỹ năng truyền tin", "VIDEO HƯỚNG DẪN GÚT DÂY": "Hướng dẫn thắt nút dây",
          "VIDEO": "Video tuyên truyền", "GIAI DIEU BAI HOC": "Giai điệu bài học"}
TOP_GROUPS = {"skills": "Kỹ năng an toàn", "science": "Video bài giảng"}
POSTER_TITLES = {("science", "CÔNG SUẤT"): "Giai điệu Công suất"}
IMAGES = {".png", ".jpg", ".jpeg"}


def build(source: Path, output: Path) -> None:
    library = {}
    output.mkdir(parents=True, exist_ok=True)
    for category, folder in SOURCES.items():
        directory = source / folder
        if not directory.is_dir():
            raise FileNotFoundError(directory)
        items = []
        for path in sorted(directory.rglob("*"), key=lambda p: p.relative_to(directory).as_posix().casefold()):
            ext = path.suffix.lower()
            if not path.is_file() or ext not in IMAGES | {".mp4"}:
                continue
            item_id = f"{category}-{len(items) + 1:02d}"
            name = item_id + (".webp" if ext in IMAGES else ext)
            group = ""
            if path.parent != directory and category in {"skills", "science"}:
                group = GROUPS.get(unicodedata.normalize("NFC", path.parent.name), path.parent.name)
            elif category == "reading":
                group = "Podcast" if path.stem.casefold().startswith("podcast") else "Chuyện nhà khoa học"
            elif category in TOP_GROUPS:
                group = TOP_GROUPS[category]
            kind = "image" if ext in IMAGES else "video"
            stem = unicodedata.normalize("NFC", path.stem)
            title = POSTER_TITLES.get((category, stem)) if kind == "image" else None
            item = {"id": item_id, "title": title or TITLES.get(stem, stem), "group": group,
                    "kind": kind, "src": f"/learning/file/{name}"}
            if kind == "image":
                with Image.open(path) as image:
                    poster = ImageOps.exif_transpose(image).convert("RGB")
                    poster.thumbnail((2600, 3400), Image.Resampling.LANCZOS)
                    poster.save(output / name, "WEBP", quality=91)
            else:
                shutil.copyfile(path, output / name)
            items.append(item)
        library[category] = items
    pending = output / "catalog.json.tmp"
    pending.write_text(json.dumps(library, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pending.replace(output / "catalog.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Repository root containing the supplied folders")
    parser.add_argument("output", type=Path, help="Output folder to deploy as the Pi's learning data")
    args = parser.parse_args()
    build(args.source, args.output)
