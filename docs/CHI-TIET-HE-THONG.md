# CHI TIẾT HỆ THỐNG LAMP AI 4.0

## Giới thiệu

**LAMP AI 4.0** là đèn học thông minh tích hợp trợ lý Lumi, được thiết kế để hỗ trợ học sinh trong quá trình tự học tại nhà. Hệ thống kết hợp chiếu sáng, nhận diện tư thế và điện thoại, quản lý phiên học, tương tác tiếng Việt, nội dung vui học và công cụ đồng hành dành cho phụ huynh.

Giá trị của sản phẩm nằm ở việc phối hợp các mô-đun phần cứng và phần mềm trong một thiết bị thống nhất. Hệ thống hỗ trợ thói quen học tập; không phải thiết bị y tế và không chẩn đoán bệnh hoặc dị tật tư thế.

### Tóm tắt cách hệ thống hoạt động

```text
Camera / micro / thao tác chạm
             ↓
Raspberry Pi: nhận dữ liệu → phân tích → áp dụng luật
             ↓
Màn hình / loa / ESP32 điều khiển đèn
             ↓
Lưu thống kê cục bộ và cập nhật trang phụ huynh
```

Nhận diện hình ảnh và các lệnh điều khiển ngắn được xử lý tại thiết bị. Chỉ hội thoại mở hoặc dịch vụ giọng nói trực tuyến mới cần Internet. Video trực tiếp chỉ mở cho phụ huynh đã xác thực.

## 1. Chức năng

### 1.1. Chiếu sáng và điều khiển đèn

- Điều khiển đèn Sunhouse APE-01LED 12 V: bật/tắt, đổi giữa ánh sáng trắng, vàng và trung tính, thay đổi độ sáng.
- Cung cấp chế độ **Đèn học**; cấu hình mặc định là màu trung tính ở độ sáng 60%. Người dùng có thể thay đổi thiết lập.
- Nhận thao tác từ màn hình cảm ứng, câu lệnh tiếng Việt hoặc điểm chạm TTP223 đặt trên đế.
- Tự tăng sáng khi có người tại bàn và hình ảnh camera cho thấy môi trường tối liên tục 20 giây theo ngưỡng đã cài đặt. Cấu hình mặc định dùng ngưỡng độ sáng ảnh 50/255.
- Cảm biến ánh sáng **BH1750 GY-302** được lắp trong hệ thống để đo cường độ ánh sáng theo lux. Firmware ESP32 hiện chưa đọc dữ liệu cảm biến; vì vậy điều khiển tự tăng sáng hiện dựa trên độ sáng ảnh camera, không dựa trên số đo BH1750.

### 1.2. Nhận diện tư thế và hiện diện

Camera phía trước cung cấp hình ảnh cho mô hình MoveNet Lightning. Hệ thống phân tích 17 điểm mốc cơ thể và các đặc trưng hình học để nhận biết:

- Ngồi quá gần bàn hoặc camera.
- Cúi đầu.
- Nghiêng đầu.
- Lệch vai.
- Chống cằm hoặc đưa tay gần mặt.
- Có mặt tại bàn hoặc rời khỏi bàn.

Người học có thể ghi nhớ tư thế tham chiếu trong 5 giây. Hệ thống lấy các mẫu hợp lệ làm chuẩn cá nhân, sau đó so sánh tư thế hiện tại theo tỉ lệ và góc thay vì chỉ dựa vào tọa độ tuyệt đối. Cách làm này hỗ trợ thích nghi với khoảng cách ngồi và vóc dáng khác nhau.

Các dấu hiệu được tính từ các điểm mốc đáng tin cậy như sau:

| Dấu hiệu | Cách tính / điều kiện mặc định | Cách hiểu |
|---|---|---|
| Ngồi quá gần | Khoảng cách hai mắt trong ảnh lớn hơn 1,30 lần giá trị chuẩn | Mặt chiếm nhiều khung hình hơn lúc ghi nhớ tư thế |
| Cúi đầu | Chiều cao mũi so với đường vai thấp hơn 0,60 lần giá trị chuẩn | Đầu hạ thấp so với tư thế tham chiếu |
| Nghiêng đầu | Góc đường nối hai mắt lệch chuẩn trên 15° | Đầu nghiêng đáng kể so với tư thế đã ghi nhớ |
| Lệch vai | Góc đường nối hai vai lệch chuẩn trên 10° | Hai vai không còn gần ngang như tư thế tham chiếu |
| Chống cằm | Cổ tay nằm gần mũi hơn 2,2 lần khoảng cách hai mắt | Dùng tay gần mặt làm dấu hiệu gần đúng của chống cằm |

Một người được coi là có mặt khi tối thiểu 3 trong 5 điểm lõi (mũi, hai mắt, hai vai) có độ tin cậy từ 0,3. Đây là quy tắc hình học từ camera phía trước; hệ thống không quan sát được mọi mặt phẳng cơ thể.

### 1.3. Phát hiện điện thoại và nhắc nhở

EfficientDet-Lite0 phát hiện điện thoại trong ảnh. Bộ xử lý tiếp tục xét vị trí điện thoại so với cổ tay hoặc khuôn mặt và thời gian duy trì, nhờ đó phân biệt tốt hơn điện thoại đang được sử dụng với điện thoại chỉ đặt trên bàn.

Để tránh phản hồi với một chuyển động thoáng qua, hệ thống làm mượt kết quả theo thời gian và chỉ phát lời nhắc khi trạng thái kéo dài. Các mốc cấu hình hiện tại gồm:

| Tham số | Giá trị mặc định | Ý nghĩa |
|---|---:|---|
| Thời gian ghi nhớ tư thế | 5 giây | Thu mẫu tư thế tham chiếu cá nhân |
| Bộ lọc tư thế | τ = 3 giây | Làm mượt kết quả nhận diện tư thế |
| Ngưỡng bật/tắt trạng thái sai | 0,6 / 0,4 | Tạo độ trễ hai chiều, hạn chế trạng thái chập chờn |
| Thời gian duy trì tư thế sai | 20 giây | Xác nhận trước khi nhắc |
| Thời gian xác nhận dùng điện thoại | 10 giây | Tránh nhắc do điện thoại xuất hiện ngắn |
| Thời gian giữa các lần nhắc điện thoại | 180 giây | Hạn chế lặp lại cảnh báo điện thoại |
| Khoảng cách tối thiểu giữa các lời nhắc | 60 giây | Hạn chế nhắc dồn |
| Lặp lại cùng một lỗi | 300 giây | Giãn khoảng cách giữa hai lời nhắc cùng loại |
| Xác nhận vắng mặt | 60 giây | Ghi nhận học sinh đã rời bàn trong phiên học |
| Chào khi quay lại ngoài phiên học | Vắng ít nhất 10 phút | Chào khi người học quay lại sau thời gian dài |
| Xác nhận bàn tối | Độ sáng ảnh dưới 50/255 trong 20 giây | Phát sự kiện tự tăng sáng nếu chức năng này được bật |

Với điện thoại, mô hình cần phát hiện vật thể với điểm tin cậy tối thiểu 0,40; khung điện thoại còn phải ở gần cổ tay hoặc khuôn mặt. Kết quả phát hiện cũ hơn 3 giây không được dùng để kết luận đang sử dụng. Sau đó bộ lọc thời gian mới xác nhận tình trạng kéo dài 10 giây. Điều này giảm nhầm lẫn khi điện thoại nằm xa người học, nhưng không loại bỏ hoàn toàn nhận diện sai.

Camera đặt phía trước không đo trực tiếp độ cong cột sống. “Cúi đầu” hoặc “ngồi gần” là dấu hiệu hình ảnh hỗ trợ nhắc người học điều chỉnh, không phải chẩn đoán gù lưng hay bệnh lý. Nếu chưa ghi nhớ được tư thế hợp lệ, hệ thống chỉ áp dụng một số ngưỡng tuyệt đối rõ rệt; các phép so sánh cần đường chuẩn sẽ không có đủ dữ liệu để kết luận.

### 1.4. Quản lý phiên học

| Tình huống | Mặc định | Phản hồi |
|---|---:|---|
| Bắt đầu học | Học sinh chọn trên màn hình hoặc ra lệnh | Tạo phiên học; có thể ghi nhớ tư thế và chuyển sang chế độ Đèn học |
| Rời bàn trong phiên | Vắng 60 giây | Ghi nhận sự kiện rời bàn và đổi biểu cảm; khi quay lại, Lumi chào/ghi nhận quay lại |
| Nghỉ đủ lâu | Vắng từ 180 giây | Tính là đã nghỉ; bộ đếm thời gian học liên tục được đặt lại khi người học quay lại |
| Ngồi đúng | 15 phút liên tục; khen lặp lại không sớm hơn 20 phút | Lumi khen bằng giọng nói và cập nhật thống kê |
| Học liên tục | 45 phút; nhắc lại sau 10 phút nếu chưa nghỉ | Lumi nhắc giải lao |
| Quay lại ngoài phiên | Vắng ít nhất 10 phút | Lumi có thể chào người học |

Thời gian học được cộng khi phiên đang bật và người học đang hiện diện. Nhật ký sự kiện và thống kê được lưu trên Raspberry Pi. Phụ huynh có thể thay đổi các ngưỡng trong trang quản lý; vì vậy các con số trên là cấu hình mặc định, không phải giá trị bắt buộc cho mọi gia đình.

### 1.5. Trợ lý Lumi và giao diện học sinh

- Màn hình cảm ứng 5 inch, độ phân giải 800 × 480, hiển thị khuôn mặt Lumi với 8 biểu cảm, phụ đề và nút điều khiển.
- Học sinh có thể gọi “Lu mi ơi”, “Đèn ơi” hoặc chạm nút nói. Vosk nhận dạng lệnh ngắn tiếng Việt ngay trên Raspberry Pi; Piper tổng hợp giọng đọc tiếng Việt ngoại tuyến.
- Bộ lệnh cục bộ hỗ trợ điều khiển đèn, phiên học, âm lượng và nội dung học tập. Azure Speech là lựa chọn trực tuyến bổ sung.
- Trò chuyện tự do dùng Claude API theo lựa chọn của gia đình. Lumi có thể duy trì hội thoại nhiều lượt, sử dụng một số thông tin hồ sơ/phiên học và yêu cầu hệ thống thực hiện thao tác được cho phép. Cấu hình mặc định kết thúc phiên sau 10 phút im lặng hoặc 20 lượt, giới hạn 80 lượt mỗi ngày. Tính năng này cần Internet và khóa API; không phải điều kiện để các chức năng cốt lõi hoạt động.

Quy trình lệnh giọng nói gồm: (1) phát hiện từ đánh thức; (2) thu một câu nói; (3) thử khớp câu với danh sách lệnh cục bộ; (4) nếu là lệnh đã biết, thực hiện ngay trên Pi; (5) nếu là câu hỏi mở, chuyển nội dung sang dịch vụ nhận dạng/hội thoại đã cấu hình; (6) phát câu trả lời qua loa và hiển thị phụ đề. Nếu mô hình nhận dạng hoặc micro chưa sẵn sàng, lệnh thoại có thể không hoạt động nhưng người học vẫn có thể dùng màn hình.

Khi Lumi đang phát âm thanh, nhạc/sách nói/video được tạm dừng để giọng nói rõ hơn. Cấu hình hiện tại tắt khử vọng phần cứng; vì vậy micro hoạt động theo kiểu luân phiên nghe và nói, không bảo đảm người học có thể ngắt lời Lumi trong lúc Lumi đang nói.

### 1.6. Góc Vui Học

Góc Vui Học là khu vực tương tác trên màn hình cảm ứng, gồm năm lựa chọn: **Học từ mới, Trò chơi, Sách nói, Nghe nhạc và Xem video**. Học sinh có thể mở bằng nút trên màn hình hoặc các lệnh như “học từ mới”, “chơi trò chơi”, “nghe truyện”, “mở nhạc” và “xem video”. Nội dung đóng gói sẵn chạy từ bộ nhớ thiết bị; phụ huynh có thể bổ sung thư viện từ trang quản lý.

#### Học từ mới

Bộ học từ vựng có 103 mục thuộc 10 chủ đề:

| Chủ đề | Nội dung |
|---|---|
| Con vật | Tên các loài vật |
| Hoa quả và đồ ăn | Tên thực phẩm |
| Màu sắc | Từ vựng về màu |
| Số đếm | Các số cơ bản |
| Cơ thể | Các bộ phận cơ thể |
| Gia đình | Thành viên gia đình |
| Trường học | Đồ dùng và khái niệm ở trường |
| Đồ vật trong nhà | Vật dụng quen thuộc |
| Thiên nhiên và thời tiết | Hiện tượng tự nhiên, thời tiết |
| Phương tiện giao thông | Các loại phương tiện |

Mỗi thẻ từ hiển thị hình minh họa, từ tiếng Anh, nghĩa tiếng Việt và một câu ví dụ song ngữ. Chạm vào hình hoặc nút nghe để Lumi đọc từ; chạm câu ví dụ để nghe cả câu tiếng Anh và phần dịch tiếng Việt. Người học có thể chuyển tới/lui giữa các thẻ và đánh dấu “Mình nhớ rồi”.

Màn hình chủ đề cho biết số từ đã thuộc trên tổng số từ; thanh tiến độ được hiển thị cho từng chủ đề. Trạng thái “đã thuộc” có thể được học sinh đánh dấu thủ công hoặc được hệ thống ghi nhận sau khi điểm đúng tích lũy vượt điểm sai ít nhất 3 lượt. Từ đã xem nhưng chưa thuộc hoặc trả lời sai được đưa vào mục **Ôn từ khó**; mục này chọn tối đa 12 từ cần luyện thêm khi đã có ít nhất 4 từ phù hợp.

#### Trò chơi tiếng Anh

Học sinh chọn một trong bốn trò chơi, sau đó chọn chủ đề cụ thể hoặc toàn bộ từ vựng. Mỗi trò dùng hình minh họa, âm thanh phản hồi và dữ liệu từ cùng bộ từ vựng:

| Trò chơi | Cách chơi | Cách tính / phản hồi |
|---|---|---|
| **Nghe và chọn hình** | Lumi đọc một từ tiếng Anh; học sinh chọn 1 trong 4 hình. Một lượt có tối đa 10 câu. | Câu đúng ngay lần đầu được tính điểm; nếu chọn sai, học sinh được thử lại. Khi đúng, màn hình hiện từ và nghĩa, Lumi đọc lại. |
| **Lật thẻ ghép cặp** | Lật các thẻ để ghép hình minh họa với từ tiếng Anh tương ứng; tối đa 6 cặp mỗi lượt. | Màn hình đếm số lượt lật và số cặp đã tìm. Điểm tối đa là 10 cho lượt ghép hoàn hảo và giảm dần khi cần thêm lượt. |
| **Xếp chữ thành từ** | Quan sát hình và gợi ý tiếng Việt, sau đó chạm các chữ cái theo đúng thứ tự; tối đa 8 từ mỗi lượt. | Mỗi chữ đúng được đưa vào ô. Sau ba lần sai ở vị trí hiện tại, giao diện đánh dấu vị trí cần điền tiếp. Khi hoàn thành, Lumi đọc từ. |
| **Đố nhanh 60 giây** | Trả lời liên tục trong 60 giây. Câu hỏi luân phiên giữa chọn nghĩa tiếng Việt cho từ tiếng Anh và chọn từ tiếng Anh khớp với hình. | Mỗi đáp án đúng ở lần chọn đầu tiên được tính điểm. Kết thúc lượt, màn hình tổng kết điểm, sao thưởng và kỷ lục. |

Kết thúc trò chơi, hệ thống ghi lại tên trò, điểm, số câu, thời gian, các từ đúng/sai và kỷ lục cá nhân. Lumi phát lời khen phù hợp với kết quả; giao diện cho phép chơi lại hoặc chọn trò khác. Kết quả của trò chơi cũng được dùng để cập nhật tiến độ từ vựng.

#### Sách nói, âm nhạc và video

| Nội dung | Cách hoạt động | Điều khiển của học sinh |
|---|---|---|
| Sách nói | Chọn truyện chữ hoặc tệp âm thanh. Truyện chữ được Piper kết xuất thành âm thanh trên thiết bị và có thể đồng bộ câu đang đọc với phần văn bản trên màn hình. | Phát/tạm dừng, bài trước/bài tiếp, dừng và chỉnh âm lượng. |
| Âm nhạc | Phát các tệp âm thanh trong thư viện cài sẵn hoặc do phụ huynh thêm. | Chọn bài, phát/tạm dừng, chuyển bài, dừng và chỉnh âm lượng. |
| Video | Phát tệp video trực tiếp trên màn hình cảm ứng; thư viện hiển thị ảnh thu nhỏ và thời lượng khi có dữ liệu. | Phát/tạm dừng, tua tới/lui bằng thanh tiến trình, chỉnh âm lượng và đóng video. |

Khi Lumi cần nghe học sinh hoặc phát lời thoại, âm nhạc/sách nói được tạm dừng rồi tiếp tục sau đó. Video cũng được tạm dừng khi quá trình thu giọng nói cần ưu tiên; việc này giúp câu lệnh dễ nghe hơn và không để âm thanh nền che lời Lumi. Tệp thư viện do phụ huynh thêm được lưu trên Raspberry Pi; thông tin tác giả và giấy phép có thể hiển thị nếu được khai báo trong danh mục nội dung.

#### Giới hạn thời gian và quyền quản lý

| Quy tắc mặc định | Tác động |
|---|---|
| Không cho chơi trò chơi, xem video hoặc nghe sách nói trong phiên học | Các mục này được khóa khi phiên học đang bật; phụ huynh có thể cho phép lại trong cài đặt. |
| Cho phép nghe nhạc và học từ mới trong giờ học | Hai hoạt động này không thuộc nhóm bị khóa mặc định trong giờ học. |
| Giới hạn giải trí 45 phút mỗi ngày | Bộ đếm tính thời gian khi khu vực trò chơi đang mở hoặc video đang phát. Theo mã hiện tại, bộ đếm này áp dụng cho trò chơi và video, không cộng thời gian nghe sách nói, nghe nhạc hoặc học từ mới. |
| Hết thời lượng cho phép | Trò chơi và video bị khóa; Lumi thông báo lý do. Đặt giới hạn bằng 0 sẽ tắt giới hạn thời lượng. |

Phụ huynh có thể thay đổi quyền vui học trong giờ, thời lượng giải trí và âm lượng; thêm hoặc xóa nội dung trong thư viện. Trang phụ huynh cũng hiển thị tiến độ theo chủ đề, số từ đã thuộc, các từ cần ôn, số lượt chơi trong ngày, điểm cao nhất theo trò và lịch sử kết quả gần đây. Nhờ đó, người lớn có thể điều chỉnh nội dung và giới hạn sử dụng thay vì để thiết bị tự mở nội dung không kiểm soát.

### 1.7. Chức năng dành cho phụ huynh

Trang phụ huynh chạy trên Raspberry Pi và được truy cập qua trình duyệt trong mạng gia đình. Sau khi đăng nhập, phụ huynh có thể:

- Theo dõi trạng thái thiết bị, phiên học, thống kê, nhật ký và kết quả nhận diện.
- Quản lý hồ sơ người học, ngưỡng vận hành, thư viện và giới hạn Góc vui học.
- Gửi lời nhắn để Lumi đọc thành tiếng; điều khiển đèn và phiên học.
- Xem video trực tiếp khi được xác thực. Màn hình báo “Bố mẹ đang xem” và ESP32 bật đèn chỉ báo để học sinh biết có người đang xem.

Luồng video trực tiếp không đồng nghĩa với video được lưu lại: hệ thống không lưu video thành bản ghi. Dữ liệu phiên, cấu hình, nhật ký và thống kê được lưu cục bộ trên Raspberry Pi. Nếu bật hội thoại Claude hoặc dịch vụ giọng nói Azure, nội dung cần xử lý được gửi tới nhà cung cấp tương ứng; gia đình cần chủ động cấu hình và kiểm soát việc sử dụng.

## 2. Cấu tạo và nguyên lý vận hành

### 2.1. Cấu tạo phần cứng

| Khối | Thành phần | Nhiệm vụ |
|---|---|---|
| Xử lý trung tâm | Raspberry Pi 4 Model B, RAM 4 GB | Chạy AI, luật nhắc, giọng nói, giao diện web, lưu hồ sơ và điều phối thiết bị |
| Hình ảnh | Raspberry Pi Camera v2, cảm biến IMX219 | Cung cấp hình ảnh cho AI và luồng video |
| Âm thanh | ReSpeaker Lite USB với 2 micro; loa trong đế | Thu lệnh nói và phát lời nhắc, hội thoại, nội dung học |
| Hiển thị | Màn hình cảm ứng 5 inch, 800 × 480 | Hiển thị Lumi, phụ đề và các thao tác chạm |
| Điều khiển đèn | ESP32 DevKit, firmware Arduino, PC817 | Nhận lệnh từ Pi và mô phỏng thao tác chạm/giữ lên mạch cảm ứng đèn |
| Chạm trực tiếp | TTP223 | Nhận thao tác chạm trên nóc đế |
| Đo ánh sáng | BH1750 GY-302 | Cảm biến đo độ rọi theo lux; phần đọc cảm biến chưa được tích hợp vào firmware hiện tại |
| Chiếu sáng | Sunhouse APE-01LED, 12 V | Nguồn sáng và mạch cảm ứng gốc của đèn |
| Cơ khí, nguồn và làm mát | Đế PETG in 3D; nguồn 12 V; mạch hạ áp 5 V; quạt | Bố trí, cấp nguồn và tản nhiệt cho các mô-đun |

Đế có kích thước thiết kế xấp xỉ 290 × 149 × 152 mm, giữ lại cổ ngỗng và chao đèn gốc, đồng thời bố trí màn hình, camera, micro, loa, Raspberry Pi và ESP32. Thiết kế có khe thông gió và hai ống cắm bút.

### 2.2. Nguyên lý hoạt động tổng thể

1. **Thu nhận:** camera tạo luồng hình ảnh 1280 × 720 ở 25 hình/giây cho video và luồng 384 × 216 cho xử lý AI.
2. **Phân tích tại thiết bị:** MoveNet nhận diện điểm mốc cơ thể (cấu hình `pose_fps = 4`); EfficientDet-Lite0 tìm điện thoại theo chu kỳ 2 giây với ngưỡng tin cậy 0,40. Phần mềm trích đặc trưng, vị trí và độ sáng ảnh để đánh giá trạng thái.
3. **Đánh giá theo thời gian:** bộ xử lý so sánh tư thế với chuẩn cá nhân, làm mượt kết quả, xác nhận thời gian duy trì và áp dụng khoảng nghỉ giữa các lời nhắc.
4. **Phản hồi:** Lumi phát lời nhắc/khen bằng loa, hiển thị phụ đề hoặc biểu cảm, cập nhật trạng thái phiên học và ghi nhận sự kiện cần thiết.
5. **Điều khiển đèn:** Raspberry Pi gửi lệnh JSON qua USB serial ở 115200 baud tới ESP32. ESP32 xếp lệnh và điều khiển PC817 để mô phỏng chạm hoặc giữ lên vùng cảm ứng của đèn.
6. **Đồng hành với phụ huynh:** máy chủ trên Pi cung cấp trang quản lý và thống kê trong mạng nội bộ. Video trực tiếp được chuyển qua MediaMTX/WebRTC khi phụ huynh đăng nhập.
7. **Dịch vụ trực tuyến tùy chọn:** câu hỏi mở có thể được gửi tới Claude; Azure Speech có thể dùng cho nhận dạng/tổng hợp tiếng nói. Nhận diện hình ảnh và các lệnh thiết yếu được thiết kế để xử lý tại chỗ.

### 2.3. Nguyên lý điều khiển đèn

Đèn APE-01LED thay đổi trạng thái theo chu kỳ chạm **tắt → trắng → vàng → trung tính → tắt**. Raspberry Pi gửi yêu cầu về ESP32; firmware thực hiện từng thao tác theo thứ tự và báo trạng thái bận/hoàn tất.

PC817 cách ly điều khiển của ESP32 với mạch cảm ứng gốc. Chạm ngắn tương ứng thao tác chạm; giữ lâu tương ứng điều chỉnh độ sáng. TTP223 cho phép người dùng chạm trực tiếp lên đế để điều khiển đèn.

Do mạch đèn gốc không gửi lại độ sáng và màu thực tế, trạng thái phần mềm được **ước tính** từ số lần chạm và thời gian giữ. Trạng thái ước tính có thể lệch nếu có thao tác ngoài điểm chạm được theo dõi hoặc xảy ra mất nguồn. Firmware còn có lựa chọn PWM/MOSFET, nhưng cấu hình chạm hộ là phương án hiện hành, không phải điều khiển PWM trực tiếp LED.

### 2.4. Kiến trúc phần mềm và dữ liệu

- **Dịch vụ camera:** điều khiển camera, phát luồng video, chạy các mô hình thị giác và phục hồi luồng khi gặp lỗi.
- **Dịch vụ chính trên Pi:** tiếp nhận kết quả AI, áp dụng luật, quản lý phiên học, giọng nói, đèn, hồ sơ và API cho trang phụ huynh.
- **Giao diện:** ứng dụng màn hình toàn màn hình cho học sinh và trang web quản lý cho phụ huynh.
- **Firmware ESP32:** giao tiếp JSON qua serial, điều khiển đèn và xử lý điểm chạm.
- **Lưu trữ:** cấu hình, hồ sơ, ghi nhớ, nhật ký, thống kê và nội dung học được quản lý trên thiết bị.

Riêng Góc Vui Học, giao diện màn hình tải danh mục sách nói, nhạc và video từ dịch vụ trên Pi; nội dung cài sẵn và nội dung phụ huynh tải lên đều được phát từ thư viện cục bộ. Từ vựng và kết quả trò chơi được lưu theo hồ sơ học tập trên Pi, để màn hình học sinh cập nhật tiến độ và trang phụ huynh xem lại kết quả. Truyện chữ được chuyển thành giọng nói bằng Piper; video được phát trên màn hình cảm ứng, không cần dịch vụ truyền phát bên ngoài.

Hình ảnh được sử dụng để phân tích và phát video trực tiếp; hệ thống không lưu bản ghi video. Khi sử dụng dịch vụ đám mây, dữ liệu hội thoại/giọng nói cần thiết được gửi tới nhà cung cấp dịch vụ và phụ thuộc vào cấu hình của gia đình.

## 3. Tính mới và sáng tạo

LAMP AI 4.0 không tuyên bố phát minh mô hình AI mới. Điểm sáng tạo nằm ở cách lựa chọn và phối hợp công nghệ sẵn có cho nhu cầu học tại nhà:

1. **Tích hợp trong một thiết bị:** kết hợp đèn, camera, AI tư thế/điện thoại, nhắc giờ, trợ lý tiếng Việt, nội dung học và công cụ phụ huynh.
2. **Cá nhân hóa tư thế:** ghi nhớ dáng ngồi tham chiếu, sử dụng các đặc trưng tương đối và nhiều mẫu để giảm phụ thuộc vào kích thước hình ảnh.
3. **Cảnh báo theo ngữ cảnh và thời gian:** kết hợp nhận diện, vị trí điện thoại, thời gian duy trì, bộ lọc và thời gian nghỉ giữa các lời nhắc; ưu tiên tránh nhắc sai do cử động ngắn.
4. **Tương thích đèn thương mại:** điều khiển cảm ứng của đèn có sẵn bằng ESP32 và cách ly quang, hạn chế sửa đổi mạch chiếu sáng gốc.
5. **Xử lý tại chỗ:** AI hình ảnh, luật nhắc, lệnh cục bộ và dữ liệu thiết yếu chạy trên Raspberry Pi; Internet chỉ cần cho một số dịch vụ hội thoại/giọng nói tùy chọn.
6. **Tương tác minh bạch:** có chỉ báo khi phụ huynh đang xem video, đồng thời thiết kế không lưu bản ghi hình.
7. **Cơ khí có thể tùy chỉnh:** đế in 3D được thiết kế theo mô-đun, có thể điều chỉnh vị trí linh kiện và sửa đổi theo nhu cầu chế tạo.

## 4. Tính khả thi và khả năng cạnh tranh

### 4.1. Tính khả thi kỹ thuật

- Raspberry Pi 4 và ESP32 là nền tảng phổ biến; các mô-đun camera, màn hình, micro, loa, cảm biến và nguồn có thể thay thế riêng.
- MoveNet Lightning và EfficientDet-Lite0 là mô hình nhẹ, phù hợp triển khai trên thiết bị nhúng; không cần máy chủ GPU để xử lý hình ảnh cốt lõi.
- Phần mềm được chia thành dịch vụ camera, dịch vụ điều phối và firmware, giúp giới hạn ảnh hưởng khi một mô-đun cần cập nhật.
- Các chức năng lệnh ngắn, nhận diện hình ảnh, luật học và trang quản lý nội bộ không phụ thuộc vào dịch vụ Claude. Hội thoại mở và Azure Speech là phần tùy chọn cần Internet.
- Học từ vựng, trò chơi và thư viện nội dung tạo thành các hoạt động có thể vận hành tại chỗ; nội dung mới có thể được phụ huynh đưa vào thiết bị mà không cần thay đổi phần cứng.
- Mô hình CAD và các tệp in 3D hỗ trợ kiểm tra bố trí màn hình, camera, micro, khe hở và khả năng lắp ráp trước khi chế tạo.

### 4.2. Kết quả kiểm thử và chi phí

Hồ sơ dự án ghi nhận các kết quả trên phần mềm và nguyên mẫu:

| Nội dung | Kết quả ghi nhận |
|---|---|
| Kiểm thử tự động trong repo | 32/32 bài đạt trong lần chạy ngày 08/12/2026; đây là kiểm thử phần mềm, không thay thế thử nghiệm toàn bộ phần cứng |
| Tốc độ nhận diện tư thế | Khoảng 7,8 lần/giây trong phép đo trên Raspberry Pi được báo cáo tháng 11/2026 |
| Nhiệt độ CPU | 58–66 °C khi sử dụng quạt trong phép đo đã ghi nhận |
| Luồng video | Chạy liên tục 20 phút trong phép thử ngày 29/11/2026 |
| Mô phỏng bộ lọc cảnh báo | So sánh ngưỡng 0, 5 và 20 giây; ngưỡng 20 giây giảm cảnh báo trong các tình huống cúi ngắn được mô phỏng, với độ trễ khoảng 22,8 giây |
| Hiểu lệnh văn bản | 50/58 câu (86,2%); 38/38 câu theo mẫu và 2/10 câu diễn đạt tự nhiên khác mẫu |
| Chi phí nguyên mẫu | Dự toán khoảng 3.300.000 đồng theo cấu hình linh kiện và phương án tận dụng đã nêu trong hồ sơ |

Các phép đo trên có phạm vi và điều kiện riêng. Mô phỏng bộ lọc không phải thử nghiệm người dùng; độ chính xác phân loại thực tế cần được đánh giá bằng Precision, Recall, F1 và tỉ lệ cảnh báo sai trên dữ liệu phù hợp.

### 4.3. Giá trị cạnh tranh và giới hạn

**Lợi thế tiềm năng**

- Tập trung vào hoạt động học tại nhà, hỗ trợ tiếng Việt và tương tác trực tiếp với học sinh.
- Tích hợp chiếu sáng, theo dõi, quản lý phiên học và nội dung vui học trong cùng thiết bị.
- Góc Vui Học kết hợp học từ theo chủ đề, luyện tập bằng nhiều dạng trò chơi, sách nói và thư viện do gia đình chọn; tiến độ và kết quả được lưu để phụ huynh theo dõi.
- Có thể hoạt động cục bộ với các chức năng chính, hạn chế phụ thuộc mạng ngoài.
- Cấu hình mô-đun và tận dụng đèn thương mại giúp dễ bảo trì, thử nghiệm và thay thế từng phần.
- Chi phí nguyên mẫu có thể tiếp cận hơn các hệ thống tùy biến cao nếu tiếp tục tối ưu linh kiện và cơ khí.

**Giới hạn cần tính đến**

- Camera một góc nhìn bị ảnh hưởng bởi ánh sáng, vị trí đặt và vật che khuất; không đo trực tiếp độ cong lưng.
- Trạng thái màu/độ sáng của đèn là ước tính do mạch gốc không phản hồi trạng thái thực.
- BH1750 GY-302 đã được lắp nhưng firmware hiện chưa đọc dữ liệu; chức năng tự tăng sáng hiện dựa vào độ sáng ảnh camera.
- Nhận dạng giọng nói có thể nhầm khi môi trường ồn hoặc câu nói khác mẫu; hội thoại mở phụ thuộc dịch vụ đám mây và có chi phí.
- Chi phí và kết quả kiểm thử hiện là của nguyên mẫu; chưa đủ để kết luận hiệu quả trên mọi người học hoặc ở quy mô sản xuất.

## 5. Hướng phát triển

1. **Tích hợp hoàn chỉnh BH1750:** đọc và hiệu chuẩn số đo lux, đối chiếu với lux kế tham chiếu, sau đó kết hợp độ rọi tại bàn với độ sáng ảnh để điều khiển ánh sáng phù hợp hơn.
2. **Nâng cao đánh giá AI:** thu thập dữ liệu thử nghiệm có đồng thuận, đo Precision/Recall/F1 theo từng tư thế và hành vi, kiểm tra nhiều góc camera, khoảng cách và điều kiện ánh sáng.
3. **Cải thiện hiểu tiếng Việt:** mở rộng cách diễn đạt lệnh, dùng xác nhận lại khi hai lệnh trái nghĩa có độ tin cậy gần nhau, cải thiện khử vọng để học sinh có thể ngắt lời.
4. **Đo phản hồi đèn thực tế:** nghiên cứu cách xác nhận màu và độ sáng thật thay vì chỉ suy luận từ số lần chạm, tăng khả năng phục hồi trạng thái sau mất điện hoặc thao tác thủ công.
5. **Hoàn thiện cơ khí và tản nhiệt:** tối ưu thể tích, lượng nhựa, khe gió và khả năng tháo lắp; kiểm thử độ vững, nhiệt độ, tiếng quạt và khả năng sửa chữa.
6. **Mở rộng Góc Vui Học:** bổ sung từ vựng theo cấp độ và chủ đề, thêm trò chơi dựa trên nội dung đang học, mở rộng sách nói/âm nhạc/video có nguồn và giấy phép rõ ràng. Cải thiện báo cáo tiến độ theo thời gian để phụ huynh nhận biết từ cần ôn, mức độ tham gia và sự cân bằng giữa học với giải trí; giữ quyền lựa chọn nội dung và giới hạn sử dụng ở trang phụ huynh.
7. **Tăng cường quyền riêng tư khi triển khai:** nếu cần truy cập từ xa, sử dụng HTTPS/VPN, xác thực phù hợp, quyền truy cập tối thiểu và thông báo rõ dữ liệu nào được gửi tới dịch vụ đám mây.

## Tài liệu liên quan

- [Mô tả hệ thống LAMP AI 4.0](./MO-TA-HE-THONG-LAMP-AI-4.0.md)
- [Báo cáo kết quả nghiên cứu](./phu-luc/PHU-LUC-3-BAO-CAO.md)
- [Kế hoạch kiểm thử](./KE-HOACH-KIEM-THU.md)
- [Cấu hình Raspberry Pi](../pi/config/lamp-ai.toml)
- [Tài liệu ESP32](../esp32/README.md)
