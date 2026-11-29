# PHỤ LỤC 6. NHẬT KÝ NGHIÊN CỨU VÀ MINH CHỨNG DỮ LIỆU

(Theo Phụ lục 6 kèm Công văn 6068/SGDĐT-GDTrH&HSSV ngày 04/11/2026 của Sở GDĐT)
(Bắt buộc đối với các công việc nghiên cứu thực hiện sau ngày 30/9/2026)

> **Hướng dẫn điền (xóa khung này trước khi nộp).** Nhật ký chỉ ghi những việc đã thực sự làm, đúng ngày, đúng người, có minh chứng gốc (ảnh, tệp, phiếu đo, ghi chép). Không ghi lùi ngày, không ghi việc chưa làm. Việc chưa làm thì đưa vào kế hoạch. Người hướng dẫn xác nhận định kỳ, ít nhất mỗi tháng một lần. Tên công nghệ trong nhật ký phải khớp với hệ thống thực tế (xem `docs/TAI-LIEU-HE-THONG.md`): ví dụ mô hình tư thế là **MoveNet** (không phải MediaPipe), đèn là **Sunhouse APE-01LED điều khiển qua ESP32 + PC817** (không phải mạch LED PWM tự chế), thời gian xác nhận mặc định là **20 s** (chỉnh được trên trang phụ huynh).

## I. THÔNG TIN CHUNG

| Mục | Nội dung |
|---|---|
| Tên dự án dự thi | LUMI LAMPS 2.0 – Người bạn thông minh kết nối ánh sáng, trí tuệ và cảm xúc |
| Lĩnh vực dự thi | Kỹ thuật điện, điện tử và viễn thông |
| Học sinh/nhóm trưởng | Võ Trần Quỳnh Giao |
| Thành viên | Hồ Khánh Ngọc |
| Người hướng dẫn nghiên cứu 1 | Lê Hồng Thân |
| Người hướng dẫn nghiên cứu 2 | [NẾU CÓ] |
| Cơ sở giáo dục phổ thông | Trường THCS Nguyễn Văn Linh |
| Đơn vị dự thi | [XÁC NHẬN ĐÚNG TÊN ĐƠN VỊ DỰ THI] |
| Thời gian thực hiện | Từ ngày 10/11/2026 đến ngày 29/11/2026 (hoàn thiện hệ thống); ngày 30/11/2026: kiểm thử |

## II. NHẬT KÝ THỰC HIỆN

### II.1. Nhật ký (10/11/2026 – 30/11/2026)

Các dòng dưới đây lấy theo ngày có minh chứng gốc: lịch sử phiên làm việc với công cụ AI Claude Code (lưu tự động kèm ngày giờ, kê khai ở Phụ lục 7), thuộc tính ngày tạo/sửa của các tệp báo cáo nháp, lịch sử phiên bản (git) của kho mã nguồn. Cột “Địa điểm” và “Người thực hiện” ghi đúng thực tế.

| TT | Ngày | Nội dung | Địa điểm thực hiện | Người thực hiện | Minh chứng | Kết quả | Xác nhận người hướng dẫn |
|---|---|---|---|---|---|---|---|
| 1 | 10/11 – 14/11/2026 | [GHI ĐÚNG THỰC TẾ] (hoạt động của nhóm trong những ngày này, ví dụ lên ý tưởng, khảo sát nhu cầu, xây dựng đề cương) | | [GHI ĐÚNG THỰC TẾ] | [GHI ĐÚNG THỰC TẾ] | | |
| 2 | 15/11/2026 | Tìm hiểu và chốt phần cứng: Raspberry Pi 4 (4 GB), Camera Pi v2, ESP32 giao tiếp UART, đèn Sunhouse APE-01LED, loa 3,5 mm. Thử phát luồng camera; kiểm tra và cài lại thẻ nhớ. Chọn phương án AI nhận diện tư thế và điện thoại chạy ngay trên thiết bị; tìm hiểu trợ lý giọng nói, biểu cảm, mô hình ngôn ngữ trên đám mây; chọn micro giá dưới 1 triệu đồng | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code ngày 15/11 | Chốt cấu hình phần cứng và phương án AI | |
| 3 | 16/11 – 18/11/2026 | Soạn bản nháp báo cáo kết quả nghiên cứu (Phụ lục 3), báo cáo tóm tắt (Phụ lục 4), nhật ký (Phụ lục 6), phiếu khai báo AI (Phụ lục 7) | | [GHI ĐÚNG THỰC TẾ] | Tệp .docx gốc (ngày tạo, ngày sửa trong thuộc tính tệp: 16/11, 17/11, 18/11) | Có bản nháp 4 phụ lục | |
| 4 | 18/11/2026 | Đặt mua mô-đun micro ReSpeaker Lite; lập kế hoạch tích hợp các chức năng | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code ngày 18/11; đơn hàng [BỔ SUNG] | Chọn được micro có khử tiếng vọng | |
| 5 | 19/11/2026 | Thiết kế phương án điều khiển đèn: ESP32 “chạm hộ” vào nút cảm ứng của đèn qua PC817. Xác định model, kích thước đèn; tìm cửa hàng linh kiện tại Đà Nẵng; chọn màn hình HDMI 5 inch | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code ngày 19/11; hóa đơn, ảnh [BỔ SUNG] | Chốt phương án điều khiển đèn an toàn điện | |
| 6 | 19/11/2026 | Thiết kế đế in 3D, phiên bản 1–3: hộp đế bo tròn thay đế gốc của đèn APE-01LED, giữ cổ ngỗng, chao và bo mạch đèn; dựng cổ ngỗng và chao đèn trong mô hình; kiểm tra màn hình HDMI 5 inch lắp vừa đế; xuất tệp STEP của đế | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code trong thư mục dự án text-to-cad ngày 19/11; ảnh dựng `3d/lich-su-thiet-ke/v1…v3-19-11.png` | Có mô hình đế đầu tiên, màn hình lắp vừa | |
| 7 | 21/11/2026 | Tính chọn điện áp mô-đun PC817 cho đèn 12 V; chọn tụ điện (220/470 pF, tụ gốm). Phiên bản đầu tiên của phần mềm: dịch vụ camera và AI, bộ luật nhắc nhở, giọng nói, trang phụ huynh, firmware ESP32 | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code ngày 21/11; commit `e9a14b1` | Phần mềm chạy được bản đầu | |
| 8 | 22/11/2026 | Thiết kế đế in 3D, phiên bản 4–5: làm lại dáng đế theo ảnh tham khảo, một màu trắng, thêm 2 ống cắm bút và lưới loa; nghiêng mặt trước để màn hình ngả ra sau | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code trong thư mục dự án text-to-cad ngày 22/11; ảnh dựng `3d/lich-su-thiet-ke/v4…v5-22-11.png` | Chốt dáng đế | |
| 9 | 23/11/2026 | Thiết kế đế in 3D, phiên bản 6–8: đưa cổ đèn vào giữa; mặt trước nghiêng 18°; giấu camera sau mép trên mặt trước; 2 lỗ micro; đặt ReSpeaker Lite áp sát mặt trong hướng vào 2 lỗ; kiểm tra camera nhìn thẳng ra trước, kích thước Camera v2; xuất tệp STL thân đế và tấm đáy | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code trong thư mục dự án text-to-cad ngày 23/11; ảnh dựng `3d/lich-su-thiet-ke/v6…v8-23-11.png`; tệp `3d/STL/` | Có tệp in đế 3D | |
| 10 | 24/11/2026 | Kết nối Raspberry Pi với máy tính qua mạng LAN, cấu hình Wi-Fi. Cài phần mềm lên Pi cùng micro ReSpeaker Lite và loa; xử lý loa nhỏ tiếng | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code ngày 24/11 | Hệ thống chạy trên Pi | |
| 11 | 29/11/2026 | Hoàn thiện và chạy thử toàn hệ thống: trang phụ huynh mới (đăng nhập, video trực tiếp), chỉnh âm lượng micro và loa, lắp quạt 5 V và tản nhiệt, giọng đọc tiếng Việt Piper, tự phục hồi luồng camera. Soạn tài liệu hệ thống, sơ đồ khối, lưu đồ giải thuật, kế hoạch kiểm thử | | [GHI ĐÚNG THỰC TẾ] | Lịch sử phiên Claude Code ngày 29/11; commit `eda6279`, `26eb627`, `adc7e43`, `90e3d7e`, `99b2455`, `1d3a989` | Hoàn thiện hệ thống | |
| 12 | 30/11/2026 | Kiểm thử trên máy tính bằng đúng mã của sản phẩm: 16 bài kiểm thử tự động; mô phỏng bộ lọc thời gian (T = 0, 5, 20 s; 200 lượt mỗi ô); kiểm thử hiểu lệnh tiếng Việt trên 58 câu | | [GHI ĐÚNG THỰC TẾ] | `docs/kiem-thu/mo_phong_bo_loc.py`, `kiem_thu_lenh_van_ban.py`; kết quả trong `docs/KE-HOACH-KIEM-THU.md` | 16/16 bài đạt; kết quả mô phỏng ở Phụ lục 3, Bảng 3.2b | |
| 13 | 30/11/2026 | Đưa mô hình đế 3D vào kho mã nguồn; chạy kiểm tra mô hình (lắp màn hình, đường âm thanh tới micro, góc nhìn camera, khe hở linh kiện, khả năng in); thêm điểm chạm TTP223 trên nóc đế vào firmware ESP32; bổ sung hình 3D và mục đế in 3D vào tài liệu hệ thống | | [GHI ĐÚNG THỰC TẾ] | Thư mục `3d/`; `docs/so-do/hinh-13…19`; kết quả ở Phụ lục 3, Bảng 3.0 | Mô hình đạt các kiểm tra; firmware biên dịch đạt; phát hiện cần nghiêng camera khoảng 15° và máy in bàn từ 300 mm | |
| 14 | 30/11/2026 | Kiểm thử với người thử (TN1–TN9): [GHI ĐÚNG THỰC TẾ] – ghi thử nghiệm nào, số lượt, người thử (mã), tệp phiếu ghi | | [GHI ĐÚNG THỰC TẾ] | `docs/kiem-thu/*.csv` | | |

*Mỗi buổi kiểm thử theo `docs/KE-HOACH-KIEM-THU.md` ghi một dòng: ngày, thử nghiệm nào (TN1…TN9), số lượt, người thử (mã), tệp phiếu ghi.*

### II.2. Minh chứng kỹ thuật có thể kiểm chứng từ kho mã nguồn

Các mốc dưới đây có ngày ghi trong lịch sử phiên bản (git) của kho mã nguồn, kiểm tra bằng lệnh `git log --format="%h %ad %s" --date=short`. Cột “Người thực hiện” phải ghi đúng người đã làm.

| Ngày | Nội dung | Minh chứng | Người thực hiện | Ghi chú |
|---|---|---|---|---|
| 21/11/2026 | Phiên bản đầu tiên của toàn bộ phần mềm: dịch vụ camera và AI, bộ luật nhắc nhở, giọng nói, trang phụ huynh, firmware ESP32, tập lệnh cài đặt | Commit `e9a14b1` | [GHI ĐÚNG THỰC TẾ] | Phần mềm được viết với hỗ trợ của công cụ AI Claude Code (kê khai ở Phụ lục 7) |
| 29/11/2026 | Sửa mốc thời gian video; thêm cơ chế tự phục hồi luồng camera | Commit `eda6279`; nhật ký dịch vụ camera | [GHI ĐÚNG THỰC TẾ] | Sau khi sửa, luồng camera chạy liên tục 20 phút không gián đoạn |
| 29/11/2026 | Giọng đọc tiếng Việt Piper chạy trên thiết bị, phát theo từng câu | Commit `26eb627` | [GHI ĐÚNG THỰC TẾ] | |
| 29/11/2026 | Trang phụ huynh phiên bản 2: trang đăng nhập, video trực tiếp trong trang | Commit `adc7e43` | [GHI ĐÚNG THỰC TẾ] | |
| 29/11/2026 | Tài liệu hệ thống, sơ đồ khối, lưu đồ giải thuật, kế hoạch kiểm thử, các phụ lục | Commit `90e3d7e`, `99b2455`, `1d3a989` | [GHI ĐÚNG THỰC TẾ] | Soạn với hỗ trợ của Claude Code (kê khai ở Phụ lục 7) |
| 30/11/2026 | Chương trình kiểm thử trên máy tính và kết quả chạy | Thư mục `docs/kiem-thu/` | [GHI ĐÚNG THỰC TẾ] | |
| 30/11/2026 | Mô hình 3D đế đèn (mã nguồn, chương trình kiểm tra, tệp STL, ảnh 8 phiên bản thiết kế); điểm chạm TTP223 trong firmware ESP32 | Thư mục `3d/`, `esp32/lamp_controller/` | [GHI ĐÚNG THỰC TẾ] | Thiết kế từ 19/11 đến 23/11/2026 trong dự án text-to-cad, có hỗ trợ của Claude Code (kê khai ở Phụ lục 7) |

### II.3. Tổng hợp minh chứng giai đoạn trước 30/9/2026

Giai đoạn trước 30/9 được tổng hợp hồi cứu từ minh chứng còn lưu, **không** xem là nhật ký đã lập vào những ngày đó. Chỉ giữ công việc có căn cứ.

| Giai đoạn | Hoạt động thực tế (nếu có) | Minh chứng gốc còn lưu | Ngày/tệp, kết quả xác nhận |
|---|---|---|---|
| 01/6 – 30/6/2026 | [CHỈ GHI NẾU CÓ MINH CHỨNG] | [Tên tệp, ngày tạo, ảnh, ghi chép] | [Nếu không có, ghi “chưa có minh chứng”] |
| 01/7 – 31/7/2026 | [CHỈ GHI NẾU CÓ MINH CHỨNG] | | |
| 01/8 – 31/8/2026 | [CHỈ GHI NẾU CÓ MINH CHỨNG] | | |
| 01/9 – 29/9/2026 | [CHỈ GHI NẾU CÓ MINH CHỨNG] | | |

Lưu ý theo mẫu Sở: Người hướng dẫn xác nhận định kỳ vào nhật ký, ít nhất 01 lần mỗi tháng.

## III. KÊ KHAI CÔNG VIỆC

Ghi đúng việc mỗi người đã làm. Các nhóm việc của dự án (để chọn và ghi chi tiết cho đúng): khảo sát nhu cầu, tổng quan tài liệu; so sánh, chọn linh kiện; lắp ráp phần cứng (Pi, camera, micro, loa, màn hình, quạt); đấu nối ESP32 + PC817 với đèn; lập trình, cấu hình phần mềm; thiết kế giao diện; tổ chức kiểm thử (TN1–TN9), ghi phiếu, tính chỉ số; đo độ rọi, nhiệt độ; viết báo cáo, poster, thuyết trình.

### 1. Học sinh 1 / Trưởng nhóm: Võ Trần Quỳnh Giao

| Nội dung công việc | Chi tiết công việc | Minh chứng |
|---|---|---|
| [GHI ĐÚNG THỰC TẾ] | | |
| | | |
| | | |

### 2. Học sinh 2: Hồ Khánh Ngọc

| Nội dung công việc | Chi tiết công việc | Minh chứng |
|---|---|---|
| [GHI ĐÚNG THỰC TẾ] | | |
| | | |
| | | |

### 3. Người hướng dẫn nghiên cứu 1

| Họ và tên | Đơn vị | Email | Điện thoại |
|---|---|---|---|
| Lê Hồng Thân | Trường THCS Nguyễn Văn Linh | [...] | [...] |

| Mối quan hệ với học sinh | Chuyên môn được đào tạo | Công việc hỗ trợ học sinh | Thời gian hỗ trợ |
|---|---|---|---|
| Giáo viên hướng dẫn | [ĐIỀN CHUYÊN MÔN ĐÀO TẠO] | Hướng dẫn phương pháp và tiêu chí; giám sát an toàn, đồng ý tham gia, dữ liệu gốc; kiểm tra tiến độ, xác nhận nhật ký; biên tập hồ sơ (có dùng ChatGPT, kê khai ở Phụ lục 7) | [XÁC NHẬN THỜI GIAN THỰC TẾ] |

### 4. Người hướng dẫn nghiên cứu 2 (nếu có)

| Họ và tên | Đơn vị | Email | Điện thoại |
|---|---|---|---|
| [Nếu có] | | | |

### 5. Người giám sát nghiên cứu (nếu có, tại cơ quan nghiên cứu ngoài nhà trường)

| Họ và tên | Đơn vị | Email | Điện thoại |
|---|---|---|---|
| [Nếu có] | | | |

### 6. Người hỗ trợ nghiên cứu khác (nếu có)

Người tham gia lập trình, cài đặt phần mềm, soạn tài liệu kỹ thuật cho dự án mà không phải học sinh hoặc người hướng dẫn phải được kê khai ở đây, ghi đúng vai trò.

| Họ và tên | Đơn vị | Email | Điện thoại |
|---|---|---|---|
| [ĐIỀN NẾU CÓ] | | | |

| Mối quan hệ với học sinh | Chuyên môn được đào tạo | Công việc hỗ trợ học sinh | Thời gian hỗ trợ |
|---|---|---|---|
| [...] | [...] | [GHI ĐÚNG VAI TRÒ, ví dụ: lập trình phần mềm trên Raspberry Pi và ESP32, cài đặt hệ thống, soạn tài liệu kỹ thuật, có dùng công cụ AI Claude Code] | [...] |

### 7. Hỗ trợ có trả phí

Học sinh và/hoặc phụ huynh có phải trả chi phí cho sự hỗ trợ nào không?

☐ Có ☐ Không

Nếu Có, kê khai khoản phí/thù lao, người hoặc đơn vị nhận phí và nội dung hỗ trợ:

[CHI TIẾT THỰC TẾ, NẾU CÓ]

## IV. DỮ LIỆU NGHIÊN CỨU

Minh chứng dữ liệu được đính kèm Nhật ký này: ☐ Có ☐ Không

Học sinh lưu dữ liệu gốc, tài liệu, ảnh, video và phải xuất trình khi được yêu cầu. Kê khai cụ thể:

| Mã | Nội dung | Nơi lưu |
|---|---|---|
| MC-01 | Mã nguồn và lịch sử phiên bản (git) của phần mềm và firmware | Kho mã nguồn `lamp-ai` (nhánh `main`) |
| MC-02 | Tài liệu hệ thống, sơ đồ khối, lưu đồ giải thuật | `docs/TAI-LIEU-HE-THONG.md`, `docs/so-do/` |
| MC-03 | Kế hoạch kiểm thử, phiếu ghi số liệu gốc | `docs/KE-HOACH-KIEM-THU.md`, `docs/kiem-thu/*.csv` [BỔ SUNG phiếu của buổi thử với người thử] |
| MC-04 | Bảng chỉ số tính từ phiếu (ma trận nhầm lẫn, F1, đối chứng bộ lọc) | Kết quả chạy `docs/kiem-thu/tinh_chi_so.py` [BỔ SUNG phiếu của buổi thử với người thử] |
| MC-04b | Kết quả kiểm thử trên máy tính ngày 30/11/2026 (mô phỏng bộ lọc, hiểu lệnh trên văn bản, kiểm thử tự động) | `docs/kiem-thu/mo_phong_bo_loc.py`, `docs/kiem-thu/kiem_thu_lenh_van_ban.py`, `docs/KE-HOACH-KIEM-THU.md` |
| MC-05 | Nhật ký sự kiện và thống kê do thiết bị ghi | `/var/lib/lamp-ai/logs/`, `/var/lib/lamp-ai/stats/` trên Raspberry Pi |
| MC-06 | Ảnh chế tạo, đấu nối, đế in 3D, màn hình cảm ứng 5 inch thay OLED | [TÊN TỆP – NGÀY] |
| MC-07 | Phiếu đo độ rọi, nhiệt độ | [BỔ SUNG] |
| MC-08 | Phiếu đồng ý tham gia của người thử và phụ huynh | [BỔ SUNG] |
| MC-09 | Nhật ký câu lệnh AI (Prompt Log) | Kèm Phụ lục 7 |
| MC-10 | Mô hình 3D đế đèn: mã nguồn, chương trình kiểm tra, tệp STL, ảnh 8 phiên bản thiết kế (19/11–23/11/2026) | `3d/`, `docs/so-do/hinh-13…19` |

## V. KÊ KHAI HỒ SƠ

☐ 1) Ý kiến bằng văn bản của người có chuyên môn phù hợp không phải người hướng dẫn hoặc chuyên gia/tổ chức chuyên môn, nếu dự án thuộc trường hợp yêu cầu đánh giá rủi ro trước nghiên cứu.

☐ 2) Dự án có thu thập dữ liệu/mẫu vật từ con người: có đồng ý bằng văn bản của người tham gia hoặc cha mẹ/người giám hộ đối với người chưa thành niên (Phiếu IVd).
*Ghi chú: các thử nghiệm TN1–TN6, TN9 có học sinh tham gia ngồi trước camera và trả lời khảo sát, nên cần phiếu đồng ý.*

☐ 3) Dự án sử dụng vi sinh vật, hóa chất nguy hiểm, nguồn phóng xạ: tuân thủ cơ sở và giám sát chuyên môn theo quy định (Phiếu IVc).

4) Kê khai công nghệ số, trí tuệ nhân tạo:

☐ a) Chỉ tra cứu tài liệu, kiểm tra chính tả, ngữ pháp: được phép, không phải khai báo.

☐ b) Có sử dụng công nghệ số/AI để hỗ trợ xử lý, phân tích dữ liệu, mô phỏng, lập trình, tạo ảnh/sơ đồ, soạn thảo báo cáo/poster...: PHẢI kê khai chi tiết ở Phụ lục 7.
*Ghi chú: dự án đã dùng ChatGPT (biên tập hồ sơ) và Claude Code (lập trình, tài liệu, sơ đồ, chương trình kiểm thử, thiết kế mô hình 3D đế đèn), nên thuộc trường hợp b.*

……………………………, ngày ….. tháng ….. năm 2026

| XÁC NHẬN CỦA NGƯỜI HƯỚNG DẪN NGHIÊN CỨU | HỌC SINH/TRƯỞNG NHÓM NGHIÊN CỨU |
|---|---|
| (Ký, ghi rõ họ tên) | (Ký, ghi rõ họ tên) |

**XÁC NHẬN CỦA CƠ SỞ GIÁO DỤC**
(Ký, ghi rõ họ tên và đóng dấu)
