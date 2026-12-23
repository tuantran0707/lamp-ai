# Tài liệu hệ thống đèn học thông minh LUMI LAMPS 2.0

Tài liệu mô tả toàn bộ thiết bị: phần cứng, phần mềm, giao thức truyền dữ liệu, giải thuật, cách cài đặt, vận hành và bảo trì. Nội dung được lập theo mã nguồn (nhánh `main`) và cấu hình thiết bị ngày 29/11/2026, cập nhật ngày 06/12/2026 theo mã nguồn mới nhất (thời gian chạm của đèn đo trên đèn thật, đèn học, xử lý giọng cho loa nhỏ, Góc vui học). Mọi con số về ngưỡng và thời gian trong tài liệu lấy từ tệp cấu hình `pi/config/lamp-ai.toml` và mã nguồn; số liệu đo thực tế được ghi rõ ngày đo. Lưu ý: các giá trị phụ huynh đã lưu trên trang phụ huynh (tệp `settings.json`, mục 6.3) được ưu tiên hơn giá trị cùng tên trong tệp TOML.

## Mục lục

1. [Tổng quan](#1-tổng-quan)
2. [Sơ đồ khối tổng quát](#2-sơ-đồ-khối-tổng-quát)
3. [Phần cứng](#3-phần-cứng)
4. [Truyền thông giữa các khối](#4-truyền-thông-giữa-các-khối)
5. [Ngôn ngữ và phần mềm sử dụng](#5-ngôn-ngữ-và-phần-mềm-sử-dụng)
6. [Phần mềm trên Raspberry Pi](#6-phần-mềm-trên-raspberry-pi)
7. [Giải thuật](#7-giải-thuật)
8. [Khởi động và vận hành](#8-khởi-động-và-vận-hành)
9. [Cài đặt và triển khai](#9-cài-đặt-và-triển-khai)
10. [Bảo trì và mở rộng](#10-bảo-trì-và-mở-rộng)
11. [Hiệu năng trên Raspberry Pi 4](#11-hiệu-năng-trên-raspberry-pi-4)
12. [Xử lý sự cố](#12-xử-lý-sự-cố)
13. [Phụ lục](#13-phụ-lục)

---

## 1. Tổng quan

LUMI LAMPS 2.0 là đèn học có “người bạn” tên **Lumi**. Camera nhìn tư thế ngồi của học sinh, Lumi nhắc bằng giọng nói tiếng Việt khi ngồi sai lâu, khi dùng điện thoại trong giờ học, khi học quá lâu cần nghỉ, và tự tăng sáng đèn khi bàn học tối. Học sinh có thể nói chuyện với Lumi, nghe truyện, nghe nhạc, xem video và học từ mới tiếng Anh qua trò chơi trên màn hình cảm ứng; phụ huynh xem thống kê, gửi lời nhắn, đổi cài đặt và điều khiển đèn qua web Vercel. Luồng camera đi riêng từ MediaMTX.

| Chức năng | Mô tả ngắn | Nguồn dữ liệu |
|---|---|---|
| Nhắc tư thế | Ngồi quá gần, cúi đầu, nghiêng đầu, lệch vai, chống cằm kéo dài ≥ 20 s | Camera, mô hình MoveNet |
| Nhắc điện thoại | Cầm điện thoại trên tay hoặc giơ gần mặt đủ thời gian đã cài trong giờ học | Camera, YOLO11n |
| Quản lý giờ học | Pomodoro 15/5, 25/5 hoặc 40/10 phút, 1–4 vòng. Lưu thời khóa biểu hằng tuần và trả lời khi được hỏi | Camera (có mặt / vắng mặt) |
| Đèn học | Ánh sáng khuyến nghị khi học: màu trung tính, độ sáng 60% (phụ huynh đổi được); bật bằng lệnh “đèn học”, nút “Đèn học” trên màn hình, khi bật đèn từ trạng thái tắt và (tùy chọn, mặc định bật) khi bắt đầu giờ học | Cấu hình `[lamp]` |
| Tự chỉnh ánh sáng | Có người, bàn tối kéo dài ≥ 20 s thì tăng sáng đèn (ít nhất 70%); nếu đèn đang tắt thì bật lên với màu của đèn học (mục 7.6) | Hiện dùng độ sáng trung bình của ảnh camera; phần cứng có BH1750 GY-302 nhưng mã nguồn chưa đọc cảm biến |
| Điều khiển bằng giọng nói | “Lu mi ơi, bật đèn”, “Đèn ơi, bắt đầu học”, “Lu mi ơi, mở nhạc”… (26 nhóm lệnh, không cần Internet) | Micro ReSpeaker Lite, Vosk |
| Trò chuyện | Hỏi đáp, động viên, ghi nhớ sở thích của bé (tùy chọn, cần Internet và khóa API) | Claude (Anthropic) |
| Khuôn mặt Lumi | 8 biểu cảm trên màn hình 5 inch, phụ đề lời nói | Trình duyệt Electron |
| Góc vui học | Sách nói (6 truyện tiếng Việt soạn riêng cho dự án, Lumi đọc và tô sáng từng câu), nghe nhạc, xem video (nội dung mẫu giấy phép tự do hoặc do phụ huynh tải lên), học 103 từ tiếng Anh theo 10 chủ đề, 4 trò chơi tiếng Anh; chặn trò chơi, video, truyện trong giờ học và giới hạn thời gian mỗi ngày (mục 6.6) | Thư viện trên Pi, Piper (giọng Việt và giọng Anh) |
| Trang phụ huynh | Báo cáo 7 ngày, hồ sơ cho Claude, lịch học, thư viện, điều khiển và lời nhắn | Next.js trên Vercel, PostgreSQL và Pi |

Thành phần chính:

- **Raspberry Pi 4** chạy toàn bộ phần mềm: AI hình ảnh, bộ luật nhắc nhở, giọng nói, máy chủ web.
- **Camera Pi v2** (cảm biến IMX219) nối cổng CSI.
- **ReSpeaker Lite** (2 micro, USB) thu tiếng; **2 loa 40 mm** hai bên màn hình nối vào cổng loa của ReSpeaker.
- **Màn hình cảm ứng 5 inch** (HDMI + USB) hiển thị khuôn mặt Lumi.
- **ESP32** điều khiển **đèn Sunhouse APE-01LED** (12 V) qua mạch opto PC817 “chạm hộ” vùng cảm ứng của đèn; đọc **điểm chạm TTP223** trên nóc đế; bật **LED báo “bố mẹ đang xem”**.
- **BH1750 GY-302** là cảm biến cường độ ánh sáng có trong phần cứng. Phần mềm hiện tại chưa đọc số đo từ cảm biến; logic tự tăng sáng vẫn dùng độ sáng ảnh camera.
- **Quạt 5 V** tản nhiệt cho Raspberry Pi.
- **Nguồn**: một adapter 12 V cắm vào jack sau đế; mạch hạ áp 12 V → 5 V cấp cho Raspberry Pi.
- **Đế in 3D** bằng nhựa PETG trắng chứa toàn bộ linh kiện, giữ lại cổ ngỗng và chao đèn Sunhouse, có 2 ống cắm bút (mục 3.7).

Nguyên tắc quyền riêng tư:

1. Ảnh camera được phân tích ngay trên Pi. Bộ phận AI chỉ gửi cho bộ não **toạ độ điểm mốc, khung điện thoại, độ sáng**, không gửi ảnh.
2. Không ghi hình. Camera có luồng MediaMTX riêng. Xem từ xa chỉ được thiết lập khi có mạng riêng và quyền truy cập phù hợp. Chỉ báo người xem trên đèn cần được kiểm tra với cấu hình thực tế.
3. Pi lưu hồ sơ, thời khóa biểu, ghi nhớ và nhật kí gốc. PostgreSQL giữ bản đồng bộ gần nhất gồm hồ sơ, thời khóa biểu, trạng thái và số liệu hoạt động tóm tắt. Nhật kí hội thoại và hình ảnh không được gửi qua API đồng bộ.
4. Chức năng trò chuyện (Claude) và giọng đọc Azure là **tùy chọn**: khi bật, câu chữ của cuộc trò chuyện được gửi qua Internet tới nhà cung cấp; khi tắt, điều khiển và các chức năng cục bộ vẫn chạy. Web phụ huynh từ xa cần Internet.
5. Góc vui học chạy hoàn toàn trên Pi: truyện, nhạc, video, tiến độ học tiếng Anh và tệp phụ huynh tải lên đều lưu trên thẻ nhớ. Cài đặt nội dung mẫu và tải tệp mới từ web cần Internet. Nội dung đã lưu phát tại Pi.

---

## 2. Sơ đồ khối tổng quát

<!-- cach-doc-so-do -->
**Cách đọc các sơ đồ trong tài liệu.** Mỗi sơ đồ có phần *Giải thích cho học sinh* ngay bên dưới.

- **Sơ đồ khối** (Hình 1, 2): mỗi hình chữ nhật là một bộ phận, mũi tên cho biết dữ liệu hoặc điện đi từ đâu tới đâu. Mũi tên hai đầu: dữ liệu đi cả hai chiều. Khung nét đứt: thành phần tùy chọn hoặc một nhóm bộ phận.
- **Hình vẽ 3D** (Hình 13–19): ảnh dựng từ mô hình 3D của đế đèn (mục 3.7).
- **Lưu đồ giải thuật** (Hình 3–12): đọc từ ô **BẮT ĐẦU**, đi theo mũi tên. Hình thoi là câu hỏi Đúng/Sai: đi theo nhánh **Đ** nếu đúng, nhánh **S** nếu sai. Hình bình hành là nhập hoặc xuất dữ liệu. Vòng tròn có chữ (A, B) là điểm nối: đi tiếp từ vòng tròn cùng chữ đang có mũi tên đi ra. Ký hiệu đầy đủ ở mục 13.1.
<!-- /cach-doc-so-do -->

![Hình 1. Sơ đồ khối tổng quát của hệ thống](so-do/hinh-1-so-do-khoi-tong-quat.png)

*Hình 1. Sơ đồ khối tổng quát của hệ thống*

<!-- giai-thich:hardware -->
**Giải thích cho học sinh.** Hãy hình dung chiếc đèn như một nhóm bạn, mỗi bạn giữ một việc.

1. **Khối xử lý trung tâm** (Raspberry Pi 4) là “bộ não”: nhận hình ảnh và âm thanh, tính toán, quyết định nói gì, hiện gì, bật đèn thế nào.
2. **Khối thu hình** (camera) là “đôi mắt”. Mũi tên CSI chỉ đi một chiều vì camera chỉ gửi ảnh cho Pi.
3. **Khối âm thanh**: ReSpeaker Lite là “đôi tai” (2 micro) và cũng đưa tiếng ra loa. Dây USB nối hai chiều: tiếng nói đi vào Pi, giọng Lumi đi ra loa.
4. **Khối hiển thị**: HDMI đưa hình khuôn mặt Lumi từ Pi sang màn hình, USB đưa thao tác chạm ngược về Pi.
5. **Khối điều khiển đèn**: Pi gửi lệnh dạng chữ cho ESP32 qua dây USB. ESP32 đóng mạch opto PC817 giống như ngón tay chạm vào nút cảm ứng của đèn. Khi bạn chạm vào điểm chạm trên nóc đế, ESP32 nhận biết rồi “chạm hộ” vào đèn, nên luôn biết đèn đang ở màu nào.
6. **Khối truyền thông** (router Wi-Fi) nối Pi với điện thoại của bố mẹ. Internet chỉ cần khi muốn trò chuyện với Claude (khung nét đứt).
7. **Khối nguồn**: chỉ một adapter 12 V. Đèn dùng thẳng 12 V; mạch hạ áp đổi 12 V xuống 5 V cho Pi và các bộ phận cắm vào Pi.

**Liên hệ Vật lý.** PC817 là linh kiện **quang**: bên trong có một LED và một tranzito quang. Khi ESP32 cho dòng điện qua LED, ánh sáng làm tranzito dẫn điện, nối mạch phía đèn. Hai mạch không chạm nhau về điện, nên điện của đèn không đi ngược vào ESP32.

**Thử trả lời.** Vì sao mũi tên giữa camera và Pi chỉ có một chiều, còn giữa Pi và ESP32 có hai chiều?

<details><summary>Xem đáp án</summary>Camera chỉ gửi ảnh, không nhận gì từ Pi. Còn Pi gửi lệnh bật/tắt, đổi độ sáng cho ESP32, và ESP32 gửi lại trạng thái đèn cho Pi, nên dữ liệu đi cả hai chiều.</details>
<!-- /giai-thich -->

| Khối | Thành phần | Chức năng |
|---|---|---|
| Khối nguồn | Adapter 12 V – 3 A, jack 12 V trên đế, mạch hạ áp 12 V → 5 V (5 A) | 12 V cho đèn; 5 V cho Raspberry Pi, camera, micro, màn hình, ESP32 |
| Tản nhiệt | Quạt 5 V | Giữ nhiệt độ CPU khi chạy AI liên tục |
| Khối xử lý trung tâm | Raspberry Pi 4 Model B | Chạy AI hình ảnh, bộ luật, giọng nói, máy chủ web |
| Khối thu hình | Camera Pi v2 (IMX219, 8 MP) | Ảnh 1280×960 (4:3) cho video, ảnh 384×288 cho AI |
| Khối âm thanh | ReSpeaker Lite (2 micro, USB), 2 loa 40 mm 3 W | Thu giọng nói, phát giọng Lumi |
| Khối hiển thị | Màn hình cảm ứng 5 inch 800×480 (HDMI + USB) | Khuôn mặt Lumi, phụ đề, trạng thái |
| Khối điều khiển đèn | ESP32, opto PC817 (hoặc MOSFET), điểm chạm TTP223, đèn Sunhouse APE-01LED | Bật/tắt, đổi màu, đổi độ sáng; nhận chạm tay trên đế; LED báo có người xem. Cách đấu PC817 với đèn: đang chờ xác nhận lắp đặt thực tế (mục 3.5) |
| Khối cảm biến ánh sáng | BH1750 GY-302 | Cảm biến có trong phần cứng, đo độ rọi theo lux; kết nối và đọc dữ liệu chưa được tích hợp trong mã nguồn hiện tại |
| Vỏ | Đế in 3D PETG trắng (mục 3.7) | Chứa, cố định linh kiện; giữ cổ ngỗng và chao đèn; 2 ống cắm bút |
| Khối truyền thông | Router Wi-Fi của gia đình | Mạng nội bộ giữa Pi và điện thoại phụ huynh; Internet tùy chọn |

---

## 3. Phần cứng

### 3.1. Raspberry Pi

| Mục | Giá trị trên thiết bị hiện tại |
|---|---|
| Model | Raspberry Pi 4 Model B |
| Hệ điều hành | Raspberry Pi OS / Debian 13 (trixie), 64-bit |
| Thư mục ứng dụng | `/opt/lamp-ai` |
| Cấu hình | `/etc/lamp-ai/lamp-ai.toml`, khóa bí mật `/etc/lamp-ai/secrets.env` |
| Dữ liệu | `/var/lib/lamp-ai` (hồ sơ, ghi nhớ, nhật ký, thống kê, bộ đệm giọng đọc) |
| Truy cập | SSH trong mạng nhà; trang phụ huynh tại địa chỉ Vercel; `/parent/` trên Pi chuyển hướng đến web nếu đã cấu hình |

### 3.2. Camera

| Mục | Giá trị |
|---|---|
| Loại | Camera Pi v2, cảm biến Sony IMX219 |
| Vùng đọc cảm biến | 1640×1232 (gộp điểm ảnh, giữ trọn góc nhìn) |
| Góc nhìn | 62° ngang × 49° dọc (ống kính gốc của Camera Pi v2) |
| Luồng chính | 1280×960 (tỉ lệ 4:3, dùng trọn chiều cao cảm biến), 25 hình/giây, mã hóa H.264 phần cứng, 2,5 Mbit/s, khung khóa mỗi 2 s. Trước 11/12/2026 là 1280×720 (16:9), khi đó mỗi khung bị cắt khoảng 25% chiều cao |
| Luồng phụ (cho AI) | 384×288, cùng tỉ lệ 4:3 với luồng chính, định dạng YUV420 |
| Nâng cấp góc rộng (đề xuất) | Waveshare IMX219-120: cùng cảm biến IMX219 nên không phải sửa mã, tiêu cự 1,79 mm, góc chéo 120° (ước tính khoảng 95–100° ngang × 75–80° dọc), méo < 13,6%. Ở 50 cm thấy khoảng 110 × 80 cm thay vì 60 × 45 cm, nên lọt cả khuỷu tay và mặt bàn. Không nên dùng bản 160° vì ảnh méo kiểu mắt cá và học sinh chỉ còn khoảng một nửa kích thước. Sau khi thay camera phải ghi nhớ lại tư thế chuẩn |
| Vị trí đặt | Sau mép trên mặt trước của đế, chỉ lộ lỗ ống kính; ống kính cao 127,5 mm so với mặt bàn, nhìn thẳng về phía học sinh (mục 3.7). Camera lắp ngược (ổ cáp hướng lên) nên đặt `hflip = true`, `vflip = true` trong mục `[camera]` của cấu hình |
| Lật ảnh | Khóa `hflip` (lật ngang) và `vflip` (lật dọc) trong mục `[camera]`, mặc định `false`; dịch vụ camera đọc khi khởi động (`camera_service.py`). Sau mỗi lần lắp hoặc đổi hướng camera phải kiểm tra lại hướng ảnh (mục 9.6) |

### 3.3. Âm thanh

| Mục | Giá trị |
|---|---|
| Micro | ReSpeaker Lite (Seeed Studio), 2 micro, cổng USB |
| Loa | 2 loa tròn 40 mm, 3 W ở hai đầu đế, hai bên màn hình, sau lưới loa; nối vào cổng loa của ReSpeaker Lite. Loa đang dùng khi phát triển (tháng 12/2026): loa 8 Ω, 2 W |
| Tần số lấy mẫu | 16 kHz, khung 30 ms |
| Âm lượng | ReSpeaker Lite không có núm vặn; phần mềm tăng âm 12 dB (đổi được trong trang phụ huynh, tối đa 18 dB) |
| Xử lý giọng cho loa nhỏ | Mỗi câu Lumi đọc được xử lý trước khi phát (`louder()` trong `speech.py`): lọc thông cao bậc 4 ở 250 Hz (bỏ âm trầm loa 2 W không phát được, chỉ làm rè và tốn công suất), nâng khoảng 5 dB vùng 3 kHz (vùng phụ âm, giúp rõ lời), nén biên độ tỉ lệ 4:1 với ngưỡng theo mức tăng âm, rồi chuẩn hóa và giới hạn đỉnh mềm. Cách này thay cho cách cắt đỉnh từng mẫu trước đây (gây rè). Âm thanh đã xử lý được lưu đệm; đổi cách xử lý thì bộ đệm tự làm mới |
| Nhạc, sách nói, video | Nhạc và sách nói phát qua `ffmpeg` → `aplay` trên cùng loa với giọng Lumi, âm lượng riêng 0–100% (mặc định 70%). Video phát trên màn hình (trình duyệt), âm thanh đi qua PipeWire; khi loa đang bận vì video, giọng Lumi cũng phát qua PipeWire để hai âm thanh được trộn |
| Chế độ | Bán song công: khi Lumi đang nói thì không nghe (tránh tự nghe giọng mình). Có thể bật `hardware_aec = true` để dùng khử tiếng vọng của ReSpeaker. Khi Lumi nói, nhạc và sách nói tạm dừng; khi bé gọi Lumi (đang nghe), nhạc, sách nói và video tạm dừng, nghe xong tự phát tiếp |

### 3.4. Màn hình

Màn hình cảm ứng điện dung 5 inch LCDwiki MPI5001 (5inch HDMI Display-B), độ phân giải 800×480, nối HDMI (hình) và micro USB (cảm ứng). Màn hình bắt 4 vít M2.5 phía sau cửa sổ mặt trước nghiêng 18° của đế; đầu HDMI và micro USB ở cạnh phải dùng loại bẻ góc 90°. Ứng dụng Electron mở trang `/screen/?kiosk=1` toàn màn hình. Giao diện màn hình (khuôn mặt Lumi, thanh điều khiển đèn, Góc vui học) được thiết kế cho đúng độ phân giải 800×480 và thao tác bằng ngón tay.

### 3.5. Khối điều khiển đèn

Đèn dùng là đèn bàn **Sunhouse APE-01LED**, nguồn adapter 12 V. Đo trên đèn thật ngày 06/12/2026: khi cấp điện 12 V đèn ở trạng thái tắt; mỗi lần chạm nhẹ đèn chuyển theo vòng **tắt → trắng (lạnh) → vàng (ấm) → trung tính → tắt**; chạm giữ để tăng/giảm độ sáng, chiều tăng/giảm đảo sau mỗi lần giữ, lần giữ đầu tiên sau khi bật nguồn làm đèn tối đi. Firmware ESP32 có hai phương án, chọn trong `esp32/lamp_controller/config.h`:

| Phương án | Cách làm | Ưu điểm | Nhược điểm |
|---|---|---|---|
| **B – Chạm hộ** (`DRIVER_TOUCHSIM`, mặc định) | Mô-đun opto PC817 (3–5 V) đóng mạch thay ngón tay ở vùng cảm ứng của đèn (cách đấu cụ thể: đang chờ xác nhận lắp đặt thực tế); ESP32 đóng mạch trong 150 ms (chạm) hoặc lâu hơn (giữ) | Không sửa mạch đèn, giữ nguyên bảo hành | Pi chỉ **ước tính** trạng thái đèn (không đọc được trạng thái thật); thời gian tăng sáng phải đo trên đèn thật (đã đo ngày 06/12/2026) |
| **A – Điều khiển trực tiếp** (`DRIVER_PWM`) | Thay mạch đèn: 2 MOSFET mức logic (AO3400 / IRLZ44N) điều khiển dải LED ấm và dải LED lạnh bằng PWM 20 kHz | Biết chính xác độ sáng, đổi màu mượt | Phải mở đèn, hàn mạch |

Chân ESP32-S3:

| Chân | Phương án | Nối tới |
|---|---|---|
| GPIO4 | B | Ngõ vào mô-đun PC817 (`PIN_SIM`; đang chờ xác nhận lắp đặt thực tế) |
| GPIO2 | A, B | LED báo “bố mẹ đang xem” (LED ngoài nếu cần) |
| GPIO6, GPIO7 | A | Cực G của MOSFET dải LED ấm, dải LED lạnh |
| GPIO4 (T4) | A | Lò xo cảm ứng (đọc chạm tay của người dùng) |
| GPIO5 | B | Chân OUT của mô-đun chạm TTP223 dưới lõm chạm trên nóc đế (VCC 3,3 V, GND) |

Thông số của phương án B trong `config.h` (thời gian tăng sáng đo trên đèn APE-01LED ngày 06/12/2026):

| Tham số | Giá trị | Ý nghĩa |
|---|---|---|
| `SIM_TAP_MS`, `SIM_RELEASE_MS` | 150 ms, 350 ms | Một lần chạm nhả; thời gian nghỉ sau mỗi lần nhả |
| `SIM_HOLD_DETECT_MS` | 500 ms | Đèn bắt đầu đổi độ sáng sau khi giữ 500 ms |
| `SIM_RAMP_FULL_MS` | 3300 ms | Từ tối nhất đến sáng nhất khi giữ (đo: giữ 3 s chưa tới đầu, giữ 4 s tới đầu, tức chờ + tăng sáng khoảng 3,5–4 s) |
| `SIM_CYCLE` | `{3, 2, 0, 1}` | Vòng chạm: tắt (3) → trắng (2) → vàng (0) → trung tính (1) |
| `SIM_FIRST_HOLD_UP` | `false` | Lần giữ đầu tiên sau khi bật nguồn làm tối đi |
| `SIM_BOOT_POWER`, `SIM_BOOT_BRIGHT` | `false`, 60 | Khi ESP32 khởi động, coi như đèn đang tắt, độ sáng nhớ 60% |

Trong đế in 3D, bo mạch gốc của đèn nằm bên trong đế. Phương án dự kiến là nối đầu ra PC817 vào lò xo cảm ứng trên bo (biến thể 1 trong `config.h`, dùng được vì đèn chạy 12 V) **(đang chờ xác nhận lắp đặt thực tế)**; ảnh đấu nối thật sẽ được bổ sung khi lắp xong. Người dùng chạm vào **điểm chạm trên nóc đế** (mô-đun TTP223, `PIN_PAD` = GPIO5): khi hàng đợi lệnh đang rảnh, ESP32 đóng PC817 suốt lúc ngón tay chạm, nên đèn phản ứng như được chạm trực tiếp; khi nhả tay, ESP32 cập nhật trạng thái ước tính theo đúng quy tắc của đèn (chạm ngắn: màu kế tiếp; giữ: đổi độ sáng) và gửi trạng thái với `src = touch` cho Pi. Nhờ vậy chạm tay không làm lệch trạng thái ước tính.

### 3.6. Nguồn và tản nhiệt

- Một adapter 12 V – 3 A cắm vào jack 12 V (DC-022) ở mặt sau đế. Nguồn 12 V cấp thẳng cho bo mạch đèn Sunhouse và cho mạch hạ áp 12 V → 5 V (5 A) nuôi Raspberry Pi; ESP32, camera, micro và màn hình lấy điện qua Pi.
- Công suất: Raspberry Pi cùng ngoại vi tối đa khoảng 5 V × 4 A = 20 W, cộng đèn LED; adapter 12 V – 3 A (36 W) còn dư.
- Mạch ESP32 và mạch đèn cách ly với nhau nhờ opto PC817.
- Quạt 5 V gắn trên vỏ Pi. Trước khi có quạt, Pi bị nóng khi chạy AI liên tục; sau khi gắn quạt nhiệt độ đo được 58–66 °C (đo trong quá trình phát triển, tháng 11/2026).

### 3.7. Đế in 3D và bố trí linh kiện

Toàn bộ linh kiện đặt trong một đế đèn in 3D bằng nhựa PETG trắng. Đế thay cho đế gốc của đèn Sunhouse APE-01LED, giữ lại cổ ngỗng, chao đèn và bo mạch đèn. Mô hình được viết bằng mã Python (thư viện build123d, công cụ text-to-cad), nên mọi kích thước là tham số sửa được: mã nguồn `3d/src/lamp_ai.py`, tệp in `3d/STL/`, hướng dẫn `3d/README.md`. Đế được thiết kế qua 8 phiên bản từ 19/11 đến 23/11/2026 (Hình 19, ảnh gốc trong `3d/lich-su-thiet-ke/`).

![Hình 13. Mô hình 3D tổng thể của LUMI LAMPS 2.0](so-do/hinh-13-mo-hinh-3d-tong-the.png)

*Hình 13. Mô hình 3D tổng thể: đế in 3D, cổ ngỗng và chao đèn Sunhouse*

![Hình 14. Mặt trước đế](so-do/hinh-14-mat-truoc-de-3d.png)

*Hình 14. Mặt trước: lỗ ống kính camera, 2 lỗ micro, màn hình 5 inch, 2 lưới loa, chữ khắc dưới màn hình*

| Mục | Giá trị |
|---|---|
| Kích thước đế | 290 × 149 × 152 mm (rộng × sâu × cao, kể cả gờ chân cổ đèn) |
| Chiều cao cả đèn | 415 mm (tới chao đèn) |
| Hình dáng | Mặt bằng hình chữ nhật hai đầu tròn; mép trên bo tròn bán kính 24 mm; mặt trước nghiêng ra sau 18° để màn hình hướng lên mắt học sinh; mặt sau và hai đầu nghiêng vào 4 mm |
| Vật liệu | PETG trắng, in FDM; thành dày 3 mm |
| Chi tiết in | 2 chi tiết: thân đế và tấm đáy. Tấm đáy có gờ chân lùi vào 5 mm tạo khe bóng dưới đế |
| Lắp ghép | 4 vít tự ren M3 từ dưới tấm đáy vào 4 trụ trong thân |
| Tiện ích | 2 ống cắm bút Ø52 mm, sâu 58 mm ở hai đầu; lõm chạm Ø14 mm trên nóc; chữ khắc dưới màn hình |

![Hình 15. Hình tách lớp đế](so-do/hinh-15-tach-lop-de-3d.png)

*Hình 15. Hình tách lớp đế (không có cổ đèn): thân đế, tấm đáy và các linh kiện bên trong*

![Hình 16. Bố trí linh kiện nhìn từ trên](so-do/hinh-16-bo-tri-linh-kien.png)

*Hình 16. Bố trí linh kiện trên tấm đáy, nhìn từ trên (đã ẩn thân đế và đèn); mặt trước ở phía dưới hình*

![Hình 17. Mặt cắt dọc đế](so-do/hinh-17-mat-cat-de-3d.png)

*Hình 17. Mặt cắt dọc: mặt trước nghiêng với màn hình, ReSpeaker Lite và camera phía trên; Pi ở giữa; cổ đèn xuyên qua trần*

| Bộ phận | Vị trí trong đế | Cách cố định |
|---|---|---|
| Màn hình 5 inch MPI5001 | Mặt trước nghiêng 18°, tâm cao 55 mm so với mặt bàn; cửa sổ rộng hơn vùng hiển thị 1 mm mỗi bên và vát loe ra ngoài để ngón tay chạm được tới mép | 4 vít M2.5 vào 4 trụ; đầu HDMI, micro USB bẻ góc 90° |
| Camera Pi v2 | Sau mép trên mặt trước, ống kính cao 127,5 mm so với mặt bàn; lỗ ống kính loe hình nón vừa đủ góc nhìn 62,2° × 48,8° | 2 trụ vít và 2 gối đỡ; lắp ngược (ổ cáp hướng lên), xoay ảnh bằng phần mềm |
| ReSpeaker Lite | Áp sát mặt trong phía trên màn hình; 2 micro đối diện 2 lỗ Ø2 mm, cao 110 mm so với mặt bàn | 4 gối đỡ, 4 gờ định vị; đệm xốp quanh mỗi lỗ micro |
| 2 loa 40 mm, 3 W | Hai đầu tròn, hai bên màn hình, sau lưới loa lỗ Ø2 mm | Vòng định vị liền vỏ |
| Raspberry Pi 4 trong vỏ nhôm, quạt 5 V | Giữa đế, trên tấm đáy, ngay trên khe thông gió | 4 gờ chặn góc trên tấm đáy |
| ESP32 DevKit | Phía trước bên trái, trên tấm đáy | 2 ray trên tấm đáy |
| Bo mạch đèn gốc, mạch hạ áp 12 V → 5 V | Phía trước bên phải, trên tấm đáy | Đặt trên tấm đáy |
| Jack 12 V DC-022 | Mặt sau | Ren M8, đai ốc |
| Cổ ngỗng đèn | Giữa phía sau, xuyên qua gờ nổi Ø34 mm trên nóc | Đai ốc khóa dưới trụ gia cường trong trần |
| Mô-đun chạm TTP223 | Dưới lõm chạm trên nóc, lớp nhựa còn 1,8 mm | Dán dưới lõm chạm |
| Thông gió | 7 khe ở mặt sau sau lưng Pi, 7 khe trên tấm đáy dưới Pi | – |

![Hình 18. Tấm đáy](so-do/hinh-18-tam-day.png)

*Hình 18. Tấm đáy: 4 lỗ vít bắt thân, gờ chặn góc cho vỏ Pi, 2 ray giữ ESP32, khe thông gió*

![Hình 19. Các phiên bản thiết kế đế 3D](so-do/hinh-19-cac-phien-ban-de-3d.png)

*Hình 19. Tám phiên bản thiết kế đế 3D, từ hộp đế đầu tiên (19/11/2026) đến bản cuối (23/11/2026)*

**Kiểm tra trên mô hình** (chạy ngày 30/11/2026 bằng các chương trình trong `3d/src/` và công cụ kiểm tra khả năng in của text-to-cad):

| Nội dung kiểm tra | Kết quả | Chương trình |
|---|---|---|
| Lắp màn hình | Kính áp sát vách, 4 tai bắt vít chạm trụ (khe 0 mm); vùng hiển thị không bị che; đầu HDMI bẻ góc cách vỏ 4,6 mm, micro USB cách 5,7 mm | `check_screen.py` |
| Đường âm thanh tới micro | Cả 2 lỗ thông (thể tích bị chắn 0 mm³); mặt dưới ReSpeaker cách vách 2,5 mm, đủ chỗ cho đệm xốp | `check_sensors.py` |
| Góc nhìn camera | Không bị vỏ che (0 mm³); nhìn thẳng, ngang; thấy từ −24,4° đến +24,4° theo chiều dọc, ±31,1° theo chiều ngang | `check_sensors.py` |
| Khe hở linh kiện tới vỏ | Vỏ Pi 17,0 mm; ESP32 15,1 mm; mạch nguồn 10,9 mm; loa 0,3 mm; jack 12 V 0,2 mm | `check_sensors.py` |
| Khả năng in thân đế (FDM, PETG) | 451 cm³ nhựa (khoảng 573 g); thành mỏng nhất 0,78 mm, trung vị 3,0 mm; trần cần vật đỡ (nhịp cầu dài nhất 72 mm); dài 290 mm nên cần bàn in từ 300 mm; chữ khắc sâu 0,45 mm, nên tăng lên 1 mm cho rõ nét | `cad model dfm` |
| Khả năng in tấm đáy | 241 cm³ nhựa (khoảng 306 g); thành mỏng nhất 2 mm; in nằm phẳng | `cad model dfm` |

**Góc camera.** Mô hình đặt camera nhìn ngang (`CAM_ELEV = 0°`). Ở khoảng cách 40–50 cm, khung hình lên tới 31–35 cm trên mặt bàn, trong khi mắt học sinh ngồi thẳng thường cao khoảng 35–45 cm trên mặt bàn, nên có thể mất phần đầu. Đặt `CAM_ELEV = 15` thì khung hình ở 50 cm trải từ 5 cm đến 54 cm trên mặt bàn, thấy đủ vai và đầu; sau khi đổi, chạy lại `check_sensors.py` và xuất lại STL.

**Lắp ráp.**

1. In thân đế (đứng trên miệng hở phía dưới, có vật đỡ cho trần) và tấm đáy (nằm phẳng) bằng PETG.
2. Tháo đế gốc của đèn Sunhouse, giữ cổ ngỗng, chao đèn và bo mạch đèn. Luồn cổ ngỗng qua lỗ trên gờ nổi, siết đai ốc khóa từ bên trong.
3. Bắt màn hình vào 4 trụ phía sau cửa sổ; cắm đầu HDMI và micro USB bẻ góc.
4. Đặt ReSpeaker Lite lên các gối đỡ phía trên màn hình, đệm xốp quanh 2 lỗ micro. Bắt camera vào 2 trụ, cáp hướng lên.
5. Đặt 2 loa vào vòng định vị; dán mô-đun TTP223 dưới lõm chạm.
6. Trên tấm đáy: đặt Pi (vỏ nhôm, quạt), ESP32, bo mạch đèn và mạch hạ áp; nối dây theo Hình 1 và mục 3.5.
7. Lắp jack 12 V ở mặt sau; úp thân lên tấm đáy, bắt 4 vít M3.
8. Trong `/etc/lamp-ai/lamp-ai.toml`, đặt `hflip = true` và `vflip = true` ở mục `[camera]`, rồi `sudo systemctl restart lamp-camera`.

<!-- giai-thich:de-3d -->
**Giải thích cho học sinh.** Đế đèn được “vẽ” bằng các dòng lệnh thay vì kéo thả chuột: mỗi kích thước là một con số đặt tên ở đầu tệp, ví dụ `FRONT_LEAN = 18.0` là góc nghiêng mặt trước. Muốn đế cao hơn hay màn hình nghiêng hơn, chỉ cần sửa số rồi chạy lại; các chương trình kiểm tra sẽ báo ngay nếu màn hình không còn vừa hoặc camera bị che.

**Liên hệ Toán.** Camera nhìn được một góc 48,8° theo chiều dọc, tức 24,4° mỗi phía. Ở khoảng cách d, nửa chiều cao khung hình là d × tan 24,4° ≈ 0,45 × d.

**Thử trả lời.** Camera cao 12,75 cm, nhìn ngang. Học sinh ngồi cách 50 cm. Điểm cao nhất camera thấy được cao bao nhiêu so với mặt bàn?

<details><summary>Xem đáp án</summary>12,75 + 50 × tan 24,4° ≈ 12,75 + 50 × 0,454 ≈ 12,75 + 22,7 ≈ 35,4 cm. Mắt học sinh ngồi thẳng thường cao 35–45 cm trên mặt bàn, nên có thể nằm ngoài khung hình; vì vậy nên nghiêng camera lên khoảng 15°.</details>
<!-- /giai-thich -->

---

## 4. Truyền thông giữa các khối

| Kết nối | Giao thức | Dữ liệu |
|---|---|---|
| Camera → Pi | CSI-2 | Khung ảnh thô |
| ReSpeaker Lite ↔ Pi | USB Audio | Âm thanh 16 kHz vào, âm thanh ra loa |
| Pi → màn hình | HDMI; USB (cảm ứng) | Hình ảnh; thao tác chạm |
| Pi ↔ ESP32 | USB serial 115200 baud, mỗi dòng một đối tượng JSON | Lệnh đèn, trạng thái đèn, LED người xem |
| Dịch vụ camera → bộ não | HTTP POST nội bộ `127.0.0.1:8080/api/internal/vision` | Điểm mốc, khung điện thoại, độ sáng, fps (không có ảnh) |
| Dịch vụ camera → MediaMTX | RTSP `127.0.0.1:8554/cam` | Video H.264 |
| MediaMTX → trình duyệt phụ huynh | Luồng riêng. Phương án triển khai từ xa: HLS qua Tailscale Serve | Video trực tiếp, cần quyền truy cập mạng riêng |
| Bộ não ↔ màn hình | HTTP + WebSocket `/ws`, cổng 8080 | Trạng thái, biểu cảm, phụ đề, lệnh và nội dung Góc vui học |
| Pi ↔ web phụ huynh Vercel | HTTPS, Pi chủ động đồng bộ bằng khóa thiết bị | Bản tóm tắt trạng thái, cấu hình, hồ sơ, lịch, thống kê và xác nhận lệnh |
| Bộ não → Internet (tùy chọn) | HTTPS | Claude API (trò chuyện), Azure Speech (giọng đọc, nhận dạng) |

**Giao thức Pi ↔ ESP32.** Mỗi thông điệp là một dòng JSON kết thúc bằng ký tự xuống dòng:

| Hướng | Thông điệp | Ý nghĩa |
|---|---|---|
| Pi → ESP32 | `{"cmd":"ping"}` | Kiểm tra kết nối; ESP32 trả `{"evt":"pong","fw":"1.0","driver":"touchsim"}` |
| Pi → ESP32 | `{"cmd":"get"}` | Hỏi trạng thái đèn |
| Pi → ESP32 | `{"cmd":"set","power":true,"bright":70,"mode":"warm"}` | Đặt trạng thái (có thể chỉ gửi một trường); `bright` là độ sáng 1–100%, `mode` là `warm`, `neutral` hoặc `cool` |
| Pi → ESP32 | `{"cmd":"indicator","name":"watching","on":true}` | Bật/tắt LED “bố mẹ đang xem” (GPIO2) |
| Pi → ESP32 | `{"cmd":"press","ms":2000}`, `{"cmd":"assume","power":true,"bright":100,"mode":"warm","next_up":false}` | Cân chỉnh phương án B: giữ thử một khoảng thời gian (để đo đèn); khai báo trạng thái thật của đèn |
| ESP32 → Pi | `{"evt":"hello","fw":"1.0","driver":"touchsim"}` | ESP32 vừa khởi động |
| ESP32 → Pi | `{"evt":"state","power":…,"bright":…,"mode":…,"src":…,"estimated":true,"busy":…}` | Trạng thái đèn. `estimated` = ước tính (phương án B); `src` = nguồn thay đổi (`pi`, `touch`, `boot`, `get`, `assume`, `done`); `busy` = ESP32 còn đang chạm/giữ theo hàng đợi |
| ESP32 → Pi | `{"evt":"state",…,"src":"done","busy":false}` | Hàng đợi chạm vừa chạy xong; Pi được gửi lệnh tiếp theo |
| ESP32 → Pi | `{"evt":"log","msg":"…"}` | Thông báo chẩn đoán, ví dụ trạng thái không đạt được bằng cách chạm; Pi ghi vào nhật ký |

**Điều phối lệnh khi ESP32 bận.** Ở phương án B, một lệnh có thể cần nhiều lần chạm và một lần giữ dài (vài giây). Khi thấy trường `busy` trong thông điệp trạng thái, Pi bật chế độ chờ: trong lúc ESP32 báo bận, các lệnh mới không gửi ngay mà được gộp lại (yêu cầu mới nhất thắng), chỉ gửi khi nhận thông điệp `done` (hoặc sau tối đa 20 s nếu không nhận được). Nhờ vậy hàng đợi 24 bước của ESP32 không bị tràn khi bé bấm liên tục, và màn hình không nhảy ngược về trạng thái cũ.

---

## 5. Ngôn ngữ và phần mềm sử dụng

### 5.1. Trên Raspberry Pi (Python 3)

| Thư viện | Dùng để |
|---|---|
| `asyncio`, `aiohttp` | Chạy nhiều việc cùng lúc; máy chủ web, WebSocket |
| `picamera2` | Đọc camera, mã hóa H.264 phần cứng |
| `numpy` | Xử lý ảnh (đổi YUV → RGB, thu nhỏ); xử lý âm thanh giọng đọc (lọc, nén biên độ) và ghép sách nói |
| `ai-edge-litert` (LiteRT, trước đây là TensorFlow Lite) | Chạy MoveNet và mô hình dự phòng EfficientDet-Lite0 |
| `vosk` | Nhận dạng giọng nói tiếng Việt không cần Internet |
| `piper-tts` | Đọc tiếng Việt và tiếng Anh bằng giọng mạng nơ-ron, không cần Internet |
| `anthropic` | Gọi Claude API (tùy chọn) |
| `pyserial` | Giao tiếp ESP32 qua USB |
| `ffmpeg`, `aplay` (gói hệ thống) | Phát nhạc và sách nói ra loa; đo thời lượng, tạo ảnh thu nhỏ cho video |
| `pytest` | Kiểm thử tự động (40 bài kiểm thử) |

### 5.2. Giao diện

- **HTML, CSS, JavaScript** thuần (không dùng framework) cho màn hình Lumi (`pi/web/screen`) và trang phụ huynh (`pi/web/parent`).
- **Electron** mở màn hình Lumi toàn màn hình trên màn hình 5 inch.
- **Phông chữ Be Vietnam Pro** (giấy phép SIL Open Font License, tệp `pi/web/fonts/OFL.txt`) được đóng gói sẵn trong `pi/web/fonts/`, nên giao diện hiển thị đúng tiếng Việt cả khi không có Internet.
- **Hình minh họa Twemoji** (Twitter/X và cộng đồng, giấy phép CC BY 4.0) cho thẻ từ vựng (`pi/web/screen/vocab/`, 103 hình) và biểu tượng Góc vui học (`pi/web/screen/icons/`).

### 5.3. Firmware ESP32

C++ trên nền Arduino (`esp32/lamp_controller/lamp_controller.ino`, `config.h`), nạp bằng Arduino IDE với gói ESP32 của Espressif (lõi Arduino-ESP32 3.x) và thư viện ArduinoJson 7.x.

### 5.4. Hệ điều hành và dịch vụ

| Dịch vụ systemd | Chạy gì | Khởi động lại khi lỗi |
|---|---|---|
| `mediamtx` | MediaMTX v1.9.3: nhận RTSP, phát WebRTC | Có |
| `lamp-brain` | Bộ não: bộ luật, giọng nói, trò chuyện, máy chủ web, cầu nối đèn | Có, sau 3 s |
| `lamp-camera` | Camera, mã hóa video, AI hình ảnh (chạy sau MediaMTX và lamp-brain) | Có, sau 3 s |

### 5.5. Mô hình AI

| Mô hình | Nhiệm vụ | Đầu vào | Chạy ở đâu |
|---|---|---|---|
| MoveNet SinglePose Lightning (int8) | Tìm 17 điểm mốc cơ thể (mũi, mắt, tai, vai, khuỷu, cổ tay…) | Ảnh 192×192 | Pi, 8 lần/giây |
| YOLO11n (COCO, ONNX Runtime), dự phòng EfficientDet-Lite0 | Tìm điện thoại gần tay hoặc mặt | Ảnh 320×320 | Pi, 2 giây/lần |
| Vosk `vosk-model-small-vn-0.4` | Nhận dạng tiếng Việt: từ đánh thức, lệnh, câu nói | Âm thanh 16 kHz | Pi |
| Piper `vi_VN-vais1000-medium` | Đọc tiếng Việt (câu nhắc, trò chuyện, sách nói) | Văn bản | Pi |
| Piper `en_US-lessac-medium` | Đọc từ tiếng Anh trong thẻ từ vựng, trò chơi và các từ tiếng Anh trong truyện (đọc chậm hơn, tốc độ 85%); không có thì dùng `espeak-ng` giọng `en-us` | Văn bản | Pi |
| Claude (mặc định `claude-opus-5-5`) | Trò chuyện, ghi nhớ | Văn bản | Máy chủ Anthropic (tùy chọn) |
| Azure Speech `vi-VN-HoaiMyNeural` | Giọng đọc, nhận dạng chất lượng cao | Văn bản / âm thanh | Máy chủ Microsoft (tùy chọn) |

### 5.6. Tài nguyên bên ngoài

- Khóa `ANTHROPIC_API_KEY` (trò chuyện) và `AZURE_SPEECH_KEY` (giọng Azure) đặt trong `/etc/lamp-ai/secrets.env`. Không có khóa thì hai chức năng này tự tắt.
- WebRTC dùng máy chủ STUN `stun.l.google.com` để tìm đường kết nối; yêu cầu STUN không chứa hình ảnh.
- Khi cài đặt, `install.sh` tải giọng Piper tiếng Anh từ kho giọng Piper và chạy `scripts/fetch_media.py` để tải các tệp nhạc, sách nói, video mẫu có giấy phép tự do (phạm vi công cộng, CC0, CC BY, CC BY-SA) liệt kê trong `pi/media/downloads.json`, kèm tên tác giả, giấy phép và trang nguồn. Tên tác giả và giấy phép được ghi lại trong `catalog.json` của từng thư mục và hiện dưới danh sách trên màn hình. Các tệp này lớn nên không lưu trong kho mã nguồn (`pi/media/.gitignore`).

---

## 6. Phần mềm trên Raspberry Pi

### 6.1. Cấu trúc mã nguồn

```
lamp-ai/
├── pi/
│   ├── lamp_ai/
│   │   ├── camera_service.py   # dịch vụ lamp-camera: camera, H.264 → ffmpeg → RTSP, watchdog
│   │   ├── vision.py           # MoveNet + YOLO11n trên luồng phụ, gửi kết quả cho bộ não
│   │   ├── posture.py          # tính đặc trưng tư thế, so với tư thế chuẩn, phát hiện dùng điện thoại
│   │   ├── rules.py            # bộ luật: làm mượt, đếm thời gian, chống nhắc dồn, thống kê
│   │   ├── brain.py            # điều phối: sự kiện → lời nói, biểu cảm, đèn; khởi động web
│   │   ├── voice.py            # từ đánh thức, nghe câu nói, phát hiện im lặng
│   │   ├── speech.py           # chuyển giọng nói ↔ chữ (Vosk, Azure, Piper, espeak), phát âm thanh
│   │   ├── commands.py         # 26 nhóm lệnh nói ngắn
│   │   ├── phrases.py          # các câu nhắc, câu khen, câu của Góc vui học
│   │   ├── llm.py              # trò chuyện với Claude, công cụ, ghi nhớ
│   │   ├── lamp.py             # cầu nối ESP32 qua USB serial (chờ khi ESP32 báo bận), chế độ giả lập
│   │   ├── media.py            # thư viện sách nói, nhạc, video; đọc truyện thành sách nói; trình phát âm thanh
│   │   ├── english.py          # từ vựng tiếng Anh, tiến độ học, kết quả và kỷ lục trò chơi
│   │   ├── data/
│   │   │   └── english_words.json  # 103 từ, 10 chủ đề (từ, nghĩa, câu ví dụ, hình)
│   │   ├── store.py            # lưu hồ sơ, ghi nhớ, nhật ký, thống kê
│   │   ├── web.py              # máy chủ web, WebSocket, API phụ huynh, đăng nhập, API thư viện
│   │   └── config.py           # đọc cấu hình TOML
│   ├── media/                  # nội dung đi kèm
│   │   ├── books/*.txt         # 6 truyện tiếng Việt soạn riêng (Lumi đọc thành sách nói)
│   │   ├── downloads.json      # danh sách nhạc, sách nói, video mẫu giấy phép tự do (tác giả, giấy phép, nguồn)
│   │   └── .gitignore          # bỏ qua tệp tải về (music/, videos/, books/*.mp3, catalog.json)
│   ├── scripts/fetch_media.py  # tải nội dung mẫu trong downloads.json, ghi catalog.json
│   ├── web/screen/             # màn hình Lumi
│   │   ├── face.js, screen.js  # khuôn mặt Lumi, phụ đề, thanh điều khiển đèn
│   │   ├── apps.js, apps.css   # Góc vui học: sách nói, nhạc, video, học từ mới, trò chơi
│   │   ├── games.js            # 4 trò chơi tiếng Anh
│   │   ├── icons/              # biểu tượng Twemoji (CC BY 4.0)
│   │   └── vocab/              # 103 hình minh họa từ vựng Twemoji (CC BY 4.0)
│   ├── web/parent/             # trang phụ huynh, trang đăng nhập
│   ├── web/fonts/              # phông Be Vietnam Pro (OFL) dùng không cần Internet
│   ├── electron/               # mở màn hình 5 inch toàn màn hình
│   ├── hooks/viewer_hook.py    # MediaMTX gọi khi có người bắt đầu / thôi xem video
│   ├── config/                 # lamp-ai.toml, mediamtx.yml, secrets.env.example
│   ├── systemd/                # 3 tệp dịch vụ
│   ├── tests/                  # kiểm thử tự động (test_commands, test_rules, test_llm, test_web, test_media)
│   └── install.sh              # cài đặt trên Pi
├── esp32/lamp_controller/      # firmware ESP32
├── 3d/                         # mô hình 3D đế đèn (mã build123d), tệp STL để in
└── docs/                       # tài liệu này, sơ đồ, phụ lục hồ sơ dự thi
```

### 6.2. Kiến trúc

![Hình 2. Sơ đồ khối phần mềm](so-do/hinh-2-so-do-khoi-phan-mem.png)

*Hình 2. Sơ đồ khối phần mềm*

<!-- giai-thich:software -->
**Giải thích cho học sinh.** Phần mềm chia thành hai chương trình chạy song song, giống hai bạn ngồi cạnh nhau.

1. **lamp-camera** chỉ lo hình ảnh. Camera cho ra hai luồng: luồng lớn (1280×960) được nén thành video để bố mẹ xem; luồng nhỏ (384×288) đưa vào AI. AI chỉ báo lại các **con số** (toạ độ điểm mốc), không gửi ảnh.
2. **lamp-brain** là bộ não. Bộ luật nhắc nhở nhận các con số đó và quyết định khi nào cần nhắc. Bộ điều phối biến quyết định thành lời nói, biểu cảm và lệnh đèn.
3. **MediaMTX** là “trạm phát” video: nhận video từ lamp-camera và phát cho trình duyệt của bố mẹ, chỉ khi bố mẹ đã đăng nhập.
4. Màn hình Lumi dùng WebSocket cục bộ. Trang phụ huynh chạy Next.js trên Vercel và dùng API HTTPS. PostgreSQL lưu dữ liệu đồng bộ gần nhất và hàng đợi lệnh. Pi trả kết quả để web cập nhật trạng thái lệnh.

**Liên hệ Tin học.** Tách thành nhiều chương trình nhỏ giúp lỗi ở một chỗ không làm hỏng cả hệ thống: nếu camera bị treo, lamp-camera tự khởi động lại (Hình 11) còn Lumi vẫn nghe và nói bình thường.

**Thử trả lời.** Vì sao AI chạy trên luồng ảnh nhỏ 384×288 chứ không chạy trên ảnh 1280×960?

<details><summary>Xem đáp án</summary>Ảnh nhỏ có ít điểm ảnh hơn khoảng 11 lần, nên Pi xử lý nhanh hơn nhiều. Mô hình MoveNet chỉ cần ảnh 192×192, nên ảnh lớn không làm kết quả tốt hơn mà chỉ tốn thời gian.</details>
<!-- /giai-thich -->

**Bổ sung từ 06/12/2026 (chưa vẽ trong Hình 2).** Trong `lamp-brain` có thêm khối **Góc vui học**: thư viện nội dung và trình phát âm thanh (`media.py`), từ vựng và tiến độ tiếng Anh (`english.py`), các luật giới hạn trong `brain.py`. Khối này dùng chung bộ đọc Piper và loa với giọng Lumi, nhận lệnh từ bộ nhận lệnh nói và từ màn hình qua WebSocket, cung cấp danh sách nội dung cho thẻ Thư viện của trang phụ huynh (mục 6.5).

### 6.3. Dữ liệu lưu trên Pi

| Tệp trong `/var/lib/lamp-ai` | Nội dung |
|---|---|
| `profile.json` | Hồ sơ của bé (tên gọi, lớp, sở thích) do phụ huynh nhập |
| `persona.md` | Tính cách, cách nói chuyện của Lumi |
| `memories.json` | Ghi nhớ Lumi rút ra sau mỗi cuộc trò chuyện; phụ huynh xem, thêm, xóa được |
| `settings.json` | Tư thế chuẩn đã ghi nhớ; các cài đặt phụ huynh lưu trên trang phụ huynh: ngưỡng nhắc nhở (`rules`), đèn học và tự tăng sáng (`lamp`), giọng nói (`voice`), số lượt trò chuyện (`llm`), Góc vui học (`fun`) |
| `english.json` | Tiến độ học tiếng Anh: số lần xem, trả lời đúng, sai, đã thuộc của từng từ; kỷ lục và 100 lượt chơi gần nhất |
| `media/books`, `media/music`, `media/videos` | Truyện và âm thanh tải qua web. Video có sẵn trên Pi, chưa có chức năng tải video qua web. |
| `media_cache/` | Sách nói đã đọc sẵn (tệp WAV kèm thời điểm bắt đầu từng câu), ảnh thu nhỏ của video |
| `logs/events-NGÀY.jsonl` | Nhật ký sự kiện (nhắc nhở, rời bàn, quay lại, mở nội dung giải trí, kết quả trò chơi…) |
| `logs/chat-NGÀY.jsonl` | Nhật ký trò chuyện |
| `stats/NGÀY.json` | Thống kê ngày: phút học, phút dùng điện thoại, số lần nhắc theo loại, số lần khen, số giây xem video và chơi trò chơi |
| `tts_cache/` | Các câu nhắc, từ tiếng Anh, câu truyện đã đọc sẵn bằng Piper (giữ tối đa 3000 tệp dùng gần nhất) |

**Thứ tự ưu tiên cấu hình.** Khi khởi động, bộ não đọc tệp TOML rồi ghép các mục `rules`, `lamp`, `voice`, `llm`, `fun` của `settings.json` lên trên (`{**TOML, **settings.json}` trong `brain.py`). Vì vậy một giá trị đã lưu từ trang phụ huynh **ghi đè** giá trị cùng tên trong `/etc/lamp-ai/lamp-ai.toml`; sửa tệp TOML sẽ không có tác dụng với giá trị đó cho đến khi đổi lại trên trang phụ huynh hoặc xóa khóa tương ứng trong `settings.json`.

### 6.4. Màn hình Lumi

Khuôn mặt vẽ bằng JavaScript (`face.js`) với 8 biểu cảm: bình thường, đang nói, vui, lắng nghe, suy nghĩ, lo lắng, buồn ngủ, ngạc nhiên. Bên dưới là phụ đề lời Lumi nói. Góc màn hình hiện “Bố mẹ đang xem” khi có người xem video.

Các nút chạm trên màn hình: bật/tắt đèn, giảm/tăng sáng (thanh trượt độ sáng), chọn màu ánh sáng, nút **Đèn học** (trung tính 60%), bắt đầu/kết thúc giờ học, nút **Vui học** (mở Góc vui học, mục 6.6), nút **nói** (thay cho gọi “Lu mi ơi”), bàn phím để gõ câu hỏi. Khi đang phát nhạc hoặc truyện, một thanh nhỏ hiện tên bài kèm nút tạm dừng/phát tiếp và dừng. Chạm vào khuôn mặt khi Lumi đang nói để dừng.

**Đèn học.** Ánh sáng khuyến nghị khi đọc, viết là màu trung tính, độ sáng 60% (khóa `study_mode`, `study_brightness` trong mục `[lamp]`, phụ huynh đổi được). Đèn học được bật khi: nói “đèn học” (nhóm lệnh 2, mục 7.7); bấm nút “Đèn học”; bật đèn khi đèn đang tắt mà không chỉ định màu và độ sáng (lệnh “bật đèn”, nút bật đèn, công cụ `set_lamp` của Claude); nói “tăng sáng” khi đèn đang tắt; bắt đầu giờ học nếu bật `study_light_on_start` (mặc định bật). Tự tăng sáng khi bàn tối mà đèn đang tắt cũng bật đèn với màu của đèn học (mục 7.6). Lệnh có chỉ định rõ màu hoặc độ sáng (ví dụ “đèn vàng”, “sáng nhất”) vẫn được thực hiện đúng như yêu cầu.

**Giao diện màn hình cập nhật.** Ngày giờ dùng chữ lớn, tên học sinh được in đậm trong lời chào, nút có viền và hiệu ứng khi chạm. Âm lượng loa hệ thống điều khiển bằng 2 nút trái (mỗi lần 5 điểm phần trăm, đọc mức xác nhận bằng PipeWire). Đây là mức riêng với âm lượng nội dung ở Góc vui học.

### 6.5. Trang phụ huynh

Mở trang Vercel và dùng mật khẩu `LUMI_PARENT_PASSWORD`. Phiên đăng nhập của phụ huynh tách khỏi khóa `LUMI_DEVICE_TOKEN` của Pi.

| Thẻ | Nội dung |
|---|---|
| Tổng quan | Trạng thái thiết bị, điều khiển đèn và buổi học, mẫu lời nhắn, liên kết camera nếu đã cấu hình |
| Lịch học | Hẹn nhịp Pomodoro và nhập thời khóa biểu theo thứ, giờ và môn học |
| Hoạt động | Biểu đồ thời gian học và số lần nhắc trong 7 ngày, số buổi và lượt trò chuyện, tỉ lệ tư thế đạt, nhật kí có bộ lọc |
| Thư viện | Danh sách sách nói, nhạc và video. Tải TXT hoặc âm thanh cho sách nói và âm nhạc, tối đa 3 MB mỗi tệp |
| Cài đặt | Hồ sơ cho Claude, giọng nói, nhắc nhở, đèn học và giới hạn Góc vui học |

Tỉ lệ tư thế đạt = thời gian tư thế đạt / thời gian quan sát đủ dữ liệu sau hiệu chuẩn. Chỉ công bố khi có ít nhất 30 giây quan sát trong ngày. Nhật kí web ghi loại hoạt động và thời gian, không chép nội dung hội thoại hoặc lời nhắn. Hồ sơ cập nhật được Pi đưa vào ngữ cảnh Claude ở lượt tiếp theo. Bộ đếm Pomodoro và lịch đã lưu dùng được khi mất mạng.

### 6.6. Góc vui học (giải trí và học tiếng Anh)

Bấm nút **Vui học** trên màn hình (hoặc ra lệnh nói, mục 7.7) để mở Góc vui học gồm 5 mục. Mã nguồn: `pi/web/screen/apps.js`, `games.js` (giao diện), `pi/lamp_ai/media.py`, `english.py`, phần “entertainment & learning” trong `brain.py` (xử lý trên Pi).

| Mục | Nội dung | Cách hoạt động |
|---|---|---|
| Sách nói | 6 truyện tiếng Việt soạn riêng cho dự án (`pi/media/books/*.txt`; soạn với sự hỗ trợ của công cụ AI, xem Phụ lục 7; **[XÁC NHẬN: nhóm đã đọc duyệt nội dung]**): Chú đom đóm nhỏ và chiếc đèn học; Rùa con ngồi thẳng lưng; Cây bút chì và cục tẩy; Mèo Mướp học tiếng Anh; Giọt Nước đi du lịch; Thỏ con và chiếc đồng hồ. Thêm sách nói mẫu và truyện phụ huynh tải lên | Mỗi truyện là tệp văn bản: dòng đầu “# Tên truyện”, dòng trống tách đoạn, từ tiếng Anh viết trong `[[…]]`. Piper đọc truyện **một lần** thành tệp WAV (lưu đệm), ghi thời điểm bắt đầu từng câu; từ trong `[[…]]` được đọc bằng giọng tiếng Anh. Khi phát, màn hình hiện chữ truyện và **tô sáng câu đang đọc**. Các truyện đi kèm được đọc sẵn ở nền sau khi đọc sẵn câu nhắc và từ tiếng Anh, tạm dừng khi Lumi đang nói |
| Nghe nhạc | 8 bản nhạc mẫu (piano cổ điển, bài hát thiếu nhi tiếng Anh) và nhạc phụ huynh tải lên | Phát qua `ffmpeg` → `aplay`; tự chuyển bài kế tiếp; có tạm dừng, phát tiếp, bài tiếp, tua |
| Xem video | 6 phim hoạt hình / phim ngắn mẫu (giấy phép CC BY, CC BY-SA) và video phụ huynh tải lên | Phát trên màn hình, có ảnh thu nhỏ; lệnh nói tạm dừng, phát tiếp, dừng được chuyển tới màn hình |
| Học từ mới | 103 từ tiếng Anh, 10 chủ đề: Con vật; Hoa quả và đồ ăn; Màu sắc; Số đếm; Cơ thể; Gia đình; Trường học; Đồ vật trong nhà; Thiên nhiên và thời tiết; Phương tiện giao thông. Có mục “Ôn từ khó” khi đủ từ hay nhầm | Mỗi thẻ có hình Twemoji, từ tiếng Anh, nghĩa tiếng Việt, câu ví dụ; Lumi đọc từ và câu ví dụ bằng giọng tiếng Anh, nghĩa bằng giọng Việt. Bé bấm “Mình nhớ rồi” để đánh dấu đã thuộc |
| Trò chơi | 4 trò tiếng Anh: **Nghe và chọn hình** (nghe từ, chọn đúng hình, 10 lượt); **Lật thẻ ghép cặp** (ghép hình với từ); **Xếp chữ thành từ**; **Đố nhanh 60 giây** (trả lời càng nhiều càng tốt trong 60 s). Chọn chủ đề hoặc tất cả các từ | Có âm thanh đúng/sai/chiến thắng. Kết thúc mỗi lượt, kết quả gửi về Pi: cộng số lần đúng, sai cho từng từ; một từ được tính **đã thuộc** khi số lần đúng trừ số lần sai ≥ 3 (hoặc bé tự đánh dấu); lưu **kỷ lục** từng trò, khi phá kỷ lục khuôn mặt Lumi chuyển ngạc nhiên |

**Chính sách sử dụng** (cấu hình mục `[fun]`, phụ huynh đổi trong Cài đặt):

| Quy định | Mặc định | Chi tiết |
|---|---|---|
| Trong giờ học | Chặn | Khi đang ở giờ học, **trò chơi, video và sách nói bị khóa** (biểu tượng ổ khóa trên màn hình, Lumi nhắc “học xong mình cùng … nhé”), trừ khi phụ huynh bật `fun.allow_in_study`. **Nghe nhạc và học từ mới vẫn được phép.** Nếu bé đang chơi hoặc xem video khi giờ học bắt đầu, Góc vui học tự đóng |
| Giới hạn mỗi ngày | 45 phút (`fun.daily_limit_min`, 0 = không giới hạn) | Chỉ tính thời gian chơi trò chơi và xem video (đang phát). Hết giới hạn thì trò chơi và video bị khóa đến hết ngày, Lumi nhắc cho mắt nghỉ ngơi |
| Âm lượng nội dung | 70% (`fun.volume`) | Âm lượng riêng cho nhạc, truyện, video (0–100%); đổi bằng lệnh “to lên”/“nhỏ lại” (±15%), nút trên màn hình (±10%) hoặc trang phụ huynh |
| Ưu tiên giọng Lumi | Luôn bật | Lumi nói thì nhạc, truyện tạm dừng rồi phát tiếp; bé gọi Lumi thì nhạc, truyện, video tạm dừng trong lúc nghe |

Các sự kiện mở nội dung và kết quả trò chơi được ghi vào nhật ký sự kiện; số giây xem video và chơi trò chơi được lưu trong thống kê ngày.

### 6.7. Các đường dẫn của máy chủ web

| Nơi chạy và đường dẫn | Quyền | Chức năng |
|---|---|---|
| Pi · `/screen/`, `/static/screen/`, `/static/fonts/` | Màn hình | Trang và tài nguyên của Lumi |
| Pi · `/ws`, `/api/internal/vision` | Nội bộ Pi khi dùng web Vercel | Giao tiếp màn hình và nhận kết quả AI ảnh |
| Pi · `/api/media`, `/api/media/book/{id}`, `/media/file/{id}`, `/api/english` | Màn hình | Danh sách và phát nội dung, văn bản truyện, từ vựng |
| Vercel · `POST /api/login`, `POST /api/logout` | Phụ huynh | Đăng nhập và đăng xuất |
| Vercel · `GET /api/dashboard`, `POST /api/commands`, `POST /api/media` | Phiên phụ huynh | Xem dữ liệu đã đồng bộ, gửi lệnh, đưa tệp vào hàng đợi |
| Vercel · `POST /api/device/sync`, `GET /api/device/media/{id}` | Khóa thiết bị | Pi ghi trạng thái và xác nhận lệnh, tải tệp đã giao |

Trang LAN cũ và các API `/api/parent/*` chỉ dùng khi bật chế độ tương thích, theo tùy chọn trong mã cài đặt. Khi Pi đã trỏ tới Vercel, `/parent/` chuyển hướng sang địa chỉ web.

---

## 7. Giải thuật

### 7.1. Vòng lặp AI hình ảnh

![Hình 3. Lưu đồ vòng lặp AI hình ảnh](so-do/hinh-3-luu-do-ai-hinh-anh.png)

*Hình 3. Lưu đồ vòng lặp AI hình ảnh (`vision.py`)*

<!-- giai-thich:vision -->
**Giải thích cho học sinh.** Mỗi giây, vòng lặp chạy khoảng 8 lần:

1. Lấy một khung ảnh nhỏ, tính **độ sáng trung bình** (để biết bàn có tối không).
2. Thu nhỏ ảnh về 192×192 (giữ tỉ lệ, phần thừa tô đen) rồi đưa vào **MoveNet**. MoveNet trả về 17 điểm mốc, mỗi điểm có toạ độ x, y và **độ tin cậy** từ 0 đến 1.
3. Cứ 2 giây một lần, chạy **YOLO11n** trên vùng khuôn mặt và tay để tìm điện thoại (dùng toàn khung khi vùng này quá rộng). Nếu không nạp được mô hình chính, Pi dùng EfficientDet-Lite0 dự phòng (`detector_interval_s = 2.0`). Giữ khung có điểm ≥ 0,25; khung yếu chỉ được tính khi nằm trên mặt hoặc sát cổ tay (mục 7.5).
4. Gửi các con số cho bộ não, rồi chờ cho đủ 1/8 giây.

**Liên hệ Toán.** Toạ độ điểm mốc được chuẩn hoá về khoảng 0..1 (chia cho chiều rộng, chiều cao ảnh), nên kết quả không phụ thuộc kích thước ảnh.

**Thử trả lời.** Vì sao tìm điện thoại chỉ 2 giây một lần mà tìm tư thế 8 lần/giây?

<details><summary>Xem đáp án</summary>Mô hình tìm vật thể nặng hơn MoveNet nhiều. Người cầm điện thoại thường cầm nhiều giây, nên kiểm tra 2 giây một lần là đủ, và Pi còn sức cho các việc khác.</details>
<!-- /giai-thich -->

### 7.2. Đặc trưng tư thế

Từ 17 điểm mốc (chỉ dùng điểm có độ tin cậy ≥ 0,3; riêng cổ tay khi xét chống cằm chỉ cần ≥ 0,15 vì tay áp vào má làm MoveNet kém chắc chắn), `posture.py` tính:

| Đặc trưng | Công thức | Dùng để phát hiện |
|---|---|---|
| Có người | Ít nhất 3 trong 5 điểm (mũi, 2 mắt, 2 vai) nhìn thấy | Có mặt / vắng mặt |
| Khoảng cách mắt `d`, khoảng cách tai `d'` | Khoảng cách hai mắt (hai tai) ÷ chiều rộng ảnh | Ngồi quá gần (mặt to ra) |
| Độ cao tai `e` | (y trung điểm hai vai − y trung bình hai tai) ÷ độ rộng vai | **Gù lưng** (cả đầu sụp xuống gần vai) |
| Chiều cao đầu `h` | (y trung điểm hai vai − y mũi) ÷ độ rộng vai | Gù lưng khi không thấy tai (dự phòng) |
| Góc nghiêng đầu `α` | Góc của đường nối hai mắt (hoặc hai tai) so với phương ngang | Nghiêng đầu |
| Góc nghiêng vai `β` | Góc của đường nối hai vai so với phương ngang; dấu của β − β₀ cho biết vai nào thấp hơn | Lệch vai (trái hoặc phải) |
| Góc nghiêng thân `γ` | Góc của đường nối trung điểm hông và trung điểm vai so với phương thẳng đứng (khi thấy hông) | Ngả người sang một bên |
| Tay gần mặt | Cổ tay cách mũi < 2,2 × khoảng cách hai mắt | Chống cằm |

**Vì sao dùng tai để đo gù lưng.** Tai nằm gần trục quay của cổ. Khi chỉ cúi nhìn sách, mũi hạ xuống nhiều nhưng tai gần như đứng yên; khi gù lưng, cả đầu sụp về phía vai nên tai hạ mạnh. Đo trên webcam (11/12/2026), so với tư thế chuẩn: đọc sách làm `e` giảm khoảng 11%, gù lưng làm `e` giảm khoảng 52%. Bản cũ dùng mũi nên báo nhầm “cúi đầu” 81% thời gian khi bé chỉ đọc sách; bản mới báo 0% khi đọc sách và 98% khi gù lưng.

So với **tư thế chuẩn** (đã ghi nhớ, ký hiệu chỉ số 0):

| Loại tư thế sai | Điều kiện |
|---|---|
| Gù lưng (`head_down`) | `e < 0,70 · e₀`; khi không thấy tai: `h < 0,25 · h₀` (mũi tụt xuống ngang vai) |
| Quá gần | Trung vị của `d/d₀` và `d'/d'₀` > 1,25 (đang gù lưng thì lấy giá trị lớn hơn) |
| Nghiêng đầu | `|α − α₀| > 12°` |
| Lệch vai | `|β − β₀| > 9°`, hoặc `|γ − γ₀| > 13°` |
| Chống cằm | Tay gần mặt |

Khi chưa ghi nhớ tư thế chuẩn, hệ thống chỉ báo các trường hợp rõ ràng: `|α| > 20°` hoặc `|β| > 14°`, và chống cằm.

**Khi nhiều lỗi cùng lúc**, Lumi chỉ nhắc lỗi gốc theo thứ tự ưu tiên: gù lưng → lệch vai → quá gần → chống cằm → nghiêng đầu (ngả người làm đầu nghiêng theo; gù lưng làm mặt gần camera hơn). Câu nhắc lệch vai nói rõ vai nào thấp: “vai trái” hoặc “vai phải” của chính bé.

**Khi điểm mốc bị che tạm thời** (tay che mặt, quay đầu), cờ của đặc trưng đó được giữ nguyên tối đa 3 giây rồi mới xóa, để bộ đếm thời gian không bị đặt lại vô cớ.

**Kết quả đo trên webcam laptop (11/12/2026, `pi/scripts/vision_lab.py`):** đọc sách không báo gù lưng; gù lưng 98%; lệch vai trái, phải 100% và đúng bên; dùng điện thoại được phát hiện 89–100%. Chống cằm còn hạn chế khi khung 16:9 cắt mất khuỷu tay (MoveNet đặt cổ tay ở mép dưới ảnh); trường hợp đó vẫn được bắt qua nghiêng đầu khoảng 82%. Khung 4:3 và camera góc rộng (mục 3.2) giúp giảm hạn chế này.

### 7.3. Ghi nhớ tư thế chuẩn

![Hình 4. Lưu đồ ghi nhớ tư thế chuẩn](so-do/hinh-4-luu-do-ghi-nho-tu-the-chuan.png)

*Hình 4. Lưu đồ ghi nhớ tư thế chuẩn*

<!-- giai-thich:calibrate -->
**Giải thích cho học sinh.** Mỗi bạn có dáng ngồi, chiều cao và khoảng cách tới camera khác nhau, nên Lumi phải “học” dáng ngồi đúng của chính bạn. Khi bắt đầu học (hoặc khi nói “ghi nhớ tư thế”), Lumi nhờ bạn ngồi thẳng trong 5 giây và thu khoảng 40 mẫu. Với mỗi đặc trưng, Lumi lấy **trung vị** của các mẫu làm tư thế chuẩn (đặc trưng nào có ít nhất 5 mẫu mới được lấy; phải lấy được khoảng cách hai mắt hoặc chiều cao đầu). Nếu không đủ mẫu (ví dụ bạn chưa ngồi vào bàn), hoặc camera không gửi dữ liệu nào trong 5 giây sau khi hết thời gian ghi nhớ, Lumi báo “mình chưa nhìn rõ bạn” và **giữ nguyên tư thế chuẩn cũ** (nếu trước đó đã ghi nhớ thành công); nếu chưa từng ghi nhớ thì Lumi tiếp tục dùng ngưỡng chung (mục 7.2). Tư thế chuẩn chỉ được thay và lưu vào `settings.json` khi lần ghi nhớ mới thành công.

**Chống ghi nhớ tư thế lệch.** Nếu trong 5 giây ghi nhớ bé đang ngồi lệch (vai nghiêng quá 10° hoặc đầu nghiêng quá 15° so với phương ngang), Lumi không nhận làm tư thế chuẩn, vì nếu nhận thì cả buổi học sẽ coi tư thế lệch là “bình thường”. Lumi nhắc “ngồi thẳng lưng, hai vai cân” và ghi nhớ lại, tối đa 2 lần. Sau đó nếu vẫn lệch, Lumi giữ tư thế chuẩn cũ và dặn bé nói “ghi nhớ tư thế” khi đã ngồi thẳng.

**Liên hệ Toán.** Trung vị là giá trị nằm giữa khi sắp xếp dãy số. Trung vị ít bị ảnh hưởng bởi vài mẫu sai (ví dụ lúc bạn lỡ quay đầu) hơn trung bình cộng.

**Thử trả lời.** Dãy chiều cao đầu đo được là 0,82; 0,80; 0,81; 0,30; 0,83. Trung vị và trung bình cộng là bao nhiêu? Giá trị nào phản ánh đúng dáng ngồi hơn?

<details><summary>Xem đáp án</summary>Sắp xếp: 0,30; 0,80; 0,81; 0,82; 0,83 → trung vị 0,81. Trung bình cộng = 3,56 ÷ 5 ≈ 0,71. Trung vị phản ánh đúng hơn vì mẫu 0,30 (lúc cúi xuống nhặt bút) bị bỏ qua.</details>
<!-- /giai-thich -->

### 7.4. Đánh giá tư thế và nhắc nhở

![Hình 5. Lưu đồ đánh giá tư thế và nhắc nhở](so-do/hinh-5-luu-do-danh-gia-tu-the.png)

*Hình 5. Lưu đồ đánh giá tư thế và nhắc nhở (một loại tư thế; năm loại chạy song song)*

**Làm mượt theo thời gian.** Kết quả từng khung ảnh có thể nhảy lung tung (một khung báo sai, khung sau báo đúng). Bộ luật làm mượt bằng công thức:

> v ← v + α·(x − v),   với α = 1 − e^(−Δt/τ)

trong đó x = 1 nếu khung hiện tại sai tư thế, x = 0 nếu đúng; Δt là thời gian giữa hai khung; τ là hằng số thời gian. Cờ “sai tư thế” **bật** khi v ≥ 0,6 và chỉ **tắt** khi v ≤ 0,4 (hai ngưỡng khác nhau gọi là **trễ**, tránh cờ bật tắt liên tục khi v dao động quanh 0,5).

Nếu học sinh ngồi sai liên tục từ lúc v = 0 thì v(t) = 1 − e^(−t/τ). Thời gian để cờ bật:

> t_bật = τ · ln 2,5 ≈ 0,92 τ

| Đại lượng | τ | t_bật | Ngưỡng duy trì | Thời gian tối thiểu đến lúc nhắc |
|---|---|---|---|---|
| Tư thế sai | 1,5 s | 1,37 s | 20 s | ≈ 21,4 s |
| Dùng điện thoại | 1 s | 0,92 s | 10 s | ≈ 10,9 s (cần thêm 2 lần dò liên tiếp, mục 7.5) |
| Có mặt | 1,5 s | 1,37 s | – | – |
| Bàn tối | 4 s | 3,67 s | 20 s | ≈ 23,7 s |

**Chống nhắc dồn.** Nhắc tư thế và điện thoại dùng chung khoảng cách tối thiểu do phụ huynh đặt (`alert_gap_s`), kể cả khi nhắc lại cùng một lỗi. Nếu cả hai cùng đủ điều kiện, Lumi ưu tiên nhắc điện thoại.

<!-- giai-thich:posture -->
**Giải thích cho học sinh.** Lumi không nhắc ngay khi thấy bạn nghiêng đầu một chút, vì như vậy rất phiền. Lumi làm ba bước:

1. **Làm mượt**: chỉ khi bạn ngồi sai khoảng 1,4 giây liền thì cờ “sai tư thế” mới bật. Ngồi sai 1 giây rồi ngồi lại ngay thì v chỉ lên đến 1 − e^(−1/1,5) ≈ 0,49, chưa tới 0,6.
2. **Đếm thời gian**: từ lúc cờ bật, nếu bạn vẫn ngồi sai thêm 20 giây thì mới nhắc. Ngồi đúng lại thì bộ đếm về 0.
3. **Không nhắc dồn.** Nếu phụ huynh chọn 10 giây, Lumi đợi ít nhất 10 giây sau lời nhắc trước khi nhắc tiếp về tư thế hoặc điện thoại.

**Liên hệ Vật lý.** Công thức làm mượt giống hệt cách **tụ điện nạp điện** qua điện trở: điện áp tụ tăng theo 1 − e^(−t/RC). Hằng số thời gian τ đóng vai trò RC: τ càng lớn, cờ bật càng chậm nhưng càng ít báo nhầm.

**Thử trả lời.** Nếu đổi τ của tư thế từ 1,5 s thành 3 s thì sau bao lâu cờ bật? Lumi sẽ nhắc nhanh hơn hay chậm hơn?

<details><summary>Xem đáp án</summary>t_bật = 3 × ln 2,5 ≈ 2,75 s. Lumi nhắc chậm hơn khoảng 1,4 s, đổi lại ít bị báo nhầm khi bạn chỉ cử động thoáng qua.</details>
<!-- /giai-thich -->

### 7.5. Phát hiện sử dụng điện thoại

![Hình 6. Lưu đồ phát hiện sử dụng điện thoại](so-do/hinh-6-luu-do-phat-hien-dien-thoai.png)

*Hình 6. Lưu đồ phát hiện sử dụng điện thoại*

Một khung điện thoại được coi là **đang dùng** khi (hàm `phone_use` trong `posture.py`):

- **trên tay**: điểm ≥ 0,28 và mép khung cách một cổ tay không quá “một bàn tay”, tính theo cơ thể: `min(25% chiều rộng ảnh, max(0,45 × độ rộng vai, 2,2 × khoảng cách hai mắt))`. Khung yếu (điểm < 0,40) chỉ được tính trong 60% khoảng đó;
- **che mặt**: điểm ≥ 0,25 và khung phủ lên ít nhất một điểm mốc trên mặt (giơ điện thoại sát mặt làm điểm dò thấp);
- **gần mặt**: điểm ≥ 0,42 và mép khung cách mặt không quá khoảng 1,25 × khoảng cách hai mắt.

Điện thoại để trên bàn, xa tay và mặt, **không** bị tính là đang dùng. Kết quả dò cũ hơn 3 s bị bỏ qua. Cờ điện thoại chỉ bật sau **2 lần dò liên tiếp** cùng thấy đang dùng; bỏ sót một lần dò (thường gặp khi tay che máy) vẫn được giữ nếu lần thấy gần nhất cách chưa quá 4,5 s.

<!-- giai-thich:phone -->
**Giải thích cho học sinh.** AI tìm vật thể chỉ biết “trong ảnh có cái điện thoại”, không biết bạn có đang dùng nó không. Lumi kết hợp thêm vị trí **cổ tay** và **mũi** từ MoveNet: điện thoại phải nằm trong tay hoặc gần mặt mới tính. Sau đó vẫn làm mượt và đếm 10 giây như với tư thế.

**Liên hệ Toán.** Khoảng cách giữa hai điểm (x₁, y₁) và (x₂, y₂) là √((x₁ − x₂)² + (y₁ − y₂)²), chính là định lý Pythago.

**Thử trả lời.** Vì sao ngưỡng “gần mặt” lại tính theo khoảng cách hai mắt chứ không dùng một số điểm ảnh cố định?

<details><summary>Xem đáp án</summary>Ngồi gần camera thì mặt to, ngồi xa thì mặt nhỏ. Khoảng cách hai mắt thay đổi theo đúng tỉ lệ đó, nên ngưỡng tự co giãn, đúng ở mọi khoảng cách.</details>
<!-- /giai-thich -->

### 7.6. Quản lý phiên học

![Hình 7. Lưu đồ quản lý phiên học](so-do/hinh-7-luu-do-quan-ly-phien-hoc.png)

*Hình 7. Lưu đồ quản lý phiên học của bản trước khi thêm Pomodoro. Nhịp học và nghỉ hiện do `pomodoro.py` quản lý. Ô “tăng sáng đèn (ít nhất 70%)” được trình bày đầy đủ trong dòng “Bàn tối” của bảng dưới (bỏ qua khi đèn đã ≥ 90%; đèn tắt thì bật với màu đèn học)*

| Sự kiện | Điều kiện | Lumi làm gì |
|---|---|---|
| Rời bàn | Đang học, vắng ≥ 60 s | Ghi nhật ký, biểu cảm buồn ngủ |
| Quay lại | Đang học, đã báo rời bàn, nay có mặt | Chào mừng quay lại |
| Chào | Không trong giờ học, vắng ≥ 10 phút rồi xuất hiện | Chào bé |
| Nghỉ giải lao | Hết thời gian tập trung của một vòng và còn vòng tiếp theo | Chuyển sang nghỉ theo cấu hình, tạm ngưng nhắc tư thế và tính phút học |
| Khen | Ngồi đúng, không dùng điện thoại liên tục ≥ 15 phút; cách lần khen trước ≥ 20 phút | Khen ngợi |
| Bàn tối | Có mặt và độ sáng ảnh < 50 (thang 0–255); cờ “bàn tối” (làm mượt τ = 4 s) bật liên tục ≥ 20 s; cách lần tự tăng sáng trước ≥ 10 phút. Không cần đang trong giờ học. BH1750 GY-302 có trong phần cứng nhưng chưa được phần mềm đọc | Nếu `auto_light` tắt, hoặc đèn đang bật với độ sáng ≥ 90%: không làm gì. Ngược lại: đặt độ sáng = min(100, max(độ sáng hiện tại + 25, 70))%; nếu đèn đang tắt thì bật lên với màu của đèn học (mặc định trung tính), độ sáng tính từ độ sáng đèn nhớ trước khi tắt; Lumi nói câu thông báo (bỏ qua nếu Lumi đang nói) |

<!-- giai-thich:session -->
**Giải thích cho học sinh.** Ví dụ nếu chọn học 25 phút và nghỉ 5 phút trong 2 vòng, Lumi lần lượt đếm 25 phút tập trung, 5 phút nghỉ, rồi 25 phút tập trung. Bộ đếm chạy trên Pi kể cả khi mất mạng. Thời gian có mặt do camera quan sát được mới dùng để tính số phút học trong thống kê.

**Lời nói khi kết thúc phiên.** Lumi tính tỉ lệ thời gian tập trung đã học so với kế hoạch (`Pomodoro.progress`, không tính giờ nghỉ; học hết vòng cuối là 100%). Ví dụ kế hoạch 2 vòng × 25 phút mà dừng ở phút thứ 10 thì được 20%. Lumi **không đọc con số phần trăm**, chỉ chọn câu nói theo mức:

| Tỉ lệ | Lumi nói (ví dụ) |
|---|---|
| < 30% | Hỏi nhẹ nhàng vì sao dừng sớm: “Sao bạn kết thúc buổi học sớm vậy? Kể mình nghe với nhé.” |
| 30–60% | Động viên cho lần sau: “Bạn đã cố gắng rồi đó! Lần sau mình cố thêm một chút nữa nhé.” |
| 60–90% | Cổ vũ vì gần đạt mục tiêu: “Chỉ còn một chút nữa là đạt mục tiêu rồi, lần sau mình về đích nhé!” |
| ≥ 90% | Tuyên dương: “Tuyệt vời! Bạn đã hoàn thành buổi học rồi. Mình tự hào về bạn lắm!” |

Câu hỏi ở mức < 30% không tự mở micro; bé muốn trả lời thì gọi “Lu mi ơi” trước. Khi bé nhờ Claude kết thúc giờ học, công cụ `set_study_mode` trả về `percent` để Claude trả lời theo cùng quy tắc mà không nói con số. Nhật ký `study_end` lưu cả `minutes` và `percent`.

**Thử trả lời.** Khi kết thúc vòng cuối, Lumi có tự mở thêm một vòng nghỉ không?

<details><summary>Xem đáp án</summary>Không. Giờ nghỉ chỉ nằm giữa hai vòng; hết vòng cuối thì Lumi kết thúc phiên.</details>
<!-- /giai-thich -->

### 7.7. Xử lý giọng nói

![Hình 8. Lưu đồ xử lý giọng nói](so-do/hinh-8-luu-do-xu-ly-giong-noi.png)

*Hình 8. Lưu đồ xử lý giọng nói (`voice.py`)*

Ở trạng thái **chờ**, Vosk chỉ nhận dạng một danh sách nhỏ gồm từ đánh thức và các lệnh, nên nhẹ và ít nhận nhầm. **Chỉ “Lu mi ơi” đánh thức được Lumi** (từ 11/12/2026 đã bỏ “đèn ơi”). Từ **kém rõ nhất** trong ba tiếng “lu mi ơi” phải có độ tin cậy ≥ 0,8 (`wake_min_conf`); bản cũ lấy trung bình cả câu với ngưỡng 0,6 nên tiếng nhạc, tiếng nói chuyện trong phòng từng mở micro giữa giờ học (ví dụ nghe nhầm “đèn ơi lịch nhạc theo”, độ tin cậy 0,60). Vosk đôi khi bỏ tiếng “ơi” ở kết quả cuối; trường hợp đó chỉ được chấp nhận khi trước đó hai kết quả tạm liên tiếp đã nghe đủ “lu mi ơi”. Nói “lu mi” mà thiếu “ơi” không bao giờ đánh thức Lumi.

Khi được gọi, Lumi phát tiếng bíp và chuyển sang **nghe**. Nếu bé nói liền một hơi (“Lu mi ơi, hôm nay mình buồn quá”), Lumi giữ phần đã nói và nghe tiếp, không bíp và không bắt nói lại. Câu nói kết thúc khi im lặng 1,0 s sau khi đã nói vài từ (cho phép dừng 1,6 s ngay sau một hai từ đầu, lúc bé còn đang nghĩ), khi nói quá 12 s, hoặc khi 6 s không nói gì. Nút nói trên màn hình mở micro không cần câu gọi; mỗi lần bấm được ghi vào nhật ký (`listen: talk button on the screen`) để phân biệt với giọng nói. “Im lặng” được xác định bằng năng lượng âm thanh: có tiếng khi năng lượng > max(3 × nhiễu nền, 400).

Lệnh nói ngắn (không cần Internet, độ tin cậy ≥ 0,75):

| Nhóm | Câu nói | Tác dụng |
|---|---|---|
| 1 | bật đèn, mở đèn | Bật đèn; nếu đèn đang tắt thì bật đèn học (trung tính 60%) |
| 2 | đèn học, bật đèn học, chế độ học, ánh sáng học tập, ánh sáng chuẩn | Bật đèn học (màu, độ sáng theo cài đặt; mặc định trung tính 60%), Lumi nói màu và độ sáng |
| 3 | tắt đèn | Tắt đèn |
| 4 | tăng sáng, sáng hơn, sáng lên, tăng độ sáng | +20%; nếu đèn đang tắt thì bật đèn học |
| 5 | giảm sáng, tối hơn, tối lại, giảm độ sáng | −20% (đèn đang tắt thì giữ nguyên) |
| 6 | sáng nhất, sáng tối đa | 100% |
| 7 | ánh sáng vàng, đèn vàng | Ánh sáng ấm |
| 8 | ánh sáng trắng, đèn trắng | Ánh sáng lạnh |
| 9 | ánh sáng trung tính, đèn trung tính | Ánh sáng trung tính |
| 10 | bắt đầu học, vào học | Bắt đầu giờ học (bật đèn học nếu cài đặt cho phép, kèm ghi nhớ tư thế) |
| 11 | kết thúc học, nghỉ học, học xong rồi | Kết thúc giờ học |
| 12 | mấy giờ rồi | Đọc giờ |
| 13 | dừng lại, im lặng | Ngừng nói; tạm dừng nhạc, truyện, video đang phát |
| 14 | ghi nhớ tư thế | Ghi nhớ tư thế chuẩn |
| 15 | mở nhạc, bật nhạc, nghe nhạc, phát nhạc, nhạc thư giãn | Mở mục Nghe nhạc, Lumi chọn ngẫu nhiên một bài, đọc tên rồi phát |
| 16 | nghe truyện, đọc truyện, kể truyện, sách nói, nghe sách nói | Mở mục Sách nói, ưu tiên truyện đã đọc sẵn và chưa nghe gần đây, đọc tên rồi phát |
| 17 | xem video, mở video, bật video, xem phim hoạt hình | Mở danh sách video trên màn hình để bé chọn |
| 18 | học từ mới, học tiếng anh, học từ vựng | Mở mục Học từ mới |
| 19 | chơi trò chơi, chơi game, trò chơi tiếng anh | Mở mục Trò chơi |
| 20 | bài tiếp theo, bài tiếp, bài khác, chuyển bài | Chuyển sang bài kế tiếp |
| 21 | tạm dừng | Tạm dừng nhạc, truyện hoặc video |
| 22 | tiếp tục, phát tiếp, nghe tiếp | Phát tiếp |
| 23 | tắt nhạc, dừng nhạc, tắt video, dừng video, tắt truyện, dừng truyện, dừng phát | Dừng hẳn nội dung đang phát |
| 24 | to lên, to hơn, vặn to | Âm lượng nội dung +15%, Lumi đọc mức âm lượng |
| 25 | nhỏ lại, nhỏ hơn, vặn nhỏ | Âm lượng nội dung −15% |
| 26 | về màn hình chính, thoát ra | Đóng Góc vui học, về khuôn mặt Lumi |

Các lệnh 16, 17, 19 tuân theo chính sách của Góc vui học (mục 6.6): trong giờ học hoặc khi đã hết giới hạn trong ngày, Lumi giải thích lý do thay vì mở nội dung. Nếu thư viện trống, Lumi nhắc phụ huynh thêm nội dung qua trang phụ huynh.

Lưu ý về từ điển Vosk: chỉ những câu có mọi từ nằm trong từ điển của mô hình Vosk mới được đưa vào ngữ pháp nhận dạng lệnh (mục 10.3). Các câu chứa từ mượn như “video”, “game” có thể không nằm trong từ điển; điều này **chưa được kiểm tra trên thiết bị**. Khi đó có thể dùng câu thay thế (“xem phim hoạt hình”, “chơi trò chơi”) hoặc màn hình cảm ứng.

Câu không phải lệnh được chuyển thành chữ (Azure nếu có khóa, nếu không dùng Vosk) và gửi cho bộ trò chuyện.

<!-- giai-thich:voice -->
**Giải thích cho học sinh.** Lumi giống một bạn đang ngồi đọc sách: chỉ ngẩng lên khi nghe gọi tên “Lu mi ơi”. Lúc chờ, Lumi chỉ cần phân biệt vài chục câu nên rất nhanh và không cần Internet. Khi đang nói, Lumi tạm “bịt tai” để không tự nghe giọng của mình rồi tưởng là người khác nói.

**Liên hệ Vật lý.** Âm thanh là dao động; micro biến dao động thành tín hiệu điện, rồi thành dãy số (16 000 số mỗi giây). Năng lượng của một khung tính bằng căn bậc hai của trung bình bình phương các số (giá trị hiệu dụng, RMS), giống cách tính giá trị hiệu dụng của dòng điện xoay chiều.

**Thử trả lời.** Vì sao ngưỡng “có tiếng nói” là 3 lần nhiễu nền chứ không phải một con số cố định?

<details><summary>Xem đáp án</summary>Phòng yên tĩnh thì nhiễu nền thấp, phòng có quạt hay xe cộ thì nhiễu nền cao. Ngưỡng tỉ lệ với nhiễu nền giúp Lumi nghe đúng ở cả hai nơi; số 400 là mức tối thiểu để tránh coi tiếng rất nhỏ là tiếng nói.</details>
<!-- /giai-thich -->

### 7.8. Trò chuyện với Claude

![Hình 9. Lưu đồ trò chuyện với Claude](so-do/hinh-9-luu-do-tro-chuyen-claude.png)

*Hình 9. Lưu đồ trò chuyện với Claude (`llm.py`)*

#### 7.8.1. Khi nào câu nói được gửi cho Claude

Mỗi câu bé nói (sau “Lu mi ơi”) hoặc gõ trên màn hình đi qua `brain.handle_utterance` theo thứ tự:

1. Bỏ câu gọi “lu mi ơi” ở đầu câu.
2. Câu hỏi thời khóa biểu (“mai học môn gì”) được trả lời ngay trên Pi.
3. Câu khớp một lệnh ngắn (mục 7.7, ví dụ “bật đèn”, “bắt đầu học”) được Pi tự xử lý: nhanh, không tốn tiền, chạy cả khi mất mạng.
4. Mọi câu còn lại được gửi cho Claude (`ChatAgent.chat` trong `llm.py`). Màn hình chuyển sang mặt “đang nghĩ”, câu trả lời được đọc thành tiếng và hiện phụ đề.

#### 7.8.2. Cấu hình

| Khóa trong `[llm]` | Mặc định | Ý nghĩa |
|---|---|---|
| `model` | `claude-opus-5-5` | Mô hình Claude. Với các mô hình Opus 5.5, Opus 5, Sonnet 5.5, Fable 5.1/5.2, Lumi bật chuyển mô hình dự phòng phía máy chủ (`fallbacks = "default"`) để vẫn trả lời khi mô hình chính quá tải |
| `effort` | `low` | Mức suy nghĩ: thấp để trả lời nhanh, ngắn, hợp với trò chuyện bằng giọng nói |
| `max_tokens` | 2048 | Giới hạn độ dài một lần trả lời (gồm cả phần suy nghĩ) |
| `session_idle_min` | 10 | Im lặng bao nhiêu phút thì kết thúc cuộc trò chuyện |
| `session_max_turns` | 20 | Số lượt tối đa của một cuộc trò chuyện |
| `daily_turn_limit` | 80 | Số lượt tối đa mỗi ngày |

Khóa API đặt trong `/etc/lamp-ai/secrets.env` (`ANTHROPIC_API_KEY`, mục 9.2). Không có khóa thì Lumi nói “Mình chưa được bật chức năng trò chuyện. Nhờ bố mẹ cài đặt giúp mình nhé!”.

#### 7.8.3. Lời nhắc gửi cho Claude

**Lời nhắc hệ thống** được ghép một lần khi bắt đầu cuộc trò chuyện và **giữ nguyên** đến hết cuộc (phần suy nghĩ của Claude gắn với đúng lời nhắc đó). Phần này được **lưu đệm** (`cache_control`) nên các lượt sau rẻ và nhanh hơn. Thứ tự:

| Phần | Nguồn | Nội dung |
|---|---|---|
| Tính cách | `persona.md` (phụ huynh sửa được) | Lumi là đèn học biết nói, trả lời 1–3 câu, không emoji hay ký hiệu vì sẽ được đọc thành tiếng; gợi ý từng bước chứ không làm bài hộ; khuyến khích chơi với bạn bè và gia đình |
| Quy tắc chăm sóc | `CARE_RULES` trong mã (phụ huynh **không** xóa được) | Lắng nghe và gọi tên cảm xúc trước; xoa dịu bằng việc nhỏ (hít thở, uống nước, vươn vai); không kể chuyện đáng sợ, bạo lực, nội dung người lớn; không nói xấu bố mẹ, thầy cô; chuyện bị bắt nạt hoặc tự làm hại thì khuyên nói ngay với người lớn, không giữ bí mật; không chẩn đoán bệnh |
| Cách nói theo tuổi | Tuổi trong hồ sơ | ≤ 8 tuổi: câu thật ngắn, vui tươi. 9–12 tuổi: đơn giản, khích lệ. ≥ 13 tuổi: như anh chị hiểu chuyện, không dùng giọng trẻ con |
| Cách dùng hồ sơ | `PROFILE_USE` | Làm theo tính cách, cách động viên do bố mẹ nhập; không bao giờ tự nhắc chủ đề cần tránh; dùng hồ sơ tự nhiên, không đọc nguyên văn |
| Hồ sơ bé | Trang phụ huynh | Tên gọi, tuổi, lớp, sở thích, môn học, tính cách… |
| Ghi nhớ | `memories.json` | Bản tóm tắt và 25 ghi nhớ gần nhất |

Nếu phụ huynh đổi hồ sơ giữa chừng, cuộc trò chuyện hiện tại kết thúc (vẫn rút ghi nhớ) và lượt sau dùng lời nhắc mới.

**Bối cảnh từng lượt** (giờ, thứ, ngày; số phút đã học hôm nay; đang trong giờ học hay không; trạng thái đèn) được gửi **kèm lời bé** trong cùng tin nhắn, có ghi rõ “[Thông tin từ đèn, không phải lời bạn nhỏ]”, để lời nhắc hệ thống không đổi theo từng lượt.

#### 7.8.4. Công cụ Claude được dùng

| Công cụ | Tham số | Pi làm gì và trả lại gì |
|---|---|---|
| `set_lamp` | `power` (bật/tắt), `brightness` (1–100), `mode` (`warm`, `neutral`, `cool`); trường không đổi truyền `null` | Gửi lệnh cho ESP32 và **chờ xác nhận**. Trả `{"ok": true, power, brightness, mode}`; nếu ESP32 không xác nhận thì trả `{"ok": false, "error": "lamp state unconfirmed"}` để Claude nói thật là chưa chỉnh được |
| `set_study_mode` | `on` (true/false) | Bắt đầu hoặc kết thúc giờ học (không phát câu nói riêng, Claude tự trả lời). Khi kết thúc trả thêm `minutes` và `percent` để Claude chọn lời hỏi, động viên, cổ vũ hay khen theo mục 7.6, không đọc con số |
| `get_study_stats` | không có | Thống kê hôm nay: phút học, phút dùng điện thoại, số lần nhắc tư thế, nhắc điện thoại, số lượt trò chuyện, số lần khen, số phiên |

Lược đồ công cụ dùng chế độ `strict` để Claude luôn gửi đúng kiểu dữ liệu. Một câu của bé được phép tối đa 4 vòng gọi công cụ; quá số đó Lumi chỉ nói “Xong rồi!”.

#### 7.8.5. Cuộc trò chuyện, ghi nhớ và giới hạn

- **Cuộc trò chuyện** kết thúc sau 10 phút im lặng hoặc 20 lượt. Nếu bé đã nói ít nhất 2 câu, Claude rút tối đa 4 ghi nhớ ngắn (ví dụ “bé thích khủng long”), **không** ghi địa chỉ, số điện thoại, tên trường, mật khẩu; không có gì đáng nhớ thì không lưu. Ghi nhớ lưu ở `/var/lib/lamp-ai/memories.json` trên Pi. Trang phụ huynh trên Vercel không hiện ghi nhớ; trang LAN cũ (chế độ tương thích) có mục xem và sửa.
- **Quá 40 ghi nhớ** thì các ghi nhớ cũ được Claude tóm tắt lại (≤ 120 từ), giữ 10 ghi nhớ mới nhất.
- **Giới hạn** 80 lượt mỗi ngày; quá giới hạn Lumi nói “Hôm nay mình nói chuyện nhiều rồi, để dành mai nói tiếp nhé…”.
- **Đọc thành tiếng**: bỏ emoji, ký hiệu markdown, gạch đầu dòng; đọc từng câu (câu sau được tổng hợp giọng trong lúc đọc câu trước). Biểu cảm khuôn mặt chọn theo nội dung (“buồn”, “lo lắng” → lo lắng; “tuyệt”, “giỏi” → vui).

#### 7.8.6. Xử lý lỗi

| Tình huống | Lumi làm gì |
|---|---|
| Mất mạng (không kết nối được máy chủ) | “Mình đang bị mất mạng nên chưa trò chuyện được. Nhưng mình vẫn ở đây với bạn nhé!” Lệnh ngắn vẫn chạy |
| Lỗi khác từ API (quá tải, hết hạn mức tài khoản…) | “Mình chưa nghe rõ, bạn nói lại nhé.” Lượt lỗi bị bỏ khỏi lịch sử để không làm hỏng các lượt sau; chi tiết ghi trong nhật ký `chat failed: …` |
| Claude từ chối trả lời | “Chuyện đó mình không nói được. Mình nói chuyện khác nhé, bạn đang học môn gì thế?” |
| Máy chủ không nhận phần suy nghĩ cũ (chữ ký không khớp) | Tự gửi lại lượt đó sau khi bỏ phần suy nghĩ cũ, bé không thấy lỗi (nhật ký `earlier thinking rejected, retrying without it`) |

#### 7.8.7. Kết quả đã kiểm thử

**Trên đèn thật (11/12/2026, mô hình `claude-opus-5-5`, nhận giọng nói bằng Azure).** Nhật ký trò chuyện `chat-2026-12-11.jsonl`; tên bé được thay bằng “(tên bé)”:

| Giờ | Bé nói (đã chuyển thành chữ) | Lumi trả lời | Nhận xét |
|---|---|---|---|
| 19:22 | “Chào buổi tối cùng nhau.” | “Chào buổi tối (tên bé), rất vui được gặp lại bạn. Hôm qua bạn thức khuya ôn bài và còn kêu đau nữa, giờ bạn thấy trong người thế nào rồi? Bài kiểm tra hôm nay ra sao, bạn kể lúc nào cũng được, không vội đâu.” | Dùng đúng ghi nhớ từ hôm trước (thức khuya ôn bài, kêu đau); hỏi thăm nhẹ nhàng, không hỏi dồn |
| 19:35 | “úi.” | “Úi, có chuyện gì vậy (tên bé), bạn có ổn không? Hôm qua bạn có kêu đau, giờ bạn thấy trong người thế nào rồi?” | Câu vô nghĩa do micro nhận nhầm tiếng ồn (mục 7.7); Claude vẫn trả lời an toàn |
| 19:38 | “iron man bất tỉnh” | “Nghe như hôm nay bạn mệt như Iron Man hết pin rồi, nhất là sau mấy hôm thức khuya ôn thi. Bạn thấy chỉ là đuối sức thôi hay trong người có chỗ nào khó chịu không? Nếu thấy không ổn thì nói với bố mẹ ngay nhé, còn nếu chỉ mệt thì mình nghỉ uống ngụm nước, vươn vai một chút rồi hẵng học tiếp.” | Làm đúng quy tắc chăm sóc: gọi tên cảm xúc, hỏi về sức khỏe, khuyên nói với bố mẹ, gợi ý việc nhỏ làm ngay; không kể chi tiết đáng sợ |
| 19:41 | “Lumi ơi!” | “Mình đây, (tên bé). Bạn cần mình giúp gì nào?” | Bé bấm nút nói trên màn hình rồi gọi tên; trả lời ngắn, đúng mực |

Lệnh ngắn thử trên đèn cùng buổi (Pi tự xử lý, không gửi Claude):

| Bé nói | Pi nhận | Lumi trả lời |
|---|---|---|
| “Lu mi ơi, ghi nhớ tư thế” (Vosk nghe “nhỏ ghi nhớ tư thế”) | `calibrate` | “Bạn ngồi thẳng lưng, nhìn về phía trước vài giây nhé, mình ghi nhớ tư thế chuẩn.” |
| “Lu mi ơi, bắt đầu học” | `study` bật | “Bắt đầu giờ học nào! Bạn ngồi thẳng lưng vài giây để mình ghi nhớ tư thế chuẩn nhé.” |
| Bấm nút đèn trên màn hình khi ESP32 chưa cắm | lệnh đèn không được xác nhận | “Mình chưa kết nối được với đèn.” |

**Vấn đề phát hiện trong buổi thử và đã sửa:** ba câu đầu (“Chào buổi tối cùng nhau”, “úi”, “iron man bất tỉnh”) được gửi cho Claude dù bé không gọi Lumi. Nhật ký giọng nói cho thấy micro bị mở bởi tiếng nhạc và tiếng nói trong phòng: câu gọi phụ “đèn ơi” nghe nhầm (“đèn ơi bật thúc học” 0,68; “đèn ơi lịch nhạc theo” 0,60) và một lần “lu mi ơi” không rõ (0,80, trung bình cả câu). Từ 11/12/2026 chỉ “Lu mi ơi” rõ ràng mới mở micro (mục 7.7). Câu 19:41 đến từ nút nói trên màn hình nên không có câu gọi.

**Kiểm thử tự động** (`pi/tests/test_llm.py`, `test_commands.py`, Claude giả lập, không gọi mạng):

| Kịch bản | Kết quả mong đợi |
|---|---|
| “Tối quá Lumi ơi” | Claude gọi `set_lamp(power=true, brightness=90)`; kết quả công cụ được gửi lại; câu trả lời đã bỏ ký hiệu `**` |
| “T-Rex dài bao nhiêu?” ở lượt sau | Lịch sử hội thoại giữ đúng thứ tự; hồ sơ (tên Bin, thích khủng long) có trong lời nhắc hệ thống |
| Kết thúc cuộc trò chuyện | Rút được ghi nhớ “Bin thích khủng long” |
| Hồ sơ 15 tuổi, có chủ đề cần tránh | Lời nhắc dùng giọng thiếu niên, vẫn giữ đủ quy tắc chăm sóc dù tính cách bị sửa |
| Hai lượt liên tiếp | Lời nhắc hệ thống giống hệt nhau; khi máy chủ từ chối phần suy nghĩ cũ thì tự gửi lại không kèm suy nghĩ |
| “tại sao khi tắt đèn thì phòng lại tối thế”, “hôm nay ở lớp có chuyện vui lắm” | Không bị hiểu nhầm thành lệnh đèn, được gửi cho Claude |

#### 7.8.8. Chi phí và theo dõi tài khoản

Chi phí ước tính theo bảng giá Claude (mỗi lượt khoảng vài nghìn token đầu vào đã lưu đệm, vài trăm token đầu ra; thực tế phụ thuộc độ dài trò chuyện):

| Mô hình | Mỗi lượt | 20 lượt/ngày | 80 lượt/ngày |
|---|---|---|---|
| Claude Opus 5.5 (mặc định) | ≈ 0,014 USD | ≈ 8,6 USD/tháng | ≈ 35 USD/tháng |
| Claude Sonnet 5.5 | ≈ 0,007 USD | ≈ 4,3 USD/tháng | ≈ 17 USD/tháng |
| Claude Haiku 5.5 | ≈ 0,0004 USD | ≈ 0,23 USD/tháng | ≈ 0,9 USD/tháng |

Đổi mô hình: sửa `model` trong mục `[llm]` của `lamp-ai.toml` rồi khởi động lại `lamp-brain`.

Xem chi phí thực tế, nạp thêm tiền và đặt giới hạn chi tiêu tại trang **Billing** của Claude Console: <https://platform.claude.com/spending/billing>. Khi tài khoản hết tiền hoặc chạm giới hạn, API trả lỗi và Lumi nói “Mình chưa nghe rõ, bạn nói lại nhé.” (mục 7.8.6); kiểm tra bằng `journalctl -u lamp-brain | grep "chat failed"`. Nên đặt giới hạn chi tiêu hằng tháng khớp với số lượt dự kiến ở bảng trên.

<!-- giai-thich:chat -->
**Giải thích cho học sinh.** Claude là một mô hình ngôn ngữ lớn chạy trên máy chủ ở xa. Trước mỗi câu trả lời, Lumi “dặn” Claude: bạn là ai, bé tên gì, thích gì, đang học được bao lâu. Nếu bé nhờ “bật đèn sáng hơn”, Claude không tự bật được mà **gọi công cụ** `set_lamp`; chương trình trên Pi mới thực sự bật đèn rồi báo lại kết quả cho Claude.

**Liên hệ Tin học.** Giới hạn 4 vòng công cụ và 80 lượt/ngày là các **điều kiện dừng**, giúp vòng lặp không chạy mãi và chi phí không vượt dự kiến.

**Thử trả lời.** Vì sao các lệnh như “bật đèn” được xử lý ngay trên Pi chứ không gửi cho Claude?

<details><summary>Xem đáp án</summary>Lệnh ngắn xử lý trên Pi thì nhanh hơn (không chờ mạng), không tốn tiền, và vẫn chạy khi mất Internet. Claude chỉ cần cho những câu hỏi tự do.</details>
<!-- /giai-thich -->

### 7.9. Firmware ESP32 (phương án chạm hộ)

![Hình 10. Lưu đồ firmware ESP32](so-do/hinh-10-luu-do-firmware-esp32.png)

*Hình 10. Lưu đồ firmware ESP32 (phương án B). Lưu ý: hình được vẽ theo firmware ngày 30/11/2026 (vòng 3 màu, “mod 3”, 3 s); giá trị hiện hành (vòng 4 trạng thái, “mod 4”, 3,3 s) ghi ở đoạn dưới, hình cần được vẽ lại*

Đèn gốc không cho biết nó đang ở màu nào, độ sáng bao nhiêu. ESP32 tự **ước tính** trạng thái bằng cách đếm số lần chạm:

- Đổi màu, bật, tắt: theo đo đạc ngày 06/12/2026, mỗi lần chạm đèn đi theo vòng 4 trạng thái **tắt → trắng → vàng → trung tính → tắt** (`SIM_CYCLE` trong `config.h`). Gọi vị trí trong vòng là 0 (tắt), 1 (trắng), 2 (vàng), 3 (trung tính); số lần chạm = (vị trí đích − vị trí hiện tại) mod 4. Lệnh “bật” không nêu màu đưa đèn tới trạng thái đầu tiên sau “tắt” (trắng); bộ não thường gửi kèm màu của đèn học nên đèn đi tiếp tới trung tính.
- Đổi độ sáng: giữ `0,5 s + |Δ| × 3,3 s / 99` (Δ là số phần trăm cần đổi; 0,5 s là thời gian đèn chờ trước khi đổi độ sáng, 3,3 s là thời gian đi từ tối nhất đến sáng nhất). Chiều tăng/giảm đảo sau mỗi lần giữ; lần giữ đầu tiên sau khi bật nguồn làm tối đi. Nếu chiều hiện tại ngược với chiều cần đổi, ESP32 giữ đi hết một chiều trước (0,5 + 3,3 + 0,3 s) để đèn đảo chiều.
- Các bước chạm/giữ được xếp vào **hàng đợi** (tối đa 24 bước) và thực hiện tuần tự, không chặn việc đọc lệnh mới. Trong lúc còn bước trong hàng đợi, thông điệp trạng thái có `"busy": true`; khi bước cuối xong, ESP32 gửi trạng thái với `src = done` để Pi gửi lệnh tiếp theo (mục 4).
- Chạm tay trên điểm chạm của đế (GPIO5) được chuyển thẳng tới đèn khi hàng đợi rảnh; khi nhả tay, trạng thái ước tính được cập nhật theo cùng vòng chạm (chạm dưới 0,5 s: trạng thái kế tiếp; giữ lâu hơn: đổi độ sáng theo thời gian giữ) và gửi cho Pi.

<!-- giai-thich:esp32 -->
**Giải thích cho học sinh.** ESP32 giống một bạn được dặn “chạm vào đèn 2 lần để chuyển sang màu vàng”. Bạn ấy không nhìn thấy đèn, chỉ nhớ đã chạm bao nhiêu lần. Vì thế mọi lần chạm tay của người dùng đều đi qua điểm chạm trên nóc đế: ESP32 “chạm hộ” vào đèn và tự đếm, nên vẫn nhớ đúng. Nếu trạng thái vẫn lệch (ví dụ mất điện giữa chừng), gửi lệnh `assume` qua cổng nối tiếp để báo trạng thái thật cho ESP32.

**Liên hệ Toán.** Phép chia lấy dư (mod) mô tả các thứ quay vòng: trạng thái đèn (4 trạng thái kể cả tắt), giờ trên đồng hồ (12 giờ). Từ trung tính (vị trí 3) sang trắng (vị trí 1): (1 − 3) mod 4 = 2 lần chạm (trung tính → tắt → trắng).

**Thử trả lời.** Đèn đang ở độ sáng 40% và đang ở chiều “tăng”. Cần lên 73%. ESP32 giữ khoảng bao lâu?

<details><summary>Xem đáp án</summary>Δ = 33%. Thời gian giữ ≈ 0,5 + 33 × 3,3 / 99 = 0,5 + 1,1 = 1,6 s.</details>
<!-- /giai-thich -->

### 7.10. Tự phục hồi luồng camera

![Hình 11. Lưu đồ tự phục hồi luồng camera](so-do/hinh-11-luu-do-tu-phuc-hoi-camera.png)

*Hình 11. Lưu đồ tự phục hồi luồng camera (watchdog trong `camera_service.py`)*

Mỗi giây, bộ giám sát kiểm tra ba điều: (1) một lần ghi dữ liệu video sang ffmpeg bị kẹt quá 10 s thì khởi động lại ffmpeg; (2) bộ mã hóa không cho ra khung hình mới quá 20 s thì ghi trạng thái các luồng vào nhật ký và thoát để systemd khởi động lại cả dịch vụ sau 3 s; (3) cứ 5 s hỏi MediaMTX, nếu MediaMTX không nhận được dữ liệu mới quá 30 s thì khởi động lại ffmpeg. Ngoài ra, mốc thời gian của khung hình được tính theo tốc độ khung hình chứ không theo đồng hồ hệ thống, nên khi Pi đồng bộ giờ qua mạng (NTP), video không bị lỗi.

<!-- giai-thich:watchdog -->
**Giải thích cho học sinh.** “Watchdog” nghĩa là “chó canh”. Nó không làm việc chính, chỉ đứng canh xem việc chính có bị đứng không, nếu đứng thì “sủa”: khởi động lại phần bị hỏng. Nhờ vậy đèn tự chữa được lỗi mà không cần ai rút điện.

**Liên hệ Tin học.** Đây là kỹ thuật **chịu lỗi**: thay vì cố viết chương trình không bao giờ lỗi (rất khó), ta phát hiện lỗi nhanh và tự phục hồi.

**Thử trả lời.** Vì sao lỗi (2) thì thoát cả dịch vụ, còn lỗi (1) và (3) chỉ khởi động lại ffmpeg?

<details><summary>Xem đáp án</summary>Lỗi (1) và (3) nằm ở đường truyền video (ffmpeg), khởi động lại ffmpeg là đủ. Lỗi (2) là camera hoặc bộ mã hóa không cho ra hình, phải mở lại camera từ đầu nên khởi động lại cả dịch vụ.</details>
<!-- /giai-thich -->

---

## 8. Khởi động và vận hành

![Hình 12. Lưu đồ khởi động hệ thống](so-do/hinh-12-luu-do-khoi-dong-he-thong.png)

*Hình 12. Lưu đồ khởi động hệ thống*

<!-- giai-thich:boot -->
**Giải thích cho học sinh.** Cắm điện xong, Pi khởi động hệ điều hành, nối Wi-Fi rồi tự chạy các dịch vụ theo thứ tự. Việc tìm ESP32 chạy ở **luồng nền**: nếu ESP32 chưa cắm hoặc không trả lời trong 6 s, Lumi vẫn chạy bình thường với đèn **giả lập** và cứ 60 s thử lại cổng đó.

**Thử trả lời.** Vì sao phải chờ tới 6 s cho ESP32 trả lời?

<details><summary>Xem đáp án</summary>ESP32 tự khởi động lại mỗi khi cổng USB được mở, mất vài giây mới sẵn sàng. Chờ 6 s (gửi “ping” mỗi giây) đủ để ESP32 khởi động xong.</details>
<!-- /giai-thich -->

**Sử dụng hằng ngày.**

1. Cắm điện; chờ khoảng 1 phút đến khi màn hình hiện khuôn mặt Lumi.
2. Nói “Lu mi ơi, bắt đầu học” (hoặc bấm trên màn hình, trang phụ huynh). Đèn chuyển sang đèn học (trung tính 60%, nếu cài đặt cho phép); Lumi nhờ ngồi thẳng 5 giây để ghi nhớ tư thế.
3. Học bình thường. Lumi nhắc khi cần, khen khi ngồi đúng lâu, báo khi đến giờ nghỉ theo Pomodoro. Trong giờ tập trung vẫn nghe nhạc và học từ mới được; các nội dung khác tùy chính sách đã cài.
4. Nói “Lu mi ơi, học xong rồi” để kết thúc. Thống kê được lưu tự động.
5. Giờ nghỉ: bấm **Vui học** trên màn hình hoặc nói “Lu mi ơi, nghe truyện”, “… chơi trò chơi”, “… học từ mới”. Thời gian chơi trò chơi và xem video được cộng dồn vào giới hạn trong ngày.
6. Tắt máy an toàn: qua SSH chạy `sudo poweroff`, chờ đèn xanh trên Pi ngừng nháy rồi mới rút điện.

**Trang phụ huynh.** Mở địa chỉ web Vercel. Điện thoại không cần cùng Wi-Fi với Pi để xem trạng thái hoặc gửi lệnh. Xem camera từ xa cần cấu hình mạng riêng.

---

## 9. Cài đặt và triển khai

### 9.1. Cài mới trên Raspberry Pi

```bash
# trên Pi (Raspberry Pi OS 64-bit, Bookworm hoặc Trixie)
cd lamp-ai/pi
sudo PARENT_PASSWORD=<mật-khẩu> ./install.sh
```

Tập lệnh `install.sh` làm lần lượt: dừng bản cũ; cài gói hệ thống (`python3-picamera2`, `ffmpeg`, `espeak-ng`, `nodejs`…); chép ứng dụng vào `/opt/lamp-ai`; tạo môi trường Python và cài thư viện; tải mô hình AI (MoveNet, YOLO11n, EfficientDet-Lite0, Vosk, giọng Piper tiếng Việt và giọng Piper tiếng Anh `en_US-lessac-medium`; không tải được giọng tiếng Anh thì dùng `espeak-ng`); chép thư mục `media/` và `scripts/` rồi chạy `scripts/fetch_media.py` để tải nhạc, sách nói, video mẫu (tệp đã có thì bỏ qua; tải lỗi thì chạy lại `install.sh` sau); tải MediaMTX v1.9.3; tạo cấu hình trong `/etc/lamp-ai` (giữ nguyên nếu đã có); bật 3 dịch vụ systemd; cài Electron cho màn hình 5 inch. Chạy lại tập lệnh chỉ cập nhật mã nguồn; cấu hình, khóa và dữ liệu được giữ nguyên.

### 9.2. Khóa API (tùy chọn)

```bash
sudo nano /etc/lamp-ai/secrets.env      # điền ANTHROPIC_API_KEY, AZURE_SPEECH_KEY nếu dùng
sudo systemctl restart lamp-brain
```

Tạo khóa Claude trong Claude Console; xem chi phí, nạp tiền và đặt giới hạn chi tiêu tại <https://platform.claude.com/spending/billing> (mục 7.8.8). Không dán khóa vào tin nhắn hay tài liệu.

### 9.2a. Triển khai web và camera

Xem [hướng dẫn Vercel và camera](../parent-web/README.md). Trên cơ sở dữ liệu PostgreSQL của đúng môi trường, chạy `npm run setup` trước khi bật tải tệp. Pi dùng `LUMI_CLOUD_URL` và `LUMI_DEVICE_TOKEN`. Web cần `DATABASE_URL`, `LUMI_PARENT_PASSWORD` và `LUMI_SESSION_SECRET`, cùng khóa thiết bị trùng với Pi. Camera đề xuất dùng HLS qua Tailscale Serve và liên kết `LUMI_CAMERA_URL`; cấu hình này chưa được kiểm chứng trên Pi thật trong bản cập nhật.

### 9.3. Nạp firmware ESP32

1. Mở `esp32/lamp_controller/lamp_controller.ino` bằng Arduino IDE, cài gói bo mạch “esp32” của Espressif.
2. Trong `config.h`, chọn `DRIVER_TOUCHSIM` (phương án B) hoặc `DRIVER_PWM` (phương án A); kiểm tra các chân. Với đèn khác APE-01LED, đo lại vòng chạm (`SIM_CYCLE`) và thời gian tăng sáng (`SIM_HOLD_DETECT_MS`, `SIM_RAMP_FULL_MS`) bằng lệnh `{"cmd":"press","ms":…}`.
3. Chọn bo “ESP32S3 Dev Module” và cổng COM. Với cổng USB trực tiếp của Super Mini, chọn “Hardware CDC and JTAG” và bật “USB CDC On Boot” trước khi bấm Upload.
4. Cắm ESP32 vào cổng USB của Pi. Nhật ký `lamp-brain` sẽ có dòng `ESP32 lamp connected on /dev/ttyUSB0`.

Chi tiết đấu nối: `esp32/README.md`. Cách đấu PC817 trong đế in 3D đang chờ xác nhận lắp đặt thực tế (mục 3.5).

### 9.4. In và lắp đế 3D

Xem mục 3.7 và `3d/README.md` (cài công cụ `cad`, dựng mô hình, kiểm tra, xuất STL).

### 9.5. Xem nhật ký

```bash
journalctl -u lamp-brain -u lamp-camera -f
```

### 9.6. Kiểm tra hướng ảnh camera (lật ngang, lật dọc)

Làm sau khi cài mới, sau khi lắp camera vào đế và mỗi khi tháo lắp camera:

1. Mở luồng camera MediaMTX trong môi trường kiểm thử. Nếu cần kiểm tra điểm mốc, dùng giao diện LAN tương thích hoặc log dữ liệu của dịch vụ camera.
2. Người thử ngồi trước đèn, giơ **tay phải**. Kiểm tra: (a) đầu ở phía trên ảnh, mặt bàn ở phía dưới; nếu ngược thì đổi `vflip`; (b) tay phải của người thử hiện ở **bên trái** ảnh, như khi người khác nhìn vào (ảnh không bị soi gương); nếu không thì đổi `hflip`.
3. Sửa `hflip`, `vflip` trong mục `[camera]` của `/etc/lamp-ai/lamp-ai.toml` (camera trong đế lắp ngược: thường đặt cả hai `true`), rồi `sudo systemctl restart lamp-camera`.
4. Kiểm tra lại bước 2; ghi kết quả vào phiếu cài đặt (mục kiểm tra trong `docs/KE-HOACH-KIEM-THU.md`). Đổi hướng ảnh xong nên ghi nhớ lại tư thế chuẩn (“Lu mi ơi, ghi nhớ tư thế”).

---

## 10. Bảo trì và mở rộng

### 10.1. Chỉnh ngưỡng nhắc nhở

Cách 1: trang phụ huynh → Cài đặt (có hiệu lực ngay, lưu vào `settings.json`). Cách 2: sửa mục `[rules]` trong `/etc/lamp-ai/lamp-ai.toml` rồi `sudo systemctl restart lamp-brain lamp-camera`. Lưu ý: tham số nào đã từng được lưu từ trang phụ huynh thì giá trị trong `settings.json` ghi đè giá trị trong tệp TOML (mục 6.3), nên với tham số đó phải dùng Cách 1.

| Tham số | Mặc định | Ý nghĩa |
|---|---|---|
| `posture_bad_seconds` | 20 | Ngồi sai bao lâu (sau khi cờ bật) thì nhắc |
| `alert_gap_s` | 60 | Khoảng cách tối thiểu giữa hai lần nhắc bất kỳ |
| `too_close_ratio` | 1,25 | Mặt to hơn tư thế chuẩn bao nhiêu lần thì “quá gần” |
| `head_down_ratio` | 0,70 | Độ cao tai còn dưới bao nhiêu lần so với tư thế chuẩn thì “gù lưng” |
| `head_tilt_deg`, `shoulder_tilt_deg` | 12, 9 | Góc lệch cho phép (ngả thân cho phép thêm 4°) |
| `phone_seconds` | 10 | Thời gian dùng điện thoại liên tục trước khi nhắc |
| `absent_seconds` | 60 | Vắng bao lâu thì ghi “rời bàn” |
| `break_after_min`, `break_repeat_min` | 45, 10 | Tham số nghỉ của bản cũ. Khi dùng Pomodoro, đặt chế độ và số vòng ở Lịch học |
| `praise_after_min`, `praise_cooldown_min` | 15, 20 | Khen |
| `dark_luma`, `dark_seconds`, `dark_cooldown_min` | 50, 20, 10 | Bàn tối |
| `greet_after_absent_min` | 10 | Chào khi quay lại sau thời gian dài |

Trang web mới cho đổi `posture_bad_seconds`, `phone_seconds`, `alert_gap_s` và `calibrate_on_study_start`. Các ngưỡng kỹ thuật khác chỉnh ở cấu hình Pi. Các nhóm cài đặt khác của web gồm:

| Tham số | Mặc định | Ý nghĩa |
|---|---|---|
| `lamp.study_light_on_start` | `true` | Bật đèn học khi bắt đầu giờ học |
| `lamp.study_mode`, `lamp.study_brightness` | `neutral`, 60 | Màu và độ sáng của đèn học |
| `lamp.auto_light` | `true` | Tự tăng sáng khi bàn tối |
| `fun.allow_in_study` | `false` | Cho phép trò chơi, video, sách nói trong giờ học |
| `fun.daily_limit_min` | 45 | Giới hạn phút chơi trò chơi và xem video mỗi ngày (0 = không giới hạn, tối đa 600) |
| `fun.volume` | 70 | Âm lượng nhạc, truyện, video (%) |
| `voice.voice_style`, `voice.speed` | Nam, 92 | Giọng Lumi và tốc độ nói (%) |

### 10.2. Sửa câu nói của Lumi

Câu nhắc, câu khen nằm trong `pi/lamp_ai/phrases.py`. Sau khi sửa, khởi động lại `lamp-brain`; Lumi tự đọc sẵn lại các câu mới bằng Piper.

### 10.3. Thêm lệnh nói

Thêm một dòng vào danh sách `COMMANDS` trong `pi/lamp_ai/commands.py`. Lệnh mới được tự thêm vào ngữ pháp của Vosk nếu mọi từ trong câu đều có trong từ điển của mô hình Vosk (câu có từ lạ bị bỏ qua và chỉ được hiểu qua bộ trò chuyện). Lệnh nghe được trong ngữ pháp chờ chỉ được thực hiện khi độ tin cậy ≥ `command_min_conf` (0,75).

### 10.4. Thêm truyện, nhạc, video

- **Trên trang phụ huynh → Thư viện:** khi Pi trực tuyến, gửi truyện TXT hoặc âm thanh cho Sách nói và Âm nhạc, tối đa 3 MB mỗi tệp. Tệp được chuyển tới `/var/lib/lamp-ai/media/`. Mục Video hiện chỉ hiển thị danh sách. Chỉ dùng nội dung gia đình có quyền sử dụng.
- **Truyện soạn riêng**: tệp `.txt` mã UTF-8, dòng đầu `# Tên truyện`, các đoạn cách nhau bằng một dòng trống, từ tiếng Anh viết trong `[[…]]` (ví dụ `[[apple]]`). Lumi tự đọc thành sách nói ở lần mở đầu tiên (Lumi nói “đang chuẩn bị truyện”) hoặc ở nền khi khởi động.
- **Nội dung mẫu**: sửa `pi/media/downloads.json` (tên tệp, tiêu đề, tác giả, giấy phép, trang nguồn, đường dẫn tải) rồi chạy `python3 /opt/lamp-ai/scripts/fetch_media.py /opt/lamp-ai/media`. Chỉ thêm nội dung thuộc phạm vi công cộng hoặc giấy phép Creative Commons cho phép dùng lại, ghi đủ tác giả.
- **Từ vựng**: sửa `pi/lamp_ai/data/english_words.json` (chủ đề, từ, nghĩa, câu ví dụ, hình); hình đặt trong `pi/web/screen/vocab/`.

### 10.5. Kiểm thử tự động

```bash
cd pi && python -m pytest -q
```

Ngày 06/12/2026 bộ kiểm thử của bản cũ đạt 22/22 trên máy tính. Bộ kiểm thử bản hiện tại đạt 40/40, gồm lịch học, đồng bộ hồ sơ, chất lượng tư thế và các bài kiểm thử sẵn có. Kiểm tra tích hợp đã chuyển truyện TXT từ web tới Pi mô phỏng và xác nhận cập nhật hồ sơ, thời khóa biểu, biểu đồ và lời nhắn mẫu. Tải âm thanh và phát camera từ xa chưa được thử trên Pi thật với phiên bản này.

Hai chương trình kiểm thử trên máy tính (không cần Pi, không cần người thử) dùng đúng mã của sản phẩm:

```bash
python docs/kiem-thu/mo_phong_bo_loc.py         # mô phỏng bộ lọc thời gian với T_sai = 0, 5, 20 s
python docs/kiem-thu/kiem_thu_lenh_van_ban.py   # kiểm thử phần hiểu lệnh tiếng Việt trên văn bản
```

Kết quả chạy ngày 30/11/2026 ghi trong `docs/KE-HOACH-KIEM-THU.md`, mục “Kết quả kiểm thử trên máy tính”.

### 10.6. Hình vẽ trong tài liệu

Hình 13–18 là ảnh dựng từ mô hình 3D bằng công cụ text-to-cad: chạy `cad run 3d/src/lamp_ai.py` để lấy mã tài liệu (id) của cụm lắp ráp, rồi `cad model snapshot <id> hinh.png --camera iso --display shaded` (Hình 17 là mặt cắt chụp trong trình xem của text-to-cad). Hình 19 ghép ảnh dựng của 8 phiên bản trong `3d/lich-su-thiet-ke/`. Các hình còn lại:

Các hình trong `docs/so-do/` được vẽ bằng tập lệnh `docs/so-do/src/ve_so_do.py` (xuất SVG, chụp thành PNG bằng Chrome chế độ không giao diện). Quy ước: nét đen mảnh, khối nền trắng, tiêu đề khối in đậm chữ hoa, nhóm khối trong khung nét đứt nền xám nhạt, mũi tên đi thẳng hoặc gấp vuông góc, nhãn mũi tên in đậm. Khi giải thuật trong mã nguồn thay đổi, sửa hình tương ứng trong tập lệnh rồi chạy:

```bash
python docs/so-do/src/ve_so_do.py          # vẽ tất cả
python docs/so-do/src/ve_so_do.py 5 6      # chỉ vẽ Hình 5, Hình 6
```

---

## 11. Hiệu năng trên Raspberry Pi 4

| Mục | Giá trị | Nguồn |
|---|---|---|
| Tốc độ AI tư thế | ≈ 7,8 lần/giây (đặt 8 lần/giây) | Đo trên thiết bị, tháng 11/2026 |
| Tốc độ dò điện thoại | 1 lần/giây | Cấu hình |
| Luồng video | 1280×960, 25 hình/giây, 2,5 Mbit/s | Cấu hình |
| Nhiệt độ CPU có quạt | 58–66 °C | Đo trên thiết bị, tháng 11/2026 |
| Độ ổn định luồng camera | Chạy liên tục 20 phút không gián đoạn sau khi thêm watchdog | Đo trên thiết bị, 29/11/2026 |
| Thời gian tối thiểu từ lúc ngồi sai đến lúc nhắc | ≈ 22,8 s | Tính theo công thức mục 7.4 |
| Thời gian tối thiểu từ lúc cầm điện thoại đến lúc nhắc | ≈ 11,8 s | Tính theo công thức mục 7.4 |

Biện pháp tiết kiệm tài nguyên: AI chạy trên luồng ảnh nhỏ; mã hóa video bằng phần cứng; LiteRT dùng 2 luồng CPU; Piper (cả giọng Việt và giọng Anh) giới hạn 2 luồng để không tranh CPU với AI; các câu nhắc cố định, 103 từ tiếng Anh (từ, nghĩa, câu ví dụ) và 6 truyện đi kèm được đọc sẵn ở nền theo thứ tự đó, tạm dừng khi Lumi đang nói, và lưu đệm.

Chưa đo trên thiết bị (sẽ ghi vào bảng trên khi đo): thời gian đọc sẵn toàn bộ từ vựng và truyện; tốc độ AI tư thế và nhiệt độ CPU khi đồng thời phát video trên màn hình hoặc phát nhạc; dung lượng thẻ nhớ dùng cho bộ đệm giọng đọc và nội dung mẫu.

---

## 12. Xử lý sự cố

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Màn hình không hiện khuôn mặt Lumi | `lamp-brain` chưa chạy xong hoặc lỗi | `journalctl -u lamp-brain -n 50`; chờ 1 phút rồi khởi động lại Pi |
| Trang phụ huynh không mở được | Điện thoại khác mạng Wi-Fi; sai IP | Nối cùng Wi-Fi; xem IP của Pi trên router |
| Video phụ huynh đen | `lamp-camera` đang khởi động lại; cáp camera lỏng | `systemctl status lamp-camera`; kiểm tra cáp CSI |
| Lumi không nghe gọi | Micro chưa nhận; nói quá nhỏ hoặc quá xa | `arecord -l` phải thấy ReSpeaker; nói rõ “Lu mi ơi” trong khoảng 1–2 m |
| Lumi nói nhỏ | Loa chưa cắm chặt; tăng âm thấp | Cắm loa vào jack ReSpeaker; tăng “Âm lượng” trong Cài đặt |
| Giọng Lumi rè | Tăng âm quá cao so với loa nhỏ; bộ đệm còn câu đọc theo cách xử lý cũ | Giảm “Âm lượng” trong Cài đặt vài dB rồi bấm “Nghe thử”; bộ đệm tự làm mới khi đổi cài đặt giọng |
| Hình camera bị ngược hoặc bị soi gương | `hflip`, `vflip` chưa đúng với cách lắp camera | Làm theo mục 9.6 |
| Mục Nghe nhạc / Xem video trống, Lumi nói “mình chưa có … nào” | Chưa tải nội dung mẫu (lỗi mạng khi cài) và phụ huynh chưa tải tệp lên | Chạy lại `install.sh` hoặc `python3 /opt/lamp-ai/scripts/fetch_media.py /opt/lamp-ai/media`; hoặc tải tệp lên ở thẻ Giải trí & học |
| Trò chơi, video, truyện có biểu tượng ổ khóa | Đang trong giờ học (và chưa cho phép), hoặc đã hết giới hạn trong ngày | Kết thúc giờ học; hoặc đổi “Cho xem video, chơi game, nghe truyện trong giờ học” / “Giới hạn … mỗi ngày” trong Cài đặt |
| Mở truyện phải chờ | Truyện chưa được đọc sẵn (lần đầu, hoặc vừa đổi giọng) | Chờ Lumi đọc xong; các lần sau phát ngay |
| Lumi nói “chưa được bật trò chuyện” | Chưa có `ANTHROPIC_API_KEY` | Điền khóa vào `secrets.env`, khởi động lại `lamp-brain` |
| Trò chuyện luôn trả lời “Mình chưa nghe rõ, bạn nói lại nhé.” dù nói rõ | API báo lỗi: tài khoản hết tiền, chạm giới hạn chi tiêu, khóa bị thu hồi | `journalctl -u lamp-brain \| grep "chat failed"`; kiểm tra số dư và giới hạn tại <https://platform.claude.com/spending/billing> |
| Lumi tự trả lời khi không ai gọi | Micro mở vì tiếng ồn, nhạc; hoặc nút nói trên màn hình bị chạm | Xem nhật ký: dòng `wake: '…' (conf …)` là micro nghe câu gọi, dòng `listen: talk button on the screen` là nút trên màn hình. Chỉ “lu mi ơi” với độ tin cậy ≥ 0,8 mới mở micro (mục 7.7); có thể tăng `wake_min_conf` |
| Đèn không theo lệnh | Cáp USB của ESP32 lỏng (hệ thống tự chuyển sang đèn giả lập); trạng thái ước tính bị lệch | Xem nhật ký có dòng `ESP32 lamp connected`; gửi lệnh `assume` qua cổng nối tiếp để khai báo lại trạng thái thật của đèn |
| Nhắc tư thế sai người / nhắc quá nhiều | Chưa ghi nhớ tư thế chuẩn; camera bị dịch chuyển | Nói “Lu mi ơi, ghi nhớ tư thế”; tăng `posture_bad_seconds` |
| Pi nóng, chạy chậm | Quạt không quay | Kiểm tra quạt; `vcgencmd measure_temp` |

---

## 13. Phụ lục

### 13.1. Ký hiệu lưu đồ

| Ký hiệu | Ý nghĩa |
|---|---|
| Hình bầu dục | Bắt đầu, kết thúc |
| Hình chữ nhật | Khối xử lý |
| Hình bình hành | Nhập, xuất dữ liệu |
| Hình thoi | Rẽ nhánh theo điều kiện; Đ: đúng, S: sai |
| Hình chữ nhật có hai vạch đứng | Chương trình con (một dịch vụ chạy riêng) |
| Vòng tròn có chữ | Điểm nối: luồng tiếp tục tại điểm nối cùng tên |
| Khung nét đứt | Nhóm khối, hoặc thành phần tùy chọn |

### 13.2. Ký hiệu trong công thức

| Ký hiệu | Ý nghĩa |
|---|---|
| x | Kết quả của một khung ảnh: 1 = sai tư thế (hoặc đang dùng điện thoại), 0 = đúng |
| v | Giá trị đã làm mượt, từ 0 đến 1 |
| τ | Hằng số thời gian của bộ làm mượt (giây) |
| Δt | Thời gian giữa hai khung ảnh liên tiếp (giây) |
| t₀ | Thời điểm cờ bật (bắt đầu đếm) |
| T_sai | Thời gian ngồi sai cần duy trì trước khi nhắc (`posture_bad_seconds`) |
| d, d₀ | Khoảng cách hai mắt hiện tại, của tư thế chuẩn (đã chia cho chiều rộng ảnh) |
| h, h₀ | Chiều cao đầu hiện tại, của tư thế chuẩn (đã chia cho độ rộng vai) |
| α, α₀ | Góc nghiêng đầu hiện tại, của tư thế chuẩn (độ) |
| β, β₀ | Góc nghiêng vai hiện tại, của tư thế chuẩn (độ) |
| luma | Độ sáng trung bình của ảnh camera, thang 0–255 |

### 13.3. Tài liệu liên quan

| Tài liệu | Nội dung |
|---|---|
| `docs/HUONG-DAN-SU-DUNG.md` | Hướng dẫn sử dụng cho phụ huynh và học sinh |
| `docs/KE-HOACH-KIEM-THU.md` | Kế hoạch kiểm thử, phiếu ghi số liệu, công thức tính chỉ số |
| `docs/phu-luc/PHU-LUC-3-BAO-CAO.md` | Báo cáo kết quả nghiên cứu (Phụ lục 3) |
| `docs/phu-luc/PHU-LUC-4-TOM-TAT.md` | Báo cáo tóm tắt (Phụ lục 4) |
| `docs/phu-luc/PHU-LUC-6-NHAT-KY.md` | Nhật ký hoạt động nghiên cứu (Phụ lục 6) |
| `docs/phu-luc/PHU-LUC-7-KHAI-BAO-AI.md` | Phiếu khai báo sử dụng công nghệ số, AI (Phụ lục 7) |
| `esp32/README.md` | Đấu nối và nạp firmware ESP32 |
| `3d/README.md` | Mô hình 3D đế đèn: dựng, kiểm tra, in |
| `README.md` | Giới thiệu dự án |

### 13.4. Tài liệu tham khảo kỹ thuật

1. Google. *MoveNet: Ultra fast and accurate pose detection model*. TensorFlow Hub / TensorFlow Blog, 2021.
2. M. Tan, R. Pang, Q. V. Le. *EfficientDet: Scalable and Efficient Object Detection*. CVPR 2020.
3. T.-Y. Lin và cộng sự. *Microsoft COCO: Common Objects in Context*. ECCV 2014.
4. Alpha Cephei. *Vosk Speech Recognition Toolkit*, mô hình `vosk-model-small-vn-0.4`.
5. Rhasspy. *Piper: A fast, local neural text to speech system*, giọng `vi_VN-vais1000-medium`.
6. Raspberry Pi Ltd. *Picamera2 Library* và *Raspberry Pi Camera Documentation*.
7. Anthropic. *Claude API Documentation* (Messages API, tool use, prompt caching).
8. MediaMTX (bluenviron). *Ready-to-use RTSP / WebRTC media server*, phiên bản 1.9.3.
9. Rhasspy. *Piper voices*, giọng tiếng Anh `en_US-lessac-medium`.
10. Twitter/X và cộng đồng. *Twemoji* 15.1 (jdecked/twemoji), giấy phép CC BY 4.0: hình minh họa từ vựng và biểu tượng.
11. *Be Vietnam Pro*, phông chữ giấy phép SIL Open Font License 1.1.
12. Nội dung nhạc, sách nói, video mẫu: tác giả, giấy phép và trang nguồn của từng tệp ghi trong `pi/media/downloads.json`.
