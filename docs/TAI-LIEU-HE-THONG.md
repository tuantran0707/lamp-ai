# Tài liệu hệ thống đèn học thông minh LUMI LAMPS 2.0

Tài liệu mô tả toàn bộ thiết bị: phần cứng, phần mềm, giao thức truyền dữ liệu, giải thuật, cách cài đặt, vận hành và bảo trì. Nội dung được lập theo mã nguồn (nhánh `main`) và cấu hình thiết bị ngày 29/11/2026. Mọi con số về ngưỡng và thời gian trong tài liệu lấy từ tệp cấu hình `pi/config/lamp-ai.toml` và mã nguồn; số liệu đo thực tế được ghi rõ ngày đo.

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

LUMI LAMPS 2.0 là đèn học có “người bạn” tên **Lumi**. Camera nhìn tư thế ngồi của học sinh, Lumi nhắc bằng giọng nói tiếng Việt khi ngồi sai lâu, khi dùng điện thoại trong giờ học, khi học quá lâu cần nghỉ, và tự tăng sáng đèn khi bàn học tối. Học sinh có thể nói chuyện với Lumi; phụ huynh xem thống kê và video trực tiếp trên trang web trong mạng nhà.

| Chức năng | Mô tả ngắn | Nguồn dữ liệu |
|---|---|---|
| Nhắc tư thế | Ngồi quá gần, cúi đầu, nghiêng đầu, lệch vai, chống cằm kéo dài ≥ 20 s | Camera, mô hình MoveNet |
| Nhắc điện thoại | Cầm điện thoại trên tay hoặc giơ gần mặt ≥ 10 s trong giờ học | Camera, mô hình EfficientDet-Lite0 |
| Quản lý giờ học | Đếm thời gian học, nhắc nghỉ sau 45 phút, khen khi ngồi đúng 15 phút, chào khi quay lại bàn | Camera (có mặt / vắng mặt) |
| Tự chỉnh ánh sáng | Bàn tối kéo dài ≥ 20 s thì tăng sáng đèn (ít nhất 70%) | Độ sáng trung bình của ảnh camera |
| Điều khiển bằng giọng nói | “Lu mi ơi, bật đèn”, “Đèn ơi, bắt đầu học”… (13 nhóm lệnh, không cần Internet) | Micro ReSpeaker Lite, Vosk |
| Trò chuyện | Hỏi đáp, động viên, ghi nhớ sở thích của bé (tùy chọn, cần Internet và khóa API) | Claude (Anthropic) |
| Khuôn mặt Lumi | 8 biểu cảm trên màn hình 5 inch, phụ đề lời nói | Trình duyệt Electron |
| Trang phụ huynh | Thống kê 7 ngày, nhật ký, video trực tiếp (cần đăng nhập), hồ sơ, cài đặt ngưỡng | Máy chủ web trên Pi |

Thành phần chính:

- **Raspberry Pi 4** chạy toàn bộ phần mềm: AI hình ảnh, bộ luật nhắc nhở, giọng nói, máy chủ web.
- **Camera Pi v2** (cảm biến IMX219) nối cổng CSI.
- **ReSpeaker Lite** (2 micro, USB) thu tiếng; **2 loa 40 mm** hai bên màn hình nối vào cổng loa của ReSpeaker.
- **Màn hình cảm ứng 5 inch** (HDMI + USB) hiển thị khuôn mặt Lumi.
- **ESP32** điều khiển **đèn Sunhouse APE-01LED** (12 V) qua mạch opto PC817 “chạm hộ” vùng cảm ứng của đèn; đọc **điểm chạm TTP223** trên nóc đế; bật **LED báo “bố mẹ đang xem”**.
- **Quạt 5 V** tản nhiệt cho Raspberry Pi.
- **Nguồn**: một adapter 12 V cắm vào jack sau đế; mạch hạ áp 12 V → 5 V cấp cho Raspberry Pi.
- **Đế in 3D** bằng nhựa PETG trắng chứa toàn bộ linh kiện, giữ lại cổ ngỗng và chao đèn Sunhouse, có 2 ống cắm bút (mục 3.7).

Nguyên tắc quyền riêng tư:

1. Ảnh camera được phân tích ngay trên Pi. Bộ phận AI chỉ gửi cho bộ não **toạ độ điểm mốc, khung điện thoại, độ sáng**, không gửi ảnh.
2. Không ghi hình. Video chỉ được phát trực tiếp cho **phụ huynh đã đăng nhập** trong mạng nhà; khi có người xem, màn hình hiện “Bố mẹ đang xem” và LED trên ESP32 sáng.
3. Hồ sơ, ghi nhớ, nhật ký và thống kê lưu trên thẻ nhớ của Pi (`/var/lib/lamp-ai`).
4. Chức năng trò chuyện (Claude) và giọng đọc Azure là **tùy chọn**: khi bật, câu chữ của cuộc trò chuyện được gửi qua Internet tới nhà cung cấp; khi tắt, mọi chức năng khác vẫn chạy không cần Internet.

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
| Khối thu hình | Camera Pi v2 (IMX219, 8 MP) | Ảnh 1280×720 cho video, ảnh 384×216 cho AI |
| Khối âm thanh | ReSpeaker Lite (2 micro, USB), 2 loa 40 mm 3 W | Thu giọng nói, phát giọng Lumi |
| Khối hiển thị | Màn hình cảm ứng 5 inch 800×480 (HDMI + USB) | Khuôn mặt Lumi, phụ đề, trạng thái |
| Khối điều khiển đèn | ESP32, opto PC817 (hoặc MOSFET), điểm chạm TTP223, đèn Sunhouse APE-01LED | Bật/tắt, đổi màu, đổi độ sáng; nhận chạm tay trên đế; LED báo có người xem |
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
| Truy cập | SSH trong mạng nhà; trang phụ huynh `http://<IP-của-Pi>:8080/parent/` |

### 3.2. Camera

| Mục | Giá trị |
|---|---|
| Loại | Camera Pi v2, cảm biến Sony IMX219 |
| Vùng đọc cảm biến | 1640×1232 (gộp điểm ảnh, giữ trọn góc nhìn) |
| Luồng chính | 1280×720, 25 hình/giây, mã hóa H.264 phần cứng, 2,5 Mbit/s, khung khóa mỗi 2 s |
| Luồng phụ (cho AI) | 384×216, cùng tỉ lệ 16:9, định dạng YUV420 |
| Vị trí đặt | Sau mép trên mặt trước của đế, chỉ lộ lỗ ống kính; ống kính cao 127,5 mm so với mặt bàn, nhìn thẳng về phía học sinh (mục 3.7). Camera lắp ngược (ổ cáp hướng lên) nên đặt `hflip = true`, `vflip = true` trong mục `[camera]` của cấu hình |

### 3.3. Âm thanh

| Mục | Giá trị |
|---|---|
| Micro | ReSpeaker Lite (Seeed Studio), 2 micro, cổng USB |
| Loa | 2 loa tròn 40 mm, 3 W ở hai đầu đế, hai bên màn hình, sau lưới loa; nối vào cổng loa của ReSpeaker Lite |
| Tần số lấy mẫu | 16 kHz, khung 30 ms |
| Âm lượng | ReSpeaker Lite không có núm vặn; phần mềm tăng âm 12 dB (đổi được trong trang phụ huynh, tối đa 18 dB) |
| Chế độ | Bán song công: khi Lumi đang nói thì không nghe (tránh tự nghe giọng mình). Có thể bật `hardware_aec = true` để dùng khử tiếng vọng của ReSpeaker |

### 3.4. Màn hình

Màn hình cảm ứng điện dung 5 inch LCDwiki MPI5001 (5inch HDMI Display-B), độ phân giải 800×480, nối HDMI (hình) và micro USB (cảm ứng). Màn hình bắt 4 vít M2.5 phía sau cửa sổ mặt trước nghiêng 18° của đế; đầu HDMI và micro USB ở cạnh phải dùng loại bẻ góc 90°. Ứng dụng Electron mở trang `/screen/?kiosk=1` toàn màn hình.

### 3.5. Khối điều khiển đèn

Đèn dùng là đèn bàn **Sunhouse APE-01LED**: chạm nhẹ để đổi màu ánh sáng (vàng → trung tính → trắng), chạm giữ để tăng/giảm độ sáng, nguồn adapter 12 V. Firmware ESP32 có hai phương án, chọn trong `esp32/lamp_controller/config.h`:

| Phương án | Cách làm | Ưu điểm | Nhược điểm |
|---|---|---|---|
| **B – Chạm hộ** (`DRIVER_TOUCHSIM`, mặc định) | Mô-đun opto PC817 (3–5 V) nối song song với lò xo/miếng đồng cảm ứng của đèn; ESP32 đóng mạch trong 150 ms (chạm) hoặc lâu hơn (giữ) | Không sửa mạch đèn, giữ nguyên bảo hành | Pi chỉ **ước tính** trạng thái đèn (không đọc được trạng thái thật); cần đo thời gian tăng sáng của đèn |
| **A – Điều khiển trực tiếp** (`DRIVER_PWM`) | Thay mạch đèn: 2 MOSFET mức logic (AO3400 / IRLZ44N) điều khiển dải LED ấm và dải LED lạnh bằng PWM 20 kHz | Biết chính xác độ sáng, đổi màu mượt | Phải mở đèn, hàn mạch |

Chân ESP32:

| Chân | Phương án | Nối tới |
|---|---|---|
| GPIO27 | B | Ngõ vào mô-đun PC817 |
| GPIO2 | A, B | LED báo “bố mẹ đang xem” (LED trên bo) |
| GPIO25, GPIO26 | A | Cực G của MOSFET dải LED ấm, dải LED lạnh |
| GPIO4 (T0) | A | Lò xo cảm ứng (đọc chạm tay của người dùng) |
| GPIO32 | B | Chân OUT của mô-đun chạm TTP223 dưới lõm chạm trên nóc đế (VCC 3,3 V, GND) |

Thông số thời gian của phương án B: chạm 150 ms, nhả 350 ms, đèn bắt đầu tăng sáng sau khi giữ 500 ms, đi từ tối nhất đến sáng nhất mất 3000 ms.

Trong đế in 3D, bo mạch gốc của đèn nằm bên trong đế, nên đầu ra PC817 nối thẳng vào lò xo cảm ứng trên bo (biến thể 1 trong `config.h`, dùng được vì đèn chạy 12 V). Người dùng chạm vào **điểm chạm trên nóc đế** (mô-đun TTP223, `PIN_PAD` = GPIO32): khi hàng đợi lệnh đang rảnh, ESP32 đóng PC817 suốt lúc ngón tay chạm, nên đèn phản ứng như được chạm trực tiếp; khi nhả tay, ESP32 cập nhật trạng thái ước tính theo đúng quy tắc của đèn (chạm ngắn: màu kế tiếp; giữ: đổi độ sáng) và gửi trạng thái với `src = touch` cho Pi. Nhờ vậy chạm tay không làm lệch trạng thái ước tính.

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
| MediaMTX → trình duyệt phụ huynh | WebRTC (WHEP qua `/api/parent/whep`, cổng 8889, UDP 8189) | Video trực tiếp, cần tài khoản phụ huynh |
| Bộ não ↔ màn hình, trang phụ huynh | HTTP + WebSocket `/ws`, cổng 8080 | Trạng thái, biểu cảm, phụ đề, thống kê, lệnh |
| Bộ não → Internet (tùy chọn) | HTTPS | Claude API (trò chuyện), Azure Speech (giọng đọc, nhận dạng) |

**Giao thức Pi ↔ ESP32.** Mỗi thông điệp là một dòng JSON kết thúc bằng ký tự xuống dòng:

| Hướng | Thông điệp | Ý nghĩa |
|---|---|---|
| Pi → ESP32 | `{"cmd":"ping"}` | Kiểm tra kết nối; ESP32 trả `{"evt":"pong"}` |
| Pi → ESP32 | `{"cmd":"get"}` | Hỏi trạng thái đèn |
| Pi → ESP32 | `{"cmd":"set","power":true,"brightness":70,"mode":"warm"}` | Đặt trạng thái (có thể chỉ gửi một trường) |
| Pi → ESP32 | `{"cmd":"indicator","watching":true}` | Bật/tắt LED “bố mẹ đang xem” |
| Pi → ESP32 | `{"cmd":"press",...}`, `{"cmd":"assume",...}` | Cân chỉnh phương án B: chạm thử, khai báo trạng thái thật của đèn |
| ESP32 → Pi | `{"evt":"hello",...}` | ESP32 vừa khởi động |
| ESP32 → Pi | `{"evt":"state","power":…,"brightness":…,"mode":…,"estimated":true}` | Trạng thái đèn (`estimated` = ước tính, ở phương án B) |

---

## 5. Ngôn ngữ và phần mềm sử dụng

### 5.1. Trên Raspberry Pi (Python 3)

| Thư viện | Dùng để |
|---|---|
| `asyncio`, `aiohttp` | Chạy nhiều việc cùng lúc; máy chủ web, WebSocket |
| `picamera2` | Đọc camera, mã hóa H.264 phần cứng |
| `numpy` | Xử lý ảnh (đổi YUV → RGB, thu nhỏ) |
| `ai-edge-litert` (LiteRT, trước đây là TensorFlow Lite) | Chạy mô hình MoveNet và EfficientDet-Lite0 |
| `vosk` | Nhận dạng giọng nói tiếng Việt không cần Internet |
| `piper-tts` | Đọc tiếng Việt bằng giọng mạng nơ-ron, không cần Internet |
| `anthropic` | Gọi Claude API (tùy chọn) |
| `pyserial` | Giao tiếp ESP32 qua USB |
| `pytest` | Kiểm thử tự động (16 bài kiểm thử) |

### 5.2. Giao diện

- **HTML, CSS, JavaScript** thuần (không dùng framework) cho màn hình Lumi (`pi/web/screen`) và trang phụ huynh (`pi/web/parent`).
- **Electron** mở màn hình Lumi toàn màn hình trên màn hình 5 inch.

### 5.3. Firmware ESP32

C++ trên nền Arduino (`esp32/lamp_controller/lamp_controller.ino`, `config.h`), nạp bằng Arduino IDE với gói ESP32 của Espressif.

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
| EfficientDet-Lite0 (int8, bộ dữ liệu COCO) | Phát hiện vật thể; chỉ giữ lớp “cell phone” | Ảnh 320×320 | Pi, 1 lần/giây |
| Vosk `vosk-model-small-vn-0.4` | Nhận dạng tiếng Việt: từ đánh thức, lệnh, câu nói | Âm thanh 16 kHz | Pi |
| Piper `vi_VN-vais1000-medium` | Đọc tiếng Việt | Văn bản | Pi |
| Claude (mặc định `claude-opus-5-5`) | Trò chuyện, ghi nhớ | Văn bản | Máy chủ Anthropic (tùy chọn) |
| Azure Speech `vi-VN-HoaiMyNeural` | Giọng đọc, nhận dạng chất lượng cao | Văn bản / âm thanh | Máy chủ Microsoft (tùy chọn) |

### 5.6. Tài nguyên bên ngoài

- Khóa `ANTHROPIC_API_KEY` (trò chuyện) và `AZURE_SPEECH_KEY` (giọng Azure) đặt trong `/etc/lamp-ai/secrets.env`. Không có khóa thì hai chức năng này tự tắt.
- WebRTC dùng máy chủ STUN `stun.l.google.com` để tìm đường kết nối; yêu cầu STUN không chứa hình ảnh.

---

## 6. Phần mềm trên Raspberry Pi

### 6.1. Cấu trúc mã nguồn

```
lamp-ai/
├── pi/
│   ├── lamp_ai/
│   │   ├── camera_service.py   # dịch vụ lamp-camera: camera, H.264 → ffmpeg → RTSP, watchdog
│   │   ├── vision.py           # MoveNet + EfficientDet trên luồng phụ, gửi kết quả cho bộ não
│   │   ├── posture.py          # tính đặc trưng tư thế, so với tư thế chuẩn, phát hiện dùng điện thoại
│   │   ├── rules.py            # bộ luật: làm mượt, đếm thời gian, chống nhắc dồn, thống kê
│   │   ├── brain.py            # điều phối: sự kiện → lời nói, biểu cảm, đèn; khởi động web
│   │   ├── voice.py            # từ đánh thức, nghe câu nói, phát hiện im lặng
│   │   ├── speech.py           # chuyển giọng nói ↔ chữ (Vosk, Azure, Piper, espeak), phát âm thanh
│   │   ├── commands.py         # 13 nhóm lệnh nói ngắn
│   │   ├── phrases.py          # các câu nhắc, câu khen của Lumi
│   │   ├── llm.py              # trò chuyện với Claude, công cụ, ghi nhớ
│   │   ├── lamp.py             # cầu nối ESP32 qua USB serial, chế độ giả lập
│   │   ├── store.py            # lưu hồ sơ, ghi nhớ, nhật ký, thống kê
│   │   ├── web.py              # máy chủ web, WebSocket, API phụ huynh, đăng nhập
│   │   └── config.py           # đọc cấu hình TOML
│   ├── web/screen/             # khuôn mặt Lumi (face.js), phụ đề
│   ├── web/parent/             # trang phụ huynh, trang đăng nhập
│   ├── electron/               # mở màn hình 5 inch toàn màn hình
│   ├── hooks/viewer_hook.py    # MediaMTX gọi khi có người bắt đầu / thôi xem video
│   ├── config/                 # lamp-ai.toml, mediamtx.yml, secrets.env.example
│   ├── systemd/                # 3 tệp dịch vụ
│   ├── tests/                  # kiểm thử tự động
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

1. **lamp-camera** chỉ lo hình ảnh. Camera cho ra hai luồng: luồng lớn (1280×720) được nén thành video để bố mẹ xem; luồng nhỏ (384×216) đưa vào AI. AI chỉ báo lại các **con số** (toạ độ điểm mốc), không gửi ảnh.
2. **lamp-brain** là bộ não. Bộ luật nhắc nhở nhận các con số đó và quyết định khi nào cần nhắc. Bộ điều phối biến quyết định thành lời nói, biểu cảm và lệnh đèn.
3. **MediaMTX** là “trạm phát” video: nhận video từ lamp-camera và phát cho trình duyệt của bố mẹ, chỉ khi bố mẹ đã đăng nhập.
4. Màn hình Lumi và trang phụ huynh đều là **trang web**, nhận dữ liệu từ bộ não qua WebSocket (một đường nối luôn mở, dữ liệu đến ngay không cần tải lại trang).

**Liên hệ Tin học.** Tách thành nhiều chương trình nhỏ giúp lỗi ở một chỗ không làm hỏng cả hệ thống: nếu camera bị treo, lamp-camera tự khởi động lại (Hình 11) còn Lumi vẫn nghe và nói bình thường.

**Thử trả lời.** Vì sao AI chạy trên luồng ảnh nhỏ 384×216 chứ không chạy trên ảnh 1280×720?

<details><summary>Xem đáp án</summary>Ảnh nhỏ có ít điểm ảnh hơn khoảng 11 lần, nên Pi xử lý nhanh hơn nhiều. Mô hình MoveNet chỉ cần ảnh 192×192, nên ảnh lớn không làm kết quả tốt hơn mà chỉ tốn thời gian.</details>
<!-- /giai-thich -->

### 6.3. Dữ liệu lưu trên Pi

| Tệp trong `/var/lib/lamp-ai` | Nội dung |
|---|---|
| `profile.json` | Hồ sơ của bé (tên gọi, lớp, sở thích) do phụ huynh nhập |
| `persona.md` | Tính cách, cách nói chuyện của Lumi |
| `memories.json` | Ghi nhớ Lumi rút ra sau mỗi cuộc trò chuyện; phụ huynh xem, thêm, xóa được |
| `settings.json` | Tư thế chuẩn đã ghi nhớ, ngưỡng nhắc nhở, cài đặt giọng nói |
| `logs/events-NGÀY.jsonl` | Nhật ký sự kiện (nhắc nhở, rời bàn, quay lại…) |
| `logs/chat-NGÀY.jsonl` | Nhật ký trò chuyện |
| `stats/NGÀY.json` | Thống kê ngày: phút học, phút dùng điện thoại, số lần nhắc theo loại, số lần khen |
| `tts_cache/` | Các câu nhắc đã đọc sẵn bằng Piper |

### 6.4. Màn hình Lumi

Khuôn mặt vẽ bằng JavaScript (`face.js`) với 8 biểu cảm: bình thường, đang nói, vui, lắng nghe, suy nghĩ, lo lắng, buồn ngủ, ngạc nhiên. Bên dưới là phụ đề lời Lumi nói. Góc màn hình hiện “Bố mẹ đang xem” khi có người xem video.

Các nút chạm trên màn hình: bật/tắt đèn, giảm/tăng sáng, chọn màu ánh sáng, bắt đầu/kết thúc giờ học, nút **nói** (thay cho gọi “Lu mi ơi”), bàn phím để gõ câu hỏi. Chạm vào khuôn mặt khi Lumi đang nói để dừng.

### 6.5. Trang phụ huynh

Mở `http://<IP-của-Pi>:8080/parent/`, đăng nhập bằng tài khoản `parent` và mật khẩu `PARENT_PASSWORD`.

| Thẻ | Nội dung |
|---|---|
| Tổng quan | Camera trực tiếp, “Lumi đang thấy” (có mặt, tư thế, điện thoại), điều khiển đèn, nhắn cho con (Lumi đọc to), hoạt động hôm nay, tình trạng thiết bị |
| Thống kê | Thời gian học 7 ngày gần nhất, chi tiết theo ngày |
| Trò chuyện | Nhật ký trò chuyện, thử trò chuyện với Lumi (mặc định không phát ra loa) |
| Hồ sơ của con | Hồ sơ, ghi nhớ của Lumi, tính cách Lumi (nâng cao) |
| Cài đặt | Giọng nói và âm thanh, ngưỡng nhắc nhở |

---

## 7. Giải thuật

### 7.1. Vòng lặp AI hình ảnh

![Hình 3. Lưu đồ vòng lặp AI hình ảnh](so-do/hinh-3-luu-do-ai-hinh-anh.png)

*Hình 3. Lưu đồ vòng lặp AI hình ảnh (`vision.py`)*

<!-- giai-thich:vision -->
**Giải thích cho học sinh.** Mỗi giây, vòng lặp chạy khoảng 8 lần:

1. Lấy một khung ảnh nhỏ, tính **độ sáng trung bình** (để biết bàn có tối không).
2. Thu nhỏ ảnh về 192×192 (giữ tỉ lệ, phần thừa tô đen) rồi đưa vào **MoveNet**. MoveNet trả về 17 điểm mốc, mỗi điểm có toạ độ x, y và **độ tin cậy** từ 0 đến 1.
3. Mỗi giây một lần, chạy thêm **EfficientDet** để tìm điện thoại. Chỉ giữ khung có điểm ≥ 0,40.
4. Gửi các con số cho bộ não, rồi chờ cho đủ 1/8 giây.

**Liên hệ Toán.** Toạ độ điểm mốc được chuẩn hoá về khoảng 0..1 (chia cho chiều rộng, chiều cao ảnh), nên kết quả không phụ thuộc kích thước ảnh.

**Thử trả lời.** Vì sao tìm điện thoại chỉ 1 lần/giây mà tìm tư thế 8 lần/giây?

<details><summary>Xem đáp án</summary>Mô hình tìm vật thể nặng hơn MoveNet nhiều. Người cầm điện thoại thường cầm nhiều giây, nên kiểm tra mỗi giây một lần là đủ, và Pi còn sức cho các việc khác.</details>
<!-- /giai-thich -->

### 7.2. Đặc trưng tư thế

Từ 17 điểm mốc (chỉ dùng điểm có độ tin cậy ≥ 0,3), `posture.py` tính:

| Đặc trưng | Công thức | Dùng để phát hiện |
|---|---|---|
| Có người | Ít nhất 3 trong 5 điểm (mũi, 2 mắt, 2 vai) nhìn thấy | Có mặt / vắng mặt |
| Khoảng cách mắt `d` | Khoảng cách hai mắt ÷ chiều rộng ảnh | Ngồi quá gần (mặt to ra) |
| Chiều cao đầu `h` | (y trung điểm hai vai − y mũi) ÷ độ rộng vai | Cúi đầu (mũi hạ xuống gần vai) |
| Góc nghiêng đầu `α` | Góc của đường nối hai mắt so với phương ngang | Nghiêng đầu |
| Góc nghiêng vai `β` | Góc của đường nối hai vai so với phương ngang | Lệch vai |
| Tay gần mặt | Cổ tay cách mũi < 2,2 × khoảng cách hai mắt | Chống cằm |

So với **tư thế chuẩn** (đã ghi nhớ, ký hiệu chỉ số 0):

| Loại tư thế sai | Điều kiện |
|---|---|
| Quá gần | `d > 1,30 · d₀` |
| Cúi đầu | `h < 0,60 · h₀` |
| Nghiêng đầu | `|α − α₀| > 15°` |
| Lệch vai | `|β − β₀| > 10°` |
| Chống cằm | Tay gần mặt |

Khi chưa ghi nhớ tư thế chuẩn, hệ thống chỉ báo các trường hợp rõ ràng: `|α| > 23°` hoặc `|β| > 15°`, và chống cằm.

**Lưu ý.** Camera đặt phía trước nên **không đo trực tiếp độ cong lưng (gù lưng)**. Gù lưng thường đi kèm cúi đầu và ngồi sát bàn, nên được phát hiện gián tiếp qua hai đặc trưng “cúi đầu” và “quá gần”.

### 7.3. Ghi nhớ tư thế chuẩn

![Hình 4. Lưu đồ ghi nhớ tư thế chuẩn](so-do/hinh-4-luu-do-ghi-nho-tu-the-chuan.png)

*Hình 4. Lưu đồ ghi nhớ tư thế chuẩn*

<!-- giai-thich:calibrate -->
**Giải thích cho học sinh.** Mỗi bạn có dáng ngồi, chiều cao và khoảng cách tới camera khác nhau, nên Lumi phải “học” dáng ngồi đúng của chính bạn. Khi bắt đầu học (hoặc khi nói “ghi nhớ tư thế”), Lumi nhờ bạn ngồi thẳng trong 5 giây và thu khoảng 40 mẫu. Với mỗi đặc trưng, Lumi lấy **trung vị** của các mẫu làm tư thế chuẩn. Nếu không đủ mẫu (ví dụ bạn chưa ngồi vào bàn), Lumi báo “mình chưa nhìn rõ bạn” và dùng tạm ngưỡng chung.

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
| Tư thế sai | 3 s | 2,75 s | 20 s | ≈ 22,8 s |
| Dùng điện thoại | 2 s | 1,83 s | 10 s | ≈ 11,8 s |
| Có mặt | 1,5 s | 1,37 s | – | – |
| Bàn tối | 4 s | 3,67 s | 20 s | ≈ 23,7 s |

**Chống nhắc dồn.** Hai lần nhắc bất kỳ cách nhau ít nhất 60 s; cùng một loại tư thế cách nhau ít nhất 300 s; điện thoại 180 s. Nhắc điện thoại được ưu tiên trước nhắc tư thế.

<!-- giai-thich:posture -->
**Giải thích cho học sinh.** Lumi không nhắc ngay khi thấy bạn nghiêng đầu một chút, vì như vậy rất phiền. Lumi làm ba bước:

1. **Làm mượt**: chỉ khi bạn ngồi sai khoảng 3 giây liền thì cờ “sai tư thế” mới bật. Ngồi sai 1 giây rồi ngồi lại ngay thì v chỉ lên đến 1 − e^(−1/3) ≈ 0,28, chưa tới 0,6.
2. **Đếm thời gian**: từ lúc cờ bật, nếu bạn vẫn ngồi sai thêm 20 giây thì mới nhắc. Ngồi đúng lại thì bộ đếm về 0.
3. **Không nhắc dồn**: đã nhắc rồi thì ít nhất 1 phút sau mới nhắc tiếp, và cùng một lỗi thì 5 phút sau mới nhắc lại.

**Liên hệ Vật lý.** Công thức làm mượt giống hệt cách **tụ điện nạp điện** qua điện trở: điện áp tụ tăng theo 1 − e^(−t/RC). Hằng số thời gian τ đóng vai trò RC: τ càng lớn, cờ bật càng chậm nhưng càng ít báo nhầm.

**Thử trả lời.** Nếu đổi τ của tư thế từ 3 s thành 6 s thì sau bao lâu cờ bật? Lumi sẽ nhắc nhanh hơn hay chậm hơn?

<details><summary>Xem đáp án</summary>t_bật = 6 × ln 2,5 ≈ 5,5 s. Lumi nhắc chậm hơn khoảng 2,75 s, đổi lại ít bị báo nhầm khi bạn chỉ cử động thoáng qua.</details>
<!-- /giai-thich -->

### 7.5. Phát hiện sử dụng điện thoại

![Hình 6. Lưu đồ phát hiện sử dụng điện thoại](so-do/hinh-6-luu-do-phat-hien-dien-thoai.png)

*Hình 6. Lưu đồ phát hiện sử dụng điện thoại*

Một khung điện thoại được coi là **đang dùng** khi:

- tâm khung cách một cổ tay không quá `0,6 × cạnh dài của khung + 4% chiều rộng ảnh` (điện thoại trên tay), hoặc
- tâm khung cách mũi không quá `4 × khoảng cách hai mắt` (giơ điện thoại lên gần mặt).

Điện thoại để trên bàn, xa tay và mặt, **không** bị tính là đang dùng. Kết quả dò điện thoại cũ hơn 3 s bị bỏ qua.

<!-- giai-thich:phone -->
**Giải thích cho học sinh.** AI tìm vật thể chỉ biết “trong ảnh có cái điện thoại”, không biết bạn có đang dùng nó không. Lumi kết hợp thêm vị trí **cổ tay** và **mũi** từ MoveNet: điện thoại phải nằm trong tay hoặc gần mặt mới tính. Sau đó vẫn làm mượt và đếm 10 giây như với tư thế.

**Liên hệ Toán.** Khoảng cách giữa hai điểm (x₁, y₁) và (x₂, y₂) là √((x₁ − x₂)² + (y₁ − y₂)²), chính là định lý Pythago.

**Thử trả lời.** Vì sao ngưỡng “gần mặt” lại tính theo khoảng cách hai mắt chứ không dùng một số điểm ảnh cố định?

<details><summary>Xem đáp án</summary>Ngồi gần camera thì mặt to, ngồi xa thì mặt nhỏ. Khoảng cách hai mắt thay đổi theo đúng tỉ lệ đó, nên ngưỡng tự co giãn, đúng ở mọi khoảng cách.</details>
<!-- /giai-thich -->

### 7.6. Quản lý phiên học

![Hình 7. Lưu đồ quản lý phiên học](so-do/hinh-7-luu-do-quan-ly-phien-hoc.png)

*Hình 7. Lưu đồ quản lý phiên học (có mặt, nghỉ giải lao, khen, ánh sáng)*

| Sự kiện | Điều kiện | Lumi làm gì |
|---|---|---|
| Rời bàn | Đang học, vắng ≥ 60 s | Ghi nhật ký, biểu cảm buồn ngủ |
| Quay lại | Đang học, đã báo rời bàn, nay có mặt | Chào mừng quay lại |
| Chào | Không trong giờ học, vắng ≥ 10 phút rồi xuất hiện | Chào bé |
| Đặt lại thời gian học liên tục | Vắng ≥ 3 phút (đã nghỉ thật) | Bộ đếm nghỉ giải lao về 0 |
| Nghỉ giải lao | Học liên tục ≥ 45 phút; nhắc lại mỗi 10 phút | Nhắc đứng dậy nghỉ |
| Khen | Ngồi đúng, không dùng điện thoại liên tục ≥ 15 phút; cách lần khen trước ≥ 20 phút | Khen ngợi |
| Bàn tối | Có mặt, độ sáng ảnh < 50 (thang 0–255) kéo dài ≥ 20 s; cách lần trước ≥ 10 phút | Tăng sáng đèn lên max(độ sáng hiện tại + 25, 70)%, tối đa 100% |

<!-- giai-thich:session -->
**Giải thích cho học sinh.** Lumi không chỉ nhắc lỗi mà còn **khen** khi bạn ngồi đúng lâu và **nhắc nghỉ** để mắt và lưng được thư giãn. Nếu bạn rời bàn hơn 3 phút, Lumi hiểu là bạn đã nghỉ thật và bắt đầu đếm lại từ đầu.

**Liên hệ Sinh học.** Ngồi nhìn gần liên tục làm mắt điều tiết lâu, dễ mỏi và tăng nguy cơ cận thị. Đứng dậy, nhìn xa sau mỗi 45 phút giúp mắt và cột sống nghỉ ngơi.

**Thử trả lời.** Bạn học 30 phút, đi uống nước 2 phút, rồi học tiếp 20 phút. Lumi có nhắc nghỉ giải lao không?

<details><summary>Xem đáp án</summary>Có. Vắng 2 phút chưa đủ 3 phút nên thời gian học liên tục không bị đặt lại. Thời gian học chỉ cộng khi có mặt: 30 + 20 = 50 phút ≥ 45 phút, nên Lumi nhắc nghỉ (khi đạt mốc 45 phút).</details>
<!-- /giai-thich -->

### 7.7. Xử lý giọng nói

![Hình 8. Lưu đồ xử lý giọng nói](so-do/hinh-8-luu-do-xu-ly-giong-noi.png)

*Hình 8. Lưu đồ xử lý giọng nói (`voice.py`)*

Ở trạng thái **chờ**, Vosk chỉ nhận dạng một danh sách nhỏ gồm từ đánh thức (“lu mi ơi”, “đèn ơi”) và các lệnh, nên nhẹ và ít nhận nhầm. Khi nghe từ đánh thức với độ tin cậy ≥ 0,6, Lumi phát tiếng bíp và chuyển sang **nghe**. Câu nói kết thúc khi im lặng 0,9 s sau khi nói, khi nói quá 12 s, hoặc khi 6 s không nói gì. “Im lặng” được xác định bằng năng lượng âm thanh: có tiếng khi năng lượng > max(3 × nhiễu nền, 400).

Lệnh nói ngắn (không cần Internet, độ tin cậy ≥ 0,75):

| Nhóm | Câu nói | Tác dụng |
|---|---|---|
| 1 | bật đèn, mở đèn | Bật đèn |
| 2 | tắt đèn | Tắt đèn |
| 3 | tăng sáng, sáng hơn, sáng lên, tăng độ sáng | +20% |
| 4 | giảm sáng, tối hơn, tối lại, giảm độ sáng | −20% |
| 5 | sáng nhất, sáng tối đa | 100% |
| 6 | ánh sáng vàng, đèn vàng | Ánh sáng ấm |
| 7 | ánh sáng trắng, đèn trắng | Ánh sáng lạnh |
| 8 | ánh sáng trung tính, đèn trung tính | Ánh sáng trung tính |
| 9 | bắt đầu học, vào học | Bắt đầu giờ học (kèm ghi nhớ tư thế) |
| 10 | kết thúc học, nghỉ học, học xong rồi | Kết thúc giờ học |
| 11 | mấy giờ rồi | Đọc giờ |
| 12 | dừng lại, im lặng | Ngừng nói |
| 13 | ghi nhớ tư thế | Ghi nhớ tư thế chuẩn |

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

- **Lời nhắc hệ thống** gồm tính cách Lumi (`persona.md`), hồ sơ của bé và các ghi nhớ; phần này được **lưu đệm (prompt caching)** để giảm chi phí. Bối cảnh thay đổi theo lượt (giờ hiện tại, số phút đã học, trạng thái đèn) đặt sau phần lưu đệm.
- **Công cụ** Claude được phép gọi: `set_lamp` (bật/tắt, độ sáng, màu), `set_study_mode` (bắt đầu/kết thúc giờ học), `get_study_stats` (thống kê hôm nay). Tối đa 4 vòng gọi công cụ cho một câu.
- **Phiên** kết thúc sau 10 phút im lặng hoặc 20 lượt; khi đó Claude rút tối đa 4 ghi nhớ ngắn (ví dụ “bé thích khủng long”). Khi quá 40 ghi nhớ, chúng được tóm tắt lại (≤ 120 từ).
- **Giới hạn** 80 lượt trò chuyện mỗi ngày.
- Câu trả lời được bỏ emoji, ký hiệu đặc biệt trước khi đọc, và đọc từng câu một (câu sau được tạo trong lúc đọc câu trước) để bé không phải chờ lâu.

Chi phí ước tính theo bảng giá Claude (mỗi lượt khoảng vài nghìn token đầu vào đã lưu đệm, vài trăm token đầu ra; thực tế phụ thuộc độ dài trò chuyện):

| Mô hình | Mỗi lượt | 20 lượt/ngày | 80 lượt/ngày |
|---|---|---|---|
| Claude Opus 5.5 (mặc định) | ≈ 0,014 USD | ≈ 8,6 USD/tháng | ≈ 35 USD/tháng |
| Claude Sonnet 5.5 | ≈ 0,007 USD | ≈ 4,3 USD/tháng | ≈ 17 USD/tháng |
| Claude Haiku 5.5 | ≈ 0,0004 USD | ≈ 0,23 USD/tháng | ≈ 0,9 USD/tháng |

Đổi mô hình: sửa `model` trong mục `[llm]` của `lamp-ai.toml`.

<!-- giai-thich:chat -->
**Giải thích cho học sinh.** Claude là một mô hình ngôn ngữ lớn chạy trên máy chủ ở xa. Trước mỗi câu trả lời, Lumi “dặn” Claude: bạn là ai, bé tên gì, thích gì, đang học được bao lâu. Nếu bé nhờ “bật đèn sáng hơn”, Claude không tự bật được mà **gọi công cụ** `set_lamp`; chương trình trên Pi mới thực sự bật đèn rồi báo lại kết quả cho Claude.

**Liên hệ Tin học.** Giới hạn 4 vòng công cụ và 80 lượt/ngày là các **điều kiện dừng**, giúp vòng lặp không chạy mãi và chi phí không vượt dự kiến.

**Thử trả lời.** Vì sao các lệnh như “bật đèn” được xử lý ngay trên Pi chứ không gửi cho Claude?

<details><summary>Xem đáp án</summary>Lệnh ngắn xử lý trên Pi thì nhanh hơn (không chờ mạng), không tốn tiền, và vẫn chạy khi mất Internet. Claude chỉ cần cho những câu hỏi tự do.</details>
<!-- /giai-thich -->

### 7.9. Firmware ESP32 (phương án chạm hộ)

![Hình 10. Lưu đồ firmware ESP32](so-do/hinh-10-luu-do-firmware-esp32.png)

*Hình 10. Lưu đồ firmware ESP32 (phương án B)*

Đèn gốc không cho biết nó đang ở màu nào, độ sáng bao nhiêu. ESP32 tự **ước tính** trạng thái bằng cách đếm số lần chạm:

- Đổi màu: đèn quay vòng vàng → trung tính → trắng, nên số lần chạm = (màu đích − màu hiện tại) mod 3.
- Đổi độ sáng: giữ thêm `0,5 s + |Δ| × 3 s / 99` (Δ là số phần trăm cần đổi). Nếu chiều tăng/giảm hiện tại ngược với chiều cần đổi, ESP32 giữ đi hết một chiều trước để đèn đảo chiều.
- Các bước chạm/giữ được xếp vào **hàng đợi** và thực hiện tuần tự, không chặn việc đọc lệnh mới.
- Chạm tay trên điểm chạm của đế (GPIO32) được chuyển thẳng tới đèn khi hàng đợi rảnh; khi nhả tay, trạng thái ước tính được cập nhật (chạm dưới 0,5 s: màu kế tiếp; giữ lâu hơn: đổi độ sáng theo thời gian giữ) và gửi cho Pi.

<!-- giai-thich:esp32 -->
**Giải thích cho học sinh.** ESP32 giống một bạn được dặn “chạm vào đèn 2 lần để chuyển sang màu trắng”. Bạn ấy không nhìn thấy đèn, chỉ nhớ đã chạm bao nhiêu lần. Vì thế mọi lần chạm tay của người dùng đều đi qua điểm chạm trên nóc đế: ESP32 “chạm hộ” vào đèn và tự đếm, nên vẫn nhớ đúng. Nếu trạng thái vẫn lệch (ví dụ mất điện giữa chừng), gửi lệnh `assume` qua cổng nối tiếp để báo trạng thái thật cho ESP32.

**Liên hệ Toán.** Phép chia lấy dư (mod) mô tả các thứ quay vòng: màu đèn (3 màu), giờ trên đồng hồ (12 giờ). Từ màu 2 (trắng) sang màu 0 (vàng): (0 − 2) mod 3 = 1 lần chạm.

**Thử trả lời.** Đèn đang ở độ sáng 40% và đang ở chiều “tăng”. Cần lên 73%. ESP32 giữ khoảng bao lâu?

<details><summary>Xem đáp án</summary>Δ = 33%. Thời gian giữ ≈ 0,5 + 33 × 3 / 99 = 0,5 + 1 = 1,5 s.</details>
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
2. Nói “Lu mi ơi, bắt đầu học” (hoặc bấm trên trang phụ huynh). Lumi nhờ ngồi thẳng 5 giây để ghi nhớ tư thế.
3. Học bình thường. Lumi nhắc khi cần, khen khi ngồi đúng lâu, nhắc nghỉ sau 45 phút.
4. Nói “Lu mi ơi, học xong rồi” để kết thúc. Thống kê được lưu tự động.
5. Tắt máy an toàn: qua SSH chạy `sudo poweroff`, chờ đèn xanh trên Pi ngừng nháy rồi mới rút điện.

**Trang phụ huynh.** Điện thoại phải nối cùng Wi-Fi với Pi. Mở `http://<IP-của-Pi>:8080/parent/`.

---

## 9. Cài đặt và triển khai

### 9.1. Cài mới trên Raspberry Pi

```bash
# trên Pi (Raspberry Pi OS 64-bit, Bookworm hoặc Trixie)
cd lamp-ai/pi
sudo PARENT_PASSWORD=<mật-khẩu> ./install.sh
```

Tập lệnh `install.sh` làm lần lượt: dừng bản cũ; cài gói hệ thống (`python3-picamera2`, `ffmpeg`, `espeak-ng`, `nodejs`…); chép ứng dụng vào `/opt/lamp-ai`; tạo môi trường Python và cài thư viện; tải mô hình AI (MoveNet, EfficientDet-Lite0, Vosk, giọng Piper); tải MediaMTX v1.9.3; tạo cấu hình trong `/etc/lamp-ai` (giữ nguyên nếu đã có); bật 3 dịch vụ systemd; cài Electron cho màn hình 5 inch. Chạy lại tập lệnh chỉ cập nhật mã nguồn; cấu hình, khóa và dữ liệu được giữ nguyên.

### 9.2. Khóa API (tùy chọn)

```bash
sudo nano /etc/lamp-ai/secrets.env      # điền ANTHROPIC_API_KEY, AZURE_SPEECH_KEY nếu dùng
sudo systemctl restart lamp-brain
```

### 9.3. Nạp firmware ESP32

1. Mở `esp32/lamp_controller/lamp_controller.ino` bằng Arduino IDE, cài gói bo mạch “esp32” của Espressif.
2. Trong `config.h`, chọn `DRIVER_TOUCHSIM` (phương án B) hoặc `DRIVER_PWM` (phương án A); kiểm tra các chân.
3. Chọn bo “ESP32 Dev Module”, cổng COM, bấm Upload.
4. Cắm ESP32 vào cổng USB của Pi. Nhật ký `lamp-brain` sẽ có dòng `ESP32 lamp connected on /dev/ttyUSB0`.

Chi tiết đấu nối: `esp32/README.md`.

### 9.4. In và lắp đế 3D

Xem mục 3.7 và `3d/README.md` (cài công cụ `cad`, dựng mô hình, kiểm tra, xuất STL).

### 9.5. Xem nhật ký

```bash
journalctl -u lamp-brain -u lamp-camera -f
```

---

## 10. Bảo trì và mở rộng

### 10.1. Chỉnh ngưỡng nhắc nhở

Cách 1: trang phụ huynh → Cài đặt. Cách 2: sửa mục `[rules]` trong `/etc/lamp-ai/lamp-ai.toml` rồi `sudo systemctl restart lamp-brain lamp-camera`.

| Tham số | Mặc định | Ý nghĩa |
|---|---|---|
| `posture_bad_seconds` | 20 | Ngồi sai bao lâu (sau khi cờ bật) thì nhắc |
| `posture_cooldown_s` | 300 | Cùng một lỗi tư thế, nhắc lại sau ít nhất |
| `alert_gap_s` | 60 | Khoảng cách tối thiểu giữa hai lần nhắc bất kỳ |
| `too_close_ratio` | 1,30 | Mặt to hơn tư thế chuẩn bao nhiêu lần thì “quá gần” |
| `head_down_ratio` | 0,60 | Chiều cao đầu nhỏ hơn bao nhiêu lần thì “cúi đầu” |
| `head_tilt_deg`, `shoulder_tilt_deg` | 15, 10 | Góc lệch cho phép |
| `phone_seconds`, `phone_cooldown_s` | 10, 180 | Điện thoại |
| `absent_seconds` | 60 | Vắng bao lâu thì ghi “rời bàn” |
| `break_after_min`, `break_repeat_min` | 45, 10 | Nghỉ giải lao |
| `praise_after_min`, `praise_cooldown_min` | 15, 20 | Khen |
| `dark_luma`, `dark_seconds`, `dark_cooldown_min` | 50, 20, 10 | Bàn tối |
| `greet_after_absent_min` | 10 | Chào khi quay lại sau thời gian dài |

### 10.2. Sửa câu nói của Lumi

Câu nhắc, câu khen nằm trong `pi/lamp_ai/phrases.py`. Sau khi sửa, khởi động lại `lamp-brain`; Lumi tự đọc sẵn lại các câu mới bằng Piper.

### 10.3. Thêm lệnh nói

Thêm một dòng vào danh sách `COMMANDS` trong `pi/lamp_ai/commands.py`. Lệnh mới được tự thêm vào ngữ pháp của Vosk nếu mọi từ trong câu đều có trong từ điển của mô hình Vosk (câu có từ lạ bị bỏ qua và chỉ được hiểu qua bộ trò chuyện).

### 10.4. Kiểm thử tự động

```bash
cd pi && python -m pytest -q
```

Bộ kiểm thử gồm 16 bài, kiểm tra lệnh nói, bộ luật nhắc nhở (với thời gian giả lập), bộ trò chuyện (không gọi mạng) và các API web.

Hai chương trình kiểm thử trên máy tính (không cần Pi, không cần người thử) dùng đúng mã của sản phẩm:

```bash
python docs/kiem-thu/mo_phong_bo_loc.py         # mô phỏng bộ lọc thời gian với T_sai = 0, 5, 20 s
python docs/kiem-thu/kiem_thu_lenh_van_ban.py   # kiểm thử phần hiểu lệnh tiếng Việt trên văn bản
```

Kết quả chạy ngày 30/11/2026 ghi trong `docs/KE-HOACH-KIEM-THU.md`, mục “Kết quả kiểm thử trên máy tính”.

### 10.5. Hình vẽ trong tài liệu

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
| Luồng video | 1280×720, 25 hình/giây, 2,5 Mbit/s | Cấu hình |
| Nhiệt độ CPU có quạt | 58–66 °C | Đo trên thiết bị, tháng 11/2026 |
| Độ ổn định luồng camera | Chạy liên tục 20 phút không gián đoạn sau khi thêm watchdog | Đo trên thiết bị, 29/11/2026 |
| Thời gian tối thiểu từ lúc ngồi sai đến lúc nhắc | ≈ 22,8 s | Tính theo công thức mục 7.4 |
| Thời gian tối thiểu từ lúc cầm điện thoại đến lúc nhắc | ≈ 11,8 s | Tính theo công thức mục 7.4 |

Biện pháp tiết kiệm tài nguyên: AI chạy trên luồng ảnh nhỏ; mã hóa video bằng phần cứng; LiteRT dùng 2 luồng CPU; Piper giới hạn 2 luồng để không tranh CPU với AI; các câu nhắc cố định được đọc sẵn và lưu đệm.

---

## 12. Xử lý sự cố

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Màn hình không hiện khuôn mặt Lumi | `lamp-brain` chưa chạy xong hoặc lỗi | `journalctl -u lamp-brain -n 50`; chờ 1 phút rồi khởi động lại Pi |
| Trang phụ huynh không mở được | Điện thoại khác mạng Wi-Fi; sai IP | Nối cùng Wi-Fi; xem IP của Pi trên router |
| Video phụ huynh đen | `lamp-camera` đang khởi động lại; cáp camera lỏng | `systemctl status lamp-camera`; kiểm tra cáp CSI |
| Lumi không nghe gọi | Micro chưa nhận; nói quá nhỏ hoặc quá xa | `arecord -l` phải thấy ReSpeaker; nói rõ “Lu mi ơi” trong khoảng 1–2 m |
| Lumi nói nhỏ | Loa chưa cắm chặt; tăng âm thấp | Cắm loa vào jack ReSpeaker; tăng “Âm lượng” trong Cài đặt |
| Lumi nói “chưa được bật trò chuyện” | Chưa có `ANTHROPIC_API_KEY` | Điền khóa vào `secrets.env`, khởi động lại `lamp-brain` |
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
