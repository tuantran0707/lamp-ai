# Ghi chú biên soạn Phụ lục 3, 4, 6, 7 (không nộp kèm hồ sơ)

Các phụ lục trong thư mục này được biên soạn lại ngày 29/11/2026 từ bản nháp `.docx` trong `docs/`, đối chiếu với mã nguồn và cấu hình thực tế. Tệp này liệt kê những gì đã thay đổi và những việc nhóm cần làm trước khi nộp.

## 1. Thay đổi so với bản nháp

| Bản nháp ghi | Hệ thống thực tế | Đã sửa ở |
|---|---|---|
| MediaPipe Pose/Face Landmarker (33 điểm), OpenCV | MoveNet Lightning (17 điểm) + EfficientDet-Lite0, chạy bằng LiteRT | PL3 §1.2, 2.1–2.3, 3.2; PL7 |
| Xác nhận trạng thái khoảng 5 giây | Ghi nhớ tư thế 5 s; làm mượt τ = 3 s; duy trì 20 s (mặc định, chỉnh được); thử nghiệm đối chứng so sánh 0/5/20 s | PL3 §2.2, 2.4, 3.2, 3.3 |
| Phát hiện gù lưng | Không đo trực tiếp (camera phía trước); dùng cúi đầu, ngồi quá gần thay thế | PL3 §2.3, 4.3 |
| Push-to-Talk, nút nhấn vật lý | Từ đánh thức “Lu mi ơi” / “Đèn ơi” (Vosk) + nút nói trên màn hình cảm ứng | PL3 §2.2, 3.2 |
| Màn hình OLED, LED RGB | Màn hình cảm ứng 5 inch, khuôn mặt 8 biểu cảm; LED báo “bố mẹ đang xem” trên ESP32 | PL3, PL4 |
| Pomodoro | Không có trong hệ thống; có nhắc nghỉ sau 45 phút, khen sau 15 phút ngồi đúng | PL3 §1.4, 4.3 (hướng phát triển); PL4 |
| IoT, truyền dữ liệu IoT | Trang web trong mạng Wi-Fi gia đình, không dùng dịch vụ đám mây | PL3 §1.6, 2.3; PL4 |
| Không truyền hình ảnh camera | Có video trực tiếp cho phụ huynh đã đăng nhập (không ghi hình), có chỉ báo người xem | PL3 §1.4, 3.2e; PL4 |
| LED hai kênh PWM/MOSFET tự chế, 3000/4000/5000 K | Đèn Sunhouse APE-01LED điều khiển qua ESP32 + PC817 (phương án B); PWM là phương án dự phòng | PL3 §2.2, 2.3, 3.1 |
| Vỏ 3D, Pi 4 RAM 4 GB | RAM 4 GB đúng (người dùng xác nhận); đế in 3D đã thiết kế (19/11–23/11/2026, thư mục `3d/`), chưa xác minh đã in | PL3 §2.3, 3.1b, Bảng 3.0; PL4; PL6; PL7 |
| Adapter 5 V – 3 A cho Pi, adapter 12 V riêng cho đèn; loa 3,5 mm | Một adapter 12 V – 3 A + mạch hạ áp 12 V → 5 V (5 A) trong đế; 2 loa 40 mm nối cổng loa ReSpeaker | PL3 §2.3, 3.1; tài liệu hệ thống §2, 3.3, 3.6 |
| Trích dẫn [1]–[8] không có danh mục | Thêm danh mục tài liệu tham khảo; [1] và Fu (2026) cần xác minh | PL3 cuối |

## 2. Việc cần làm trước khi nộp

1. **Kiểm thử với người thử và điền số liệu** theo `docs/KE-HOACH-KIEM-THU.md`: các ô [CẬP NHẬT] trong PL3 (Bảng 3.2, 4.1) và các dòng chấm trong PL4; ghi buổi thử vào PL6 (dòng 14) đúng ngày thực hiện. Không điền số ước đoán. Kết quả kiểm thử trên máy tính ngày 30/11/2026 (PL3 Bảng 3.2b) đã có, luôn ghi kèm chữ “mô phỏng”, không chuyển sang cột “thực đo”.
2. **Xác minh trích dẫn**: tài liệu [1] (tiêu chuẩn chiếu sáng) và Fu và cộng sự (2026).
3. **Xác nhận các mục [XÁC NHẬN]** trong PL3: đế 3D đã in và lắp chưa (máy in, thời gian in); trích dẫn [1] và [7].
3b. **Trước khi in đế 3D** (`3d/README.md`): đo linh kiện thật và sửa tham số; cân nhắc đặt `CAM_ELEV = 15` để camera thấy đủ đầu học sinh; tăng độ sâu chữ khắc lên 1 mm; máy in cần bàn in từ 300 mm hoặc chia đôi thân đế. Sau khi lắp, đặt `hflip = true`, `vflip = true` trong mục `[camera]`; mua mạch hạ áp 12 V → 5 V 5 A, adapter 12 V 3 A, mô-đun TTP223, 2 loa 40 mm, đầu HDMI và micro USB bẻ góc 90°.
4. **Lắp khối điều khiển đèn** (ESP32 + PC817) trước buổi trình bày để điều khiển đèn bằng giọng nói và tự tăng sáng chạy trên đèn thật (lỗi ký tự thừa ở dòng 1 của firmware đã được sửa ngày 30/11/2026).
5. **PL6**: ghi nhật ký đúng ngày, đúng người; điền mục III.6 (người hỗ trợ lập trình, nếu có) và III.7 (hỗ trợ có trả phí) đúng thực tế.
6. **PL7**: ghi người trực tiếp sử dụng Claude Code, phạm vi mã nguồn do AI tạo; nhật ký câu lệnh Claude Code đã có ngày (15/11–30/11/2026); xuất nhật ký phiên và xóa mật khẩu, khóa API, email trước khi đính kèm.
7. **Chèn ảnh** vào các vị trí [CHÈN ẢNH]; không chụp rõ mặt người thử nếu chưa có đồng ý.
8. Khi chuyển sang Word: các sơ đồ PNG trong `docs/so-do/` chèn trực tiếp được; Sơ đồ 3.1 của PL3 là Hình 5; Hình 3.1, 3.2, 3.3, 3.4 của PL3 là Hình 13, 15, 17, 19.
