#!/usr/bin/env python3
"""Vẽ các sơ đồ khối và lưu đồ trong docs/so-do/ (SVG, rồi chụp thành PNG bằng Chrome headless).

Chạy:  python docs/so-do/src/ve_so_do.py            (vẽ tất cả)
       python docs/so-do/src/ve_so_do.py 5 6         (chỉ vẽ Hình 5 và Hình 6)

Quy ước giống bộ tài liệu teach-physics: mũi tên đi thẳng hoặc gấp vuông góc, vào giữa cạnh của
khối kế tiếp; Đ là nhánh đúng, S là nhánh sai; vòng tròn có chữ là điểm nối.
Khi giải thuật trong mã nguồn thay đổi, sửa hình tương ứng ở đây rồi chạy lại.
"""
from __future__ import annotations

import html
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent
FONT = "'Segoe UI', 'Be Vietnam Pro', 'Noto Sans', Arial, sans-serif"
INK = "#1f2937"
FS = 15          # cỡ chữ trong khối
LH = 20          # khoảng cách dòng
SK = 16          # độ xiên của hình bình hành
CHROME = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "google-chrome", "chromium", "chromium-browser",
]


class Node:
    def __init__(self, cx, cy, w, h, shape, text, title=None, dashed=False):
        self.cx, self.cy, self.w, self.h = cx, cy, w, h
        self.shape, self.text, self.title, self.dashed = shape, text, title, dashed

    def port(self, side):
        cx, cy, w, h = self.cx, self.cy, self.w, self.h
        if self.shape == "conn":
            r = w / 2
            return {"top": (cx, cy - r), "bottom": (cx, cy + r), "left": (cx - r, cy), "right": (cx + r, cy)}[side]
        dx = w / 2 - (SK / 2 if self.shape == "io" else 0)
        return {"top": (cx, cy - h / 2), "bottom": (cx, cy + h / 2),
                "left": (cx - dx, cy), "right": (cx + dx, cy)}[side]


class Diagram:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.back: list[str] = []   # nhóm (vẽ dưới cùng)
        self.mid: list[str] = []    # đường nối
        self.front: list[str] = []  # khối và chữ

    # ---- khối -----------------------------------------------------------
    def node(self, cx, cy, w, h, text, shape="rect", title=None, dashed=False):
        n = Node(cx, cy, w, h, shape, text, title, dashed)
        x, y = cx - w / 2, cy - h / 2
        st = f'fill="#fff" stroke="{INK}" stroke-width="1.6"' + (' stroke-dasharray="7 5"' if dashed else "")
        if shape in ("rect", "sub"):
            self.front.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {st}/>')
            if shape == "sub":
                for xx in (x + 10, x + w - 10):
                    self.front.append(f'<line x1="{xx}" y1="{y}" x2="{xx}" y2="{y + h}" stroke="{INK}" stroke-width="1.6"/>')
        elif shape == "term":
            self.front.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" {st}/>')
        elif shape == "io":
            pts = [(x + SK, y), (x + w, y), (x + w - SK, y + h), (x, y + h)]
            self.front.append(f'<polygon points="{_pts(pts)}" {st}/>')
        elif shape == "dec":
            pts = [(cx, y), (x + w, cy), (cx, y + h), (x, cy)]
            self.front.append(f'<polygon points="{_pts(pts)}" {st}/>')
        elif shape == "conn":
            self.front.append(f'<circle cx="{cx}" cy="{cy}" r="{w / 2}" {st}/>')
        lines = [] if text is None else text.split("\n")
        bold_first = shape in ("term", "conn") or title is not None
        if title:
            lines = [title] + lines
        y0 = cy - (len(lines) - 1) * LH / 2 + FS * 0.35
        for i, ln in enumerate(lines):
            weight = ' font-weight="700"' if (bold_first and i == 0) or shape in ("term", "conn") else ""
            self.front.append(f'<text x="{cx}" y="{y0 + i * LH}" text-anchor="middle" font-size="{FS}"{weight}>'
                              f'{html.escape(ln)}</text>')
        return n

    def rect(self, cx, cy, w, h, text, **kw):
        return self.node(cx, cy, w, h, text, "rect", **kw)

    def term(self, cx, cy, text, w=200, h=48):
        return self.node(cx, cy, w, h, text, "term")

    def io(self, cx, cy, w, h, text, **kw):
        return self.node(cx, cy, w, h, text, "io", **kw)

    def dec(self, cx, cy, w, h, text):
        return self.node(cx, cy, w, h, text, "dec")

    def sub(self, cx, cy, w, h, text):
        return self.node(cx, cy, w, h, text, "sub")

    def conn(self, cx, cy, letter="A"):
        return self.node(cx, cy, 40, 40, letter, "conn")

    def group(self, x, y, w, h, title, title_at="top"):
        self.back.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f4f5f7" stroke="#6b7280" '
                         f'stroke-width="1.3" stroke-dasharray="7 5"/>')
        ty = y + 26 if title_at == "top" else y + h - 14
        self.back.append(f'<text x="{x + 16}" y="{ty}" font-size="{FS}" font-weight="700">{html.escape(title)}</text>')

    # ---- đường nối ------------------------------------------------------
    def line(self, pts, label=None, at=None, both=False, dashed=False, head=True, bg=True):
        attrs = f'fill="none" stroke="{INK}" stroke-width="1.6"'
        if head:
            attrs += ' marker-end="url(#ah)"'
        if both:
            attrs += ' marker-start="url(#ah)"'
        if dashed:
            attrs += ' stroke-dasharray="7 5"'
        self.mid.append(f'<polyline points="{_pts(pts)}" {attrs}/>')
        if label:
            self.label(label, *(at or _midpoint(pts)), bg=bg)

    def edge(self, a: Node, b: Node, exit="bottom", enter="top", via=None, yn=None, **kw):
        p1, p2 = a.port(exit), b.port(enter)
        x1, y1 = p1
        x2, y2 = p2
        if exit in ("top", "bottom") and enter in ("top", "bottom"):
            if abs(x1 - x2) < 0.5:
                pts = [p1, p2]
            else:
                ym = via if via is not None else (y1 + y2) / 2
                pts = [p1, (x1, ym), (x2, ym), p2]
        elif exit in ("left", "right") and enter in ("top", "bottom"):
            pts = [p1, (x2, y1), p2]
        elif exit in ("left", "right") and enter in ("left", "right"):
            if abs(y1 - y2) < 0.5:
                pts = [p1, p2]
            else:
                xm = via if via is not None else (x1 + x2) / 2
                pts = [p1, (xm, y1), (xm, y2), p2]
        else:  # top/bottom -> left/right
            pts = [p1, (x1, y2), p2]
        self.line(pts, **kw)
        if yn:
            self.yn(a, exit, yn)

    def yn(self, n: Node, side: str, text: str):
        x, y = n.port(side)
        if side == "right":
            self.label(text, x + 8, y - 9, anchor="start", bg=False)
        elif side == "left":
            self.label(text, x - 8, y - 9, anchor="end", bg=False)
        elif side == "bottom":
            self.label(text, x + 9, y + 17, anchor="start", bg=False)
        else:
            self.label(text, x + 9, y - 8, anchor="start", bg=False)

    def label(self, text, x, y, anchor="middle", bg=True, size=14):
        if bg:
            w = len(text) * size * 0.56 + 10
            x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
            self.front.append(f'<rect x="{x0}" y="{y - size * 0.95}" width="{w}" height="{size * 1.5}" fill="#fff"/>')
        self.front.append(f'<text x="{x}" y="{y + size * 0.1}" text-anchor="{anchor}" font-size="{size}" '
                          f'font-weight="700">{html.escape(text)}</text>')

    # ---- xuất -----------------------------------------------------------
    def svg(self) -> str:
        defs = (f'<defs><marker id="ah" viewBox="0 0 10 10" refX="10" refY="5" markerUnits="userSpaceOnUse" '
                f'markerWidth="11" markerHeight="11" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>')
        body = "\n".join(self.back + self.mid + self.front)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}" fill="{INK}">'
                f'<rect width="100%" height="100%" fill="#fff"/>{defs}\n{body}\n</svg>')


def _pts(pts):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def _midpoint(pts):
    best, bl = None, -1
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        length = abs(x2 - x1) + abs(y2 - y1)
        if length > bl:
            best, bl = ((x1 + x2) / 2, (y1 + y2) / 2), length
    return best


# =========================================================================
# Hình 1. Sơ đồ khối tổng quát
# =========================================================================
def hinh1():
    d = Diagram(1040, 900)
    d.group(690, 40, 330, 230, "KHỐI ÂM THANH")
    d.group(30, 520, 530, 360, "KHỐI ĐIỀU KHIỂN ĐÈN")
    cam = d.rect(460, 200, 240, 64, "Camera Pi v2 (IMX219)", title="KHỐI THU HÌNH")
    loa = d.rect(855, 105, 280, 52, "2 loa 40 mm, 3 W")
    mic = d.rect(855, 215, 280, 60, "ReSpeaker Lite\n2 micro, khử tiếng vọng")
    pi = d.rect(520, 400, 280, 90, "Raspberry Pi 4 Model B", title="KHỐI XỬ LÝ TRUNG TÂM")
    pw = d.rect(160, 360, 230, 76, "Adapter 12 V – 3 A\n+ hạ áp 12 V → 5 V", title="KHỐI NGUỒN")
    fan = d.rect(160, 432, 230, 52, "Quạt 5 V", title="TẢN NHIỆT")
    scr = d.rect(900, 400, 240, 70, "Màn hình cảm ứng 5 inch", title="KHỐI HIỂN THỊ")
    rt = d.rect(700, 560, 200, 64, "Router Wi-Fi", title="KHỐI TRUYỀN THÔNG")
    par = d.rect(700, 680, 260, 60, "Điện thoại / máy tính\ncủa phụ huynh")
    net = d.rect(935, 560, 170, 64, "Internet (tùy chọn)\nClaude API, Azure", dashed=True)
    esp = d.rect(420, 590, 220, 56, "Vi điều khiển ESP32")
    led = d.rect(160, 590, 200, 56, "LED báo\n“bố mẹ đang xem”")
    opto = d.rect(420, 700, 220, 60, "Opto PC817 (chạm hộ)\nhoặc MOSFET (PWM)")
    lamp = d.rect(420, 815, 220, 60, "Đèn Sunhouse APE-01LED\n(vùng cảm ứng + LED)")
    ad12 = d.rect(160, 815, 200, 56, "12 V từ khối nguồn\n(jack 12 V trên đế)")
    pad = d.rect(160, 700, 200, 56, "Điểm chạm TTP223\ntrên nóc đế")

    d.line([cam.port("bottom"), (460, 355)], label="CSI", at=(460, 293))
    d.line([(630, 355), (630, 215), mic.port("left")], label="USB", at=(630, 290), both=True)
    d.edge(mic, loa, "top", "bottom", label="Cổng loa", at=(855, 158))
    d.line([pw.port("right"), (380, 360)])
    d.line([(380, 432), fan.port("right")])
    d.line([(660, 385), (780, 385)], label="HDMI", at=(720, 372), bg=False)
    d.line([(780, 420), (660, 420)], label="USB (cảm ứng)", at=(720, 440), bg=False)
    d.line([(630, 445), (630, 528)], label="Wi-Fi", at=(630, 488), both=True)
    d.edge(rt, par, label="Wi-Fi / LAN", at=(700, 621), both=True)
    d.edge(rt, net, "right", "left", both=True, dashed=True)
    d.line([(420, 445), esp.port("top")], label="USB serial (JSON)", at=(420, 497), both=True)
    d.edge(esp, led, "left", "right")
    d.edge(esp, opto)
    d.edge(opto, lamp)
    d.edge(ad12, lamp, "right", "left")
    d.line([(260, 712), (290, 712), (290, 608), (310, 608)])
    return d


# =========================================================================
# Hình 2. Sơ đồ khối phần mềm
# =========================================================================
def hinh2():
    d = Diagram(1160, 900)
    d.group(20, 20, 1120, 112, "THIẾT BỊ NGOẠI VI VÀ MẠNG")
    d.group(20, 170, 330, 270, "lamp-camera (tự phục hồi)")
    d.group(380, 170, 760, 450, "lamp-brain (Python asyncio)", title_at="bottom")
    d.group(380, 680, 760, 120, "GIAO DIỆN NGƯỜI DÙNG")
    cam = d.rect(275, 88, 200, 52, "Camera Pi v2")
    mic = d.rect(500, 88, 220, 52, "ReSpeaker Lite (micro, loa)")
    esp = d.rect(760, 88, 220, 52, "ESP32 + đèn học")
    net = d.rect(1020, 88, 220, 52, "Internet (tùy chọn)", dashed=True)

    pc2 = d.rect(185, 235, 290, 56, "Picamera2: luồng chính 1280×720\nvà luồng phụ 384×216")
    h264 = d.rect(105, 355, 150, 76, "Mã hóa H.264\nphần cứng\n+ ffmpeg")
    ai = d.rect(260, 355, 140, 76, "AI hình ảnh:\nMoveNet,\nEfficientDet")
    mtx = d.rect(105, 560, 170, 64, "MediaMTX\nRTSP → WebRTC")

    voice = d.rect(500, 240, 200, 60, "Nghe – nói: Vosk,\nSTT, TTS Piper")
    lampb = d.rect(760, 240, 200, 60, "Cầu nối đèn\n(USB serial)")
    chat = d.rect(1020, 240, 200, 60, "Trò chuyện:\nClaude + công cụ")
    coord = d.rect(760, 370, 300, 60, "Điều phối (Brain): sự kiện →\nlời nói, biểu cảm, đèn")
    rule = d.rect(500, 510, 200, 64, "Bộ luật nhắc nhở\n(tư thế, điện thoại,\ngiờ học)")
    webs = d.rect(760, 510, 220, 64, "Máy chủ web: HTTP,\nWebSocket, WHEP")
    store = d.rect(1020, 510, 200, 64, "Lưu trữ: hồ sơ, ghi\nnhớ, nhật ký, thống kê")

    scr = d.rect(640, 750, 260, 56, "Màn hình 5 inch:\nElectron (/screen/)")
    par = d.rect(960, 750, 280, 56, "Trình duyệt phụ huynh\n(/parent/)")

    d.line([cam.port("bottom"), (275, 207)], label="CSI", at=(275, 150))
    d.line([(105, 263), h264.port("top")])
    d.line([(260, 263), ai.port("top")])
    d.edge(h264, mtx, label="RTSP", at=(105, 470))
    d.line([ai.port("right"), (360, 355), (360, 510), rule.port("left")], label="HTTP nội bộ", at=(360, 455))
    d.edge(mic, voice, both=True)
    d.edge(esp, lampb, both=True, label="JSON", at=(760, 160))
    d.edge(net, chat, both=True, dashed=True, label="HTTPS", at=(1020, 160))
    d.line([voice.port("bottom"), (500, 370), coord.port("left")], both=True)
    d.edge(lampb, coord, both=True)
    d.line([chat.port("bottom"), (1020, 370), coord.port("right")], both=True)
    d.line([(660, 400), (660, 445), (500, 445), rule.port("top")], both=True)
    d.edge(coord, webs, both=True)
    d.line([(860, 400), (860, 445), (1020, 445), store.port("top")], both=True)
    d.line([(700, 542), (700, 722)], label="WebSocket", at=(700, 650), both=True)
    d.line([(840, 542), (840, 722)], label="HTTP, WebSocket", at=(840, 610), both=True)
    d.line([mtx.port("bottom"), (105, 860), (960, 860), par.port("bottom")],
           label="WebRTC: video trực tiếp (cần đăng nhập)", at=(530, 860))
    return d


# =========================================================================
# Hình 3. Lưu đồ vòng lặp AI hình ảnh
# =========================================================================
def hinh3():
    d = Diagram(900, 980)
    X0, X1, XL = 380, 720, 110
    s = d.term(X0, 50, "BẮT ĐẦU")
    n1 = d.rect(X0, 140, 340, 64, "Nạp mô hình MoveNet Lightning\nvà EfficientDet-Lite0 (LiteRT)")
    n2 = d.io(X0, 240, 340, 60, "Lấy khung ảnh luồng phụ\n384×216 (YUV420)")
    a1 = d.conn(XL, 240)
    n3 = d.rect(X0, 335, 340, 60, "Tính độ sáng trung bình (luma)\nĐổi YUV → RGB")
    n4 = d.rect(X0, 445, 340, 80, "Thu nhỏ giữ tỉ lệ về 192×192\nMoveNet → 17 điểm mốc\n(x, y, độ tin cậy)")
    d1 = d.dec(X0, 580, 320, 120, "Đã ≥ 1 s từ lần\ndò điện thoại trước?")
    n5 = d.rect(X1, 580, 260, 100, "EfficientDet-Lite0 (320×320):\ngiữ khung lớp “cell phone”\ncó điểm ≥ 0,40")
    n6 = d.io(X0, 735, 380, 80, "Gửi cho bộ não (HTTP nội bộ):\nđiểm mốc, khung điện thoại,\nluma, fps; không gửi ảnh")
    n7 = d.rect(X0, 845, 300, 56, "Chờ cho đủ chu kỳ 1/8 s")
    a2 = d.conn(X0, 935)
    d.edge(s, n1); d.edge(n1, n2); d.edge(a1, n2, "right", "left"); d.edge(n2, n3); d.edge(n3, n4)
    d.edge(n4, d1)
    d.edge(d1, n5, "right", "left", yn="Đ")
    d.edge(d1, n6, yn="S")
    d.edge(n5, n6, via=675)
    d.edge(n6, n7); d.edge(n7, a2)
    return d


# =========================================================================
# Hình 4. Lưu đồ ghi nhớ tư thế chuẩn
# =========================================================================
def hinh4():
    d = Diagram(920, 1290)
    X0, X1, XL = 400, 740, 120
    s = d.term(X0, 50, "BẮT ĐẦU")
    n1 = d.io(X0, 140, 380, 64, "Lumi nhắc: “Bạn ngồi thẳng lưng,\nnhìn về phía trước vài giây nhé”")
    n2 = d.rect(X0, 240, 340, 60, "Hạn kết thúc = t + 5 s\nDanh sách mẫu = rỗng")
    n3 = d.io(X0, 335, 300, 52, "Nhận một mẫu điểm mốc")
    a1 = d.conn(XL, 335)
    d1 = d.dec(X0, 455, 300, 110, "Có người trong\nkhung hình?")
    n4 = d.rect(X0, 600, 360, 100, "Tính 5 đặc trưng: khoảng cách\nhai mắt, chiều cao đầu, góc\nnghiêng đầu, góc nghiêng vai,\nđộ rộng vai; thêm vào danh sách")
    d2 = d.dec(X0, 750, 300, 110, "Đã hết 5 s?")
    a2 = d.conn(XL, 750)
    d3 = d.dec(X0, 900, 360, 130, "Mỗi đặc trưng có ≥ 5 mẫu\n(có khoảng cách mắt hoặc\nchiều cao đầu)?")
    nf = d.io(X1, 900, 250, 80, "Lumi nói: “Mình chưa\nnhìn rõ bạn…”")
    n5 = d.rect(X0, 1050, 360, 64, "Tư thế chuẩn = trung vị các mẫu\nLưu vào settings.json")
    n6 = d.io(X0, 1145, 380, 60, "Lumi nói: “Mình đã nhớ\ntư thế chuẩn của bạn”")
    e = d.term(X0, 1240, "KẾT THÚC")
    d.edge(s, n1); d.edge(n1, n2); d.edge(n2, n3); d.edge(a1, n3, "right", "left"); d.edge(n3, d1)
    d.edge(d1, n4, yn="Đ")
    d.edge(d1, d2, "right", "right", via=X1, yn="S")
    d.edge(n4, d2)
    d.edge(d2, a2, "left", "right", yn="S")
    d.edge(d2, d3, yn="Đ")
    d.edge(d3, nf, "right", "left", yn="S")
    d.edge(d3, n5, yn="Đ")
    d.edge(n5, n6); d.edge(n6, e)
    d.edge(nf, e, "bottom", "right")
    return d


# =========================================================================
# Hình 5. Lưu đồ đánh giá tư thế và nhắc nhở (một loại tư thế)
# =========================================================================
def hinh5():
    d = Diagram(960, 1440)
    X0, X1, XL = 400, 760, 110
    s = d.term(X0, 50, "BẮT ĐẦU")
    n1 = d.io(X0, 140, 380, 64, "Camera thu khung ảnh;\nMoveNet trả về 17 điểm mốc")
    a0 = d.conn(XL, 140)
    n2 = d.rect(X0, 250, 380, 80, "Tính đặc trưng tư thế, so với\ntư thế chuẩn: x = 1 nếu sai,\nx = 0 nếu đúng")
    n3 = d.rect(X0, 360, 380, 64, "Làm mượt theo thời gian (τ = 3 s):\nv ← v + (1 − e^(−Δt/τ))·(x − v)")
    d1 = d.dec(X0, 490, 320, 120, "Cờ đang tắt\nvà v ≥ 0,6?")
    b1 = d.rect(X1, 490, 240, 64, "Bật cờ\nt₀ = t (bắt đầu đếm)")
    d2 = d.dec(X0, 680, 320, 120, "Cờ đang bật\nvà v ≤ 0,4?")
    b2 = d.rect(X1, 680, 240, 64, "Tắt cờ\nĐặt lại bộ đếm t₀")
    c2 = d.conn(X1, 755)
    d3 = d.dec(X0, 830, 300, 110, "Cờ đang bật?")
    c3 = d.conn(X1, 830)
    d4 = d.dec(X0, 985, 360, 130, "Đang giờ học và\nt − t₀ ≥ T_sai (20 s)?")
    c4 = d.conn(X1, 985)
    d5 = d.dec(X0, 1150, 380, 140, "Cách lần nhắc bất kỳ ≥ 60 s\nvà lần nhắc cùng loại\n≥ 300 s?")
    c5 = d.conn(X1, 1150)
    n4 = d.io(X0, 1300, 400, 80, "Nhắc bằng giọng nói, biểu cảm\nlo lắng; ghi sự kiện, cộng số\nlần nhắc")
    c6 = d.conn(X0, 1395)
    d.edge(s, n1); d.edge(a0, n1, "right", "left"); d.edge(n1, n2); d.edge(n2, n3); d.edge(n3, d1)
    d.edge(d1, b1, "right", "left", yn="Đ"); d.edge(d1, d2, yn="S"); d.edge(b1, d2, via=590)
    d.edge(d2, b2, "right", "left", yn="Đ"); d.edge(b2, c2); d.edge(d2, d3, yn="S")
    d.edge(d3, c3, "right", "left", yn="S"); d.edge(d3, d4, yn="Đ")
    d.edge(d4, c4, "right", "left", yn="S"); d.edge(d4, d5, yn="Đ")
    d.edge(d5, c5, "right", "left", yn="S"); d.edge(d5, n4, yn="Đ")
    d.edge(n4, c6)
    return d


# =========================================================================
# Hình 6. Lưu đồ phát hiện sử dụng điện thoại
# =========================================================================
def hinh6():
    d = Diagram(980, 1460)
    X0, X1, XL = 400, 770, 110
    s = d.term(X0, 50, "BẮT ĐẦU")
    n1 = d.io(X0, 140, 380, 64, "Nhận mẫu: 17 điểm mốc\nvà các khung điện thoại")
    a0 = d.conn(XL, 140)
    d1 = d.dec(X0, 295, 400, 150, "Dữ liệu điện thoại còn mới\n(≤ 3 s), có người và\ncó khung điện thoại?")
    d2 = d.dec(X0, 485, 380, 140, "Tâm khung điện thoại\ngần cổ tay hoặc\ngần mũi?")
    x0 = d.rect(X1, 485, 180, 52, "x = 0")
    x1 = d.rect(X0, 625, 180, 52, "x = 1")
    n2 = d.rect(X0, 735, 400, 64, "Làm mượt (τ = 2 s): cờ bật khi\nv ≥ 0,6, tắt khi v ≤ 0,4")
    d3 = d.dec(X0, 875, 320, 120, "Đang giờ học\nvà cờ bật?")
    c3 = d.conn(X1, 875)
    n3 = d.rect(X0, 1005, 340, 56, "Cộng thời gian dùng điện thoại")
    d4 = d.dec(X0, 1165, 420, 170, "Cờ bật liên tục ≥ 10 s,\ncách lần nhắc bất kỳ ≥ 60 s\nvà lần nhắc điện thoại\n≥ 180 s?")
    c4 = d.conn(X1, 1165)
    n4 = d.io(X0, 1325, 400, 64, "Nhắc cất điện thoại; ghi sự kiện,\ncộng số lần nhắc")
    c5 = d.conn(X0, 1415)
    d.edge(s, n1); d.edge(a0, n1, "right", "left"); d.edge(n1, d1)
    d.edge(d1, x0, "right", "top", yn="S"); d.edge(d1, d2, yn="Đ")
    d.edge(d2, x0, "right", "left", yn="S"); d.edge(d2, x1, yn="Đ")
    d.edge(x1, n2); d.edge(x0, n2, via=690)
    d.edge(n2, d3)
    d.edge(d3, c3, "right", "left", yn="S"); d.edge(d3, n3, yn="Đ")
    d.edge(n3, d4)
    d.edge(d4, c4, "right", "left", yn="S"); d.edge(d4, n4, yn="Đ")
    d.edge(n4, c5)
    return d


# =========================================================================
# Hình 7. Lưu đồ quản lý phiên học (có mặt, nghỉ giải lao, khen, ánh sáng)
# =========================================================================
def hinh7():
    d = Diagram(1000, 1240)
    X0, X1, XL = 360, 760, 100
    s = d.term(X0, 50, "BẮT ĐẦU")
    n1 = d.io(X0, 140, 360, 64, "Nhận mẫu; cập nhật cờ có mặt\n(làm mượt τ = 1,5 s)")
    a0 = d.conn(XL, 140)
    d1 = d.dec(X0, 285, 320, 120, "Bé vừa quay\nlại bàn?")
    b1 = d.rect(X1, 285, 330, 124, "Đang học, đã báo rời bàn:\nchào mừng quay lại\nKhông học, vắng ≥ 10 phút: chào\nVắng ≥ 3 phút: đặt lại thời\ngian học liên tục")
    d2 = d.dec(X0, 470, 340, 130, "Đang học và vắng\n≥ 60 s (chưa báo)?")
    b2 = d.rect(X1, 470, 300, 64, "Ghi “rời bàn”;\nbiểu cảm buồn ngủ")
    d3 = d.dec(X0, 655, 380, 150, "Đang học, có mặt, học\nliên tục ≥ 45 phút, cách\nlần nhắc nghỉ ≥ 10 phút?")
    b3 = d.io(X1, 655, 300, 52, "Nhắc nghỉ giải lao")
    d4 = d.dec(X0, 845, 380, 140, "Ngồi đúng liên tục\n≥ 15 phút, cách lần\nkhen ≥ 20 phút?")
    b4 = d.io(X1, 845, 300, 52, "Khen ngợi")
    d5 = d.dec(X0, 1040, 400, 160, "Có mặt, ảnh tối\n(luma < 50) kéo dài\n≥ 20 s, cách lần trước\n≥ 10 phút?")
    b5 = d.rect(X1, 1040, 300, 64, "Tăng sáng đèn (ít nhất 70%)\nvà thông báo")
    c = d.conn(X0, 1195)
    d.edge(s, n1); d.edge(a0, n1, "right", "left"); d.edge(n1, d1)
    for dd, bb, nxt, via in ((d1, b1, d2, 385), (d2, b2, d3, 560), (d3, b3, d4, 755), (d4, b4, d5, 940)):
        d.edge(dd, bb, "right", "left", yn="Đ")
        d.edge(dd, nxt, yn="S")
        d.edge(bb, nxt, via=via)
    d.edge(d5, b5, "right", "left", yn="Đ")
    d.edge(d5, c, yn="S")
    d.edge(b5, c, via=1150)
    return d


# =========================================================================
# Hình 8. Lưu đồ xử lý giọng nói
# =========================================================================
def hinh8():
    d = Diagram(1260, 1170)
    XL, X0, X1, XR = 110, 420, 860, 1150
    s = d.term(X0, 50, "BẮT ĐẦU")
    n1 = d.io(X0, 140, 360, 64, "Đọc khung âm thanh 30 ms\n(16 kHz) từ micro")
    a0 = d.conn(XL, 140)
    d0 = d.dec(X0, 275, 280, 110, "Trạng thái\n= chờ?")
    d1 = d.dec(X0, 430, 360, 130, "Lumi đang nói và không\ncó khử vọng phần cứng?")
    a1 = d.conn(XL, 430)
    n2 = d.rect(X0, 575, 340, 64, "Vosk nhận dạng với ngữ pháp\nnhỏ: từ đánh thức + lệnh")
    d2 = d.dec(X0, 720, 360, 140, "Nghe “Lu mi ơi” /\n“Đèn ơi”, độ tin\ncậy ≥ 0,6?")
    a2 = d.conn(XL, 720)
    d3 = d.dec(X0, 890, 280, 120, "Có lệnh ngay\nsau từ đánh\nthức?")
    cmd1 = d.rect(140, 890, 200, 52, "Thực hiện lệnh")
    a3 = d.conn(140, 975)
    n3 = d.rect(X0, 1030, 340, 64, "Chuyển sang nghe: phát tiếng bíp,\nbiểu cảm lắng nghe")
    a4 = d.conn(X0, 1120)
    l1 = d.rect(X1, 430, 320, 64, "Ghi âm; so năng lượng\nvới nhiễu nền")
    l2 = d.dec(X1, 590, 380, 150, "Im lặng 0,9 s sau khi nói,\nquá 12 s, hoặc 6 s\nkhông nói?")
    b2 = d.conn(XR, 590)
    l3 = d.dec(X1, 775, 340, 140, "Vosk nhận ra lệnh\noffline (độ tin\ncậy ≥ 0,75)?")
    cmd2 = d.rect(XR, 775, 160, 52, "Thực hiện lệnh")
    b3 = d.conn(XR, 860)
    l4 = d.rect(X1, 935, 360, 64, "Chuyển giọng nói thành chữ (Azure\nnếu có khóa, nếu không dùng Vosk)")
    l5 = d.io(X1, 1035, 340, 60, "Gửi câu nói cho bộ\ntrò chuyện (Hình 9)")
    b5 = d.conn(X1, 1125)
    d.edge(s, n1); d.edge(a0, n1, "right", "left"); d.edge(n1, d0)
    d.edge(d0, d1, yn="Đ"); d.edge(d0, l1, "right", "top", yn="S")
    d.edge(d1, a1, "left", "right", yn="Đ"); d.edge(d1, n2, yn="S")
    d.edge(n2, d2)
    d.edge(d2, a2, "left", "right", yn="S"); d.edge(d2, d3, yn="Đ")
    d.edge(d3, cmd1, "left", "right", yn="Đ"); d.edge(cmd1, a3); d.edge(d3, n3, yn="S")
    d.edge(n3, a4)
    d.edge(l1, l2)
    d.edge(l2, b2, "right", "left", yn="S"); d.edge(l2, l3, yn="Đ")
    d.edge(l3, cmd2, "right", "left", yn="Đ"); d.edge(cmd2, b3); d.edge(l3, l4, yn="S")
    d.edge(l4, l5); d.edge(l5, b5)
    return d


# =========================================================================
# Hình 9. Lưu đồ trò chuyện với Claude
# =========================================================================
def hinh9():
    d = Diagram(1120, 1610)
    XL, X0, X1, XB = 150, 520, 900, 1075
    s = d.term(X0, 50, "BẮT ĐẦU")
    n1 = d.io(X0, 140, 380, 60, "Câu nói của bé\n(giọng nói hoặc bàn phím)")
    d1 = d.dec(X0, 275, 320, 120, "Là lệnh offline\nngắn?")
    r1 = d.rect(X1, 275, 260, 64, "Thực hiện lệnh,\ntrả lời ngắn")
    d2 = d.dec(X0, 430, 340, 120, "Đã có khóa\nANTHROPIC_API_KEY?")
    r2 = d.io(X1, 430, 260, 64, "Nói: “Mình chưa được\nbật trò chuyện…”")
    d3 = d.dec(X0, 595, 360, 140, "Phiên cũ im lặng\n> 10 phút hoặc\nđủ 20 lượt?")
    l1 = d.rect(XL, 595, 240, 100, "Kết thúc phiên: Claude\nrút tối đa 4 ghi nhớ,\nlưu trên Pi")
    d4 = d.dec(X0, 770, 320, 120, "Đã đủ 80 lượt\nhôm nay?")
    r3 = d.io(X1, 770, 260, 64, "Nói: “Để dành mai\nnói tiếp nhé”")
    n2 = d.rect(X0, 925, 400, 100, "Lời nhắc hệ thống = tính cách\n+ hồ sơ + ghi nhớ (được cache)\n+ bối cảnh: giờ, phút học,\ntrạng thái đèn")
    n3 = d.io(X0, 1065, 420, 80, "Gửi Claude: lịch sử phiên và\n3 công cụ (set_lamp, set_study_mode,\nget_study_stats)")
    b0 = d.conn(XL, 1065, "B")
    d5 = d.dec(X0, 1215, 340, 130, "Claude yêu cầu\ndùng công cụ\n(tối đa 4 vòng)?")
    l2 = d.rect(XL, 1215, 240, 80, "Thực hiện công cụ,\ngửi kết quả lại")
    b1 = d.conn(XL, 1300, "B")
    n4 = d.rect(X0, 1365, 380, 64, "Làm sạch câu trả lời (bỏ emoji,\nký hiệu); chọn biểu cảm")
    n5 = d.io(X0, 1465, 380, 60, "Đọc câu trả lời (Piper),\nhiện phụ đề")
    e = d.term(X0, 1560, "KẾT THÚC")
    d.edge(s, n1); d.edge(n1, d1)
    d.edge(d1, r1, "right", "left", yn="Đ"); d.edge(d1, d2, yn="S")
    d.edge(d2, r2, "right", "left", yn="S"); d.edge(d2, d3, yn="Đ")
    d.edge(d3, l1, "left", "right", yn="Đ"); d.edge(d3, d4, yn="S"); d.edge(l1, d4, via=690)
    d.edge(d4, r3, "right", "left", yn="Đ"); d.edge(d4, n2, yn="S")
    d.edge(n2, n3); d.edge(b0, n3, "right", "left"); d.edge(n3, d5)
    d.edge(d5, l2, "left", "right", yn="Đ"); d.edge(l2, b1); d.edge(d5, n4, yn="S")
    d.edge(n4, n5); d.edge(n5, e)
    for r in (r1, r2, r3):
        x, y = r.port("right")
        d.line([(x, y), (XB, y)], head=False)
    d.line([(XB, 275), (XB, 1560), e.port("right")])
    return d


# =========================================================================
# Hình 10. Lưu đồ firmware ESP32 (phương án chạm hộ)
# =========================================================================
def hinh10():
    d = Diagram(1060, 1490)
    XL, X0, X1, XB = 110, 420, 820, 1015
    s = d.term(X0, 50, "BẮT ĐẦU")
    n1 = d.rect(X0, 145, 400, 80, "Khởi tạo cổng nối tiếp 115200,\nchân PC817 (GPIO27), LED quyền riêng\ntư (GPIO2), điểm chạm (GPIO32)")
    n2 = d.io(X0, 255, 380, 60, "Gửi {\"evt\":\"hello\"} và\ntrạng thái ban đầu")
    d1 = d.dec(X0, 390, 320, 120, "Nhận đủ một dòng\nJSON từ Pi?")
    a0 = d.conn(XL, 390)
    d2 = d.dec(X0, 550, 300, 110, "Lệnh “set”?")
    r1 = d.rect(X1, 550, 320, 104, "ping → trả “pong”\nget → gửi trạng thái\nindicator → bật/tắt LED\npress, assume → cân chỉnh")
    n3 = d.rect(X0, 700, 400, 64, "Đổi màu: thêm (đích − hiện tại)\nmod 3 lần chạm nhả 150 ms")
    n4 = d.rect(X0, 815, 400, 80, "Đổi độ sáng: thêm một lần giữ\n0,5 s + |Δ| × 3 s / 99 (đi hết một\nchiều trước nếu ngược chiều)")
    n5 = d.io(X0, 925, 380, 60, "Gửi trạng thái ước tính\n(estimated = true)")
    np = d.rect(X0, 1070, 440, 104, "Điểm chạm trên đế (GPIO32): hàng\nđợi rảnh thì chạm tay → đóng PC817;\nnhả → chạm ngắn: màu kế tiếp, giữ:\nđổi độ sáng; gửi trạng thái (touch)")
    d5 = d.dec(X0, 1225, 340, 130, "Hàng đợi có bước\nvà đã đến giờ?")
    a1 = d.conn(XL, 1225)
    n6 = d.rect(X0, 1370, 400, 64, "Đóng hoặc nhả PC817 theo thời\ngian của bước (chạm hộ)")
    a2 = d.conn(X0, 1455)
    d.edge(s, n1); d.edge(n1, n2); d.edge(n2, d1); d.edge(a0, d1, "right", "left")
    d.edge(d1, d2, yn="Đ")
    x, y = d1.port("right")
    d.line([(x, y), (XB, y), (XB, 1070), np.port("right")])
    d.yn(d1, "right", "S")
    d.edge(d2, r1, "right", "left", yn="S")
    x, y = r1.port("right")
    d.line([(x, y), (XB, y)], head=False)
    d.edge(d2, n3, yn="Đ"); d.edge(n3, n4); d.edge(n4, n5); d.edge(n5, np); d.edge(np, d5)
    d.edge(d5, a1, "left", "right", yn="S"); d.edge(d5, n6, yn="Đ"); d.edge(n6, a2)
    return d


# =========================================================================
# Hình 11. Lưu đồ tự phục hồi luồng camera (watchdog)
# =========================================================================
def hinh11():
    d = Diagram(1000, 1120)
    XL, X0, X1 = 110, 420, 800
    s = d.term(X0, 50, "BẮT ĐẦU")
    n0 = d.rect(X0, 140, 240, 52, "Chờ 1 giây")
    a0 = d.conn(XL, 140)
    d1 = d.dec(X0, 275, 360, 130, "Một lần ghi vào\nffmpeg bị kẹt\n> 10 s?")
    r1 = d.rect(X1, 275, 240, 56, "Khởi động lại ffmpeg")
    d2 = d.dec(X0, 475, 360, 130, "Bộ mã hóa không có\nkhung hình mới\n> 20 s?")
    r2 = d.io(X1, 475, 280, 64, "Ghi ngăn xếp các luồng\nvào nhật ký")
    r3 = d.rect(X1, 585, 280, 64, "Thoát; systemd khởi động\nlại dịch vụ sau 3 s")
    e = d.term(X1, 685, "KẾT THÚC")
    d3 = d.dec(X0, 655, 340, 120, "Đã 5 s từ lần hỏi\nMediaMTX trước?")
    a1 = d.conn(XL, 655)
    n1 = d.io(X0, 805, 400, 80, "Hỏi API MediaMTX: luồng sẵn\nsàng? số byte nhận được có\ntăng?")
    d4 = d.dec(X0, 955, 360, 130, "MediaMTX không nhận\nđược dữ liệu\n> 30 s?")
    r4 = d.rect(X1, 955, 240, 56, "Khởi động lại ffmpeg")
    a2 = d.conn(X1, 1040)
    a3 = d.conn(X0, 1075)
    d.edge(s, n0); d.edge(a0, n0, "right", "left"); d.edge(n0, d1)
    d.edge(d1, r1, "right", "left", yn="Đ"); d.edge(d1, d2, yn="S"); d.edge(r1, d2, via=375)
    d.edge(d2, r2, "right", "left", yn="Đ"); d.edge(r2, r3); d.edge(r3, e); d.edge(d2, d3, yn="S")
    d.edge(d3, a1, "left", "right", yn="S"); d.edge(d3, n1, yn="Đ")
    d.edge(n1, d4)
    d.edge(d4, r4, "right", "left", yn="Đ"); d.edge(r4, a2); d.edge(d4, a3, yn="S")
    return d


# =========================================================================
# Hình 12. Lưu đồ khởi động hệ thống
# =========================================================================
def hinh12():
    d = Diagram(1180, 880)
    X0, X1, XR = 330, 830, 1075
    d.group(660, 290, 500, 420, "LUỒNG KẾT NỐI ĐÈN (CHẠY NỀN)")
    s = d.term(X0, 50, "CẤP NGUỒN", w=220)
    n1 = d.rect(X0, 150, 440, 64, "Raspberry Pi khởi động Debian 13;\nkết nối Wi-Fi (ưu tiên mạng nhà)")
    n2 = d.sub(X0, 260, 440, 56, "systemd chạy MediaMTX và lamp-brain")
    n3 = d.rect(X0, 370, 440, 64, "lamp-brain: nạp cấu hình, dữ liệu;\nmở máy chủ web cổng 8080")
    n4 = d.rect(X0, 480, 440, 64, "Bật micro và Vosk; tạo sẵn các câu\nnhắc bằng giọng Piper (chạy nền)")
    n5 = d.sub(X0, 590, 440, 64, "systemd chạy lamp-camera: mở camera,\nphát video, chạy AI hình ảnh")
    n6 = d.rect(X0, 700, 440, 64, "Màn hình: chờ web sẵn sàng, mở Electron\ntoàn màn hình (khuôn mặt Lumi)")
    e = d.term(X0, 810, "SẴN SÀNG", w=220)
    l1 = d.rect(X1, 370, 260, 52, "Tìm cổng USB của ESP32")
    l2 = d.dec(X1, 500, 250, 120, "ESP32 trả lời\n“ping” trong 6 s?")
    r = d.rect(XR, 500, 130, 80, "Bỏ qua cổng\n60 s; tạm\ndùng giả lập")
    l3 = d.rect(X1, 640, 280, 64, "Kết nối; đọc và đồng bộ\ntrạng thái đèn (lệnh get)")
    d.edge(s, n1); d.edge(n1, n2); d.edge(n2, n3); d.edge(n3, n4); d.edge(n4, n5); d.edge(n5, n6); d.edge(n6, e)
    d.edge(n3, l1, "right", "left")
    d.edge(l1, l2)
    d.edge(l2, r, "right", "left", yn="S")
    d.edge(r, l1, "top", "right")
    d.edge(l2, l3, yn="Đ")
    return d


FIGURES = {
    1: ("hinh-1-so-do-khoi-tong-quat", hinh1),
    2: ("hinh-2-so-do-khoi-phan-mem", hinh2),
    3: ("hinh-3-luu-do-ai-hinh-anh", hinh3),
    4: ("hinh-4-luu-do-ghi-nho-tu-the-chuan", hinh4),
    5: ("hinh-5-luu-do-danh-gia-tu-the", hinh5),
    6: ("hinh-6-luu-do-phat-hien-dien-thoai", hinh6),
    7: ("hinh-7-luu-do-quan-ly-phien-hoc", hinh7),
    8: ("hinh-8-luu-do-xu-ly-giong-noi", hinh8),
    9: ("hinh-9-luu-do-tro-chuyen-claude", hinh9),
    10: ("hinh-10-luu-do-firmware-esp32", hinh10),
    11: ("hinh-11-luu-do-tu-phuc-hoi-camera", hinh11),
    12: ("hinh-12-luu-do-khoi-dong-he-thong", hinh12),
}


def find_chrome() -> str | None:
    for c in CHROME:
        if os.path.isabs(c) and os.path.exists(c):
            return c
        if not os.path.isabs(c) and shutil.which(c):
            return shutil.which(c)
    return None


def render(name: str, d: Diagram, chrome: str | None, tmp: Path) -> None:
    svg = d.svg()
    (OUT / "src" / f"{name}.svg").write_text(svg, encoding="utf-8")
    if not chrome:
        return
    page = tmp / f"{name}.html"
    page.write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff">{svg}</body>',
                    encoding="utf-8")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    f"--user-data-dir={tmp / 'profile'}", "--force-device-scale-factor=2",
                    f"--window-size={d.w},{d.h}", f"--screenshot={OUT / (name + '.png')}", page.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    wanted = [int(a) for a in sys.argv[1:]] or list(FIGURES)
    chrome = find_chrome()
    if not chrome:
        print("Không tìm thấy Chrome/Chromium: chỉ xuất SVG trong docs/so-do/src/")
    with tempfile.TemporaryDirectory() as t:
        for k in wanted:
            name, fn = FIGURES[k]
            render(name, fn(), chrome, Path(t))
            print("đã vẽ", name)


if __name__ == "__main__":
    main()
