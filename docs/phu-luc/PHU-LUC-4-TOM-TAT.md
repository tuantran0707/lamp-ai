**BÁO CÁO TÓM TẮT KẾT QUẢ THỰC HIỆN DỰ ÁN DỰ THI**

**Tên dự án dự thi:** LUMI LAMPS 4.0 – Người bạn kết nối ánh sáng, trí tuệ và cảm xúc.

**Lĩnh vực dự thi:** Kĩ thuật điện, điện tử và viễn thông.

**Tóm tắt kết quả:**

- **Mục tiêu:** Chế tạo đèn học giúp học sinh điều chỉnh ánh sáng, tư thế và thời gian tự học, hạn chế lời nhắc gây gián đoạn.

- **Phương pháp nghiên cứu:** Hệ thống lấy tư thế riêng của từng học sinh làm mốc, theo dõi thời gian duy trì tư thế và xét vị trí điện thoại so với tay, mặt. Nhóm so sánh ba ngưỡng chờ nhắc (0, 5 và 20 giây) để phân biệt cử động thoáng qua với tư thế cần điều chỉnh.

- **Quá trình thực hiện:** Nhóm cải tiến đế đèn qua tám phiên bản thiết kế 3D, tận dụng cụm đèn có sẵn và tích hợp camera, màn hình, micro, loa. Raspberry Pi 4 xử lí hình ảnh và giọng nói, ESP32 điều khiển đèn.

- **Kết quả chính:** Hệ thống xử lí tư thế khoảng 7,8 lần/giây trên Raspberry Pi. Trong mô phỏng cúi 8 giây với 5% khung hình nhận diện nhầm, ngưỡng chờ 20 giây giúp giảm số lượt nhắc sai từ 200/200 xuống 0/200 so với ngưỡng 5 giây. Với tư thế sai kéo dài ở cùng mức nhiễu, thời gian nhắc trung bình là 22,8 giây.

- **Ý nghĩa/Kết luận:** Lumi kết hợp nhắc tư thế theo từng người, nhắc nghỉ và điều khiển đèn bằng tiếng Việt ngay cả khi mất Internet. Khi có kết nối, học sinh có thể hỏi đáp nhiều lượt với trợ lí AI dùng mô hình ngôn ngữ lớn Claude. Phụ huynh có thể theo dõi thời gian học, gửi lời nhắn và xem video trực tiếp trong mạng gia đình. Đèn báo cho học sinh biết khi có người xem và không lưu video.
