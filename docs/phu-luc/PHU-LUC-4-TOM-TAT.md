# BÁO CÁO TÓM TẮT KẾT QUẢ THỰC HIỆN DỰ ÁN

**Tên dự án:** LAMP AI 4.0 – Đèn học thông minh tích hợp trợ lý Lumi

**Lĩnh vực:** Kĩ thuật điện, điện tử và viễn thông

LAMP AI 4.0 đã tích hợp chiếu sáng, AI nhận diện, quản lí phiên học, tương tác tiếng Việt, Góc Vui Học và trang phụ huynh. Raspberry Pi 4 xử lí tại thiết bị; ESP32 điều khiển đèn. Claude và Azure Speech là dịch vụ tùy chọn cần Internet.

## 1. Mục tiêu và chức năng

- **Học sinh:** điều khiển đèn; nhận nhắc tư thế, điện thoại và giờ nghỉ; sử dụng Lumi, học 103 từ tiếng Anh/10 chủ đề, bốn trò chơi, sách nói, nhạc và video.
- **Phụ huynh:** theo dõi phiên học, thống kê, nhật kí và tiến độ; quản lí hồ sơ, nội dung, giới hạn vui học; gửi lời nhắn và điều khiển đèn.
- **Ánh sáng:** tự tăng sáng theo độ tối ảnh camera (ngưỡng mặc định 50/255 trong 20 giây). BH1750 GY-302 được lắp; chức năng này hiện dùng camera.

## 2. Cấu tạo và nguyên lí vận hành

| Bộ phận | Thành phần chính |
|---|---|
| Xử lí và hình ảnh | Raspberry Pi 4 (4 GB), Camera Pi v2 IMX219 |
| Tương tác | Màn hình cảm ứng 5 inch, ReSpeaker Lite, hai micro và loa |
| Điều khiển đèn | ESP32, PC817, TTP223, Sunhouse APE-01LED 12 V |
| Cảm biến và cơ khí | BH1750 GY-302, đế PETG, nguồn 12 V, hạ áp 5 V, quạt |

Camera AI dùng MoveNet Lightning nhận diện tư thế và EfficientDet-Lite0 phát hiện điện thoại. Tư thế được hiệu chuẩn 5 giây; bộ lọc xác nhận tư thế sai 20 giây, điện thoại 10 giây. Raspberry Pi gửi lệnh qua USB serial cho ESP32 mô phỏng thao tác chạm đèn. Vosk và Piper hỗ trợ tiếng Việt ngoại tuyến; video trực tiếp yêu cầu phụ huynh đăng nhập và không được lưu thành bản ghi.

## 3. Quá trình thực hiện

Nhóm lựa chọn linh kiện và mô hình AI, thiết kế tám phiên bản đế 3D, phát triển phần mềm/firmware, tích hợp phần cứng và kiểm thử hệ thống.

## 4. Kết quả kiểm chứng

| Nội dung | Kết quả |
|---|---|
| Kiểm thử phần mềm | 32/32 bài đạt (08/12/2026) |
| Vận hành trên Pi | AI tư thế khoảng 7,8 lần/giây; CPU 58–66 °C có quạt; video chạy 20 phút |
| Lệnh tiếng Việt | 50/58 câu đúng (86,2%) trong kiểm thử văn bản |
| Mô phỏng bộ lọc | Với cúi 8 giây, nhiễu 5%, cảnh báo sai là 100%, 100%, 0% tại ngưỡng 0, 5, 20 giây; độ trễ ngưỡng 20 giây khoảng 22,8 giây |
| Chi phí dự toán | Khoảng 3.300.000 đồng theo cấu hình trong hồ sơ |

## 5. Kết luận

LAMP AI 4.0 đã hoàn thiện các chức năng chính trên Raspberry Pi 4 và ESP32, kết hợp AI tại chỗ, điều khiển đèn và công cụ học tập. Đây là thiết bị hỗ trợ học tập, không chẩn đoán sức khỏe; kết quả mô phỏng và kiểm thử văn bản không đại diện cho mọi tình huống thực tế.
