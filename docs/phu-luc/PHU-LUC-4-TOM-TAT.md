# PHỤ LỤC 4. BÁO CÁO TÓM TẮT KẾT QUẢ THỰC HIỆN

SỞ GIÁO DỤC VÀ ĐÀO TẠO THÀNH PHỐ ĐÀ NẴNG
**CUỘC THI KHOA HỌC KĨ THUẬT DÀNH CHO HỌC SINH TRUNG HỌC NĂM HỌC 2026 – 2027**

**Tên dự án dự thi:** LUMI LAMPS 2.0 – Người bạn kết nối ánh sáng, trí tuệ và cảm xúc

**Lĩnh vực dự thi:** Kỹ thuật điện, điện tử và viễn thông

*Đà Nẵng, tháng 11 năm 2026*

---

## Tóm tắt kết quả

### 1. Mục tiêu

Thiết kế đèn học thông minh LUMI LAMPS 2.0 tích hợp điều chỉnh ánh sáng, nhận diện tư thế ngồi và hành vi sử dụng điện thoại, nhắc nhở học tập bằng giọng nói tiếng Việt, tương tác và thống kê giờ học; hướng đến hỗ trợ học sinh tự học tại nhà và bảo vệ quyền riêng tư.

### 2. Phương pháp nghiên cứu

Kết hợp khảo sát nhu cầu, so sánh phương án kỹ thuật, thiết kế và chế tạo nguyên mẫu với thử nghiệm có kiểm soát. Hệ thống được đánh giá qua độ rọi, độ chính xác nhận diện (ma trận nhầm lẫn, Precision, Recall, F1), thời gian phản hồi cảnh báo, thử nghiệm đối chứng bộ lọc thời gian (0 s, 5 s, 20 s), tỉ lệ thực hiện đúng lệnh nói và khả năng hoạt động khi mất Internet.

### 3. Quá trình thực hiện

Dự án thực hiện từ ngày 10/11/2026 đến ngày 29/11/2026, kiểm thử ngày 30/11/2026. Các bước: khảo sát nhu cầu, so sánh giải pháp, thiết kế sơ đồ khối và mạch điện, lắp ráp nguyên mẫu, lập trình các chức năng, tích hợp hệ thống, kiểm thử trong những điều kiện khác nhau, phân tích dữ liệu và điều chỉnh sản phẩm. Trong quá trình hoàn thiện, màn hình OLED được thay bằng màn hình cảm ứng 5 inch; phương án đèn LED tự chế được thay bằng đèn LED thương mại điều khiển qua vi điều khiển ESP32 và linh kiện quang cách ly để bảo đảm an toàn điện. Toàn bộ linh kiện được đặt trong một đế in 3D do nhóm thiết kế bằng mã lệnh (19/11–23/11/2026): mặt trước nghiêng 18° cho màn hình, camera giấu sau mép trên, 2 lỗ micro, 2 loa, 2 ống cắm bút; mô hình được kiểm tra trên máy tính về độ khớp màn hình, đường âm thanh, góc nhìn camera và khả năng in.

### 4. Kết quả chính

LUMI LAMPS 2.0 là đèn học All-in-One dùng máy tính nhúng Raspberry Pi 4. Camera kết hợp AI chạy ngay trên thiết bị (MoveNet nhận 17 điểm mốc cơ thể, EfficientDet-Lite0 phát hiện điện thoại) nhận biết 5 loại tư thế sai (ngồi quá gần, cúi đầu, nghiêng đầu, lệch vai, chống cằm), việc rời bàn và việc cầm điện thoại trong giờ học. Lumi ghi nhớ tư thế chuẩn của từng học sinh và chỉ nhắc khi tư thế sai kéo dài, tránh nhắc khi học sinh chỉ cúi nhặt bút hay lật trang. Học sinh ra lệnh bằng giọng nói tiếng Việt (“Lu mi ơi, bật đèn”) không cần Internet; khuôn mặt Lumi với 8 biểu cảm hiển thị trên màn hình cảm ứng 5 inch. Lumi nhắc nghỉ giải lao sau 45 phút học liên tục, khen khi ngồi đúng 15 phút và tự tăng sáng đèn khi bàn học tối. Phụ huynh xem thống kê thời gian học, số lần nhắc nhở và video trực tiếp trên trang web trong mạng Wi-Fi gia đình. Hình ảnh được phân tích tại thiết bị, không ghi hình; video trực tiếp chỉ dành cho phụ huynh đã đăng nhập và thiết bị báo cho học sinh khi có người đang xem.

- Độ chính xác nhận diện tư thế (F1 trung bình): .......... (với ...... lượt thử)
- Thời gian phản hồi cảnh báo tư thế: .......... (giây)
- Tỉ lệ cảnh báo sai với chuyển động ngắn (thử với người thật): không lọc .......... % / có lọc .......... %
- Mô phỏng bộ lọc thời gian trên máy tính (30/11/2026, 200 lượt mỗi cấu hình): khi cúi ngắn 3 giây, tỉ lệ cảnh báo sai 87% nếu không lọc, 0% khi lọc 5 giây và 20 giây; lọc 20 giây không cảnh báo sai với cử động đến 8 giây, độ trễ nhắc 22,8 giây
- Tỉ lệ phát hiện đúng việc dùng điện thoại: .......... (%)
- Tỉ lệ thực hiện đúng lệnh nói: .......... (%)
- Kiểm thử phần hiểu lệnh tiếng Việt trên văn bản (30/11/2026, 58 câu): 86,2% đúng; lệnh theo mẫu 100%; câu trò chuyện không bị nhầm thành lệnh 100%
- Kiểm thử tự động phần mềm: 16/16 bài đạt
- Tỉ lệ dữ liệu hiển thị đúng trên trang phụ huynh: .......... (%); các chức năng vẫn hoạt động khi mất Internet: ..........
- Kết quả khảo sát mức độ hài lòng của học sinh: ..........

*(Chỉ điền các số trên sau khi đo theo `docs/KE-HOACH-KIEM-THU.md`; số liệu lấy từ Phụ lục 3, Bảng 4.1.)*

### 5. Ý nghĩa / Kết luận

LUMI LAMPS 2.0 góp phần đổi mới thiết bị học tập truyền thống bằng việc tích hợp chiếu sáng thông minh, trí tuệ nhân tạo và tương tác giọng nói trong một người bạn đồng hành đặt trên bàn học. Sản phẩm hỗ trợ cải thiện điều kiện chiếu sáng, nhắc nhở tư thế, duy trì sự tập trung, góp phần hình thành thói quen tự học và kết nối phụ huynh với quá trình học tập của con mà vẫn tôn trọng quyền riêng tư của học sinh. Dự án có ý nghĩa thực tiễn trong giáo dục STEM, vận dụng kiến thức liên môn để giải quyết vấn đề đời sống. Trong tương lai, nhóm hướng đến nâng cao độ chính xác AI qua thử nghiệm trên nhiều học sinh, đo được độ cong lưng, bổ sung chế độ Pomodoro, hoàn thiện giao tiếp tiếng Việt, cho phép phụ huynh truy cập từ xa an toàn và tối ưu chi phí.
