# Lamp-AI (Lumi): đèn học thông minh

Raspberry Pi 4 + Camera v2 + màn hình 5" + ESP32 + micro/loa (ReSpeaker Lite).

Trang phụ huynh chạy riêng bằng Next.js. Xem [hướng dẫn triển khai và kết nối Pi](parent-web/README.md). Pi vẫn phục vụ màn hình cảm ứng và xử lý nhận diện tại chỗ.

| Tính năng | Trạng thái | Ghi chú |
|---|---|---|
| Stream camera cho phụ huynh (WebRTC, có đăng nhập) | ✅ | `http://<pi>:8889/cam` |
| Nhận diện tư thế sai (cúi sát, cúi đầu, nghiêng đầu, lệch vai, chống cằm) | ✅ | Ghi nhớ tư thế chuẩn của từng bé khi bắt đầu học |
| Nhận diện cầm điện thoại trong giờ học | ✅ | Điện thoại ở gần tay hoặc gần mặt |
| Nhắc nghỉ giải lao, khen khi ngồi đúng, chào khi bé tới, tự tăng sáng khi tối | ✅ | |
| Khuôn mặt robot + điều khiển đèn trên màn hình 5" (Electron) | ✅ | 8 biểu cảm |
| Trang phụ huynh: trạng thái thiết bị, điều khiển đèn, Pomodoro, thống kê và cài đặt | ✅ | `parent-web/` trên máy chủ riêng |
| Trò chuyện với Claude, có tính cách, hồ sơ bé, trí nhớ dài hạn | ✅ | Cần `ANTHROPIC_API_KEY` |
| Gọi "Lumi ơi" và nhận lệnh bằng Azure Speech | ✅ | Cần micro, Internet và `AZURE_SPEECH_KEY` |
| Giọng đọc tiếng Việt | ✅ | Azure hoặc giọng đọc cục bộ |
| Điều khiển đèn qua ESP32 (2 phương án phần cứng) | ✅ | Chạy giả lập khi chưa nối ESP32 |

## Cấu trúc

```
pi/                        chạy trên Raspberry Pi
  install.sh               cài đặt / cập nhật toàn bộ (sudo ./install.sh)
  config/                  lamp-ai.toml (cấu hình), secrets.env.example (khóa API), mediamtx.yml
  lamp_ai/
    camera_service.py      giữ camera: stream H.264 + chạy AI hình ảnh (vision.py)
    brain.py               bộ não: luật nhắc nhở, đèn, giọng nói, chat, web
    rules.py, posture.py   logic tư thế / điện thoại / giờ học (có unit test)
    voice.py, speech.py    micro, từ đánh thức, lệnh offline, STT/TTS, loa
    llm.py                 Claude: tính cách + hồ sơ + ghi nhớ + công cụ điều khiển đèn
    lamp.py                giao tiếp ESP32 qua USB serial (JSON) + giả lập
    store.py               dữ liệu trên Pi: hồ sơ, ghi nhớ, nhật ký, thống kê
    web.py                 API cho màn hình và phụ huynh
  web/screen/              giao diện màn hình 5" (khuôn mặt robot)
  web/parent/              trang phụ huynh
  electron/                vỏ Electron toàn màn hình cho màn 5"
  systemd/                 mediamtx, lamp-brain, lamp-camera
  tests/                   pytest
esp32/lamp_controller/     firmware ESP32 (Arduino)
3d/                        đế in 3D: mô hình build123d, kiểm tra, STL (xem 3d/README.md)
```

## Cài đặt trên Pi

```bash
scp -r pi pi@<ip-pi>:~/lamp-ai
ssh pi@<ip-pi>
cd ~/lamp-ai && chmod +x install.sh && sudo ./install.sh
```

Sau khi cài xong, điền khóa API cho giọng nói và trò chuyện nếu dùng dịch vụ trực tuyến:

```bash
sudo nano /etc/lamp-ai/secrets.env      # ANTHROPIC_API_KEY, AZURE_SPEECH_KEY, AZURE_SPEECH_REGION
sudo systemctl restart lamp-brain
sudo reboot                             # để màn hình 5" tự mở giao diện
```

Muốn cập nhật code thì chạy lại `sudo ./install.sh`. Cấu hình, khóa API và dữ liệu được giữ nguyên.

## Sử dụng

**Trên màn hình 5":**
- Bật/tắt đèn, kéo độ sáng, chọn 3 màu ánh sáng.
- **Bắt đầu học:** Lumi nhắc ngồi thẳng 5 giây để ghi nhớ tư thế chuẩn, sau đó bắt đầu theo dõi tư thế và điện thoại.
- **Nói chuyện:** bấm nút mic, hoặc gọi "Lu mi ơi". Khi chưa có micro, nút này mở bàn phím và các câu gợi ý.
- Chạm vào khuôn mặt: Lumi cười. Chạm khi Lumi đang nói: Lumi dừng nói.
- Chip "Bố mẹ đang xem" hiện lên khi có người xem camera, để minh bạch với bé.

Với `[voice]` và `stt = "azure"`, Pi lọc tiếng nói bằng WebRTC VAD rồi gửi từng đoạn âm thanh lên Azure Speech để kiểm tra câu gọi. Hội thoại gần đèn có thể được gửi ngay cả khi bạn chưa gọi Lumi và có thể phát sinh phí. Cả câu gọi và nút nói chuyện đều cần mạng. Khi mất kết nối, Lumi không chuyển sang Vosk. Cài đặt cũ giữ nguyên tệp `/etc/lamp-ai/lamp-ai.toml` khi cập nhật.

Trong mục `[voice]`, `fan_filter = true` bật bộ lọc thông cao 160 Hz và giảm nhiễu thích ứng trên Pi cho cả câu gọi và nút nói chuyện. Bộ lọc ước lượng nền trong khoảng 4 giây gần nhất và thêm 30 ms trễ xử lý theo khung. Để so sánh với âm thanh gốc, đặt `fan_filter = false` rồi chạy `sudo systemctl restart lamp-brain`.

**Lệnh giọng nói** (sau "Lumi ơi") gồm bật đèn · tắt đèn · tăng sáng · giảm sáng · sáng nhất · ánh sáng vàng / trắng / trung tính · bắt đầu học · kết thúc học · mấy giờ rồi · dừng lại · ghi nhớ tư thế.

Câu nói tự do sẽ được gửi tới Claude. Claude cũng điều khiển được đèn khi bé nói kiểu "tối quá", "chói mắt quá".

**Trang phụ huynh** mở qua địa chỉ HTTPS của web sau khi triển khai.
- Theo dõi trạng thái Pi, camera, micro và ESP32. Bật/tắt đèn, chỉnh độ sáng và màu ánh sáng.
- Chọn lịch học Pomodoro và xem thời gian học, nhắc nhở trong tuần.
- Nhắn để Lumi đọc trên loa. Đổi tên gọi và chọn giọng trong Cài đặt.

## Lệnh hữu ích

```bash
journalctl -u lamp-brain -u lamp-camera -f        # log
sudo systemctl restart lamp-brain lamp-camera     # sau khi sửa /etc/lamp-ai/lamp-ai.toml
arecord -l ; aplay -l                             # kiểm tra micro / loa
```

## Khi ReSpeaker Lite về

1. Cắm vào cổng USB. Lumi tự nhận micro trong khoảng 10 giây, không cần cài thêm gì.
2. Sửa `hardware_aec = true` trong `/etc/lamp-ai/lamp-ai.toml` để bé ngắt lời Lumi được, rồi `sudo systemctl restart lamp-brain`.
3. Cắm loa vào cổng loa hoặc jack 3.5mm của ReSpeaker. Lumi tự chọn ReSpeaker làm đầu ra âm thanh, cần thiết để khử tiếng vọng hoạt động.

## Chạy test (trên máy tính)

```bash
cd pi && pip install aiohttp anthropic numpy pytest && python -m pytest -q tests
```
