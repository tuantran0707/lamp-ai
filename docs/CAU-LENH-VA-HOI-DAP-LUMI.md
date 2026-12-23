# Lumi | Câu lệnh giọng nói và hỏi đáp với AI

Gọi **“Lumi ơi”** rồi nói điều bạn muốn. Bạn có thể nói liền một câu, chẳng hạn **“Lumi ơi, bật đèn học”**, hoặc chờ Lumi lắng nghe rồi nói **“Bật đèn học”**.

| Bạn muốn làm gì? | Câu nên thử |
| --- | --- |
| Chỉnh ánh sáng để học | Lumi ơi, bật đèn học. |
| Bắt đầu tính giờ và theo dõi tư thế | Lumi ơi, bắt đầu học. |
| Nghe lịch ngày mai | Lumi ơi, ngày mai học gì? |
| Hỏi AI về buổi học | Lumi ơi, hôm nay mình đã học được bao nhiêu phút? |

**Khi mất Internet**, Lumi có thể xử lý 81 mẫu lệnh điều khiển và 21 câu hỏi thời khóa biểu ngay trên Pi. Để nghe được giọng nói lúc mất mạng, Pi cần chạy Vosk với mô hình tiếng Việt. Nếu Pi đang dùng riêng Azure, hãy xem phần kiểm tra ở cuối tài liệu. Hỏi đáp tự do với Claude cần Internet.

## 1. Danh sách 102 mẫu câu xử lý trên Pi

Mỗi cụm trong dấu ngoặc kép là một cách nói riêng. Với lệnh bật và tắt đèn, hãy nói đúng cụm từ sau khi gọi Lumi. Tránh thêm từ như “giúp mình” để Lumi nhận đúng lệnh.

### Đèn học

| Chức năng | Cách nói |
| --- | --- |
| Bật đèn | “Bật đèn” · “Mở đèn” · “Mở đèn lên” |
| Chọn ánh sáng học tập | “Đèn học” · “Bật đèn học” · “Chế độ học” · “Ánh sáng học tập” · “Ánh sáng chuẩn” |
| Tắt đèn | “Tắt đèn” · “Tắt đèn học” · “Tắt bóng đèn” · “Tắt đèn đi” · “Cho đèn tắt” |
| Tăng độ sáng 20 mức | “Tăng sáng” · “Sáng hơn” · “Sáng lên” · “Tăng độ sáng” |
| Giảm độ sáng 20 mức | “Giảm sáng” · “Tối hơn” · “Tối lại” · “Giảm độ sáng” |
| Đặt độ sáng 100% | “Sáng nhất” · “Sáng tối đa” |
| Chọn ánh sáng vàng | “Ánh sáng vàng” · “Đèn vàng” |
| Chọn ánh sáng trắng | “Ánh sáng trắng” · “Đèn trắng” |
| Chọn ánh sáng trung tính | “Ánh sáng trung tính” · “Đèn trung tính” |

**Mẹo:** “Bật đèn học” áp dụng màu và độ sáng đã cài đặt. Để Lumi bắt đầu tính giờ, hãy nói thêm “Bắt đầu học”.

### Buổi học, tư thế và thời gian

| Chức năng | Cách nói |
| --- | --- |
| Bắt đầu phiên học | “Bắt đầu học” · “Vào học” |
| Kết thúc phiên học | “Kết thúc học” · “Nghỉ học” · “Học xong rồi” |
| Ghi nhận tư thế ngồi chuẩn | “Ghi nhớ tư thế” |
| Nghe giờ hiện tại | “Mấy giờ rồi” |
| Ngừng lời nói của Lumi và tạm dừng nội dung đang phát | “Dừng lại” · “Im lặng” |

Khi dùng “Ghi nhớ tư thế”, hãy ngồi thẳng ở vị trí học thường ngày, để camera nhìn rõ mặt và hai vai. Trong phiên học, Lumi có thể nhắc tư thế, nhắc khi sử dụng điện thoại và báo giờ nghỉ theo cài đặt.

### Thời khóa biểu

Lumi đọc giờ và môn học theo lịch tuần đã lưu trên Pi. Nếu chưa có môn nào cho ngày được hỏi, Lumi sẽ báo lịch trống.

| Ngày | Cách nói |
| --- | --- |
| Hôm nay | “Hôm nay học gì” · “Hôm nay học môn gì” · “Lịch học hôm nay” · “Thời khóa biểu” |
| Ngày mai | “Ngày mai học gì” · “Mai học môn gì” · “Lịch học ngày mai” |
| Thứ hai | “Thứ hai học gì” · “Lịch học thứ hai” |
| Thứ ba | “Thứ ba học gì” · “Lịch học thứ ba” |
| Thứ tư | “Thứ tư học gì” · “Lịch học thứ tư” |
| Thứ năm | “Thứ năm học gì” · “Lịch học thứ năm” |
| Thứ sáu | “Thứ sáu học gì” · “Lịch học thứ sáu” |
| Thứ bảy | “Thứ bảy học gì” · “Lịch học thứ bảy” |
| Chủ nhật | “Chủ nhật học gì” · “Lịch học chủ nhật” |

### Nhạc, truyện, video và tiếng Anh

| Chức năng | Cách nói |
| --- | --- |
| Nghe nhạc | “Mở nhạc” · “Bật nhạc” · “Nghe nhạc” · “Phát nhạc” · “Nhạc thư giãn” |
| Nghe truyện | “Nghe truyện” · “Đọc truyện” · “Kể truyện” · “Sách nói” · “Nghe sách nói” |
| Mở thư viện video | “Xem video” · “Mở video” · “Bật video” · “Xem phim hoạt hình” |
| Học từ vựng | “Học từ mới” · “Học tiếng Anh” · “Học từ vựng” |
| Mở trò chơi | “Chơi trò chơi” · “Chơi game” · “Trò chơi tiếng Anh” |
| Thoát ứng dụng | “Về màn hình chính” · “Thoát ra” |

Nhạc, truyện và video cần có sẵn trên Pi. Cài đặt của phụ huynh có thể giới hạn thời gian hoặc quyền sử dụng các chức năng này trong giờ học.

### Điều khiển nội dung đang phát

| Chức năng | Cách nói |
| --- | --- |
| Chuyển bài | “Bài tiếp theo” · “Bài tiếp” · “Bài khác” · “Chuyển bài” |
| Tạm dừng | “Tạm dừng” |
| Phát tiếp | “Tiếp tục” · “Phát tiếp” · “Nghe tiếp” |
| Dừng phát | “Tắt nhạc” · “Dừng nhạc” · “Tắt video” · “Dừng video” · “Tắt truyện” · “Dừng truyện” · “Dừng phát” |
| Tăng âm lượng 15 mức | “To lên” · “To hơn” · “Vặn to” |
| Giảm âm lượng 15 mức | “Nhỏ lại” · “Nhỏ hơn” · “Vặn nhỏ” |

## 2. Hỏi đáp với AI khi có Internet

Bạn có thể diễn đạt theo cách của mình. Sau khi gọi **“Lumi ơi”**, hãy thử các câu sau. Để trò chuyện, Pi cần kết nối Internet và đã được cấu hình dịch vụ Claude.

### Khám phá khoa học

- Tại sao bầu trời có màu xanh?
- Vì sao chúng ta có ngày và đêm?
- Tại sao tàu thủy bằng sắt mà vẫn nổi?
- Cầu vồng hình thành như thế nào sau cơn mưa?
- Trái Đất cách Mặt Trời bao xa?
- Hãy kể cho mình nghe về hệ Mặt Trời.
- Tại sao lá cây có màu xanh?

### Học Toán

- Phân số là gì? Giải thích bằng cách chia một chiếc bánh nhé.
- Hướng dẫn mình cách tính diện tích hình tròn.
- Hãy đố mình một bài toán lớp 5 và chờ mình trả lời.
- Giải thích cho mình định lý Pythagoras.
- Giúp mình luyện bảng cửu chương 7, mỗi lần hỏi một phép tính.
- Một hộp có 24 chiếc bút chia đều cho 6 bạn. Hãy gợi ý cách làm và để mình tự tìm đáp án.

### Luyện tiếng Anh

- Con mèo trong tiếng Anh gọi là gì?
- Dạy mình năm từ tiếng Anh về gia đình.
- Hãy đặt câu với từ “beautiful”.
- Khi nào mình dùng “is”, khi nào dùng “are”?
- Hãy đố mình một câu tiếng Anh về con vật.
- Hướng dẫn mình giới thiệu bản thân bằng tiếng Anh trong ba câu.

### Ngữ văn và Lịch sử

- Gợi ý cho mình cách mở bài khi viết văn tả mẹ.
- Biện pháp nhân hóa là gì? Cho mình một ví dụ.
- Hãy kể cho mình nghe về Hai Bà Trưng.
- Câu “Có công mài sắt, có ngày nên kim” có nghĩa là gì?
- Giúp mình lập dàn ý cho bài văn tả trường học.

### Trò chuyện và chia sẻ cảm xúc

- Hôm nay mình hơi buồn. Bạn nghe mình kể nhé?
- Mình bị điểm thấp thì phải làm sao?
- Mình không muốn học nữa. Bạn giúp mình tìm cách bắt đầu lại nhé?
- Mình đang thấy áp lực trước bài kiểm tra ngày mai.
- Hãy động viên mình học bài.
- Làm thế nào để tập trung hơn khi làm bài tập?
- Mình vừa cãi nhau với bạn thân. Mình nên nói gì để làm hòa?
- Hãy kể cho mình một câu chuyện vui.

### Hỏi về buổi học hôm nay

Lumi có thể dùng số liệu Pi đã ghi nhận, gồm thời gian học, số lần nhắc tư thế và thời gian phát hiện sử dụng điện thoại.

- Hôm nay mình đã học được bao nhiêu phút?
- Hôm nay mình bị nhắc về tư thế bao nhiêu lần?
- Hôm nay mình đã dùng điện thoại bao lâu trong giờ học?
- Bạn nhận xét giúp mình về buổi học hôm nay được không?
- Dựa vào kết quả hôm nay, mình nên cải thiện điều gì trong buổi học tới?

### Điều chỉnh đèn bằng lời nói tự nhiên

- Chỉnh độ sáng đèn xuống 30 phần trăm.
- Chuyển đèn sang màu vàng với độ sáng 50 phần trăm.
- Mình muốn đọc sách. Hãy chỉnh ánh sáng phù hợp.
- Đặt độ sáng đèn ở mức 75 phần trăm.
- Hãy chuẩn bị ánh sáng để mình làm bài tập.

## 3. Kiểm tra khả năng dùng giọng nói khi mất mạng

Trong Terminal của Raspberry Pi Connect, chạy lệnh sau để xem cấu hình đang lưu trên Pi.

```bash
grep -E '^[[:space:]]*(stt|tts|wake_phrases|vosk_model)[[:space:]]*=' /etc/lamp-ai/lamp-ai.toml
```

| Cấu hình nhận giọng nói | Cách hoạt động |
| --- | --- |
| `stt = "azure"` | Cần Internet để nghe câu đánh thức và nhận lệnh. |
| `stt = "vosk"` | Dùng Vosk trên Pi. Cần cài mô hình tiếng Việt và có đủ từ trong từ điển. |
| `stt = "auto"` | Dùng Vosk cho câu đánh thức và lệnh mẫu. Với câu nói tự do, Lumi có thể dùng Azure nếu đã cấu hình khóa và thử lại bằng Vosk khi cần. |

Để kiểm tra dịch vụ đã nạp bộ nhận diện nào, xem nhật ký lần khởi động hiện tại.

```bash
sudo journalctl -u lamp-brain -b --no-pager | grep -Ei 'Vosk ready|Vosk model|vosk not installed|Azure Speech active|wake phrases not in' | tail -n 10
```

- **Vosk ready** cho biết Vosk đã nạp. Con số trước `commands` là số mẫu câu có đủ từ trong mô hình trên Pi.
- **Azure Speech active for wake and commands** cho biết Lumi đang dùng Azure để nghe câu đánh thức và lệnh.
- **Vosk model not found** cho biết cần kiểm tra thư mục mô hình tại `vosk_model`.

Danh sách 102 mẫu câu được đối chiếu với [bộ lệnh của Lumi](../pi/lamp_ai/commands.py) và [bộ câu hỏi thời khóa biểu](../pi/lamp_ai/timetable.py). Khả năng nghe đúng từng câu còn phụ thuộc vào mô hình, micrô và tiếng ồn xung quanh.
