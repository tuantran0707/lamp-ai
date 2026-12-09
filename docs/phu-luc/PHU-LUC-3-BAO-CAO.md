# 1. VẤN ĐỀ NGHIÊN CỨU HOẶC CẦN GIẢI QUYẾT

## 1.1. Lí do chọn đề tài

Trong bối cảnh cuộc Cách mạng công nghiệp lần thứ tư, sự phát triển của trí tuệ nhân tạo (AI), Internet vạn vật (IoT) và hệ thống nhúng đang từng bước chuyển đổi những thiết bị truyền thống thành các hệ thống thông minh có khả năng thu nhận, xử lí thông tin và tương tác với người sử dụng. Trong giáo dục, việc ứng dụng những công nghệ này vào môi trường tự học mở ra hướng phát triển các thiết bị không chỉ đáp ứng nhu cầu sử dụng thông thường mà còn có khả năng đồng hành cùng người học.

Đối với học sinh, chất lượng tự học không chỉ phụ thuộc vào kiến thức và phương pháp học tập mà còn liên quan đến điều kiện chiếu sáng, tư thế ngồi, khả năng tập trung và việc phân bố thời gian học tập, nghỉ ngơi hợp lí. Tuy nhiên, trong quá trình tự học tại nhà, chúng em đôi khi chưa nhận ra những thói quen chưa phù hợp như cúi đầu quá thấp, ngồi quá gần bàn học, sử dụng điện thoại ngoài mục đích học tập hoặc học liên tục mà quên nghỉ ngơi. Trong khi đó, phụ huynh không phải lúc nào cũng có điều kiện theo dõi và nhắc nhở trực tiếp. Thực tế này đặt ra nhu cầu về một giải pháp giúp học sinh tự nhận biết và chủ động điều chỉnh hành vi, thay vì chỉ phụ thuộc vào sự giám sát từ bên ngoài.

Qua tìm hiểu, nhóm nhận thấy các sản phẩm đèn học thông minh được khảo sát chủ yếu hướng đến cải thiện điều kiện chiếu sáng và tự động hóa việc điều khiển. Những tiến bộ của công nghệ thị giác máy tính, nhận dạng giọng nói và xử lí dữ liệu trên thiết bị nhúng cho phép mở rộng chức năng của đèn học theo hướng nhận diện và tương tác với người học. Vấn đề đặt ra là làm thế nào để các chức năng này phối hợp hiệu quả trong một hệ thống thống nhất, thích ứng với từng người học và hạn chế những cảnh báo không cần thiết.

Từ thực tiễn đó, nhóm hình thành ý tưởng phát triển chiếc đèn học quen thuộc thành một người bạn đồng hành thông minh: không chỉ cung cấp ánh sáng mà còn có khả năng nhận diện, nhắc nhở, động viên và kết nối người học với gia đình. Với mong muốn hiện thực hóa ý tưởng này, nhóm lựa chọn thực hiện dự án “LUMI LAMPS 4.0 - Người bạn kết nối ánh sáng, trí tuệ và cảm xúc”, hướng tới thiết kế, chế tạo và kiểm chứng một thiết bị hỗ trợ học tập thông minh, gần gũi, có tính khả thi và phù hợp với nhu cầu tự học của học sinh trong thời đại số.

## 1.2. Tổng quan nghiên cứu và các giải pháp hiện có

Hiện nay, các thiết bị hỗ trợ học tập được phát triển theo nhiều hướng, từ tự động điều chỉnh ánh sáng đến nhận diện tư thế và tương tác thông minh. Tiêu biểu là một số sản phẩm và công trình nghiên cứu sau:

**Bảng 1. So sánh một số giải pháp hiện có**

| **Giải pháp** | **Ưu điểm** | **Hạn chế** |
|----|----|----|
| Đèn BenQ e-Reading \[1\] | Tự động điều chỉnh độ sáng theo môi trường. | Chủ yếu tập trung vào chức năng chiếu sáng. |
| Smart Desk Lamp \[2\] | Kết hợp chiếu sáng và cảnh báo tư thế. | Cần gắn cảm biến lên cơ thể. |
| Đèn thông minh sử dụng STM32 (2024) \[3\] | Tích hợp nhắc tư thế và điều khiển thông minh. | Chưa thể hiện khả năng nhận diện điện thoại bằng hình ảnh. |
| MoveNet và EfficientDet-Lite0 \[4\], \[5\] | Nhận diện điểm mốc cơ thể và phát hiện vật thể. | Cần bổ sung thuật toán phân tích trạng thái và xử lí cảnh báo. |

Qua tìm hiểu, nhóm nhận thấy các giải pháp trên đã đạt được những kết quả nhất định về chiếu sáng, nhận diện và tự động hóa. Tuy nhiên, việc phối hợp các chức năng này trong một hệ thống thống nhất, thích ứng với từng người học và đưa ra phản hồi phù hợp vẫn là vấn đề cần tiếp tục nghiên cứu. Đây là cơ sở để nhóm kế thừa, phát triển và đề xuất giải pháp kĩ thuật cho LUMI LAMPS 4.0.

**1.3. Khoảng trống nghiên cứu và vấn đề kĩ thuật đặt ra**

Từ các giải pháp và công nghệ đã tìm hiểu, nhóm xác định ba vấn đề kĩ thuật cần giải quyết:

Thứ nhất, khả năng phối hợp đa chức năng: việc thực hiện đồng thời nhận diện tư thế, phát hiện điện thoại, xử lí giọng nói, hiển thị và kết nối trên máy tính nhúng đòi hỏi tổ chức hệ thống phù hợp với tài nguyên tính toán.

Thứ hai, độ tin cậy của cảnh báo: sự khác biệt về vóc dáng, góc quan sát và các chuyển động tức thời như cúi nhặt bút hoặc lật trang vở có thể gây nhận diện sai. Vì vậy, cần hiệu chuẩn theo từng người học và xác nhận trạng thái kéo dài trước khi cảnh báo.

Thứ ba, kết nối và quyền riêng tư: cần cung cấp thông tin học tập cho phụ huynh, đồng thời kiểm soát quyền truy cập hình ảnh và duy trì các chức năng thiết yếu khi không có Internet.

Vấn đề nghiên cứu tập trung vào việc phối hợp các chức năng trên cùng một thiết bị, nâng cao độ tin cậy của phản hồi và bảo vệ dữ liệu cá nhân.

## 1.4. Tính mới và tính sáng tạo của dự án

**a) Tính mới**

Trong phạm vi các giải pháp đã khảo sát, dự án tiếp cận bài toán hỗ trợ tự học theo chu trình nhận diện - xác nhận trạng thái - phản hồi - thống kê. Điểm mới được đề xuất tập trung vào cơ chế lựa chọn thời điểm và hình thức phản hồi phù hợp, thay vì chỉ phát hiện trạng thái bất thường.

**b) Tính sáng tạo**

\- Hiệu chuẩn tư thế cá nhân: ghi nhận tư thế tham chiếu trong 5 giây, kết hợp làm mượt dữ liệu, xác nhận trạng thái kéo dài và giới hạn tần suất cảnh báo.

\- Phát hiện điện thoại theo ngữ cảnh: kết hợp vị trí điện thoại với cổ tay hoặc khuôn mặt để giảm nhầm lẫn với điện thoại đặt trên bàn.

\- Tận dụng cụm đèn thương mại: sử dụng ESP32 kết hợp linh kiện cách li quang PC817 để mô phỏng thao tác chạm, hạn chế thay đổi mạch chiếu sáng có sẵn.

\- Tương tác ngoại tuyến: nhận lệnh và phát lời nói tiếng Việt ngay trên thiết bị; đối với câu hỏi mở, Lumi sử dụng mô hình ngôn ngữ lớn (LLM) để đối thoại, khai thác ngữ cảnh phiên học và thực hiện một số yêu cầu qua các chức năng của đèn.

\- Bảo vệ thông tin: AI hình ảnh chạy trên Pi. Web nhận bản tóm tắt hoạt động, hồ sơ và lịch đã đồng bộ, còn video đi theo luồng riêng. Hệ thống không lưu bản ghi video. Chỉ báo người xem trực tiếp có trong thiết kế, cần được kiểm tra lại khi cấu hình đường xem từ xa.

Tính khả thi của các giải pháp được đánh giá thông qua kiểm thử và đối chiếu với các tiêu chí kĩ thuật đã xác định.

## 1.5. Câu hỏi và mục tiêu nghiên cứu

Câu hỏi nghiên cứu: Làm thế nào để thiết kế hệ thống đèn học tích hợp AI và IoT có khả năng nhận diện phù hợp với từng người học, phản hồi đúng thời điểm, đáp ứng yêu cầu về độ tin cậy, ổn định, an toàn, quyền riêng tư và chi phí?

Mục tiêu: Thiết kế, chế tạo và kiểm chứng nguyên mẫu LUMI LAMPS 4.0; đánh giá khả năng phối hợp chức năng, hiệu quả lọc cảnh báo và mức độ đáp ứng các tiêu chí kĩ thuật; đề xuất cải tiến và tối ưu chi phí.

## 1.6. Tiêu chí và ràng buộc kĩ thuật

**a) Tiêu chí của giải pháp**

*Bảng 2. Các tiêu chí đánh giá giải pháp kĩ thuật*

| **Tiêu chí** | **Yêu cầu cần đạt** |
|----|----|
| Chiếu sáng | Ba chế độ màu, điều chỉnh sáng, tự tăng sáng khi tối. |
| Nhận diện tư thế | Năm dạng tư thế sai, tư thế đúng, rời bàn; F1 trung bình ≥ 0,85. |
| Lọc cảnh báo | Giảm nhắc sai khi cử động 2–8 giây; ngưỡng duy trì mặc định 20 giây. |
| Điện thoại | Phân biệt điện thoại đặt bàn với điện thoại gần tay/mặt. |
| Quản lí phiên học | Chuyển giữa tập trung và nghỉ theo Pomodoro; ghi nhận thời gian có mặt, rời bàn và các lần nhắc. |
| Giọng nói | 13 nhóm lệnh; lệnh thiết yếu ngoại tuyến; phản hồi dưới 2 giây. |
| Hội thoại với AI | Duy trì nội dung qua nhiều lượt hỏi đáp, dùng đúng thông tin phiên học khi được hỏi, cho phép phụ huynh quản lí ghi nhớ và giới hạn số lượt trò chuyện. |
| Kết nối, riêng tư | Đăng nhập web phụ huynh, lệnh có xác nhận từ Pi, không lưu bản ghi camera. Kiểm tra riêng quyền xem từ xa và chỉ báo người xem. |
| Hỗ trợ học tập | Cung cấp thư viện sách nói, nhạc, video và bài luyện từ vựng; cho phép giới hạn thời gian sử dụng trong phiên học. |
| Kết nối gia đình | Phụ huynh theo dõi phiên học, gửi lời nhắn để đèn đọc thành tiếng và quản lí nội dung phù hợp với người học. |
| Ổn định, an toàn | Vận hành liên tục 4 giờ; nguồn thấp áp, tản nhiệt và vỏ bảo vệ. |

**b) Ràng buộc kĩ thuật**

Tài nguyên phần cứng: năng lực tính toán giới hạn của Raspberry Pi 4 đòi hỏi lựa chọn mô hình AI nhẹ và phân chia nhiệm vụ xử lí hợp lí.

Điều kiện nhận diện: ánh sáng, góc camera, vóc dáng và vật che khuất có thể ảnh hưởng kết quả. Camera phía trước không đo trực tiếp độ cong cột sống.

Độ trễ phản hồi: thời gian xác nhận ngắn có thể làm tăng cảnh báo sai, trong khi thời gian xác nhận dài có thể làm chậm phản hồi. Cần lựa chọn ngưỡng phù hợp thông qua kiểm thử đối chứng.

Điều kiện triển khai: duy trì các chức năng thiết yếu ngoại tuyến, kiểm soát truy cập hình ảnh, bảo đảm yêu cầu về nguồn điện, tản nhiệt và kết cấu. Chi phí dự toán sau tối ưu là 3.300.000 đồng.

# 2. THIẾT KẾ VÀ PHƯƠNG PHÁP NGHIÊN CỨU

## 2.1. Cơ sở khoa học và định hướng thiết kế

Nhóm vận dụng phương pháp thiết kế kĩ thuật kết hợp kiểm thử. MoveNet Lightning xác định 17 điểm mốc cơ thể; EfficientDet-Lite0 nhận diện vật thể thuộc 80 lớp COCO, trong đó có điện thoại. Hai mô hình chạy trên Raspberry Pi bằng LiteRT. Các đặc trưng hình học tương đối về khoảng cách, tỉ lệ và góc là cơ sở phân tích tư thế sau hiệu chuẩn \[3\]-\[5\].

## 2.2. Phân tích, so sánh và lựa chọn giải pháp kĩ thuật

*Bảng 3. Phân tích, so sánh và lựa chọn giải pháp kĩ thuật*

| **Nội dung** | **Phương án xem xét** | **Giải pháp và lí do lựa chọn** |
|----|----|----|
| Bộ xử lí | Pi 4 / Pi 5 | Pi 4 (4 GB): cân đối tài nguyên, nguồn và chi phí. |
| Tư thế | Tọa độ cố định / MediaPipe / MoveNet | MoveNet 17 điểm và hiệu chuẩn cá nhân: đủ điểm cần thiết, mô hình nhẹ. |
| Điện thoại | Chỉ phát hiện vật thể / kết hợp điểm mốc | EfficientDet-Lite0 và vị trí tay, mặt: giảm nhầm điện thoại đặt bàn. |
| Cảnh báo | Tức thời / 5 s / lọc và xác nhận | Làm mượt τ = 3 s, duy trì 20 s và giới hạn tần suất nhắc; dùng 0/5/20 s để đối chứng. |
| Chiếu sáng | PWM/MOSFET / đèn có sẵn | ESP32 + PC817 mô phỏng chạm, tận dụng đèn Sunhouse; PWM dự phòng. |
| Hiển thị | OLED / cảm ứng | Cảm ứng 5 inch: đủ không gian biểu cảm và thao tác. |
| Giọng nói | Dịch vụ mạng / xử lí tại thiết bị | Vosk, Piper chạy ngoại tuyến; từ đánh thức và nút nói. |
| Kết nối | Trang chạy trên Pi trong mạng nhà / web trực tuyến | Web phụ huynh chạy trực tuyến trên Vercel. Pi chủ động kết nối HTTPS để gửi trạng thái và nhận lệnh. Màn hình tại đèn chạy ngay trên Pi. |
| Trò chuyện | Không tích hợp / mô hình trực tuyến | Chọn Claude cho câu hỏi mở, có thể trao đổi nhiều lượt và sử dụng dữ liệu phiên học. Lệnh ngắn do Pi xử lí tại chỗ để vẫn điều khiển được khi mất Internet. |

## 2.3. Thiết kế nguyên mẫu LUMI LAMPS 4.0

**a) Thiết kế tổng thể và phần cứng**

<img src="PHU-LUC-3-NGUYEN-VAN-media/media/image1.png" style="width:6.18648in;height:5.35369in" />

*Hình 1. Sơ đồ khối tổng thể hệ thống LUMI LAMPS 4.0*

Raspberry Pi 4 đảm nhiệm xử lí trung tâm, tiếp nhận dữ liệu từ camera và microphone, điều phối hiển thị, âm thanh và điều khiển đèn. Camera cung cấp hai luồng ảnh: 1280 × 720 pixel cho video và 384 × 216 pixel cho AI. Phương án điều khiển sử dụng ESP32 – PC817 để mô phỏng thao tác chạm, tận dụng mạch chiếu sáng có sẵn.

*Bảng 4. Danh mục linh kiện chính và chức năng*

| **Linh kiện** | **Thông số chính** | **Chức năng** |
|----|----|----|
| Raspberry Pi 4 | Model B, RAM 4 GB | Xử lí trung tâm |
| Camera Pi v2 | IMX219, 8 MP | Thu hình cho AI và video |
| Màn hình cảm ứng | 5 inch, 800 × 480 | Hiển thị, thao tác |
| ReSpeaker Lite; loa | 2 micro; 2 loa 40 mm, 3 W | Thu và phát tiếng nói |
| ESP32; PC817; TTP223 | USB serial; cách li quang; cảm ứng | Điều khiển đèn, nhận chạm |
| Cảm biến ánh sáng | BH1750 GY-302 | Đo độ rọi môi trường theo lux |
| Cụm đèn LED | Sunhouse APE-01LED, 12 V | Chiếu sáng |
| Nguồn và tản nhiệt | 12 V-3 A; hạ áp 5 V-5 A; quạt 5 V | Cấp nguồn, làm mát |

**b) Kết cấu cơ khí và kiến trúc phần mềm**

| <img src="PHU-LUC-3-NGUYEN-VAN-media/media/image2.png" style="width:2.95276in;height:1.9685in" /> | <img src="PHU-LUC-3-NGUYEN-VAN-media/media/image3.png" style="width:2.95276in;height:1.9685in" /> |
|----|----|

*Hình 2. Mô hình thiết kế 3D và bố trí linh kiện trong đế đèn*

Đế đèn được thiết kế với kích thước 290 × 149 × 152 mm, sử dụng vật liệu PETG trắng. Mặt trước nghiêng 18° tạo góc quan sát màn hình phù hợp. Kết cấu bố trí camera, microphone, loa, hai ống cắm bút và khe thông gió như Hình 2.

<img src="PHU-LUC-3-NGUYEN-VAN-media/media/image4.png" style="width:6.37654in;height:4.94732in" />

*Hình 3. Sơ đồ kiến trúc phần mềm của hệ thống*

Kiến trúc phần mềm gồm hai dịch vụ hoạt động song song: dịch vụ camera thực hiện xử lí hình ảnh và phát video; dịch vụ chính tiếp nhận kết quả nhận diện, điều phối phản hồi, quản lí phiên học, giao diện và giao tiếp với ESP32. Cách phân chia này nhằm hạn chế ảnh hưởng giữa các nhiệm vụ xử lí.

Giao diện web phụ huynh hoạt động sau khi đăng nhập. Phụ huynh có thể xem báo cáo 7 ngày, chỉnh đèn, gửi lời nhắn, cập nhật hồ sơ và thời khóa biểu. Pi lưu hồ sơ và lịch để sử dụng tại đèn. Web lưu bản sao gần nhất trong PostgreSQL để phụ huynh xem được cả khi Pi tạm mất kết nối.

<img src="PHU-LUC-3-NGUYEN-VAN-media/media/image5.jpg" style="width:6.22047in;height:1.40212in" />

*Hình 4. Giao diện đăng nhập và hồ sơ của phiên bản trước, minh họa cách tổ chức thông tin người học*

**c) Dự toán kinh phí chế tạo nguyên mẫu**

Nhằm nâng cao khả năng tiếp cận sản phẩm, nhóm đề xuất sử dụng linh kiện đã qua sử dụng được tuyển chọn tại chợ trời và tận dụng cụm đèn có sẵn.

*Bảng 5. Dự toán kinh phí chế tạo nguyên mẫu*

| **Thiết bị, vật liệu, dịch vụ** | **Tối ưu (đ)** |
|---------------------------------|----------------|
| Raspberry Pi 4                  | 1.200.000      |
| Màn hình 5 inch                 | 550.000        |
| Camera                          | 200.000        |
| Microphone USB                  | 400.000        |
| Cảm biến ánh sáng               | 35.000         |
| Chao, cần và cụm LED tận dụng   | 0              |
| ESP32, mạch, linh kiện phụ      | 100.000        |
| Nguồn, dây, vỏ, tản nhiệt       | 250.000        |
| Loa                             | 60.000         |
| In 3D, gia công cơ khí          | 265.000        |
| Phần mềm, công cụ hỗ trợ        | 240.000        |
| Tổng cộng                       | 3.300.000      |

## 2.4. Thiết kế thuật toán và cơ chế hoạt động

**a) Hiệu chuẩn và nhận diện tư thế**

Ở bước hiệu chuẩn, người học duy trì tư thế ngồi chuẩn trong 5 giây để hệ thống xác lập giá trị tham chiếu. Với tốc độ thiết kế 8 lần/giây, hệ thống thu khoảng 40 mẫu, lấy trung vị từ ít nhất 5 mẫu hợp lệ và sử dụng điểm mốc có độ tin cậy từ 0,3. Các đặc trưng tư thế hiện tại được đối chiếu với giá trị tham chiếu cá nhân.

*Bảng 6. Đặc trưng hình học và ngưỡng nhận diện tư thế*

| **Đặc trưng** | **Cách tính** | **Điều kiện sai** |
|----|----|----|
| Khoảng cách hai mắt d | Khoảng cách hai mắt ÷ chiều rộng ảnh | Quá gần: d \> 1,30·d₀ |
| Chiều cao đầu h | (y trung điểm hai vai - y mũi) ÷ độ rộng vai | Cúi đầu: h \< 0,60·h₀ |
| Góc nghiêng đầu α | Góc đường nối hai mắt với phương ngang | Nghiêng đầu: \|α − α₀\| \> 15° |
| Góc nghiêng vai β | Góc đường nối hai vai với phương ngang | Lệch vai: \|β − β₀\| \> 10° |
| Tay gần mặt | Cổ tay cách mũi \< 2,2 lần khoảng cách hai mắt | Chống cằm |

**b) Lọc trạng thái và cảnh báo**

Để hạn chế cảnh báo sai do chuyển động tức thời, nhóm áp dụng bộ lọc làm mượt theo thời gian trước khi xác nhận trạng thái. Gọi x = 1 khi nhận diện sai, x = 0 khi nhận diện đúng; v là giá trị sau khi làm mượt:

v ← v + (1 − e^(−Δt/τ)) × (x − v), với τ = 3 s.

Trạng thái sai được kích hoạt khi v ≥ 0,6 và kết thúc khi v ≤ 0,4. Cảnh báo được phát khi trạng thái sai tiếp tục duy trì 20 giây; khoảng cách giữa hai lời nhắc tối thiểu 60 giây, với cùng một lỗi là 300 giây. Theo tính toán lí thuyết, lỗi duy trì liên tục từ v = 0 có độ trễ khoảng 22,8 giây nếu không bị giới hạn tần suất; lỗi kéo dài 1 giây chỉ làm v tăng khoảng 0,28.

| <img src="PHU-LUC-3-NGUYEN-VAN-media/media/image6.png" style="width:2.50025in;height:3.50579in" /> | <img src="PHU-LUC-3-NGUYEN-VAN-media/media/image7.png" style="width:2.3339in;height:3.50085in" /> |
|----|----|

*Hình 5. Lưu đồ hiệu chuẩn và đánh giá tư thế*

**c) Phát hiện điện thoại và các chức năng hỗ trợ**

| <img src="PHU-LUC-3-NGUYEN-VAN-media/media/image8.png" style="width:2.00787in;height:2.99132in" /> | <img src="PHU-LUC-3-NGUYEN-VAN-media/media/image9.png" style="width:2.00787in;height:2.48976in" /> |
|----|----|

*Hình 6. Lưu đồ phát hiện điện thoại và quản lí phiên học*

Theo cấu hình vận hành hiện tại, EfficientDet-Lite0 dò tìm điện thoại theo chu kì 2 giây với ngưỡng tin cậy 0,40. Vị trí điện thoại được đối chiếu với cổ tay hoặc mũi để xác định dấu hiệu sử dụng, kết hợp làm mượt (τ = 2 giây) và xác nhận trong 10 giây. Kết quả nhận diện còn được sử dụng để quản lí phiên học. Khi bắt đầu học, hệ thống ghi nhận tư thế tham chiếu của học sinh. Nếu lần lấy mẫu mới thiếu các điểm mốc đủ tin cậy, hệ thống giữ lại mốc đã ghi trước đó. Lumi ghi nhận thời gian có mặt và rời bàn, chào khi học sinh quay lại sau một khoảng vắng dài, và có thể khen khi duy trì tư thế tốt. Pi đếm nhịp Pomodoro với ba chế độ học/nghỉ 15/5, 25/5 hoặc 40/10 phút, từ 1 đến 4 vòng. Thời gian nghỉ nằm giữa các vòng. Trong giờ nghỉ Lumi tạm ngưng nhắc tư thế và không cộng thời gian nghỉ vào thống kê học.

**d) Điều khiển đèn và tự điều chỉnh ánh sáng**

Học sinh có thể bật, tắt, thay đổi độ sáng và chọn ánh sáng trắng, vàng hoặc trung tính bằng màn hình cảm ứng hoặc lệnh nói. Điểm chạm TTP223 trên nóc đế cho phép thao tác trực tiếp. Khi bắt đầu phiên học, hệ thống chuyển đèn sang chế độ học đã cài đặt, mặc định là ánh sáng trung tính ở mức 60%. Khi có người tại bàn và ảnh camera cho thấy bàn học tối liên tục trong 20 giây, hệ thống tự tăng sáng. Nhóm đã lắp cảm biến BH1750 để đo độ rọi theo lux. Phiên bản hiện tại vẫn dựa vào ảnh camera để quyết định khi nào cần tăng sáng.

Raspberry Pi gửi lệnh qua cổng USB đến ESP32. ESP32 điều khiển PC817 để mô phỏng thao tác chạm hoặc giữ trên mạch cảm ứng gốc của đèn, sau đó báo trạng thái thực hiện về Pi. Do mạch đèn gốc không trả về mức sáng và màu thực tế, ESP32 ước tính trạng thái đèn theo số lần chạm và thời gian giữ. Khi kiểm tra chức năng điều khiển, nhóm cần đối chiếu trạng thái trên giao diện với ánh sáng quan sát được ở đèn.

**e) Trợ lí giọng nói và giao diện của học sinh**

Học sinh gọi “Lu mi ơi”, “Đèn ơi” hoặc nhấn nút nói trên màn hình để ra lệnh. Vosk chuyển tiếng nói thành văn bản ngay trên Raspberry Pi. Bộ xử lí lệnh xác định yêu cầu như chỉnh đèn, bắt đầu hoặc kết thúc phiên học, mở nhạc hay sách nói. Piper tổng hợp giọng đọc tiếng Việt. Màn hình cảm ứng hiển thị khuôn mặt Lumi với tám biểu cảm, phụ đề và nút điều khiển có viền và phản hồi khi chạm. Giờ, ngày và tên học sinh được làm nổi bật. Nút âm lượng ở bên trái điều chỉnh loa hệ thống và hiện mức Pi xác nhận.

Sau khi nhận dạng tiếng nói, Raspberry Pi ưu tiên xử lí các lệnh quen thuộc bằng bộ lệnh cục bộ. Chẳng hạn, câu “tăng sáng” có thể được thực hiện ngay cả khi mất Internet. Với câu hỏi mở, hệ thống chuyển phần văn bản sang bộ hội thoại. Nếu gia đình chọn dịch vụ giọng nói trực tuyến, Azure Speech có thể đảm nhiệm việc chuyển tiếng nói thành chữ hoặc đọc thành tiếng.

**f) Trò chuyện với mô hình ngôn ngữ lớn và ghi nhớ theo người học**

Nhóm tích hợp Claude của Anthropic qua giao diện lập trình (API) để Lumi có thể tiếp nối một cuộc trò chuyện. Chẳng hạn, sau khi hỏi về một con vật, học sinh có thể hỏi tiếp “Nó sống ở đâu?” mà không phải nhắc lại tên. Raspberry Pi gửi các lượt trao đổi trong phiên cùng những thông tin cần cho câu trả lời: cách xưng hô của Lumi, hồ sơ do phụ huynh cung cấp, các ghi nhớ đã lưu, thời gian học trong ngày và trạng thái đèn. Hồ sơ gồm thông tin học tập, sở thích, tính cách, cách động viên, cách hỗ trợ khi buồn hoặc căng thẳng và chủ đề nên tránh. Lumi dùng những thông tin phụ huynh cung cấp để chọn cách đáp phù hợp, không suy đoán cảm xúc từ camera. Claude tạo câu trả lời bằng văn bản. Pi chuẩn bị lời đọc, chọn biểu cảm và hiển thị phụ đề trên màn hình khi Lumi trả lời.

Trong hội thoại, Claude có thể yêu cầu Pi thực hiện ba nhóm việc: chỉnh nguồn sáng, màu và độ sáng của đèn; bắt đầu hoặc kết thúc phiên học; tra cứu thống kê học tập trong ngày. Ví dụ, với câu “Hôm nay mình đã học bao nhiêu phút?”, Lumi có thể lấy số phút từ thống kê do chính thiết bị ghi nhận. Với yêu cầu đổi ánh sáng, chương trình trên Pi tiếp nhận yêu cầu và chuyển thao tác tới bộ điều khiển đèn. Kết quả do chương trình trả về được đưa vào lượt xử lí tiếp theo để Lumi soạn lời đáp.

Theo cấu hình mặc định, một phiên hội thoại kết thúc sau 10 phút im lặng hoặc khi đạt 20 lượt. Cuối phiên, hệ thống có thể rút ra tối đa bốn ghi nhớ ngắn, chẳng hạn chủ đề học sinh yêu thích, để dùng trong lần trò chuyện sau. Trang phụ huynh mới cho phép cập nhật hồ sơ và cách hỗ trợ học sinh. Pi vẫn duy trì ghi nhớ hội thoại tại chỗ. Nhật kí trò chuyện và ghi nhớ được lưu trên Pi. Chức năng này cần Internet và khóa truy cập dịch vụ vì nội dung hội thoại, hồ sơ và ngữ cảnh liên quan được gửi tới Claude. Khi dịch vụ không khả dụng, Lumi thông báo cho người dùng; các chức năng nhận diện tư thế và điều khiển đèn tại chỗ vẫn hoạt động.

**g) Góc vui học và kết nối với phụ huynh**

Từ màn hình của đèn, học sinh có thể mở sách nói, nghe nhạc, xem video và luyện 103 từ tiếng Anh thuộc 10 chủ đề qua bốn trò chơi: chọn đáp án, ghép cặp, xếp chữ và đố nhanh. Pi lưu tiến độ và kết quả chơi. Phụ huynh có thể gửi truyện TXT hoặc tệp âm thanh vào thư viện qua web, tối đa 3 MB mỗi tệp. Mục video trên web hiện hiển thị thư viện. Pi vẫn có thể phát video có sẵn.

Trang phụ huynh chạy trên Vercel. Pi gửi tình trạng thiết bị, số phút học, số lần nhắc, loại hoạt động và bản sao hồ sơ, thời khóa biểu. Khi phụ huynh điều khiển đèn hoặc gửi lời nhắn, web báo đã thực hiện sau khi Pi xác nhận. Hệ thống có mẫu lời nhắn và ba nhóm số liệu: thời gian học, số lần nhắc và tỉ lệ tư thế đạt trên khoảng thời gian camera quan sát đủ sau hiệu chuẩn. Phụ huynh có thể lọc từng lần nhắc, buổi học và tương tác. Nội dung hội thoại không xuất hiện trong nhật kí web.

Thời khóa biểu lặp lại theo tuần. Phụ huynh nhập thứ, giờ và môn. Khi học sinh hỏi “Ngày mai học gì?” hoặc “Thứ hai học gì?”, Pi đọc lịch đã lưu mà không cần gửi câu hỏi cho Claude. Camera dùng MediaMTX trên Pi. Hướng xem từ xa qua mạng riêng Tailscale và HLS đã được đề xuất, chưa kiểm chứng trên Pi thật trong đợt cập nhật này.

## 2.5. Phương pháp nghiên cứu và kiểm chứng giải pháp

Khung kiểm chứng gồm tám nội dung TN1–TN8: tư thế, lọc cảnh báo, điện thoại, phiên học, chiếu sáng, giọng nói, kết nối và độ ổn định. Các biến khảo sát gồm ánh sáng, góc camera, người thử và tiếng ồn. Phép đối chứng sử dụng các ngưỡng 0, 5 và 20 giây. Khung đánh giá sử dụng Accuracy, Precision, Recall, F1, tỉ lệ cảnh báo sai và độ trễ; quy trình thử nghiệm với người học yêu cầu sự tự nguyện, đồng ý của phụ huynh và mã hóa thông tin.

# 3. THỰC HIỆN, CHẾ TẠO VÀ KIỂM TRA

## 3.1. Quá trình chế tạo nguyên mẫu

Quá trình phát triển nguyên mẫu gồm lựa chọn linh kiện, thiết kế cơ khí, lập trình các phân hệ, tích hợp phần mềm trên Raspberry Pi và kiểm thử. Các mốc thực hiện được trình bày trong Bảng 7.

*Bảng 7. Tiến trình nghiên cứu và chế tạo nguyên mẫu*

| **Thời gian** | **Công việc và minh chứng** |
|:--:|----|
| 15–19/11/2026 | Chọn Raspberry Pi, camera, micro, màn hình; nghiên cứu phương án ESP32–PC817. |
| 19–23/11/2026 | Thiết kế 8 phiên bản đế 3D; xuất mô hình STEP/STL. |
| 21–24/11/2026 | Xây dựng dịch vụ camera, luật nhắc nhở, giọng nói, web, firmware; cài phần mềm lên Pi. |
| 29/11/2026 | Hoàn thiện trang phụ huynh, Piper, tản nhiệt và tự phục hồi camera. |
| 30/11/2026 | Kiểm thử tự động, mô phỏng bộ lọc, hiểu lệnh trên văn bản và kiểm tra mô hình 3D. |

<img src="PHU-LUC-3-NGUYEN-VAN-media/media/image10.png" style="width:5.90551in;height:2.59037in" />

*Hình 7. Quá trình cải tiến thiết kế đế đèn qua tám phiên bản*

Qua tám phiên bản thiết kế, kết cấu đế được điều chỉnh từ hộp bo tròn sang đế tích hợp hai ống cắm bút, mặt trước nghiêng và cổ đèn ở giữa; vị trí camera và microphone cũng được bố trí lại. Phần mềm được tích hợp và chạy thử trên Raspberry Pi. Thiết kế đế và phương án điều khiển ESP32 – PC817 hướng tới sự đồng bộ giữa các phân hệ cơ khí, điện tử và phần mềm.

## 3.2. Tổ chức thực nghiệm và kết quả kiểm thử

**a) Kiểm tra mô hình 3D trên máy tính**

*Bảng 8. Kết quả kiểm tra mô hình thiết kế 3D trên máy tính*

| **Nội dung kiểm tra** | **Kết quả** |
|----|----|
| Lắp màn hình 5 inch | Vừa khít, vùng hiển thị không bị che; đầu cắm HDMI và micro USB bẻ góc còn cách vỏ 4,6 mm và 5,7 mm |
| Đường âm thanh tới 2 micro | Không bị chắn (thể tích bị chắn 0 mm³) |
| Góc nhìn camera (62,2° × 48,8°) | Không bị vỏ che (0 mm³) |
| Khe hở linh kiện tới vỏ | Nhỏ nhất 0,2 mm (jack nguồn), không linh kiện nào chạm vỏ |
| Khả năng in (FDM, PETG) | Thân đế khoảng 573 g nhựa, cần vật đỡ cho trần và máy in có bàn in từ 300 mm; tấm đáy khoảng 306 g |

| <img src="PHU-LUC-3-NGUYEN-VAN-media/media/image11.png" style="width:2.87402in;height:1.91601in" /> | <img src="PHU-LUC-3-NGUYEN-VAN-media/media/image12.png" style="width:2.87402in;height:2.15551in" /> |
|----|----|

*Hình 8. Bản vẽ tách lớp và mặt cắt kết cấu đế đèn*

Kết quả kiểm tra hình học cho thấy camera đặt ngang ở độ cao 12,75 cm có thể không thu đủ phần đầu ở khoảng cách 40-50 cm. Nhóm lựa chọn phương án điều chỉnh góc camera hướng lên 15° nhằm mở rộng vùng quan sát, tăng khả năng thu nhận các điểm mốc cơ thể và tối ưu kết cấu đế đèn.

**b) Kiểm thử phần mềm và số liệu vận hành**

*Bảng 9. Kết quả kiểm thử phần mềm và vận hành hệ thống*

| **Nội dung**              | **Kết quả ghi nhận**                  |
|---------------------------|---------------------------------------|
| Kiểm thử tự động phần mềm | 16/16 bài đạt (30/11/2026).           |
| Tốc độ AI tư thế trên Pi  | Khoảng 7,8 lần/giây (tháng 11/2026).  |
| Nhiệt độ CPU có quạt      | 58-66 °C (tháng 11/2026).             |
| Video sau cải tiến        | 20 phút không gián đoạn (29/11/2026). |

Giao diện chạy thử hiển thị tốc độ 6,7-7,2 FPS, hình ảnh camera, điểm mốc nhận diện tư thế, bảng điều khiển đèn, chức năng gửi lời nhắn và nhật kí hoạt động. Việc tích hợp các chức năng trên cùng một nền tảng thể hiện tính đồng bộ của thiết kế phần mềm, tạo thuận lợi cho quản lí học tập, cá nhân hóa và kết nối phụ huynh với học sinh.

<img src="PHU-LUC-3-NGUYEN-VAN-media/media/image13.jpg" style="width:6.22047in;height:1.39983in" />

*Hình 9. Giao diện chạy thử camera AI, điều khiển đèn và nhắn tin*

**c) Kiểm thử đối chứng cơ chế lọc cảnh báo**

Ngày 30/11/2026, nhóm thực hiện mô phỏng đối chứng bộ lọc với 200 lượt mỗi cấu hình, giả định tỉ lệ nhận diện nhầm là 5% hoặc 15% số khung hình. Ba ngưỡng xác nhận 0, 5 và 20 giây đều sử dụng bước làm mượt, nhằm đánh giá ảnh hưởng của thời gian xác nhận đến cảnh báo sai và độ trễ.

*Bảng 10. Kết quả mô phỏng đối chứng cơ chế lọc cảnh báo*

| **Tình huống mô phỏng**      | **0 s** | **5 s** | **20 s** |
|------------------------------|---------|---------|----------|
| Cúi 3 s, nhầm 5%             | 87%     | 0%      | 0%       |
| Cúi 3 s, nhầm 15%            | 60%     | 0%      | 0%       |
| Cúi 8 s, nhầm 5%             | 100%    | 100%    | 0%       |
| Ngồi đúng 5 phút, nhầm 15%   | 14%     | 0,5%    | 0%       |
| Độ trễ, lỗi kéo dài, nhầm 5% | 2,8 s   | 7,9 s   | 22,8 s   |

Kết quả mô phỏng cho thấy ngưỡng 5 giây hạn chế cảnh báo khi cúi 3 giây, trong khi ngưỡng 20 giây không ghi nhận cảnh báo sai trong các kịch bản khảo sát, kể cả khi cúi 8 giây. Độ trễ đối với lỗi kéo dài khoảng 22,8 giây trong điều kiện mô phỏng tương ứng. Đây là cơ sở lựa chọn ngưỡng cảnh báo phù hợp cho hệ thống.

**d) Kiểm thử hiểu lệnh tiếng Việt trên văn bản**

*Bảng 11. Kết quả kiểm thử khả năng hiểu lệnh tiếng Việt trên văn bản*

| **Nhóm câu**                         |  **Kết quả**  |
|--------------------------------------|:-------------:|
| Lệnh theo mẫu                        |     38/38     |
| Câu tự nhiên khác mẫu                |     2/10      |
| Câu trò chuyện không nhầm thành lệnh |     10/10     |
| Tổng                                 | 50/58 (86,2%) |

Bộ hiểu lệnh xử lí đúng 50/58 câu văn bản (86,2%), trong đó đạt 38/38 lệnh theo mẫu và 2/10 câu tự nhiên khác mẫu. Kết quả xác định thế mạnh của bộ lệnh chuẩn hóa và định hướng tối ưu khả năng hiểu cách diễn đạt tự nhiên.

**Kiểm tra chức năng hội thoại và sử dụng công cụ**

Trong đợt kiểm thử phần mềm ngày 06/12/2026, tài liệu hệ thống ghi nhận 22/22 bài đạt, gồm các bài về bộ lệnh, quy tắc nhắc nhở, hội thoại, giao diện web và Góc vui học. Riêng bài kiểm tra hội thoại sử dụng phản hồi Claude giả lập. Với câu “Tối quá Lumi ơi”, chương trình thử xác nhận rằng bộ hội thoại chuyển đúng yêu cầu tăng sáng tới công cụ điều khiển và gửi kết quả công cụ trở lại trong lượt trao đổi kế tiếp. Bài thử còn kiểm tra việc đưa sở thích trong hồ sơ vào ngữ cảnh, chuẩn bị câu trả lời để phát qua loa, lưu nhật kí hai lượt trao đổi và trích ghi nhớ khi kết thúc phiên. Phạm vi kiểm tra là đường đi của dữ liệu trong phần mềm. Chất lượng câu trả lời của dịch vụ trực tuyến, độ trễ từ micro đến loa và độ sáng thực tế của đèn cần được đánh giá trên thiết bị. [Bài kiểm thử hội thoại](../../pi/tests/test_llm.py) · [Tài liệu hệ thống](../TAI-LIEU-HE-THONG.md)

**Kiểm tra phiên bản bổ sung.** Bộ kiểm thử hiện tại đạt 40/40 trên máy tính. Thử tích hợp web với Pi mô phỏng đã xác nhận lưu hồ sơ và thời khóa biểu, chọn lời nhắn mẫu, chuyển một truyện TXT sang thư viện Pi, hiển thị biểu đồ và bố cục màn hình nhỏ. Chưa có số đo độ chính xác nhận giọng hỏi thời khóa biểu, chưa thử tải nhạc hay phát camera từ xa trên Pi thật với bản này.

## 3.3. Quá trình cải tiến và hoàn thiện sản phẩm

*Bảng 12. Quá trình cải tiến và hoàn thiện giải pháp kĩ thuật*

| **Vấn đề phát hiện** | **Điều chỉnh** | **Kết quả ghi nhận** |
|----|----|----|
| Video lỗi khi đồng bộ giờ | Tính mốc thời gian theo tốc độ khung hình thay cho đồng hồ hệ thống. | Không xuất hiện ở các lần chạy sau khi sửa. |
| Luồng camera bị kẹt | Tự phục hồi ba mức khi ghi bị kẹt, thiếu khung hình hoặc máy chủ không nhận dữ liệu. | Chạy 20 phút không gián đoạn. |
| Piper tranh tài nguyên CPU | Giới hạn 2 luồng, đọc sẵn câu nhắc, phát theo từng câu. | Câu nhắc phát ngay; AI hình ảnh không bị gián đoạn theo ghi nhận phát triển. |
| CPU nóng | Bổ sung quạt 5 V. | 58–66 °C khi có quạt. |
| OLED nhỏ | Thay màn hình cảm ứng 5 inch. | Hiển thị 8 biểu cảm và phụ đề. |

<img src="PHU-LUC-3-NGUYEN-VAN-media/media/image14.png" style="width:3.8348in;height:4.29497in" />

*Hình 10. Lưu đồ tự phục hồi luồng camera*

Quá trình cải tiến được thực hiện thông qua phát hiện lỗi, phân tích nguyên nhân, điều chỉnh và chạy thử lại. Sau cải tiến, luồng video hoạt động liên tục trong 20 phút thử nghiệm không gián đoạn, thể hiện hiệu quả bước đầu của cơ chế tự phục hồi.

**3.4. Đánh giá và bàn luận kết quả**

Trên cơ sở kết quả thiết kế, tích hợp hệ thống, kiểm thử phần mềm và mô phỏng đối chứng, nhóm tiến hành đánh giá mức độ đáp ứng các tiêu chí kĩ thuật đã xác định tại Mục 1.6.

*Bảng 13. Đánh giá kết quả thực hiện các tiêu chí kĩ thuật*

<table>
<colgroup>
<col style="width: 15%" />
<col style="width: 52%" />
<col style="width: 32%" />
</colgroup>
<thead>
<tr>
<th>Tiêu chí</th>
<th>Kết quả đạt được</th>
<th>Đánh giá</th>
</tr>
</thead>
<tbody>
<tr>
<td>Chiếu sáng</td>
<td>Xây dựng phương án điều khiển ba chế độ màu, điều chỉnh độ sáng và tự tăng sáng khi môi trường tối.</td>
<td>Giải pháp thiết kế phù hợp với yêu cầu chiếu sáng linh hoạt.</td>
</tr>
<tr>
<td>Nhận diện tư thế</td>
<td>Tích hợp MoveNet Lightning với 17 điểm mốc cơ thể; hiệu chuẩn tư thế cá nhân; tốc độ xử lí đạt 7,8 lần/giây.</td>
<td>Đáp ứng bước đầu yêu cầu xử lí trên thiết bị nhúng.</td>
</tr>
<tr>
<td>Lọc cảnh báo</td>
<td>Mô phỏng 200 lượt cho mỗi cấu hình; ngưỡng 20 giây loại bỏ cảnh báo sai trong các kịch bản đã thử, độ trễ trung bình 22,8 giây.</td>
<td>Cho thấy hiệu quả của cơ chế lọc và xác nhận trạng thái kéo dài trong mô phỏng.</td>
</tr>
<tr>
<td>Phát hiện điện thoại</td>
<td>Xây dựng thuật toán kết hợp nhận diện vật thể với vị trí cổ tay và khuôn mặt.</td>
<td>Có khả năng phân tích ngữ cảnh, hướng tới hạn chế cảnh báo nhầm.</td>
</tr>
<tr>
<td>Quản lí học tập</td>
<td>Tích hợp nhịp Pomodoro và thời khóa biểu theo tuần. Pi trả lời lịch học khi được hỏi, đồng thời ghi nhận thời gian học và các lần nhắc.</td>
<td>Đáp ứng về mặt thiết kế các chức năng quản lí phiên học.</td>
</tr>
<tr>
<td>Tương tác giọng nói</td>
<td>Tích hợp Vosk, Piper và 13 nhóm lệnh tiếng Việt; kiểm thử hiểu lệnh trên văn bản đạt 86,2%.</td>
<td>Thể hiện tính khả thi của giải pháp tương tác tiếng Việt.</td>
</tr>
<tr>
<td>Kết nối và quyền riêng tư</td>
<td>Xây dựng web phụ huynh trực tuyến có đăng nhập, thống kê và đồng bộ với Pi qua HTTPS. Luồng camera từ xa cần được kiểm tra riêng.</td>
<td>Đáp ứng về mặt thiết kế yêu cầu kết nối và kiểm soát truy cập.</td>
</tr>
<tr>
<td>Ổn định và an toàn</td>
<td>Nhiệt độ CPU ghi nhận từ 58–66°C; luồng video duy trì liên tục 20 phút sau cải tiến; thiết kế sử dụng nguồn thấp áp và tản nhiệt chủ động.</td>
<td>Ghi nhận kết quả tích cực bước đầu về khả năng vận hành và phục hồi hệ thống.</td>
</tr>
</tbody>
</table>

Kết quả nghiên cứu bước đầu cho thấy giải pháp tích hợp AI, IoT và hệ thống nhúng có tính khả thi. Các phân hệ được tổ chức theo kiến trúc thống nhất, tạo cơ sở phối hợp chức năng chiếu sáng, nhận diện tư thế, phát hiện điện thoại, tương tác và quản lí hoạt động tự học.

# 4. KẾT QUẢ, KẾT LUẬN VÀ KHẢ NĂNG ỨNG DỤNG

## 4.1. Kết quả và kết luận

Dự án LUMI LAMPS 4.0 đã xây dựng thành công mô hình thiết kế đèn học thông minh tích hợp trí tuệ nhân tạo, Internet vạn vật và hệ thống nhúng, hình thành một hệ thống hỗ trợ tự học theo chu trình: nhận diện - phân tích - phản hồi - thống kê.

Trên nguyên mẫu, học sinh có thể điều khiển ánh sáng bằng tiếng Việt, theo dõi phiên học trên màn hình và sử dụng Góc vui học. Bộ hội thoại LLM bổ sung khả năng hỏi đáp nhiều lượt, ghi nhớ sở thích và tra cứu thời gian học trong khi trò chuyện. Nhờ đó, học sinh có thể hỏi lại về chính phiên học đang diễn ra bằng lời nói. Trang phụ huynh kết nối các hoạt động tại bàn với hồ sơ người học, thống kê, thư viện học liệu và lời nhắn bằng giọng nói.

Kết quả kiểm thử tự động đạt 16/16 bài; tốc độ xử lí nhận diện tư thế đạt 7,8 lần/giây; khả năng hiểu lệnh trên văn bản đạt 86,2%. Kết quả mô phỏng đối chứng cho thấy ngưỡng xác nhận 20 giây có ưu thế trong việc hạn chế cảnh báo sai do những chuyển động nhất thời, với độ trễ phản hồi khoảng 23 giây.

Những kết quả đạt được cho thấy tính khả thi của giải pháp tích hợp đa chức năng trên nền tảng phần cứng nhúng, đồng thời khẳng định giá trị của cơ chế cá nhân hóa nhận diện và lựa chọn thời điểm phản hồi phù hợp với hoạt động tự học.

## 4.2. Giá trị đóng góp của dự án

Về khoa học và kĩ thuật: Dự án đề xuất giải pháp kết hợp hiệu chuẩn tư thế cá nhân, lọc dữ liệu theo thời gian và phân tích ngữ cảnh sử dụng điện thoại nhằm nâng cao độ tin cậy của phản hồi. Việc phối hợp các chức năng AI, IoT và điều khiển chiếu sáng trên cùng một hệ thống góp phần mở rộng khả năng ứng dụng của thiết bị học tập thông minh.

Về giáo dục: LUMI LAMPS 4.0 hướng tới xây dựng môi trường tự học khoa học, hỗ trợ học sinh chủ động điều chỉnh tư thế, duy trì sự tập trung, quản lí thời gian và hình thành thói quen học tập tích cực. Sản phẩm còn tạo điều kiện để phụ huynh đồng hành cùng con thông qua thông tin thống kê hoạt động học tập. Giao diện hồ sơ và lời nhắn hướng tới tăng cường sự đồng hành, động viên của gia đình.

Về kinh tế và môi trường: Việc tận dụng cụm đèn có sẵn, lựa chọn linh kiện phù hợp và tối ưu kết cấu giúp đưa chi phí dự toán chế tạo xuống còn 3.300.000 đồng, góp phần tiết kiệm tài nguyên, hạn chế rác thải điện tử và nâng cao khả năng tiếp cận sản phẩm.

## 4.3. Khả năng ứng dụng

LUMI LAMPS 4.0 có tiềm năng ứng dụng tại các bàn học cá nhân trong gia đình, phòng tự học và không gian học tập tại trường. Thiết kế tích hợp, giao diện trực quan, khả năng tương tác bằng tiếng Việt và xử lí các chức năng thiết yếu ngoại tuyến tạo điều kiện thuận lợi cho học sinh sử dụng trong sinh hoạt hằng ngày.

Kiến trúc phần cứng và phần mềm được tổ chức theo các phân hệ chức năng, thuận lợi cho việc bảo trì, nâng cấp và phát triển thêm các tiện ích phù hợp với nhu cầu của người học.

Sản phẩm không chỉ hướng tới vai trò của một thiết bị chiếu sáng mà còn là người bạn đồng hành thông minh, hỗ trợ học sinh từng bước xây dựng năng lực tự học, tính tự giác và ý thức làm chủ công nghệ.

## 4.4. Hạn chế và hướng phát triển

**a) Nhận diện phù hợp hơn với từng người học**

Lumi đã ghi nhớ tư thế chuẩn của từng học sinh, nhưng khi quyển sách che một bên mặt hoặc khi học sinh dịch ghế, vị trí mắt và vai trong ảnh có thể thay đổi dù bạn vẫn ngồi đúng. Nhóm đề xuất dùng độ tin cậy của các điểm mốc để tạm hoãn lời nhắc khi camera nhìn chưa rõ. Nếu tình trạng này kéo dài, màn hình sẽ hướng dẫn học sinh chỉnh lại góc camera hoặc ghi nhận lại tư thế chuẩn. Với chức năng chiếu sáng, nhóm sẽ đối chiếu độ sáng ảnh với số đo từ cảm biến BH1750 sẵn có, nhất là khi trang giấy trắng hoặc bóng người chiếm phần lớn khung hình. Hai cải tiến này có thể thử ngay trên phần cứng hiện tại. Nhóm sẽ so sánh số lần nhắc nhầm, số tư thế bị bỏ sót và số lần đèn đổi sáng ngoài ý muốn trước và sau điều chỉnh trên cùng một tập tình huống.

**b) Giao tiếp rõ ràng, thân thiện với học sinh**

Bộ hiểu lệnh xử lí đúng 38/38 câu văn bản theo mẫu nhưng chỉ đúng 2/10 câu diễn đạt khác mẫu. Khi dùng micro, nhóm còn ghi nhận hiện tượng “tắt đèn” bị nghe thành “bật đèn”. Hướng ưu tiên là ghi riêng câu người dùng nói, phần chữ Lumi nhận được và thao tác đèn thực hiện để xác định lỗi xuất hiện ở bước nào. Trên màn hình, nhóm đề xuất hiển thị “Đang nghe” kèm thanh âm lượng trong suốt lúc học sinh nói, sau đó hiện câu vừa nhận. Khi chưa phân biệt chắc chắn hai lệnh trái nghĩa, Lumi sẽ hỏi ngắn gọn “Bạn muốn tắt đèn phải không?”. Lời đáp và phụ đề sẽ dùng chung kết quả xử lí của bộ điều khiển. Do ESP32 hiện ước tính trạng thái theo thao tác chạm, nhóm sẽ đối chiếu kết quả ấy với ánh sáng thực tế khi thử nghiệm.

Để chọn giọng đọc tự nhiên hơn, nhóm sẽ cho học sinh nghe cùng một lời nhắc ở vài tốc độ và cách ngắt câu. Tiêu chí lựa chọn gồm mức dễ nghe, mức dễ chịu và thời gian chờ từ lúc nói xong đến khi đèn đổi sáng. Với phần trò chuyện LLM, nhóm sẽ thử các câu hỏi nối tiếp về cùng một chủ đề và hỏi học sinh xem câu trả lời có vừa sức, đúng ý hay cần nhắc lại. Học sinh cũng có thể được chọn mức nhắc nhở và chu kì học – nghỉ phù hợp với mình.

**c) Giảm chi phí chế tạo và sử dụng**

Dự toán nguyên mẫu là 3.300.000 đồng, trong đó Raspberry Pi 4 và màn hình cảm ứng chiếm 1.750.000 đồng, khoảng 53%. Nhóm ưu tiên giữ lại hai bộ phận này để tối ưu chương trình khi camera, video và giọng nói cùng hoạt động. Chỉ sau khi đo được phần gây chậm, nhóm mới có cơ sở so sánh chi phí nâng cấp linh kiện với hiệu quả đạt được. Khi nhân rộng tại trường, nhóm sẽ lập hai bảng chi phí theo cùng một danh mục: một phương án mua linh kiện và một phương án dùng lại Pi, màn hình hoặc cụm đèn mà trường đang có. Mỗi bảng sẽ ghi cả tiền in vỏ và gia công.

Chi phí trò chuyện trực tuyến phát sinh trong quá trình sử dụng. Nhóm đề xuất giữ các lệnh điều khiển trên Pi, tận dụng giới hạn lượt hội thoại hiện có và theo dõi chi phí LLM theo tháng. Khi so sánh các cấu hình, nhóm sẽ dùng cùng một bộ câu hỏi để đối chiếu chất lượng trả lời, thời gian chờ và chi phí cho mỗi lượt hỏi đáp thành công.

**d) Cải tiến kết cấu đế, tản nhiệt và khả năng sửa chữa**

Theo ước tính từ mô hình 3D, thân đế cần khoảng 573 g nhựa, tấm đáy khoảng 306 g và thân đế liền khối cần bàn in từ 300 mm. Trên bản vẽ, khe hở nhỏ nhất tại jack nguồn chỉ 0,2 mm. Nhóm đề xuất chia vỏ thành các phần có thể in riêng, dùng gân ở vị trí chịu lực và bố trí tấm đáy tháo bằng vít để tiếp cận Pi, quạt và đầu nối. Trước khi in cả đế, nhóm sẽ in thử riêng vùng jack nguồn và giá camera để kiểm tra độ vừa của đầu cắm, hành trình chỉnh góc và vùng nhìn ở khoảng cách học thực tế.

Việc giảm khối lượng vỏ cần đi cùng phép thử độ vững khi kéo cần đèn về phía trước hoặc chạm vào màn hình. Nhóm sẽ so hai mẫu đế theo lượng nhựa thực dùng kể cả vật liệu đỡ, thời gian in, độ ổn định và thời gian tháo thay quạt. Mẫu hiện tại đã ghi nhận nhiệt độ CPU 58–66 °C khi có quạt và một lượt phát video liên tục 20 phút. Với vỏ mới, nhóm sẽ kiểm tra lại đường gió và tiếng quạt tại micro trong phép thử 4 giờ có phát video và nhận lệnh. Kết quả này sẽ quyết định có thể giảm vật liệu đến mức nào mà chiếc đèn vẫn đứng vững, thu âm rõ và vận hành ổn định.

# TÀI LIỆU THAM KHẢO

\[1\] World Health Organization. WHO guidelines on physical activity and sedentary behaviour. Geneva: WHO, 2020.

\[2\] Stothart, C.; Mitchum, A.; Yehnert, C. The attentional cost of receiving a cell phone notification. Journal of Experimental Psychology: Human Perception and Performance, 41(4), 893–897, 2015.

\[3\] Google Research. MoveNet: Ultra fast and accurate pose detection model. TensorFlow Hub / TensorFlow Blog, 2021.

\[4\] Tan, M.; Pang, R.; Le, Q. V. EfficientDet: Scalable and Efficient Object Detection. Proceedings of CVPR, 2020.

\[5\] Lin, T.-Y. và cộng sự. Microsoft COCO: Common Objects in Context. Proceedings of ECCV, 2014.

\[6\] Raspberry Pi Ltd. Raspberry Pi 4 Model B – Product brief; Raspberry Pi Camera Documentation.

\[7\] Alpha Cephei. Vosk Speech Recognition Toolkit.

\[8\] Rhasspy. Piper – A fast, local neural text to speech system.
