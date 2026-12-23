kiể# Mô tả hệ thống đèn học thông minh LAMP AI 4.0

## Tóm tắt

**LAMP AI 4.0** là hệ thống đèn học thông minh tích hợp trợ lý Lumi, hỗ trợ học sinh trong lúc tự học tại nhà. Phiên bản hiện tại đã hoàn thiện các chức năng được thiết kế: đèn học, camera, cảm biến ánh sáng, AI tại chỗ, nhắc nhở bằng tiếng Việt, giao diện cảm ứng, góc vui học và trang dành cho phụ huynh. Các mô-đun phối hợp thành một thiết bị thống nhất để hỗ trợ tư thế, tập trung, chiếu sáng và hoạt động học tập.

LAMP AI 4.0 là thiết bị hỗ trợ học tập, không phải thiết bị y tế và không thay thế sự hướng dẫn của người lớn. Các mô hình AI thành phần là công nghệ nền được tích hợp vào hệ thống; giá trị kỹ thuật nằm ở thiết kế tổng thể, cách phối hợp các mô-đun và các luật xử lý phù hợp với tình huống học tại nhà.

## 1. Chức năng

### 1.1. Chức năng dành cho học sinh

| Nhóm | Chức năng hiện có | Cách sử dụng / giới hạn |
|---|---|---|
| Ánh sáng | Bật/tắt đèn; chọn ánh sáng vàng, trung tính hoặc trắng; chỉnh độ sáng; chọn chế độ “Đèn học” | Điều khiển từ màn hình cảm ứng hoặc câu lệnh tiếng Việt. Chế độ học mặc định là trung tính, 60%, có thể thay đổi trong cấu hình. |
| Theo dõi tư thế | Nhận diện các dấu hiệu ngồi quá gần, cúi đầu, nghiêng đầu, lệch vai và chống cằm | Có thể ghi nhớ tư thế chuẩn riêng trong 5 giây khi bắt đầu buổi học hoặc khi được yêu cầu. Nhắc nhở có độ trễ để tránh phản ứng với một cử động thoáng qua. |
| Theo dõi điện thoại | Phát hiện điện thoại ở gần tay/cổ tay hoặc gần mặt, sau đó xem xét thời gian duy trì | Kết hợp kết quả nhận diện vật thể với vị trí tay và mặt; không đánh đồng điện thoại đặt xa người học với hành vi đang sử dụng. |
| Hỗ trợ phiên học | Ghi nhận có mặt/rời bàn; nhắc nghỉ sau thời gian học liên tục; khen khi duy trì tư thế tốt; chào khi quay lại | Các mốc mặc định gồm nghỉ sau 45 phút, khen sau 15 phút ngồi tốt; có thể chỉnh trong cài đặt. |
| Tự điều chỉnh ánh sáng | Khi có người và bàn học tối liên tục, hệ thống tăng sáng đèn theo cấu hình | Cảm biến BH1750 GY-302 đo cường độ ánh sáng môi trường; thuật toán tự tăng sáng hiện sử dụng độ sáng ảnh camera để xác định điều kiện tối. |
| Trợ lý giọng nói | Gọi “Lu mi ơi” hoặc “Đèn ơi”, ra lệnh bật/tắt/chỉnh đèn, bắt đầu/kết thúc học, nghe truyện/nhạc và các lệnh khác | Vosk nhận dạng lệnh ngắn ngoại tuyến; chất lượng thu nhận phụ thuộc khoảng cách nói, tiếng ồn và âm lượng giọng nói. |
| Trò chuyện | Hỏi đáp với Lumi; Lumi có hồ sơ, tính cách và ghi nhớ tùy chọn; có thể thực hiện một số thao tác như điều khiển đèn | Tính năng trò chuyện tự do sử dụng Claude qua Internet và cần khóa API. Không có khóa hoặc mạng thì các chức năng cốt lõi khác vẫn có thể hoạt động. |
| Hiển thị và tương tác | Khuôn mặt Lumi với 8 biểu cảm, phụ đề, nút đèn, nút nói và nút mở khu vực vui học | Hiển thị trên màn hình cảm ứng 5 inch. |
| Góc vui học | Sách nói, nghe nhạc, xem video, học 103 từ tiếng Anh theo 10 chủ đề và 4 trò chơi từ vựng | Có thể giới hạn thời gian giải trí và khóa trò chơi/video/sách nói trong giờ học theo cấu hình. Thư viện có thể được phụ huynh bổ sung. |

### 1.2. Chức năng dành cho phụ huynh

Trang phụ huynh chạy trên Raspberry Pi, truy cập trong mạng nội bộ qua trình duyệt. Các chức năng gồm:

- Xem trạng thái thiết bị, luồng camera trực tiếp và thông tin AI đang nhận diện.
- Xem thống kê thời gian học, sự kiện và các lần nhắc nhở.
- Quản lý hồ sơ của bé, ghi nhớ của Lumi, tính cách và các ngưỡng vận hành.
- Gửi tin nhắn để Lumi đọc thành tiếng; thử trò chuyện; điều khiển đèn và phiên học.
- Quản lý nội dung thư viện, xem tiến độ từ vựng và cài đặt giới hạn vui học.

Video trực tiếp dành cho phụ huynh đã đăng nhập. Khi có người xem, giao diện báo “Bố mẹ đang xem” và ESP32 bật đèn báo tương ứng. Cơ chế này giúp trẻ nhận biết khi phụ huynh đang xem; truy cập được thiết kế cho mạng gia đình.

### 1.3. Các khối chức năng của thiết bị

| Hạng mục | Vai trò trong hệ thống |
|---|---|
| Giao diện và trang phụ huynh | Hiển thị biểu cảm, phụ đề, điều khiển đèn, trạng thái học tập, thống kê, nhật ký và cấu hình. |
| AI tư thế và điện thoại | Phân tích hình ảnh tại Pi; kết hợp điểm mốc cơ thể, vị trí điện thoại và bộ lọc thời gian để phát hiện tình huống cần nhắc. |
| Điều khiển đèn APE-01LED bằng ESP32 | Nhận lệnh từ Pi qua USB serial; firmware mô phỏng thao tác chạm/giữ lên mạch cảm ứng đèn và theo dõi trạng thái theo chu kỳ vận hành đã hiệu chỉnh. |
| Điểm chạm TTP223 | Nhận thao tác chạm trên thân đế và chuyển thành điều khiển đèn qua ESP32. |
| Cảm biến ánh sáng BH1750 GY-302 | Đo cường độ ánh sáng môi trường theo lux, bổ sung kênh cảm biến chuyên dụng cho thiết bị. |
| Tự tăng sáng | Theo dõi điều kiện bàn học tối qua độ sáng ảnh camera, sau đó tăng độ sáng đèn theo cấu hình. |
| Giọng nói, Claude và Góc vui học | Cung cấp lệnh tiếng Việt, trò chuyện tùy chọn, sách nói, nhạc, video, từ vựng và trò chơi học tập. |
| Camera và khả năng phục hồi luồng | Watchdog giám sát luồng camera; hồ sơ vận hành ghi nhận một lần chạy liên tục 20 phút không gián đoạn (29/11/2026). |

## 2. Cấu tạo và nguyên lý vận hành

### 2.1. Cấu tạo tổng thể

![Sơ đồ khối tổng quát của hệ thống](so-do/hinh-1-so-do-khoi-tong-quat.png)

| Khối | Thành phần | Vai trò |
|---|---|---|
| Xử lý trung tâm | Raspberry Pi 4 Model B | Chạy AI, luật nhắc nhở, trợ lý, máy chủ web, lưu dữ liệu và điều phối các thiết bị. |
| Thu nhận hình ảnh | Camera Raspberry Pi v2, cảm biến IMX219 | Cung cấp hình ảnh cho luồng video và AI. Cấu hình hiện tại đặt luồng camera 1280×960 (tỉ lệ 4:3, dùng trọn cảm biến), 25 hình/giây; luồng nhỏ 384×288 phục vụ xử lý AI. |
| Âm thanh | ReSpeaker Lite USB với 2 micro; loa trong đế | Thu tiếng nói và phát giọng Lumi, sách nói, nhạc. |
| Giao diện | Màn hình cảm ứng HDMI/USB 5 inch, độ phân giải 800×480 | Hiển thị khuôn mặt, phụ đề và các nút tương tác. Ứng dụng Electron mở giao diện toàn màn hình. |
| Điều khiển đèn | ESP32 DevKit, firmware Arduino, đèn Sunhouse APE-01LED 12 V | Nhận lệnh từ Pi và điều khiển đèn. Phương án mặc định là mô phỏng thao tác chạm nút cảm ứng gốc qua mạch cách ly quang; không phải phương án PWM điều khiển trực tiếp LED. |
| Đầu vào chạm | TTP223 | Đặt dưới điểm chạm trên nóc đế để chuyển thao tác chạm của người dùng tới đèn và cập nhật trạng thái đèn ước tính. |
| Đo cường độ ánh sáng | Cảm biến BH1750 GY-302 | Đo độ rọi môi trường theo lux, cung cấp dữ liệu ánh sáng tại thiết bị. |
| Vỏ và cơ khí | Đế PETG in FDM theo mô hình tham số build123d; giữ cổ ngỗng/chao đèn gốc | Bố trí Pi, ESP32, camera, micro, loa, màn hình và bo đèn trong một cụm. Thiết kế có hai ống cắm bút và khe thông gió. |
| Nguồn và tản nhiệt | Adapter 12 V; mạch hạ áp 12 V xuống 5 V; quạt 5 V cho Pi | Cấp nguồn cho đèn và khối xử lý; quạt hỗ trợ tản nhiệt khi Pi chạy AI liên tục. |

Mô hình cơ khí và tệp STL có trong [`3d/`](../3d/). Kích thước thiết kế của đế xấp xỉ 290 × 149 × 152 mm. Camera được bố trí phía trước, màn hình nghiêng về phía người dùng; góc camera có thể điều chỉnh để phù hợp vị trí ngồi và mở rộng vùng quan sát.

### 2.2. Luồng hoạt động

![Sơ đồ khối phần mềm](so-do/hinh-2-so-do-khoi-phan-mem.png)

1. **Thu hình:** dịch vụ camera trên Pi nhận ảnh; tách luồng lớn cho video và luồng nhỏ cho AI.
2. **Phân tích tại chỗ:** MoveNet Lite tìm 17 điểm mốc cơ thể. EfficientDet-Lite0 tìm vật thể điện thoại. AI gửi các đặc trưng như điểm mốc, khung điện thoại, độ sáng và thời điểm về bộ não; không cần gửi ảnh cho mô hình AI đám mây để phân tích tư thế.
3. **Đánh giá theo thời gian:** bộ não so sánh đặc trưng với tư thế chuẩn, lọc dao động ngắn, tính thời gian duy trì và áp dụng thời gian nghỉ giữa các lời nhắc.
4. **Phản hồi:** khi cần, Lumi phát lời nhắc/khen bằng loa, đổi biểu cảm hoặc phụ đề trên màn hình; các điều kiện về học, nghỉ và ánh sáng cũng được cập nhật.
5. **Điều khiển đèn:** Pi gửi lệnh JSON qua USB serial 115200 baud đến ESP32. ESP32 thực hiện thao tác chạm/giữ lên mạch cảm ứng của đèn, sau đó gửi trạng thái hoặc báo bận/xong về Pi.
6. **Theo dõi của phụ huynh:** bộ não cung cấp trang web và thống kê trong mạng nội bộ. Luồng camera trực tiếp được chuyển qua MediaMTX/WebRTC khi phụ huynh đăng nhập.
7. **Tùy chọn Internet:** câu hỏi trò chuyện tự do có thể đi tới Claude; Azure Speech có thể được chọn cho nhận dạng/đọc tiếng nói. Các lệnh cục bộ, AI hình ảnh và những giao diện cốt lõi không phụ thuộc vào Claude.

### 2.3. Nguyên lý nhận diện và nhắc nhở

- **Ghi nhớ chuẩn cá nhân:** khi bắt đầu học, Lumi lấy mẫu tư thế trong 5 giây. Hệ thống dùng trung vị các đặc trưng đủ tin cậy làm đường chuẩn; nếu lần ghi nhớ mới không đạt thì giữ chuẩn cũ.
- **Đặc trưng tư thế:** khoảng cách hai mắt tương đối với khung hình, chiều cao đầu so với vai, góc đầu, góc vai và khoảng cách tay tới mặt. Ngưỡng như ngồi quá gần/cúi đầu dựa vào tỷ lệ so với chuẩn, giúp thích nghi phần nào với vóc dáng và khoảng cách của từng bé.
- **Làm mượt:** bộ lọc hàm mũ có hai ngưỡng bật/tắt để giảm hiện tượng cảnh báo chập chờn. Cấu hình mặc định yêu cầu tư thế xấu duy trì 20 giây trước khi nhắc; điện thoại duy trì 10 giây. Vì vậy thời gian phản hồi thực tế dài hơn các mốc này một chút.
- **Điện thoại:** AI phát hiện vật thể trước; logic tiếp theo xét vị trí điện thoại so với cổ tay hoặc mặt, tránh quy mọi điện thoại xuất hiện trên bàn là đang sử dụng. Theo cấu hình hiện tại, bộ dò điện thoại chạy theo chu kỳ 2 giây và ngưỡng điểm phát hiện 0,40.
- **Giờ học và ánh sáng:** bộ luật theo dõi có mặt, thời gian học, thời gian vắng và độ sáng ảnh. Điều kiện mặc định gồm nghỉ sau 45 phút, khen sau 15 phút tư thế tốt, và tăng sáng sau khi ảnh tối duy trì 20 giây. Cảm biến BH1750 GY-302 bổ sung khả năng đo cường độ sáng môi trường theo lux.

**Giới hạn quan trọng:** camera nhìn từ phía trước không đo trực tiếp độ cong lưng; dấu hiệu “cúi đầu” hoặc “ngồi gần” chỉ là chỉ báo gián tiếp, không phải chẩn đoán gù lưng hay bệnh lý. Hiệu quả phụ thuộc góc đặt camera, ánh sáng, vật che khuất và cách người học ngồi.

### 2.4. Nguyên lý điều khiển đèn hiện tại

Firmware có hai lựa chọn phần cứng; cấu hình hiện tại chọn **`DRIVER_TOUCHSIM`** trong [`config.h`](../esp32/lamp_controller/config.h):

- **Phương án đang chọn – chạm hộ:** ESP32 dùng đầu ra GPIO để điều khiển mạch cách ly quang PC817 (hoặc linh kiện cách ly tương đương), tạo thao tác tương tự ngón tay chạm vùng cảm ứng của đèn. Mạch đèn gốc được giữ lại. Firmware xếp các lần chạm/giữ vào hàng đợi để đổi trạng thái tuần tự.
- Đèn Sunhouse APE-01LED được ghi nhận dùng vòng chạm: **tắt → trắng → vàng → trung tính → tắt**. Firmware giữ một trạng thái suy luận bằng cách đếm số lần chạm, ước tính độ sáng theo thời gian giữ và điều chỉnh thông số theo kết quả đo đèn.
- Vì đèn gốc không gửi trạng thái điện tử về ESP32, trạng thái trong phần mềm là **ước tính**, không phải phép đo trực tiếp độ sáng hay màu thực. Mất điện, chạm ngoài điểm chạm được theo dõi hoặc thao tác bất thường có thể làm trạng thái lệch.
- TTP223 chuyển thao tác chạm trên nóc đế tới đèn khi hàng đợi đang rảnh.
- **Phương án thay thế – PWM:** firmware cũng có lựa chọn điều khiển hai dải LED bằng MOSFET và đọc cảm ứng trực tiếp. Cách này cần can thiệp mạch đèn; **không phải cấu hình được chọn mặc định** cho thiết bị mô tả ở đây.

Giao tiếp giữa Pi và ESP32 là JSON, mỗi lệnh một dòng. Ví dụ Pi gửi `{"cmd":"set","power":true,"bright":60,"mode":"neutral"}`; ESP32 trả sự kiện trạng thái. Khi ESP32 đang thực hiện các lần chạm/giữ, Pi chờ tín hiệu hoàn tất và gộp các yêu cầu mới để tránh đẩy quá nhiều thao tác vào hàng đợi.

### 2.5. Phần mềm, dữ liệu và quyền riêng tư

- Python trên Pi đảm nhiệm camera/AI, luật, giọng nói, đèn, lưu trữ và web; giao diện dùng HTML/CSS/JavaScript; ESP32 dùng C++/Arduino; vỏ được dựng bằng Python/build123d.
- Cấu hình vận hành nằm trong `pi/config/lamp-ai.toml`. Hồ sơ, ghi nhớ, nhật ký, thống kê và dữ liệu vui học được lưu cục bộ trên Pi.
- Ảnh camera được dùng để phân tích và phát video trực tiếp; tài liệu hệ thống nêu dự án không ghi hình thành kho lưu trữ. Kết quả AI gửi cho bộ não là dữ liệu đặc trưng, không phải luồng ảnh.
- Trò chuyện Claude và Azure Speech là dịch vụ tùy chọn qua Internet. Khi bật, nội dung liên quan được gửi tới nhà cung cấp dịch vụ tương ứng; cần thông báo rõ cho gia đình và chỉ bật khi phù hợp.
- Trang phụ huynh có đăng nhập và luồng camera yêu cầu xác thực, được thiết kế sử dụng trong mạng gia đình. Khi triển khai truy cập từ xa, sử dụng kết nối bảo mật như VPN hoặc HTTPS cùng chính sách truy cập phù hợp.

## 3. Tính mới và sáng tạo

### 3.1. Điểm sáng tạo ở cấp độ thiết kế hệ thống

Điểm đáng chú ý của LAMP AI 4.0 không phải là tạo ra mô hình nhận diện, đèn LED hay trợ lý giọng nói mới. Giá trị kỹ thuật là **tích hợp và điều chỉnh các thành phần sẵn có thành một hệ thống thống nhất cho bối cảnh học tại nhà**, gồm:

1. **Chu trình hỗ trợ học liên tục:** cùng một thiết bị kết hợp ánh sáng, tư thế, điện thoại, giờ nghỉ, lời nhắc và phản hồi cho phụ huynh thay vì chỉ làm một chức năng đơn lẻ.
2. **Cá nhân hóa tư thế:** ghi nhớ dáng ngồi chuẩn của người dùng rồi so sánh theo tỷ lệ cơ thể; dùng trung vị để giảm ảnh hưởng của một vài mẫu nhiễu.
3. **Kết hợp không gian và thời gian:** đánh giá tư thế, sự gần mặt/tay của điện thoại, bộ lọc thời gian và thời gian duy trì trước khi nhắc. Cách này ưu tiên tránh làm phiền bởi cử động ngắn; đánh đổi là có độ trễ.
4. **Tái sử dụng đèn thay vì thay toàn bộ mạch:** phương án firmware mặc định mô phỏng chạm nút cảm ứng của đèn 12 V, đồng thời tách điều khiển bằng opto. Đây là hướng tích hợp ít can thiệp mạch hơn phương án PWM, nhưng trạng thái độ sáng chỉ ước tính.
5. **Xử lý tại thiết bị:** các lệnh cơ bản, AI hình ảnh, luật nhắc nhở và lưu dữ liệu cốt lõi được bố trí để chạy trên Pi. Mạng ngoài chủ yếu cần cho các chức năng AI hội thoại/giọng nói tùy chọn.
6. **Cảm biến ánh sáng chuyên dụng:** BH1750 GY-302 đo độ rọi môi trường theo lux, bổ sung dữ liệu ánh sáng bên cạnh phân tích độ sáng ảnh từ camera.
7. **Thiết kế cơ khí tham số:** mô hình đế có mã nguồn và kích thước chỉnh sửa được; có các kiểm tra CAD nhằm rà soát vị trí màn hình, camera, micro và khe hở linh kiện trước khi in.

### 3.2. Phạm vi tuyên bố về tính mới

Tính sáng tạo của LAMP AI 4.0 thể hiện ở thiết kế tích hợp và cách phối hợp các mô-đun, không phải tuyên bố phát minh thuật toán AI mới hay là sản phẩm đầu tiên trên thị trường. Khi đánh giá khả năng cạnh tranh, hệ thống có thể được đối chiếu với các sản phẩm cùng nhóm theo chức năng, chi phí, quyền riêng tư và mức độ hỗ trợ học tập.

## 4. Tính khả thi và khả năng cạnh tranh

### 4.1. Tính khả thi kỹ thuật

| Yếu tố | Đánh giá hiện tại |
|---|---|
| Linh kiện | Sử dụng Raspberry Pi, ESP32, camera, màn hình, micro/loa, cảm biến chạm, BH1750 GY-302 và đèn bàn 12 V. Có thể thay mô-đun độc lập khi cần bảo trì hoặc nâng cấp. |
| Năng lực xử lý | AI tư thế và phát hiện điện thoại dùng mô hình lượng tử hóa trên Pi; không đòi hỏi máy chủ GPU. Cấu hình đặt `pose_fps = 4` và dò điện thoại mỗi 2 giây. |
| Điều khiển đèn | ESP32 giao tiếp với Pi bằng USB serial, chạy phương án chạm hộ và xếp lệnh theo thứ tự. Trạng thái đèn được ước tính từ chu kỳ chạm và thời gian giữ. |
| Phần mềm | Dịch vụ camera và bộ não hoạt động tách biệt; watchdog giám sát luồng camera; cấu hình TOML và dữ liệu được quản lý cục bộ. Hồ sơ dự án ghi nhận 22/22 kiểm thử tự động đạt ngày 06/12/2026. |
| Cơ khí | Hệ thống có mô hình tham số và STL thân đế/tấm đáy; mô hình được kiểm tra vị trí màn hình, camera, micro và khe hở linh kiện. |
| Vận hành ngoại tuyến | Các chức năng cốt lõi có thể hoạt động trên Pi trong mạng nội bộ. Trò chuyện Claude/Azure là tùy chọn và cần kết nối Internet, khóa dịch vụ. |

### 4.2. Tiềm năng cạnh tranh và giá trị ứng dụng

**Lợi thế tiềm năng**

- Tập trung vào bối cảnh học tại nhà và tương tác với học sinh bằng tiếng Việt.
- Gom các chức năng đèn, hỗ trợ tư thế, quản lý phiên học, nội dung học và giao diện phụ huynh vào một thiết bị.
- Có thể hoạt động tại chỗ với các chức năng chính, hạn chế phụ thuộc vào dịch vụ đám mây.
- Thiết kế mô-đun, cấu hình được; có thể dùng các phụ kiện phổ thông và thay thế từng phần.
- Có cơ chế thông báo khi phụ huynh đang xem, hướng tới sự minh bạch với trẻ.

**Rào cản và giới hạn cạnh tranh**

- Đế in PETG có kích thước lớn hơn nhiều đế đèn học phổ thông và cần máy in FDM khổ phù hợp; đây là lựa chọn thuận tiện cho chế tạo, sửa đổi và trình diễn hệ thống.
- Camera một góc nhìn dễ bị ảnh hưởng bởi vị trí đặt, ánh sáng và che khuất; không đo trực tiếp độ cong cột sống.
- Trạng thái đèn ở phương án chạm hộ là ước tính theo số lần chạm và thời gian giữ. BH1750 GY-302 đo độ rọi tại vị trí cảm biến; kết quả phụ thuộc vào vị trí lắp, ánh sáng môi trường và ánh sáng từ đèn.
- AI có thể nhận diện nhầm hoặc bỏ sót; lời nhắc quá nhiều có thể làm người học khó chịu. Ngưỡng phải được đánh giá trên nhiều vóc dáng và điều kiện thực tế.
- Tính năng hội thoại đám mây phát sinh chi phí và liên quan dữ liệu trẻ em; cần minh bạch về dữ liệu, quyền truy cập và giới hạn sử dụng.

**Nhận định:** LAMP AI 4.0 là hệ thống kỹ thuật tích hợp có khả năng vận hành trên nền tảng máy tính nhúng phổ thông. Các hướng cạnh tranh chính là thiết kế đa chức năng, xử lý tại chỗ, cảm biến chuyên dụng và khả năng cá nhân hóa trải nghiệm học tập.

### 4.3. Kết quả kiểm thử và thông số vận hành

Hồ sơ vận hành ghi nhận các kết quả: AI tư thế đạt khoảng 7,8 lần/giây trong lần đo tháng 11/2026 ở cấu hình khi đó; nhiệt độ Pi có quạt 58–66 °C; luồng camera chạy liên tục 20 phút trong phép thử ngày 29/11/2026; vòng chạm và thời gian giữ của đèn APE-01LED được đo ngày 06/12/2026. Bộ kiểm thử tự động đạt 22/22 bài ngày 06/12/2026. Mô phỏng bộ lọc thời gian với 200 lượt mỗi cấu hình cho thấy ngưỡng xác nhận 20 giây loại được cảnh báo do tư thế xấu ngắn 3 giây trong các mức nhận diện nhầm 5% và 15%; độ trễ theo mô hình là khoảng 22,8 giây.

Các chỉ số vận hành gồm độ rọi tại bàn, precision/recall/F1 tư thế và điện thoại, tỷ lệ cảnh báo sai/bỏ sót, độ trễ, tỷ lệ nhận lệnh giọng nói đúng và độ khớp trạng thái đèn. BH1750 đo độ rọi tại vị trí cảm biến; có thể đối chiếu số đo với lux kế tham chiếu. Mô phỏng lọc thời gian và kiểm thử phần mềm bổ sung dữ liệu đánh giá cho hệ thống.

## 5. Hướng phát triển các phiên bản tiếp theo

Các nội dung dưới đây là cơ hội nâng cấp sau khi LAMP AI 4.0 đã hoàn thành các chức năng cốt lõi; không phải điều kiện để sử dụng phiên bản hiện tại.

### 5.1. Tối ưu trải nghiệm và độ ổn định

- Tiếp tục tối ưu thời gian phản hồi, độ ổn định khi chạy camera, AI, âm thanh và giao diện đồng thời.
- Hoàn thiện quy trình bảo trì định kỳ cho nguồn, tản nhiệt, kết nối cảm biến và bộ điều khiển đèn.
- Tinh chỉnh ngưỡng cảnh báo theo nhu cầu từng gia đình và điều kiện bàn học.

### 5.2. Mở rộng đánh giá và cá nhân hóa

- Mở rộng bộ dữ liệu đánh giá tư thế, điện thoại và giọng nói trên nhiều điều kiện ánh sáng, khoảng cách và môi trường học tập.
- Dùng số đo BH1750 GY-302 để tăng cường khả năng đánh giá độ rọi tại bàn và cá nhân hóa đáp ứng ánh sáng.
- Tiếp tục cải thiện khả năng nhận diện theo vóc dáng, vị trí camera và thói quen sử dụng của từng học sinh.
- Khi tổ chức thử nghiệm người dùng, tiếp tục áp dụng quy trình đồng ý tham gia và bảo vệ dữ liệu cá nhân.

### 5.3. Nâng cấp phần cứng và khả năng tích hợp

- Kết hợp nhiều nguồn dữ liệu ánh sáng để điều khiển thích ứng chính xác hơn theo vị trí học và điều kiện môi trường.
- Khảo sát camera góc phụ hoặc cảm biến bổ sung để mở rộng khả năng quan sát tư thế.
- Nghiên cứu phương án phản hồi trạng thái đèn trực tiếp, bổ sung cho cơ chế chạm hộ hiện tại.
- Tối ưu kích thước, vật liệu vỏ, khả năng lắp ráp và bảo trì khi mở rộng sản xuất.

### 5.4. Mở rộng triển khai và bảo vệ dữ liệu

- Hoàn thiện phương án triển khai an toàn khi phụ huynh cần truy cập ngoài mạng gia đình, sử dụng HTTPS/VPN và chính sách truy cập phù hợp.
- Mở rộng công cụ để phụ huynh quản lý lựa chọn dịch vụ đám mây và dữ liệu được gửi tới nhà cung cấp.
- Bổ sung nội dung học, chủ đề từ vựng và chế độ Pomodoro theo nhu cầu sử dụng.

## Đối chiếu với tiêu chí trong ảnh

| Nhóm tiêu chí | Cách hệ thống đáp ứng | Nội dung minh họa trong tài liệu |
|---|---|---|
| I. Câu hỏi/vấn đề nghiên cứu hoặc kỹ thuật | Hệ thống hướng tới nhu cầu hỗ trợ học tại nhà: tư thế, tập trung, ánh sáng và kết nối phụ huynh. | Mô tả mục tiêu, người dùng và bối cảnh sử dụng. |
| II. Thiết kế và phương pháp | Thiết kế kết hợp Raspberry Pi, camera, AI, cảm biến BH1750, ESP32, đèn và phần mềm điều phối. | Sơ đồ khối, luồng xử lý hình ảnh, luật lọc thời gian và nguyên lý chạm hộ điều khiển đèn. |
| III. Thực hiện, kiểm tra và dữ liệu | Hệ thống có phần mềm, firmware, mô hình cơ khí và kiểm thử tự động; các phép thử vận hành được ghi theo ngày. | Kết quả 22/22 bài kiểm thử tự động, phép đo hiệu năng/nhiệt độ, chạy camera liên tục và mô phỏng bộ lọc thời gian. |
| IV. Tính sáng tạo và tác động tiềm năng | Giá trị kỹ thuật đến từ tích hợp đa chức năng, cá nhân hóa tư thế, xử lý tại chỗ và tương tác dành cho học sinh. | Phân tích tính mới ở cấp thiết kế hệ thống, lợi ích ứng dụng và các đặc tính vận hành. |
| Hướng phát triển | Các hướng phát triển tập trung vào hiệu chuẩn, đo lường, cá nhân hóa và bảo vệ dữ liệu. | Mục 5 trình bày các nhóm nâng cấp theo từng ưu tiên kỹ thuật. |

## Tài liệu kỹ thuật liên quan trong dự án

- [Tài liệu hệ thống chi tiết](TAI-LIEU-HE-THONG.md)
- [Kế hoạch kiểm thử](KE-HOACH-KIEM-THU.md)
- [Báo cáo kết quả nghiên cứu](phu-luc/PHU-LUC-3-BAO-CAO.md)
- [Tóm tắt dự án](phu-luc/PHU-LUC-4-TOM-TAT.md)
- [Firmware ESP32](../esp32/lamp_controller/lamp_controller.ino)
- [Cấu hình firmware](../esp32/lamp_controller/config.h)
- [Thiết kế đế in 3D](../3d/README.md)
