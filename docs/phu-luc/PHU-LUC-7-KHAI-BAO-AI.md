**Phụ lục 7**

**PHIẾU KHAI BÁO SỬ DỤNG CÔNG NGHỆ SỐ, TRÍ TUỆ NHÂN TẠO**

**I. THÔNG TIN CHUNG**

**Tên dự án dự thi:** LUMI LAMPS 4.0 - Người bạn kết nối ánh sáng, trí tuệ và cảm xúc

**Lĩnh vực dự thi:** Kĩ thuật điện, điện tử và viễn thông

**Họ và tên học sinh/nhóm trưởng:** Học sinh A - Lớp (đã ẩn danh)

**Họ và tên thành viên (nếu có):** Học sinh B - Lớp (đã ẩn danh)

**Họ và tên người hướng dẫn nghiên cứu:** Lê Hồng Thân

**Cơ sở giáo dục:** Trường THCS Nguyễn Văn Linh, Cẩm Lệ, Đà Nẵng

**Đơn vị dự thi:** Trường THCS Nguyễn Văn Linh, Cẩm Lệ, Đà Nẵng

**II. KÊ KHAI SỬ DỤNG CÔNG NGHỆ SỐ, TRÍ TUỆ NHÂN TẠO**

**1. Công cụ sử dụng**

**a) Công cụ hỗ trợ thực hiện dự án**

| **TT** | **Tên công cụ công nghệ số, AI** | **Mục đích sử dụng; công việc/nội dung sử dụng** | **Mức độ sử dụng công cụ** | **Ghi chú** |
|:--:|----|:---|:---|:---|
| 1 | Claude Code (Anthropic) | Tạo, sửa và cải tiến mã nguồn camera, AI, cảnh báo, giọng nói, web phụ huynh, firmware ESP32, tập lệnh cài đặt; triển khai trên Pi; tạo tài liệu, sơ đồ, mô hình 3D, chương trình kiểm tra và mô phỏng; hỗ trợ biên soạn phụ lục. | Mức độ cao: AI tạo mã nguồn, mô hình, sơ đồ, tài liệu và chương trình kiểm thử theo yêu cầu; hồ sơ ghi nhận có chạy thử trên thiết bị và máy tính. Không đồng nhất kết quả mô phỏng với thực nghiệm trên người. | Đối chiếu nhật ký công việc ở Phụ lục 6 và các yêu cầu tại mục II.2. |
| 2 | Text-to-cad; Python; Git; công cụ soạn thảo Word | Dựng mô hình tham số, xuất STEP/STL; vẽ sơ đồ, chạy kiểm thử và mô phỏng; quản lí phiên bản mã; trình bày hồ sơ. | Sử dụng trực tiếp trong quá trình phát triển và tạo minh chứng; một phần mã, mô hình và sơ đồ được Claude Code hỗ trợ tạo. | Tệp 3d/, mã nguồn, hồ sơ Word và nhật ký phiên. |
| 3 | Pandoc | Chuyển Phụ lục 3, 4, 6, 7 từ Word sang Markdown. | Công cụ chuyển đổi định dạng; không tạo hoặc biên tập nội dung. | Dùng để chuyển định dạng tài liệu. |

**b) Mô hình và dịch vụ AI tích hợp trong sản phẩm**

| **TT** | **Tên công cụ công nghệ số, AI** | **Mục đích sử dụng; công việc/nội dung sử dụng** | **Mức độ sử dụng công cụ** | **Ghi chú** |
|:--:|----|:---|:---|:---|
| 1 | MoveNet SinglePose Lightning (int8); LiteRT | Nhận diện 17 điểm mốc cơ thể phục vụ phân tích tư thế và trạng thái có mặt. | Mô hình huấn luyện sẵn, chạy trên Raspberry Pi; không huấn luyện lại. | Xử lí ảnh tại thiết bị. |
| 2 | EfficientDet-Lite0 (int8); LiteRT | Phát hiện điện thoại trong ảnh; kết hợp vị trí cổ tay, mặt để phân tích ngữ cảnh. | Mô hình huấn luyện sẵn trên COCO, chạy tại thiết bị. | Không tự huấn luyện mô hình. |
| 3 | Vosk (vosk-model-small-vn-0.4) | Nhận dạng từ đánh thức, lệnh nói và câu nói tiếng Việt. | Mô hình có sẵn, chạy ngoại tuyến trên Raspberry Pi. | Không cần Internet. |
| 4 | Piper (vi_VN-vais1000-medium) | Tổng hợp giọng nói tiếng Việt để đọc lời nhắc và phản hồi. | Mô hình giọng đọc có sẵn, chạy ngoại tuyến. | Không cần Internet. |
| 5 | Claude API (Anthropic) | Hỏi đáp nhiều lượt theo hồ sơ và ngữ cảnh phiên học. Claude có thể gọi công cụ chỉnh đèn, bắt đầu hoặc kết thúc phiên học, tra cứu thống kê trong ngày. Cuối phiên, hệ thống có thể trích ghi nhớ ngắn. | Tích hợp tùy chọn trong mã nguồn; cần khóa API và Internet. |  |
| 6 | Azure Speech (Microsoft) | Phương án tùy chọn nhận dạng, tổng hợp giọng nói qua mạng. | Có cấu hình tùy chọn; chỉ hoạt động khi có khóa dịch vụ. |  |

**2. Minh chứng sử dụng trí tuệ nhân tạo**

**Tên công cụ: Claude Code (Anthropic)**

| **TT** | **Nội dung yêu cầu (tóm tắt)** | **Tóm tắt phản hồi và phạm vi sử dụng** |
|:--:|:---|:---|
| 1 | Mô tả cấu hình phần cứng hiện có (Raspberry Pi 4 – 4 GB, Camera Pi v2, ESP32 giao tiếp UART, đèn học điều khiển bằng nút chạm, loa 3,5 mm) và đề nghị tư vấn kiến trúc hệ thống; làm rõ cách điều khiển nút chạm dạng lò xo của đèn bằng ESP32 | Tư vấn kiến trúc hệ thống, phân chia nhiệm vụ giữa Raspberry Pi và ESP32; giải thích cách giả lập thao tác chạm vào cảm biến điện dung |
| 2 | Xây dựng dịch vụ phát luồng video từ camera trên Raspberry Pi 4; kiểm tra lỗi thẻ nhớ và hướng dẫn ghi lại hệ điều hành; chạy thử khả năng phát luồng và đánh giá năng lực phần cứng | Tạo dịch vụ phát luồng camera; hướng dẫn kiểm tra và ghi lại thẻ nhớ; chạy thử luồng video |
| 3 | Đề xuất phương pháp nhận diện tư thế ngồi sai, hành vi sử dụng điện thoại và các hành vi cần cảnh báo; phương án điều khiển bằng giọng nói, trả lời câu hỏi, đưa ra lời khen và biểu cảm; giải thích cách sử dụng mô hình ngôn ngữ lớn trên nền tảng đám mây để thiết bị trở thành người bạn đồng hành của học sinh | Đề xuất MoveNet và EfficientDet-Lite0 chạy trên thiết bị, Vosk cho lệnh nói, Claude API cho trò chuyện; giải thích cách dùng mô hình ngôn ngữ trên đám mây |
| 4 | Khảo sát các mô-đun micro giá dưới 1 triệu đồng, có sẵn hàng (trong đó có ReSpeaker 2-Mic HAT); đánh giá khả năng dùng màn hình MIPI với Raspberry Pi 4 | So sánh các mô-đun micro, gợi ý micro USB có khử tiếng vọng; giải thích các loại màn hình |
| 5 | Thông báo đã đặt mua micro ReSpeaker Lite; đề nghị hoàn thiện phần mềm để vận hành đầy đủ các chức năng của hệ thống | Viết phần mềm đầy đủ: dịch vụ camera và AI, bộ luật nhắc nhở, nghe – nói, trò chuyện, trang phụ huynh, firmware ESP32, tập lệnh cài đặt (commit e9a14b1, 21/11/2026) |
| 6 | Xây dựng phương án điều khiển đèn bằng ESP32 theo cách mô phỏng thao tác chạm vào cảm biến điện dung, không can thiệp mạch đèn; xác định model và kích thước đèn; tìm nơi cung cấp linh kiện tại Đà Nẵng và màn hình HDMI 5 inch | Phương án ESP32 + opto PC817 “chạm hộ”, chế độ firmware tương ứng; thông tin đèn Sunhouse APE-01LED; danh sách cửa hàng linh kiện, màn hình |
| 7 | Thiết kế mô hình 3D hộp đế cho đèn AI, tái sử dụng đèn APE-01LED: bỏ đế gốc, giữ cần đèn, chao đèn và bo mạch; đế dạng hộp vuông bo tròn (dự án text-to-cad) | Dựng mô hình đế phiên bản 1 bằng mã build123d: thân đế, tấm đáy, lỗ cổ đèn, cửa sổ màn hình, vị trí linh kiện bên trong; ảnh dựng các góc nhìn |
| 8 | Mô phỏng cổ ngỗng và chao đèn trong mô hình; đổi cổ ngỗng màu trắng, thay đổi kiểu chao; tinh chỉnh thẩm mỹ của đế | Thêm cổ ngỗng, chao đèn vào cụm lắp ráp; đế phiên bản 2 |
| 9 | Kiểm tra màn hình HDMI 5inch (theo thông số của nhà cung cấp) có lắp vừa đế; xuất tệp STEP của đế không gồm cổ ngỗng | Dựng màn hình theo bản vẽ kích thước, chương trình kiểm tra lắp màn hình; đế phiên bản 3; xuất tệp STEP |
| 10 | Xác định mức điện áp phù hợp của mô-đun opto PC817 cách ly một kênh khi nối ESP32 với đèn dùng nguồn 12 V; lựa chọn tụ điện 220 pF / 470 pF (tụ gốm hay tụ hóa) | Chọn mô-đun PC817 theo mức logic 3,3 V của ESP32; chọn tụ gốm |
| 11 | Thiết kế lại đế theo ảnh tham khảo, một màu trắng; sau đó nghiêng nhẹ mặt trước để màn hình ngả ra sau | Đế phiên bản 4 (mặt bằng chữ nhật hai đầu tròn, 2 ống cắm bút, lưới loa) và phiên bản 5 (mặt trước nghiêng) |
| 12 | Đặt cổ đèn ở giữa; nghiêng mặt trước 18°; giấu camera trong đế; khoét 2 lỗ micro ở mặt trước | Đế phiên bản 6: cổ đèn giữa, mặt trước nghiêng 18°, camera sau mép trên chỉ lộ lỗ ống kính, 2 lỗ micro |
| 13 | Rà soát toàn bộ mô hình; đặt ReSpeaker Lite áp sát mặt trong mặt trước, hướng vào 2 lỗ micro; kiểm tra camera hướng đúng ra phía trước và kích thước Camera v2; xác định vị trí tệp STL để in | Đế phiên bản 7–8; chương trình kiểm tra micro, camera, khe hở linh kiện; sửa hướng camera theo bản vẽ Camera Module 2; xuất tệp STL thân đế và tấm đáy |
| 14 | Kiểm tra kết nối mạng LAN giữa Raspberry Pi 4 và máy tính; cấu hình Wi-Fi; cài đặt phần mềm lên Raspberry Pi cùng micro ReSpeaker Lite và loa; khắc phục âm lượng loa nhỏ | Kết nối mạng, cài đặt phần mềm và dịch vụ lên Pi, cấu hình micro và loa, chỉnh âm lượng |
| 15 | Nâng cấp giao diện trang quản lý dành cho phụ huynh theo hướng chuyên nghiệp; khắc phục âm lượng loa; tổng hợp tiến độ sau khi lắp quạt tản nhiệt 5 V; hướng dẫn sử dụng trang phụ huynh | Làm lại trang phụ huynh (trang đăng nhập, video trong trang); chỉnh âm lượng; tổng hợp chức năng đã có (commit adc7e43) |
| 16 | Chẩn đoán và khắc phục lỗi mất kết nối luồng camera; hướng dẫn căn chỉnh khoảng cách và góc đặt camera để cải thiện nhận diện hành vi sử dụng điện thoại | Sửa mốc thời gian video theo tốc độ khung hình; thêm cơ chế tự phục hồi luồng camera (commit eda6279); hướng dẫn đặt camera; giọng đọc Piper phát theo từng câu (commit 26eb627) |
| 17 | Đánh giá hiện trạng khối micro - loa; xác định các bước kết nối mô hình ngôn ngữ lớn và ước tính chi phí vận hành | Mô tả micro ReSpeaker Lite, loa, chuỗi xử lý giọng nói; các bước cần để bật trò chuyện (khóa API); ước tính chi phí theo bảng giá cho ba mô hình Claude |
| 18 | Quản lý phiên bản mã nguồn (tạo commit, đẩy lên kho mã nguồn); dừng hệ thống và tắt Raspberry Pi an toàn | Tạo các commit theo nhóm thay đổi và đẩy lên kho mã nguồn; dừng các dịch vụ, tắt Raspberry Pi an toàn |
| 19 | Tích hợp mô hình 3D đế đèn vào dự án và tài liệu hệ thống | Chép mô hình, chương trình kiểm tra, tệp STL vào thư mục 3d/; chạy lại kiểm tra mô hình và kiểm tra khả năng in; thêm điểm chạm TTP223 trên nóc đế vào firmware ESP32 (biên dịch đạt); dựng Hình 13–19; cập nhật sơ đồ khối, lưu đồ firmware, tài liệu hệ thống và các phụ lục; chỉ ra cần nghiêng camera khoảng 15° và máy in có bàn in từ 300 mm |

*Cẩm Lệ, ngày …… tháng …… năm ……*

<table>
<colgroup>
<col style="width: 50%" />
<col style="width: 50%" />
</colgroup>
<thead>
<tr>
<th style="text-align: center;"><strong>Người hướng dẫn nghiên cứu</strong><em><br />
(Ký, ghi rõ họ tên)<br />
<br />
<br />
</em></th>
<th style="text-align: center;"><strong>Học sinh/Trưởng nhóm</strong><em><br />
(Ký, ghi rõ họ tên)<br />
<br />
<br />
</em></th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: center;"><strong>Lê Hồng Thân</strong></td>
<td style="text-align: center;"><strong>Học sinh A</strong></td>
</tr>
</tbody>
</table>

**Thành viên**

(Ký, ghi rõ họ tên)

Học sinh B
