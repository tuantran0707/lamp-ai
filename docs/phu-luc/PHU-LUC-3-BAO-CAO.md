# PHỤ LỤC 3. BÁO CÁO KẾT QUẢ NGHIÊN CỨU

**Dự án:** LUMI LAMPS 2.0 – Người bạn thông minh kết nối ánh sáng, trí tuệ và cảm xúc
**Lĩnh vực:** Kỹ thuật điện, điện tử và viễn thông

> Quy ước trong bản này: **[CẬP NHẬT SỐ LIỆU]** là chỗ chỉ điền sau khi có số liệu đo thật theo `docs/KE-HOACH-KIEM-THU.md`; **[CHÈN ẢNH]** là chỗ đặt ảnh chụp thật; **[XÁC NHẬN]** là thông tin nhóm cần kiểm tra lại. Không điền số ước đoán vào các chỗ này.

---

## 1. VẤN ĐỀ NGHIÊN CỨU HOẶC CẦN GIẢI QUYẾT

> *Mô tả đòi hỏi của thực tế và xác định vấn đề cần giải quyết (lý giải được sự cấp thiết của vấn đề cần giải quyết; xác định các tiêu chí cho giải pháp giải quyết vấn đề).*

### 1.1. Tính cấp thiết của vấn đề

Trong quá trình tự học tại nhà, học sinh cần được bảo đảm điều kiện chiếu sáng phù hợp, duy trì tư thế ngồi hợp lý và hạn chế những yếu tố gây gián đoạn sự tập trung. Tuy nhiên, việc kiểm soát đồng thời các yếu tố này không phải lúc nào cũng được thực hiện thường xuyên, nhất là khi phụ huynh không thể ngồi cạnh con suốt buổi học.

Về chiếu sáng, tiêu chuẩn chiếu sáng nơi làm việc trong nhà quy định mức độ rọi tối thiểu cho hoạt động đọc, viết [1]. Về sức khỏe học đường, Tổ chức Y tế Thế giới (WHO, 2020) khuyến nghị trẻ em và thanh thiếu niên hạn chế thời gian ngồi lâu, ít vận động [2]. Bên cạnh đó, nghiên cứu của Stothart và cộng sự (2015) cho thấy chỉ riêng việc nhận thông báo điện thoại, kể cả khi không cầm máy lên, đã làm giảm hiệu quả các nhiệm vụ đòi hỏi tập trung [3].

Những vấn đề trên đặt ra nhu cầu một thiết bị đặt ngay trên bàn học, giúp học sinh tự nhận biết khi tư thế, ánh sáng hoặc thói quen học tập cần thay đổi, quản lý thời gian tự học, và giúp phụ huynh đồng hành mà không cần giám sát trực tiếp liên tục.

### 1.2. Tổng quan nghiên cứu và giải pháp hiện có

Các sản phẩm đèn học thông minh hiện nay đã ứng dụng công nghệ LED, điều chỉnh độ sáng, nhiệt độ màu và cảm biến ánh sáng, nhưng phần lớn không nhận biết được người đang học ngồi thế nào. Trong lĩnh vực thị giác máy tính, các mô hình ước lượng tư thế người như MoveNet (Google, 2021) xác định 17 điểm mốc cơ thể từ một ảnh, đủ nhẹ để chạy trên máy tính nhúng [4]; các mô hình phát hiện vật thể như EfficientDet [5], huấn luyện trên bộ dữ liệu COCO [6], nhận ra được nhiều loại đồ vật, trong đó có điện thoại di động.

Fu và cộng sự (2026) đã phát triển nguyên mẫu đèn học tích hợp điều chỉnh chiếu sáng, theo dõi tư thế và tương tác giọng nói trên hệ thống nhúng [7] **[XÁC NHẬN: tên bài, nơi công bố, năm của tài liệu này trước khi nộp]**. Nghiên cứu này cho thấy việc kết hợp các chức năng hỗ trợ học tập trong một thiết bị là khả thi, đồng thời khẳng định đây không còn là hướng công nghệ hoàn toàn mới.

### 1.3. Khoảng trống nghiên cứu và vấn đề kỹ thuật đặt ra

Từ tổng quan các giải pháp đã khảo sát, dự án xác định ba vấn đề kỹ thuật cần tiếp tục giải quyết:

**Thứ nhất, khả năng phối hợp đa chức năng trên phần cứng giá rẻ:** Việc chạy đồng thời nhận diện tư thế, phát hiện điện thoại, phát video, nhận dạng và tổng hợp giọng nói trên một máy tính nhúng đòi hỏi tổ chức hệ thống hợp lý để các chức năng không làm chậm lẫn nhau.

**Thứ hai, độ tin cậy của cơ chế cảnh báo:** Nhận diện từ một khung hình có thể bị ảnh hưởng bởi góc camera, điều kiện sáng hoặc những thay đổi tư thế tức thời (cúi nhặt bút, lật trang). Cần cơ chế xác nhận trạng thái kéo dài, phù hợp với vóc dáng từng học sinh, hạn chế nhắc sai và nhắc dồn, và kiểm chứng được thời gian phản hồi.

**Thứ ba, kết nối và quyền riêng tư:** Thiết bị cần cung cấp thông tin học tập cho phụ huynh nhưng hạn chế lưu trữ, truyền dữ liệu hình ảnh cá nhân; học sinh cần biết khi nào mình đang được xem; các chức năng thiết yếu phải chạy được khi không có Internet.

Như vậy, khoảng trống kỹ thuật mà LUMI LAMPS 2.0 hướng tới là thiết kế và kiểm chứng một hệ thống hỗ trợ tự học tích hợp, phản hồi theo trạng thái đã được xác nhận và ưu tiên bảo vệ dữ liệu hình ảnh, thay vì chỉ phát triển riêng lẻ các công nghệ thành phần.

### 1.4. Tính mới và tính sáng tạo

LUMI LAMPS 2.0 tích hợp trong một thiết bị: điều khiển ánh sáng, AI nhận diện tư thế và hành vi sử dụng điện thoại, quản lý giờ học (nhắc nghỉ giải lao, khen khi ngồi đúng), tương tác bằng giọng nói tiếng Việt và khuôn mặt biểu cảm trên màn hình cảm ứng, kết nối phụ huynh qua mạng nội bộ của gia đình.

Các điểm sáng tạo trong thiết kế:

1. **Nhắc nhở theo trạng thái đã xác nhận:** ghi nhớ tư thế chuẩn của từng học sinh (trung vị trong 5 giây), làm mượt kết quả theo thời gian với hai ngưỡng bật/tắt, chỉ nhắc khi tư thế sai kéo dài, và giới hạn tần suất nhắc.
2. **Phát hiện dùng điện thoại theo ngữ cảnh:** chỉ tính khi điện thoại nằm gần cổ tay hoặc gần mặt, điện thoại để trên bàn không bị tính.
3. **Điều khiển đèn thương mại không cần sửa mạch:** vi điều khiển “chạm hộ” vùng cảm ứng của đèn qua linh kiện quang cách ly PC817.
4. **Hoạt động không cần Internet:** nhận dạng lệnh và đọc tiếng Việt chạy ngay trên thiết bị; trò chuyện bằng mô hình ngôn ngữ lớn là tùy chọn.
5. **Minh bạch quyền riêng tư:** không ghi hình; AI chỉ truyền toạ độ điểm mốc; video trực tiếp chỉ dành cho phụ huynh đã đăng nhập và thiết bị báo cho học sinh biết khi có người đang xem.

Tính khả thi và hiệu quả của giải pháp được đánh giá qua kiểm thử nguyên mẫu, không chỉ dựa trên sự hiện diện của các chức năng.

### 1.5. Câu hỏi và mục tiêu nghiên cứu

**Câu hỏi nghiên cứu:** Làm thế nào để thiết kế một đèn học tích hợp AI có khả năng hỗ trợ chiếu sáng, phát hiện trạng thái học tập và phản hồi kịp thời, đồng thời đáp ứng yêu cầu về độ chính xác, tính ổn định, an toàn và quyền riêng tư?

**Mục tiêu:** Thiết kế, chế tạo và kiểm chứng nguyên mẫu LUMI LAMPS 2.0 với các chức năng: chiếu sáng điều chỉnh được; nhận diện tư thế và việc sử dụng điện thoại; nhắc nhở, tương tác bằng giọng nói; thống kê giờ học cho phụ huynh.

### 1.6. Tiêu chí và ràng buộc kỹ thuật

| Tiêu chí | Chỉ số kiểm chứng |
|---|---|
| Chiếu sáng | Độ rọi tại bàn (lx); các mức độ sáng, chế độ màu; tự tăng sáng khi tối |
| AI nhận diện | Accuracy, Precision, Recall, F1 cho từng loại tư thế và cho điện thoại; tỉ lệ cảnh báo sai |
| Phản hồi | Thời gian từ lúc ngồi sai đến lúc nhắc; khả năng lọc các trạng thái ngắn |
| Tương tác | Tỉ lệ thực hiện đúng lệnh nói; thời gian phản hồi; số lần đánh thức nhầm |
| Kết nối phụ huynh | Tỉ lệ sự kiện hiển thị đúng trên trang phụ huynh; các chức năng còn chạy khi mất Internet |
| Riêng tư, an toàn | Dữ liệu được lưu/truyền đi đâu; quyền truy cập; an toàn điện, nhiệt độ vận hành; chi phí |

Các điều kiện kiểm thử cụ thể được xác định trong kế hoạch thử nghiệm (`docs/KE-HOACH-KIEM-THU.md`); kết quả đánh giá trình bày ở Mục 3 và Mục 4.

---

## 2. THIẾT KẾ VÀ PHƯƠNG PHÁP NGHIÊN CỨU

> *Trình bày về quá trình nghiên cứu để xác định giải pháp giải quyết vấn đề theo các tiêu chí đã xác định (thể hiện việc tìm tòi các giải pháp khác nhau để phân tích và lựa chọn giải pháp khả thi) từ đó thiết kế mô hình/nguyên mẫu (bản thiết kế của sản phẩm, thiết bị sẽ chế tạo; quy trình công nghệ) thể hiện giải pháp giải quyết vấn đề.*

### 2.1. Cơ sở khoa học và định hướng thiết kế

Dự án vận dụng phương pháp thiết kế kỹ thuật kết hợp nghiên cứu thực nghiệm, trong đó giải pháp được lựa chọn theo các tiêu chí: khả năng tích hợp, tốc độ xử lý, độ tin cậy, an toàn, chi phí và bảo vệ dữ liệu cá nhân.

Về phần cứng, Raspberry Pi 4 Model B có cổng camera CSI, cổng USB, HDMI và Wi-Fi, cho phép kết nối camera, micro, màn hình và vi điều khiển [8]. Về phần mềm, mô hình MoveNet SinglePose Lightning trả về 17 điểm mốc (mũi, mắt, tai, vai, khuỷu tay, cổ tay…) kèm độ tin cậy của từng điểm [4]; mô hình EfficientDet-Lite0 phát hiện vật thể thuộc 80 lớp của COCO, trong đó có lớp “cell phone” [5], [6]. Cả hai mô hình ở dạng số nguyên 8 bit, chạy bằng thư viện LiteRT ngay trên Raspberry Pi. Từ các điểm mốc, thuật toán tính các **đặc trưng hình học tương đối** (tỉ lệ, góc) thay vì dùng toạ độ điểm ảnh tuyệt đối, nên ít phụ thuộc kích thước ảnh và khoảng cách ngồi.

Nguyên tắc thiết kế là: **xử lý tại thiết bị → xác nhận điều kiện cảnh báo → phản hồi phù hợp → thống kê dữ liệu cần thiết**, nhằm giảm các cảnh báo tức thời và hạn chế truyền hình ảnh cá nhân qua mạng.

### 2.2. Phân tích và lựa chọn giải pháp kỹ thuật

| Thành phần | Phương án xem xét | Phương án chọn và cơ sở lựa chọn |
|---|---|---|
| Bộ xử lý | Raspberry Pi 4 hoặc Raspberry Pi 5 | **Raspberry Pi 4**: cân đối khả năng xử lý, giao tiếp ngoại vi và chi phí; Pi 5 mạnh hơn nhưng cần nguồn và tản nhiệt lớn hơn |
| Nhận diện tư thế | Quy tắc toạ độ cố định; MediaPipe Pose (33 điểm); MoveNet Lightning (17 điểm) | **MoveNet Lightning** kết hợp ghi nhớ tư thế chuẩn: mô hình nhẹ, đủ các điểm đầu, vai, tay cần cho các đặc trưng; để lại tài nguyên cho mã hóa video và giọng nói |
| Phát hiện điện thoại | Chỉ dùng mô hình phát hiện vật thể; kết hợp vị trí tay, mặt | **Kết hợp**: điện thoại phải ở gần cổ tay hoặc gần mặt mới tính là đang dùng, tránh báo khi điện thoại để trên bàn |
| Cơ chế cảnh báo | Cảnh báo ngay; xác nhận cố định 5 giây; làm mượt + xác nhận kéo dài có thể chỉnh | **Làm mượt theo thời gian (τ = 3 s) + duy trì T_sai** (mặc định 20 s, phụ huynh chỉnh được) + giới hạn tần suất nhắc. Giá trị 5 s của đề cương ban đầu được giữ làm một cấu hình để so sánh trong thử nghiệm đối chứng (Mục 3.3) |
| Kích hoạt giọng nói | Ghi âm liên tục; nhấn nút để nói (Push-to-Talk); từ đánh thức | **Từ đánh thức “Lu mi ơi” / “Đèn ơi”** nhận dạng ngay trên thiết bị (Vosk) với từ vựng nhỏ; âm thanh không rời thiết bị khi chưa gọi. Màn hình cảm ứng có nút nói bổ sung |
| Tổng hợp giọng nói | Dịch vụ trực tuyến; giọng đọc trên thiết bị | **Piper** (giọng nơ-ron tiếng Việt, chạy trên thiết bị); dịch vụ Azure là tùy chọn |
| Chiếu sáng | Tự chế LED hai kênh PWM + MOSFET; dùng đèn thương mại và điều khiển từ bên ngoài | **Đèn thương mại Sunhouse APE-01LED + ESP32 “chạm hộ” qua opto PC817** cho nguyên mẫu: không can thiệp mạch 12 V của đèn, an toàn và giữ chất lượng quang học của nhà sản xuất. Phương án PWM + MOSFET được giữ trong firmware làm phương án dự phòng |
| Hiển thị | Màn hình OLED nhỏ; màn hình cảm ứng 5 inch | **Màn hình cảm ứng 5 inch**: đủ chỗ cho khuôn mặt biểu cảm, phụ đề và thao tác chạm |
| Báo cáo phụ huynh | Truyền hình ảnh; dịch vụ đám mây IoT; trang web trong mạng gia đình | **Trang web trong mạng gia đình**: thống kê, nhật ký lưu trên thiết bị; video trực tiếp chỉ khi phụ huynh đăng nhập; không phụ thuộc máy chủ bên ngoài |
| Trò chuyện | Không có; mô hình ngôn ngữ lớn trực tuyến | **Claude (Anthropic), tùy chọn**: cần Internet và khóa API; có giới hạn số lượt mỗi ngày; các chức năng khác không phụ thuộc |

Việc lựa chọn Raspberry Pi 4 không đồng nghĩa với việc thiết bị này có hiệu năng cao nhất. Tính phù hợp của phương án được đánh giá qua khả năng vận hành đồng thời các chức năng trên nguyên mẫu thực tế (Mục 3).

### 2.3. Thiết kế nguyên mẫu LUMI LAMPS 2.0

Hệ thống gồm bốn phân hệ liên kết với bộ xử lý trung tâm Raspberry Pi 4 (Hình 1).

**Phân hệ chiếu sáng:** Đèn LED Sunhouse APE-01LED (12 V) có ba chế độ màu (vàng, trung tính, trắng) và điều chỉnh độ sáng bằng cảm ứng. Vi điều khiển ESP32 nhận lệnh từ Raspberry Pi qua cáp USB và đóng mạch opto PC817 nối song song với vùng cảm ứng của đèn: đóng 150 ms tương đương một lần chạm (đổi màu), đóng lâu hơn tương đương chạm giữ (đổi độ sáng). Học sinh vẫn chạm tay được vào điểm chạm trên nóc đế: ESP32 nhận biết lần chạm (mô-đun cảm ứng TTP223) và chạm hộ vào đèn, nhờ vậy luôn biết đèn đang ở chế độ nào. Nhiệt độ màu và độ rọi thực tế của từng chế độ cần được đo để kiểm chứng **[CẬP NHẬT SỐ LIỆU]**.

**Phân hệ nhận diện:** Camera Pi v2 cho hai luồng ảnh: luồng 1280×720 để phát video, luồng 384×216 cho AI. MoveNet chạy khoảng 8 lần/giây; EfficientDet-Lite0 chạy 1 lần/giây. Hệ thống phân biệt: ngồi đúng, ngồi quá gần, cúi đầu, nghiêng đầu, lệch vai, chống cằm, rời bàn và đang dùng điện thoại. Do camera đặt phía trước, độ cong lưng (gù lưng) không đo trực tiếp được; dấu hiệu đi kèm của gù lưng là cúi đầu và ngồi sát bàn được dùng thay thế.

**Phân hệ tương tác:** Màn hình cảm ứng 5 inch hiển thị khuôn mặt Lumi với 8 biểu cảm và phụ đề. Micro ReSpeaker Lite (2 micro) thu tiếng, loa phát giọng đọc. Học sinh gọi “Lu mi ơi” để ra 13 nhóm lệnh ngắn (bật/tắt đèn, tăng/giảm sáng, đổi màu, bắt đầu/kết thúc học, hỏi giờ, ghi nhớ tư thế…) hoặc trò chuyện tự do. Bộ quản lý giờ học đếm thời gian học, nhắc nghỉ sau 45 phút học liên tục và khen khi học sinh ngồi đúng liên tục 15 phút.

**Phân hệ kết nối phụ huynh:** Trang web trên Raspberry Pi, truy cập trong mạng Wi-Fi gia đình, có đăng nhập. Phụ huynh xem thống kê 7 ngày (phút học, phút dùng điện thoại, số lần nhắc theo loại), nhật ký, điều khiển đèn, nhắn lời cho con và xem video trực tiếp. Khi có người xem video, màn hình hiện “Bố mẹ đang xem” và một đèn LED trên ESP32 sáng.

**Nguồn:** một adapter 12 V – 3 A cắm vào jack sau đế. Đèn dùng thẳng 12 V; mạch hạ áp 12 V → 5 V (5 A) cấp cho Raspberry Pi, các bộ phận khác lấy điện qua Pi. Quạt 5 V tản nhiệt cho Pi; mạch điều khiển cách ly với mạch đèn nhờ opto.

**Vỏ (đế in 3D):** Toàn bộ linh kiện đặt trong một đế in 3D bằng nhựa PETG trắng, kích thước 290 × 149 × 152 mm, thay cho đế gốc của đèn và giữ lại cổ ngỗng, chao đèn. Mặt trước nghiêng ra sau 18° để màn hình hướng lên mắt học sinh; camera giấu sau mép trên mặt trước, chỉ lộ lỗ ống kính (cao 12,75 cm so với mặt bàn); 2 lỗ micro phía trên màn hình; 2 loa 40 mm hai bên; 2 ống cắm bút ở hai đầu; khe thông gió ở mặt sau và tấm đáy. Mô hình được viết bằng mã lệnh (thư viện build123d), nên mọi kích thước là tham số sửa được; mô hình được kiểm tra bằng chương trình về độ khớp màn hình, đường âm thanh tới micro, góc nhìn camera và khả năng in (Mục 3.1).

![Hình 1. Sơ đồ khối tổng quát LUMI LAMPS 2.0](../so-do/hinh-1-so-do-khoi-tong-quat.png)

*Hình 1. Sơ đồ khối tổng quát LUMI LAMPS 2.0*

![Hình 2. Sơ đồ khối phần mềm](../so-do/hinh-2-so-do-khoi-phan-mem.png)

*Hình 2. Sơ đồ khối phần mềm*

### 2.4. Phương pháp nhận diện và cơ chế phản hồi

Quy trình nhận diện gồm năm bước:

**Thu nhận ảnh → Trích xuất điểm mốc → Tính đặc trưng, so với tư thế chuẩn → Xác nhận trạng thái → Phản hồi.**

**Ghi nhớ tư thế chuẩn.** Khi bắt đầu giờ học, Lumi nhờ học sinh ngồi thẳng 5 giây và thu khoảng 40 mẫu. Với mỗi đặc trưng, giá trị chuẩn là **trung vị** các mẫu (cần ít nhất 5 mẫu), nên vài khung hình lỗi không làm sai giá trị chuẩn.

**Đặc trưng và điều kiện tư thế sai** (chỉ số 0 là giá trị tư thế chuẩn):

| Đặc trưng | Cách tính | Điều kiện sai |
|---|---|---|
| Khoảng cách hai mắt d | Khoảng cách hai mắt ÷ chiều rộng ảnh | Quá gần: d > 1,30·d₀ |
| Chiều cao đầu h | (y trung điểm hai vai − y mũi) ÷ độ rộng vai | Cúi đầu: h < 0,60·h₀ |
| Góc nghiêng đầu α | Góc đường nối hai mắt với phương ngang | Nghiêng đầu: \|α − α₀\| > 15° |
| Góc nghiêng vai β | Góc đường nối hai vai với phương ngang | Lệch vai: \|β − β₀\| > 10° |
| Tay gần mặt | Cổ tay cách mũi < 2,2 lần khoảng cách hai mắt | Chống cằm |

**Xác nhận trạng thái.** Kết quả từng khung (x = 1 nếu sai, 0 nếu đúng) được làm mượt: v ← v + (1 − e^(−Δt/τ))·(x − v) với τ = 3 s. Trạng thái “sai” bật khi v ≥ 0,6 và chỉ tắt khi v ≤ 0,4. Lumi nhắc khi trạng thái sai duy trì thêm T_sai giây (mặc định 20 s), hai lần nhắc bất kỳ cách nhau ít nhất 60 s, cùng một lỗi cách nhau ít nhất 300 s. Theo tính toán, ngồi sai liên tục thì sau khoảng τ·ln 2,5 + T_sai ≈ 22,8 s Lumi nhắc; cúi nhặt bút 1 giây chỉ đưa v lên khoảng 0,28 nên không bị nhắc.

**Phản hồi.** Lời nhắc bằng giọng nói (câu nhắc cố định được đọc sẵn để phát ngay), khuôn mặt Lumi chuyển biểu cảm lo lắng, sự kiện được ghi vào nhật ký và thống kê.

Các ngưỡng phân loại và thời gian xác nhận là **thông số thiết kế cần hiệu chỉnh bằng thực nghiệm**, không mặc nhiên bảo đảm độ chính xác trong mọi điều kiện.

![Hình 5. Lưu đồ đánh giá tư thế và nhắc nhở](../so-do/hinh-5-luu-do-danh-gia-tu-the.png)

*Sơ đồ 3.1 (Hình 5 trong tài liệu hệ thống). Lưu đồ đánh giá tư thế và nhắc nhở, gồm nhánh đặt lại bộ đếm khi trạng thái sai kết thúc*

### 2.5. Phương pháp kiểm chứng giải pháp

Dự án sử dụng phương pháp thực nghiệm có kiểm soát, thay đổi lần lượt điều kiện ánh sáng, góc đặt camera và người sử dụng. Bộ tình huống gồm: ngồi đúng, ngồi quá gần, cúi đầu, nghiêng đầu, lệch vai, chống cằm, rời bàn, và các tình huống điện thoại (cầm trên tay, giơ gần mặt, để trên bàn, vật giống điện thoại).

Mỗi lượt thử được gán nhãn thực tế độc lập với kết quả của hệ thống. Mục tiêu tối thiểu 50 lượt độc lập cho mỗi tình huống; các khung hình liên tiếp của cùng một lần thực hiện không được coi là các mẫu độc lập.

Dữ liệu được tổng hợp bằng ma trận nhầm lẫn và các chỉ số Accuracy, Precision, Recall, F1-score. Đồng thời đo thời gian từ lúc ngồi sai đến lúc nhắc, so sánh các mức xác nhận 0 s, 5 s và 20 s trên cùng bộ tình huống, đo độ rọi tại bàn, nhiệt độ thiết bị, tỉ lệ thực hiện đúng lệnh nói và khả năng hoạt động khi mất Internet. Quy trình chi tiết, phiếu ghi và chương trình tính chỉ số nằm trong `docs/KE-HOACH-KIEM-THU.md`.

Người tham gia thử nghiệm tham gia tự nguyện, có sự đồng ý của phụ huynh; phiếu ghi dùng mã người thử thay cho họ tên; không lưu ảnh của người thử.

---

## 3. THỰC HIỆN, CHẾ TẠO VÀ KIỂM TRA

> *Trình bày quá trình chế tạo (sản phẩm, thiết bị), thực hiện quy trình công nghệ và kiểm tra (trong nhiều điều kiện/thử nghiệm) chứng minh được sự khả thi, hiệu quả của giải pháp giải quyết vấn đề; việc hoàn thiện sản phẩm, thiết bị, quy trình công nghệ trong quá trình chế tạo và kiểm tra (thử nghiệm).*

### 3.1. Chế tạo nguyên mẫu LUMI LAMPS 2.0

Quá trình phát triển theo quy trình thiết kế kỹ thuật: lắp ráp phần cứng, lập trình từng phân hệ, tích hợp hệ thống, kiểm thử và điều chỉnh.

**a) Lắp ráp phần cứng**

| Khối | Linh kiện | Kết nối |
|---|---|---|
| Xử lý trung tâm | Raspberry Pi 4 Model B (4 GB RAM) trong vỏ nhôm, thẻ nhớ, quạt 5 V | Nguồn 5 V từ mạch hạ áp |
| Thu hình | Camera Pi v2 (IMX219) | Cáp CSI |
| Âm thanh | ReSpeaker Lite (2 micro), 2 loa 40 mm 3 W | USB; loa nối cổng loa của ReSpeaker |
| Hiển thị | Màn hình cảm ứng 5 inch, 800×480 | HDMI + micro USB (đầu cắm bẻ góc 90°) |
| Điều khiển đèn | ESP32, mô-đun opto PC817, mô-đun chạm TTP223, đèn Sunhouse APE-01LED | USB đến Pi; PC817 nối song song vùng cảm ứng trên bo mạch đèn; TTP223 vào GPIO32 |
| Nguồn | Adapter 12 V – 3 A, jack DC trên đế, mạch hạ áp 12 V → 5 V (5 A) | 12 V cho đèn, 5 V cho Pi |
| Vỏ | Đế in 3D PETG trắng (thân đế và tấm đáy, 4 vít M3) | Các trụ, gờ, ray giữ từng linh kiện |

Trong quá trình hoàn thiện nguyên mẫu, màn hình cảm ứng 5 inch được chọn thay hoàn toàn màn hình OLED nhỏ của phương án ban đầu. Thay đổi này cho phép hiển thị khuôn mặt biểu cảm, phụ đề và thao tác chạm, đồng thời đặt ra yêu cầu về bố trí cơ khí, nguồn cấp và tải xử lý giao diện.

Phương án chiếu sáng tự chế (LED hai kênh điều khiển PWM qua MOSFET, mục tiêu 3000/4000/5000 K) trong đề cương được chuyển sang dùng đèn LED thương mại có sẵn ba chế độ màu, điều khiển từ bên ngoài, để không phải can thiệp mạch điện 12 V và bảo đảm an toàn cho nguyên mẫu. Firmware vẫn giữ phương án PWM làm dự phòng.

**[CHÈN ẢNH 3.1: Ảnh ghép các giai đoạn: bố trí linh kiện, đấu nối, đế in 3D, nguyên mẫu hoàn thiện có màn hình cảm ứng 5 inch.]**

**[BỔ SUNG MINH CHỨNG: Ảnh đấu nối thực tế PC817 với vùng cảm ứng của đèn khi khối điều khiển đèn được lắp.]**

**b) Thiết kế đế in 3D**

Đế được thiết kế trên máy tính bằng mã lệnh, qua 8 phiên bản từ ngày 19/11 đến 23/11/2026: phiên bản đầu là hộp bo tròn giữ cổ ngỗng của đèn; các phiên bản sau làm lại dáng đế theo ảnh tham khảo, nghiêng mặt trước 18°, đưa cổ đèn vào giữa, giấu camera sau mép trên mặt trước, khoét 2 lỗ micro và đặt micro ReSpeaker Lite áp sát mặt trước. Ở mỗi bước, các chương trình kiểm tra được chạy lại để bảo đảm màn hình còn vừa và không linh kiện nào bị che (Hình 3.4).

![Hình 3.1. Mô hình 3D tổng thể](../so-do/hinh-13-mo-hinh-3d-tong-the.png)

*Hình 3.1 (Hình 13 trong tài liệu hệ thống). Mô hình 3D tổng thể: đế in 3D, cổ ngỗng và chao đèn*

![Hình 3.2. Hình tách lớp đế](../so-do/hinh-15-tach-lop-de-3d.png)

*Hình 3.2 (Hình 15 trong tài liệu hệ thống). Hình tách lớp: thân đế, tấm đáy và các linh kiện bên trong*

![Hình 3.3. Mặt cắt dọc đế](../so-do/hinh-17-mat-cat-de-3d.png)

*Hình 3.3 (Hình 17 trong tài liệu hệ thống). Mặt cắt dọc: màn hình trên mặt trước nghiêng, micro và camera phía trên, Raspberry Pi ở giữa*

![Hình 3.4. Các phiên bản thiết kế đế 3D](../so-do/hinh-19-cac-phien-ban-de-3d.png)

*Hình 3.4 (Hình 19 trong tài liệu hệ thống). Tám phiên bản thiết kế đế, từ 19/11 đến 23/11/2026*

**Bảng 3.0. Kết quả kiểm tra mô hình đế 3D trên máy tính** (ngày 30/11/2026; chương trình trong thư mục `3d/src/` của mã nguồn)

| Nội dung kiểm tra | Kết quả |
|---|---|
| Lắp màn hình 5 inch | Vừa khít, vùng hiển thị không bị che; đầu cắm HDMI và micro USB bẻ góc còn cách vỏ 4,6 mm và 5,7 mm |
| Đường âm thanh tới 2 micro | Không bị chắn (thể tích bị chắn 0 mm³) |
| Góc nhìn camera (62,2° × 48,8°) | Không bị vỏ che (0 mm³) |
| Khe hở linh kiện tới vỏ | Nhỏ nhất 0,2 mm (jack nguồn), không linh kiện nào chạm vỏ |
| Khả năng in (FDM, PETG) | Thân đế khoảng 573 g nhựa, cần vật đỡ cho trần và máy in có bàn in từ 300 mm; tấm đáy khoảng 306 g |

Tính toán trên mô hình cũng cho thấy camera đặt nhìn ngang ở độ cao 12,75 cm chỉ thấy tới khoảng 31–35 cm trên mặt bàn khi học sinh ngồi cách 40–50 cm, nên có thể mất phần đầu khi ngồi thẳng; nhóm đề xuất nghiêng camera lên 15° (sửa một tham số trong mô hình rồi in lại).

**[XÁC NHẬN: đế đã được in và lắp chưa; máy in, thời gian in thực tế.]**

**c) Xây dựng phần mềm**

Phần mềm chia thành hai dịch vụ chạy song song trên Raspberry Pi (Hình 2):

- **Dịch vụ camera:** đọc camera, mã hóa video H.264 bằng phần cứng và gửi tới máy chủ phát video MediaMTX; chạy AI (MoveNet, EfficientDet-Lite0) trên luồng ảnh nhỏ và chỉ gửi toạ độ điểm mốc, khung điện thoại, độ sáng cho dịch vụ chính.
- **Dịch vụ chính:** bộ luật nhắc nhở và thống kê; nghe – nói (Vosk, Piper); trò chuyện (Claude, tùy chọn); cầu nối ESP32; máy chủ web cho màn hình Lumi và trang phụ huynh.

Ngôn ngữ: Python (Raspberry Pi), JavaScript/HTML/CSS (giao diện), C++ Arduino (ESP32). Các phần tính toán (đặc trưng tư thế, bộ luật nhắc nhở, nhận dạng lệnh, trang web) có bộ kiểm thử tự động gồm 16 bài, đều đạt ở phiên bản ngày 29/11/2026. Mô tả đầy đủ trong `docs/TAI-LIEU-HE-THONG.md`.

### 3.2. Xây dựng thuật toán nhận diện và cơ chế phản hồi

**a) Nhận diện tư thế có ghi nhớ tư thế chuẩn**

Mỗi vòng xử lý (khoảng 1/8 giây): lấy ảnh 384×216, thu nhỏ giữ tỉ lệ về 192×192, MoveNet trả về 17 điểm mốc; chỉ dùng điểm có độ tin cậy ≥ 0,3. Có người trong khung khi nhìn thấy ít nhất 3 trong 5 điểm mũi, hai mắt, hai vai. Các đặc trưng và điều kiện tư thế sai như Mục 2.4. Khi chưa ghi nhớ tư thế chuẩn, hệ thống chỉ báo các trường hợp rõ ràng (nghiêng đầu > 23°, lệch vai > 15°, chống cằm).

**[BỔ SUNG MINH CHỨNG: Ảnh chụp màn hình ô “Lumi đang thấy” trên trang phụ huynh (khung xương điểm mốc, không có ảnh người) ở tư thế đúng và tư thế sai.]**

**b) Cơ chế xác nhận trạng thái trước khi cảnh báo**

Cơ chế lọc theo thời gian gồm ba lớp: (1) làm mượt hàm mũ với hằng số thời gian τ = 3 s và hai ngưỡng 0,6/0,4; (2) duy trì T_sai giây; (3) giới hạn tần suất nhắc. Lớp (1) loại bỏ dao động của từng khung hình; lớp (2) loại bỏ các chuyển động ngắn như cúi nhặt bút, lật trang; lớp (3) tránh nhắc dồn gây phiền. Kéo dài thời gian xác nhận làm tăng độ trễ cảnh báo; mức đánh đổi được đánh giá bằng thử nghiệm đối chứng ở Mục 3.3.

**c) Phát hiện sử dụng điện thoại**

EfficientDet-Lite0 chạy mỗi giây, giữ khung lớp “cell phone” có điểm ≥ 0,40. Điện thoại được tính là đang dùng khi tâm khung cách cổ tay không quá 0,6 lần cạnh dài của khung cộng 4% chiều rộng ảnh, hoặc cách mũi không quá 4 lần khoảng cách hai mắt. Trạng thái được làm mượt (τ = 2 s); Lumi nhắc khi đang dùng điện thoại liên tục 10 s trong giờ học.

**d) Tương tác và quản lý giờ học**

Lumi nghe từ đánh thức bằng Vosk với từ vựng nhỏ (độ tin cậy ≥ 0,6), thực hiện lệnh ngắn ngay trên thiết bị (độ tin cậy ≥ 0,75); câu nói khác được chuyển thành văn bản và gửi cho bộ trò chuyện nếu có kết nối. Khi Lumi đang nói, micro tạm ngừng nghe để Lumi không tự nhận giọng của mình. Bộ quản lý giờ học ghi nhận: rời bàn (vắng ≥ 60 s), quay lại, nghỉ thật (vắng ≥ 3 phút thì đặt lại thời gian học liên tục), nhắc nghỉ sau 45 phút, khen sau 15 phút ngồi đúng, tự tăng sáng khi ảnh camera tối (độ sáng trung bình < 50/255) kéo dài 20 s.

**e) Bảo vệ dữ liệu**

Ảnh camera không được lưu và không rời dịch vụ camera; chỉ toạ độ điểm mốc được truyền nội bộ trên Raspberry Pi. Video trực tiếp chỉ phát cho phụ huynh đã đăng nhập trong mạng gia đình, không ghi lại; khi có người xem, màn hình và đèn LED báo cho học sinh. Hồ sơ, ghi nhớ, nhật ký, thống kê lưu trên thẻ nhớ của thiết bị. Khi bật trò chuyện, nội dung câu chữ được gửi tới máy chủ của Anthropic; phụ huynh có thể tắt chức năng này bằng cách không cấu hình khóa API.

**[CHÈN ẢNH 3.2: Khuôn mặt Lumi trên màn hình 5 inch (một biểu cảm bình thường, một biểu cảm khi nhắc tư thế) và trang phụ huynh thẻ Tổng quan.]**

### 3.3. Tổ chức kiểm thử và đánh giá nguyên mẫu

**Bảng 3.1. Phương pháp kiểm thử hệ thống**

| Nội dung | Phương pháp kiểm thử | Chỉ số đánh giá |
|---|---|---|
| Chiếu sáng | Đo 5 điểm trên mặt bàn cho từng chế độ màu, độ sáng; thử tự tăng sáng khi tối | Độ rọi (lx), độ đồng đều; thời gian tự tăng sáng |
| AI tư thế | Gán nhãn độc lập, 7 tình huống, nhiều người thử, 2 điều kiện ánh sáng × 2 góc camera | Ma trận nhầm lẫn, Accuracy, Precision, Recall, F1 |
| Lọc cảnh báo | So sánh T_sai = 0 s, 5 s, 20 s trên cùng bộ tình huống ngắn và kéo dài | Tỉ lệ cảnh báo sai, bỏ sót, độ trễ |
| Phát hiện điện thoại | Cầm tay, gần mặt, để trên bàn, vật giống điện thoại, không có | Tỉ lệ phát hiện đúng, tỉ lệ báo nhầm |
| Giọng nói | 13 lệnh × 10 lần ở 0,5 m và 1,5 m, yên tĩnh và có tiếng ồn; 30 phút đếm đánh thức nhầm | Tỉ lệ thực hiện đúng, thời gian phản hồi, số lần đánh thức nhầm |
| Kết nối phụ huynh | 20 sự kiện, 10 lần mở video, thử mất Internet, thử truy cập khi chưa đăng nhập | Tỉ lệ hiển thị đúng; chức năng còn chạy khi mất mạng |
| Vận hành tổng thể | Chạy liên tục 2 giờ, có 30 phút mở video | Nhiệt độ CPU, số lần tự phục hồi, số lỗi |

**a) Thử nghiệm nhận diện tư thế**

Bộ tình huống gồm ngồi đúng, quá gần, cúi đầu, nghiêng đầu, lệch vai, chống cằm, rời bàn; mục tiêu tối thiểu 50 lượt thử độc lập cho mỗi tình huống. Người quan sát xác định nhãn thực tế để đối chiếu với kết quả hệ thống.

**[CẬP NHẬT SỐ LIỆU: Số học sinh tham gia, số lượt thử từng tình huống, điều kiện ánh sáng và góc camera, ma trận nhầm lẫn, Precision/Recall/F1 từng loại, Accuracy. Bảng tính bằng `docs/kiem-thu/tinh_chi_so.py nhan-dien`.]**

**b) Thử nghiệm đối chứng cơ chế cảnh báo**

So sánh ba cấu hình thời gian xác nhận (0 s, 5 s, 20 s) trên cùng bộ tình huống: chuyển động ngắn (cúi nhặt bút, lật trang, quay sang nói chuyện…) và ngồi sai kéo dài 40 s. Lưu ý: bước làm mượt τ = 3 s luôn hoạt động nên cấu hình 0 s không hoàn toàn là cảnh báo tức thời.

**[CHÈN BIỂU ĐỒ 3.1: Tỉ lệ cảnh báo sai và bỏ sót của ba cấu hình; chỉ vẽ sau khi có dữ liệu gốc. Bảng tính bằng `docs/kiem-thu/tinh_chi_so.py loc`.]**

**c) Thử nghiệm phát hiện điện thoại, giọng nói, kết nối phụ huynh**

**[CẬP NHẬT SỐ LIỆU theo TN3, TN6, TN7 của kế hoạch kiểm thử.]**

**d) Kiểm tra vận hành tổng thể**

**[CẬP NHẬT SỐ LIỆU: Thời gian vận hành liên tục, nhiệt độ cao nhất, số lần tự phục hồi luồng camera, các lỗi ghi nhận.]**

Các phép thử có người tham gia tuân thủ yêu cầu đồng ý tham gia, bảo vệ dữ liệu cá nhân và ghi chép trung thực trong nhật ký nghiên cứu.

### 3.4. Kết quả kiểm tra, cải tiến và hoàn thiện nguyên mẫu

Kết quả kiểm thử được đối chiếu với mục tiêu thiết kế để xác định mức độ đáp ứng của từng chức năng. Những chỉ tiêu chưa có dữ liệu thực đo không được xem là kết quả đã đạt.

**Bảng 3.2. Tổng hợp kết quả kiểm thử**

| Chỉ tiêu | Mục tiêu thiết kế | Kết quả thực đo |
|---|---|---|
| F1-score trung bình nhận diện tư thế | ≥ 0,85 | [CẬP NHẬT] |
| Số lượt thử mỗi tình huống | ≥ 50 | [CẬP NHẬT] |
| Thời gian từ lúc ngồi sai đến lúc nhắc (T_sai = 20 s) | ≈ 23 s theo tính toán | [CẬP NHẬT] |
| Tỉ lệ cảnh báo sai với chuyển động ngắn: 0 s / 5 s / 20 s | Đánh giá đối chứng | [CẬP NHẬT] |
| Tỉ lệ phát hiện đúng / báo nhầm điện thoại | [XÁC ĐỊNH NGƯỠNG] | [CẬP NHẬT] |
| Độ rọi mặt bàn | Theo mức tham khảo TCVN 7114-1:2008 [1] | [CẬP NHẬT] |
| Tỉ lệ thực hiện đúng lệnh nói (0,5 m, yên tĩnh) | [XÁC ĐỊNH NGƯỠNG] | [CẬP NHẬT] |
| Thời gian phản hồi lệnh nói | Dưới 2 giây | [CẬP NHẬT] |
| Tỉ lệ sự kiện hiển thị đúng trên trang phụ huynh | 100% | [CẬP NHẬT] |
| Hoạt động khi mất Internet | Lệnh nói, nhắc nhở, trang phụ huynh trong mạng nhà vẫn chạy | [CẬP NHẬT] |

*Các giá trị mục tiêu kế thừa từ đề cương nghiên cứu hoặc chờ nhóm xác định; không phải kết quả đã được kiểm chứng.*

**Bảng 3.2b. Kết quả kiểm thử trên máy tính** (ngày 30/11/2026; dùng đúng mã nguồn của sản phẩm, không có người thử; chi tiết và cách chạy lại ở `docs/KE-HOACH-KIEM-THU.md`, mục “Kết quả kiểm thử trên máy tính”)

| Phép kiểm thử | Kết quả |
|---|---|
| Kiểm thử tự động phần mềm (16 bài) | 16/16 bài đạt |
| Mô phỏng bộ lọc thời gian, tỉ lệ cảnh báo sai khi cúi ngắn 3 s, T_sai = 0 / 5 / 20 s (200 lượt mỗi cấu hình, mô hình nhận diện nhầm 5% / 15% số khung hình) | 87,0% / 0% / 0% (nhầm 5%); 60,0% / 0% / 0% (nhầm 15%) |
| Mô phỏng: tỉ lệ cảnh báo sai khi cúi 8 s, T_sai = 0 / 5 / 20 s (nhầm 5%) | 100% / 100% / 0% |
| Mô phỏng: báo nhầm khi ngồi đúng 5 phút, T_sai = 0 / 5 / 20 s (nhầm 15%) | 14,0% / 0,5% / 0% |
| Mô phỏng: độ trễ từ lúc ngồi sai đến lúc nhắc, T_sai = 0 / 5 / 20 s (nhầm 5%) | 2,8 / 7,9 / 22,8 s (lý thuyết: 2,75 + T_sai) |
| Hiểu lệnh tiếng Việt trên văn bản (58 câu) | 86,2% đúng; lệnh theo mẫu 38/38; câu nói tự nhiên khác mẫu 2/10; câu trò chuyện không bị nhầm thành lệnh 10/10 |

*Kết quả mô phỏng kiểm tra phần thuật toán (bộ lọc, bộ luật nhắc nhở, phần hiểu lệnh); không thay thế thử nghiệm với người thật ở Bảng 3.2.*

**Bảng 3.3. Số liệu ghi nhận trong quá trình phát triển** (đo trên nguyên mẫu trong quá trình phát triển)

| Nội dung | Giá trị | Thời điểm |
|---|---|---|
| Tốc độ xử lý AI tư thế thực tế (đặt 8 lần/giây) | ≈ 7,8 lần/giây | Tháng 11/2026 |
| Nhiệt độ CPU khi chạy đầy đủ chức năng, có quạt | 58–66 °C | Tháng 11/2026 |
| Luồng camera chạy liên tục sau khi thêm cơ chế tự phục hồi | 20 phút không gián đoạn | 29/11/2026 |
| Kiểm thử tự động phần mềm | 16/16 bài đạt | 29/11/2026 |

**Các cải tiến tiêu biểu** (trình bày theo chuỗi Lỗi phát hiện → Nguyên nhân → Điều chỉnh → Kết quả):

| Lỗi phát hiện | Nguyên nhân | Điều chỉnh | Kết quả kiểm tra lại |
|---|---|---|---|
| Video trực tiếp bị lỗi sau khi Raspberry Pi khởi động và đồng bộ giờ qua mạng | Mốc thời gian của khung hình lấy theo đồng hồ hệ thống; đồng hồ nhảy khi đồng bộ (NTP) làm bộ chuyển luồng video từ chối dữ liệu | Tính mốc thời gian theo tốc độ khung hình (25 hình/giây) thay vì đồng hồ hệ thống | Lỗi không còn xuất hiện ở các lần chạy sau khi sửa |
| Luồng camera ngừng hai lần (21:17 và 21:50 ngày 29/11/2026) khi đang có người xem video | Một bước ghi dữ liệu video bị kẹt; chương trình không tự phát hiện | Thêm cơ chế tự phục hồi ba mức: ghi kẹt > 10 s thì khởi động lại bộ chuyển luồng; không có khung hình > 20 s thì khởi động lại dịch vụ; máy chủ video không nhận dữ liệu > 30 s thì khởi động lại bộ chuyển luồng (Hình 11 trong tài liệu hệ thống) | Chạy liên tục 20 phút không gián đoạn |
| Khi Lumi đọc câu dài, AI hình ảnh chậm lại và Lumi trả lời chậm | Bộ đọc giọng nơ-ron (Piper) dùng hết các nhân CPU, tranh tài nguyên với AI hình ảnh | Giới hạn Piper dùng 2 luồng; đọc sẵn các câu nhắc cố định và lưu lại; đọc câu dài theo từng câu (tạo câu sau trong lúc phát câu trước) | Câu nhắc phát ngay khi cần; AI hình ảnh không bị gián đoạn |
| Raspberry Pi nóng khi chạy AI liên tục | Tải CPU cao kéo dài, tản nhiệt thụ động không đủ | Gắn quạt 5 V | 58–66 °C khi chạy đầy đủ chức năng |
| Màn hình OLED nhỏ không đủ hiển thị biểu cảm và thao tác | Kích thước, độ phân giải thấp | Thay bằng màn hình cảm ứng 5 inch | Hiển thị khuôn mặt 8 biểu cảm, phụ đề |

Các giới hạn kỹ thuật cần xem xét gồm góc khuất camera, sự thay đổi ánh sáng, khác biệt vóc dáng, tải xử lý khi vận hành đồng thời và sự phụ thuộc vào mạng đối với chức năng trò chuyện. Phạm vi ảnh hưởng của từng yếu tố chỉ được kết luận sau khi có kết quả kiểm thử.

**[CHÈN ẢNH 3.3: Ảnh quá trình thử nghiệm (ưu tiên ảnh có lux kế, đồng hồ bấm giây, trang phụ huynh), không chụp rõ mặt người thử nếu chưa được đồng ý.]**

---

## 4. KẾT QUẢ, KẾT LUẬN VÀ KHẢ NĂNG ỨNG DỤNG

> *Trình bày giá trị đóng góp của dự án đối với học tập, đời sống hoặc khoa học, kèm theo hướng phát triển (nếu có).*

### 4.1. Kết quả thực hiện dự án

**a) Kết quả chế tạo nguyên mẫu**

Nguyên mẫu LUMI LAMPS 2.0 sử dụng Raspberry Pi 4 làm bộ xử lý trung tâm, kết nối camera, micro, loa, màn hình cảm ứng 5 inch, và vi điều khiển ESP32 để điều khiển đèn học. Toàn bộ linh kiện đặt gọn trong một đế in 3D, dùng một adapter 12 V.

**Bảng 4.0. Các chức năng của nguyên mẫu**

| Chức năng | Mô tả |
|---|---|
| Nhận diện tư thế và nhắc nhở | 5 loại tư thế sai (quá gần, cúi đầu, nghiêng đầu, lệch vai, chống cằm); so với tư thế chuẩn của từng học sinh; nhắc bằng giọng nói khi tư thế sai kéo dài |
| Phát hiện dùng điện thoại | Điện thoại ở gần tay hoặc mặt trong giờ học; nhắc nhẹ nhàng |
| Ghi nhớ tư thế chuẩn | Lấy trung vị các đặc trưng trong 5 giây khi bắt đầu học hoặc khi học sinh nói “ghi nhớ tư thế” |
| Quản lý giờ học | Ghi nhận rời bàn và quay lại, nhắc nghỉ sau 45 phút, khen khi ngồi đúng 15 phút, thống kê giờ học |
| Giọng nói | Từ đánh thức “Lu mi ơi”, 13 nhóm lệnh tiếng Việt không cần Internet, giọng đọc tiếng Việt Piper chạy trên thiết bị |
| Khuôn mặt Lumi | 8 biểu cảm và phụ đề trên màn hình cảm ứng 5 inch; nút nói, nút điều khiển đèn |
| Điều khiển đèn | ESP32 nhận lệnh từ Raspberry Pi, đóng opto PC817 song song vùng cảm ứng của đèn để bật/tắt, đổi màu, đổi độ sáng; chạm tay trên nóc đế được chuyển tới đèn |
| Tự tăng sáng khi bàn tối | Độ sáng trung bình của ảnh thấp kéo dài 20 s thì tăng độ sáng đèn |
| Trò chuyện | Trả lời câu hỏi, trò chuyện với học sinh qua Claude khi có Internet; điều khiển đèn và giờ học bằng câu nói tự nhiên |
| Trang phụ huynh | Đăng nhập; thống kê, nhật ký sự kiện, video trực tiếp; chỉ báo “bố mẹ đang xem” trên màn hình và đèn báo |
| Tự phục hồi luồng camera | Phát hiện luồng video bị kẹt và tự khởi động lại theo ba mức |

**[CHÈN ẢNH 4.1: Ảnh nguyên mẫu hoàn thiện, thể hiện rõ màn hình cảm ứng 5 inch, camera, đèn và bố trí trên bàn học.]**

**b) Kết quả kiểm thử chức năng**

**Bảng 4.1. Tổng hợp kết quả đánh giá nguyên mẫu**

| Tiêu chí đánh giá | Kết quả thực nghiệm |
|---|---|
| Độ rọi tại mặt bàn học | [CẬP NHẬT: … lx] |
| F1-score trung bình nhận diện tư thế | [CẬP NHẬT: …] |
| Tỉ lệ cảnh báo sai với chuyển động ngắn (T_sai = 20 s) | [CẬP NHẬT: …%] |
| Thời gian từ lúc ngồi sai đến lúc nhắc | [CẬP NHẬT: … giây] |
| Tỉ lệ phát hiện đúng điện thoại | [CẬP NHẬT: …%] |
| Tỉ lệ thực hiện đúng lệnh nói | [CẬP NHẬT: …%] |
| Thời gian phản hồi lệnh nói | [CẬP NHẬT: … giây] |
| Tỉ lệ sự kiện hiển thị đúng trên trang phụ huynh | [CẬP NHẬT: …%] |

**[CẬP NHẬT PHÂN TÍCH: Đối chiếu các chỉ số thực đo với mục tiêu ở Mục 1 và Bảng 3.2; nêu rõ chỉ tiêu đạt, chưa đạt và nguyên nhân.]**

### 4.2. Bàn luận và giá trị đóng góp của dự án

**a) Đóng góp về kỹ thuật**

Giá trị kỹ thuật của LUMI LAMPS 2.0 không nằm ở việc phát minh các công nghệ thành phần như LED, mô hình AI hay giọng nói, mà ở thiết kế một nguyên mẫu tích hợp chạy hoàn toàn trên máy tính nhúng giá rẻ, phục vụ hoạt động tự học.

Trong đó, cơ chế nhận diện tư thế kết hợp ghi nhớ tư thế chuẩn theo từng người, làm mượt theo thời gian có hai ngưỡng và xác nhận trạng thái kéo dài là hướng xử lý trọng tâm. Về nguyên lý, bộ lọc thời gian hạn chế được các cảnh báo do chuyển động ngắn (Mục 2.4); mức độ cải thiện thực tế phải được chứng minh bằng thử nghiệm đối chứng giữa các cấu hình.

Kết quả mô phỏng trên máy tính (Bảng 3.2b) cho thấy rõ sự đánh đổi này: khi không lọc, một lần cúi 3 giây đã bị nhắc ở 60–87% số lượt, và nếu mô hình AI nhận diện nhầm 15% số khung hình thì Lumi báo nhầm cả khi học sinh ngồi đúng (14%); lọc 5 giây loại được cử động dưới 3 giây nhưng vẫn nhắc khi cúi 8 giây; lọc 20 giây không có cảnh báo sai, không bỏ sót, đổi lại độ trễ khoảng 23 giây, đúng như tính toán.

**[CẬP NHẬT SỐ LIỆU: Tỉ lệ cảnh báo sai và độ trễ của các cấu hình 0 s, 5 s, 20 s khi thử với người thử (TN2).]**

Ngoài ra, cách phát hiện dùng điện thoại dựa trên vị trí tay và mặt, và cách điều khiển đèn thương mại bằng linh kiện quang cách ly là các giải pháp đơn giản, có thể áp dụng cho nhiều thiết bị khác.

**b) Giá trị thực tiễn**

LUMI LAMPS 2.0 hướng tới hỗ trợ học sinh nhận biết tư thế cần thay đổi, hạn chế dùng điện thoại trong giờ học, nghỉ ngơi hợp lý và học dưới ánh sáng đủ. Thống kê giờ học giúp phụ huynh đồng hành với con mà không cần quan sát trực tiếp liên tục, trong khi học sinh luôn biết khi nào mình đang được xem.

Đối với hoạt động giáo dục STEM, dự án tạo cơ hội vận dụng kiến thức về điện tử, lập trình, xử lý hình ảnh, trí tuệ nhân tạo và phương pháp thực nghiệm để giải quyết một vấn đề gần gũi với học sinh.

**[BỔ SUNG MINH CHỨNG: Kết quả khảo sát trải nghiệm học sinh/phụ huynh nếu đã thực hiện; số người tham gia, nội dung khảo sát và kết quả.]**

### 4.3. Giới hạn nghiên cứu và hướng phát triển

Các giới hạn đã xác định:

- Camera đặt phía trước nên không đo trực tiếp được độ cong lưng; kết quả còn chịu ảnh hưởng của góc quan sát, ánh sáng, sự che khuất và vóc dáng người học. Việc xác định tư thế qua hình ảnh không thay thế đánh giá chuyên môn về sức khỏe cơ xương hoặc thị lực.
- Ở phương án chạm hộ, thiết bị chỉ **ước tính** trạng thái đèn từ số lần chạm. Chạm tay trên nóc đế đã được ESP32 đếm, nhưng nếu mất điện giữa chừng thì trạng thái ước tính có thể lệch.
- Camera trong đế nhìn ngang ở độ cao 12,75 cm; khi học sinh ngồi thẳng cách 40–50 cm, phần đầu có thể nằm ngoài khung hình (cần nghiêng camera lên khoảng 15°).
- Nhận dạng lệnh nói dùng mô hình nhỏ nên chỉ hiểu một số câu cố định; khi Lumi đang nói thì không nghe được lời học sinh.
- Chức năng trò chuyện cần Internet, phát sinh chi phí theo số lượt và gửi nội dung câu chữ tới máy chủ bên ngoài.
- Trang phụ huynh chỉ dùng được trong mạng Wi-Fi gia đình.

Kiểm thử phần hiểu lệnh trên văn bản (Bảng 3.2b) cho thấy câu lệnh nói theo mẫu được hiểu đúng 38/38, nhưng câu nói tự nhiên chen thêm từ (“bật cái đèn lên”, “tắt cái đèn đi”) chỉ được hiểu 2/10 và được chuyển sang trò chuyện; khi có Internet, Claude vẫn thực hiện được các câu này, khi mất Internet thì chưa.

**[CẬP NHẬT MINH CHỨNG: Những giới hạn quan sát được khi thử với người thử; điều kiện xảy ra, số lượt gặp lỗi.]**

Hướng phát triển: bỏ các từ đệm thường gặp trước khi so khớp lệnh nói để hiểu được câu nói tự nhiên khi mất Internet; thêm camera bên hông hoặc cảm biến để đo độ cong lưng; mở rộng thử nghiệm trên nhiều học sinh để hiệu chỉnh ngưỡng; bổ sung chế độ Pomodoro; dùng khử tiếng vọng của micro để học sinh có thể ngắt lời Lumi; truy cập từ xa an toàn cho phụ huynh; đo trạng thái đèn thực tế bằng cảm biến ánh sáng.

### 4.4. Kết luận

Dự án đã chế tạo nguyên mẫu LUMI LAMPS 2.0 tích hợp chiếu sáng, xử lý hình ảnh, tương tác giọng nói và kết nối phụ huynh trong một thiết bị hỗ trợ tự học, với toàn bộ xử lý hình ảnh và nhận dạng lệnh thực hiện ngay trên thiết bị.

Giá trị nghiên cứu của dự án tập trung vào quá trình lựa chọn, phối hợp và kiểm chứng các giải pháp kỹ thuật, đặc biệt là cơ chế nhận diện tư thế có ghi nhớ tư thế chuẩn và xác nhận trạng thái trước khi cảnh báo.

**[CẬP NHẬT KẾT LUẬN ĐỊNH LƯỢNG: Nêu 2–3 kết quả kỹ thuật nổi bật có dữ liệu xác nhận, chỉ tiêu đạt hoặc chưa đạt, cùng kết quả của thử nghiệm đối chứng bộ lọc thời gian.]**

Kết quả nghiên cứu là cơ sở đánh giá khả năng ứng dụng nguyên mẫu trong môi trường tự học tại nhà và định hướng hoàn thiện sản phẩm ở những giai đoạn tiếp theo.

---

## TÀI LIỆU THAM KHẢO

1. Bộ Khoa học và Công nghệ. *TCVN 7114-1:2008 (ISO 8995-1:2002) Ecgônômi – Chiếu sáng nơi làm việc – Phần 1: Trong nhà*. **[XÁC NHẬN: đây là tài liệu nhóm dùng cho trích dẫn [1] trong bản nháp]**
2. World Health Organization. *WHO guidelines on physical activity and sedentary behaviour*. Geneva: WHO, 2020.
3. C. Stothart, A. Mitchum, C. Yehnert. *The attentional cost of receiving a cell phone notification*. Journal of Experimental Psychology: Human Perception and Performance, 41(4), 893–897, 2015.
4. Google Research. *MoveNet: Ultra fast and accurate pose detection model*. TensorFlow Hub / TensorFlow Blog, 2021.
5. M. Tan, R. Pang, Q. V. Le. *EfficientDet: Scalable and Efficient Object Detection*. Proceedings of CVPR, 2020.
6. T.-Y. Lin và cộng sự. *Microsoft COCO: Common Objects in Context*. Proceedings of ECCV, 2014.
7. Fu và cộng sự, 2026. **[XÁC NHẬN đầy đủ: tác giả, tên bài, nơi công bố]**
8. Raspberry Pi Ltd. *Raspberry Pi 4 Model B – Product brief* và *Raspberry Pi Camera Documentation*.
9. Alpha Cephei. *Vosk Speech Recognition Toolkit* (mô hình vosk-model-small-vn-0.4).
10. Rhasspy. *Piper – A fast, local neural text to speech system* (giọng vi_VN-vais1000-medium).
11. Anthropic. *Claude API Documentation*.
