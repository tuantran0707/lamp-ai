# PHỤ LỤC 6. NHẬT KÝ NGHIÊN CỨU VÀ MINH CHỨNG DỮ LIỆU

(Theo Phụ lục 6 kèm Công văn 6068/SGDĐT-GDTrH&HSSV ngày 04/11/2026 của Sở GDĐT)
(Bắt buộc đối với các công việc nghiên cứu thực hiện sau ngày 30/9/2026)

> **Hướng dẫn điền (xóa khung này trước khi nộp).** Nhật ký chỉ ghi những việc đã thực sự làm, đúng ngày, đúng người, có minh chứng gốc (ảnh, tệp, phiếu đo, ghi chép). Không ghi lùi ngày, không ghi việc chưa làm. Việc chưa làm thì đưa vào kế hoạch. Người hướng dẫn xác nhận định kỳ, ít nhất mỗi tháng một lần. Tên công nghệ trong nhật ký phải khớp với hệ thống thực tế (xem `docs/TAI-LIEU-HE-THONG.md`): ví dụ mô hình tư thế là **MoveNet** (không phải MediaPipe), đèn là **Sunhouse APE-01LED điều khiển qua ESP32 + PC817** (không phải mạch LED PWM tự chế), thời gian xác nhận mặc định là **20 s** (5 s là giá trị đề cương ban đầu).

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
| Thời gian thực hiện | Từ ngày [NGÀY BẮT ĐẦU CÓ MINH CHỨNG] đến ngày [NGÀY KẾT THÚC THỰC TẾ] |

## II. NHẬT KÝ THỰC HIỆN

### II.1. Nhật ký (từ 30/9/2026)

| TT | Ngày | Nội dung | Địa điểm thực hiện | Người thực hiện | Minh chứng | Kết quả | Xác nhận người hướng dẫn |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| 4 | | | | | | | |
| 5 | | | | | | | |
| 6 | | | | | | | |
| 7 | | | | | | | |
| 8 | | | | | | | |

*Mỗi buổi kiểm thử theo `docs/KE-HOACH-KIEM-THU.md` ghi một dòng: ngày, thử nghiệm nào (TN1…TN9), số lượt, người thử (mã), tệp phiếu ghi.*

### II.2. Minh chứng kỹ thuật có thể kiểm chứng từ kho mã nguồn

Các mốc dưới đây có ngày ghi trong lịch sử phiên bản (git) của kho mã nguồn, kiểm tra bằng lệnh `git log --format="%h %ad %s" --date=short`. Cột “Người thực hiện” phải ghi đúng người đã làm.

| Ngày | Nội dung | Minh chứng | Người thực hiện | Ghi chú |
|---|---|---|---|---|
| 21/11/2026 | Phiên bản đầu tiên của toàn bộ phần mềm: dịch vụ camera và AI, bộ luật nhắc nhở, giọng nói, trang phụ huynh, firmware ESP32, tập lệnh cài đặt | Commit `e9a14b1` | [GHI ĐÚNG THỰC TẾ] | Phần mềm được viết với hỗ trợ của công cụ AI Claude Code (kê khai ở Phụ lục 7) |
| 29/11/2026 | Sửa lỗi mốc thời gian video khi đồng bộ giờ; thêm cơ chế tự phục hồi luồng camera | Commit `eda6279`; nhật ký dịch vụ camera | [GHI ĐÚNG THỰC TẾ] | Hai lần luồng camera ngừng lúc 21:17 và 21:50 trước khi sửa; sau khi sửa chạy liên tục 20 phút |
| 29/11/2026 | Giọng đọc tiếng Việt Piper chạy trên thiết bị, phát theo từng câu | Commit `26eb627` | [GHI ĐÚNG THỰC TẾ] | |
| 29/11/2026 | Trang phụ huynh phiên bản 2: trang đăng nhập, video trực tiếp trong trang | Commit `adc7e43` | [GHI ĐÚNG THỰC TẾ] | |
| 29/11/2026 | Tài liệu hệ thống, sơ đồ khối, lưu đồ giải thuật, kế hoạch kiểm thử | Thư mục `docs/` | [GHI ĐÚNG THỰC TẾ] | Soạn với hỗ trợ của Claude Code (kê khai ở Phụ lục 7) |

### II.3. Mốc gợi ý cần đối chiếu (không phải nhật ký)

Bảng dưới đây là các mốc do giáo viên đề xuất trong bản nháp để nhóm tìm lại chứng cứ. Chỉ chuyển một mốc sang Bảng II.1 khi có minh chứng gốc khớp ngày và nội dung; nội dung phải sửa theo hệ thống thực tế.

| Mốc gợi ý | Nội dung gợi ý | Lưu ý đối chiếu với hệ thống thực tế |
|---|---|---|
| 30/09 | Rà soát kết quả trước 30/9, xác định nhiệm vụ, tiêu chí | – |
| 03/10 | So sánh bộ xử lý Pi 4/5, camera, đèn, nguồn, hiển thị | Hệ thống dùng Pi 4, Camera Pi v2, đèn Sunhouse + ESP32, màn hình 5 inch |
| 07/10 | Sơ đồ khối và sơ đồ kết nối | Sơ đồ hiện tại: `docs/so-do/hinh-1`, `hinh-2` |
| 11/10 | Thiết kế vỏ 3D | Chỉ giữ nếu có tệp thiết kế, ảnh gia công |
| 15/10 | Lắp mạch nguồn DC, LED hai màu PWM | Phương án LED PWM tự chế không được dùng; chỉ giữ nếu thực sự đã lắp thử |
| 19/10 | Tích hợp camera, trích xuất điểm mốc | Mô hình thực tế: MoveNet (17 điểm), không phải MediaPipe |
| 23/10 | Hiệu chuẩn tư thế, quy tắc phân loại | Thực tế: ghi nhớ tư thế 5 s, trung vị; 5 loại tư thế; gù lưng không đo trực tiếp |
| 27/10 | Cơ chế xác nhận 5 giây | Thực tế: làm mượt τ = 3 s + duy trì 20 s (chỉnh được) |
| 31/10 | Thay OLED bằng màn hình cảm ứng 5 inch | – |
| 04/11 | Tích hợp màn hình cảm ứng, âm thanh, nút nhấn | Thực tế: ReSpeaker Lite + loa; từ đánh thức “Lu mi ơi” và nút nói trên màn hình |
| 07/11 | Phiên học, giọng nói, thống kê/IoT | Thực tế: trang phụ huynh trong mạng nhà (không dùng dịch vụ IoT đám mây) |
| 10/11 – 16/11 | Kiểm thử đa điều kiện, đối chứng, đo chiếu sáng, phân tích F1 | Tính đến 29/11/2026 chưa có phiếu số liệu kiểm thử có hệ thống; thực hiện theo kế hoạch kiểm thử rồi ghi ngày thật |
| 18/11 | Hoàn thiện nguyên mẫu, rà soát hồ sơ | Khối điều khiển đèn (ESP32 + PC817) chưa lắp tính đến 29/11/2026 |

### II.4. Tổng hợp minh chứng giai đoạn trước 30/9/2026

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
| MC-01 | Mã nguồn và lịch sử phiên bản (git) của phần mềm và firmware | Kho mã nguồn `lamp-ai` (nhánh `feat/parent-v2-voice-camera`) |
| MC-02 | Tài liệu hệ thống, sơ đồ khối, lưu đồ giải thuật | `docs/TAI-LIEU-HE-THONG.md`, `docs/so-do/` |
| MC-03 | Kế hoạch kiểm thử, phiếu ghi số liệu gốc | `docs/KE-HOACH-KIEM-THU.md`, `docs/kiem-thu/*.csv` [BỔ SUNG khi đã thử] |
| MC-04 | Bảng chỉ số tính từ phiếu (ma trận nhầm lẫn, F1, đối chứng bộ lọc) | Kết quả chạy `docs/kiem-thu/tinh_chi_so.py` [BỔ SUNG khi đã thử] |
| MC-05 | Nhật ký sự kiện và thống kê do thiết bị ghi | `/var/lib/lamp-ai/logs/`, `/var/lib/lamp-ai/stats/` trên Raspberry Pi |
| MC-06 | Ảnh chế tạo, đấu nối, màn hình cảm ứng 5 inch thay OLED | [TÊN TỆP – NGÀY] |
| MC-07 | Phiếu đo độ rọi, nhiệt độ | [BỔ SUNG] |
| MC-08 | Phiếu đồng ý tham gia của người thử và phụ huynh | [BỔ SUNG] |
| MC-09 | Nhật ký câu lệnh AI (Prompt Log) | Kèm Phụ lục 7 |

## V. KÊ KHAI HỒ SƠ

☐ 1) Ý kiến bằng văn bản của người có chuyên môn phù hợp không phải người hướng dẫn hoặc chuyên gia/tổ chức chuyên môn, nếu dự án thuộc trường hợp yêu cầu đánh giá rủi ro trước nghiên cứu.

☐ 2) Dự án có thu thập dữ liệu/mẫu vật từ con người: có đồng ý bằng văn bản của người tham gia hoặc cha mẹ/người giám hộ đối với người chưa thành niên (Phiếu IVd).
*Ghi chú: các thử nghiệm TN1–TN6, TN9 có học sinh tham gia ngồi trước camera và trả lời khảo sát, nên cần phiếu đồng ý.*

☐ 3) Dự án sử dụng vi sinh vật, hóa chất nguy hiểm, nguồn phóng xạ: tuân thủ cơ sở và giám sát chuyên môn theo quy định (Phiếu IVc).

4) Kê khai công nghệ số, trí tuệ nhân tạo:

☐ a) Chỉ tra cứu tài liệu, kiểm tra chính tả, ngữ pháp: được phép, không phải khai báo.

☐ b) Có sử dụng công nghệ số/AI để hỗ trợ xử lý, phân tích dữ liệu, mô phỏng, lập trình, tạo ảnh/sơ đồ, soạn thảo báo cáo/poster...: PHẢI kê khai chi tiết ở Phụ lục 7.
*Ghi chú: dự án đã dùng ChatGPT (biên tập hồ sơ) và Claude Code (lập trình, tài liệu, sơ đồ), nên thuộc trường hợp b.*

……………………………, ngày ….. tháng ….. năm 2026

| XÁC NHẬN CỦA NGƯỜI HƯỚNG DẪN NGHIÊN CỨU | HỌC SINH/TRƯỞNG NHÓM NGHIÊN CỨU |
|---|---|
| (Ký, ghi rõ họ tên) | (Ký, ghi rõ họ tên) |

**XÁC NHẬN CỦA CƠ SỞ GIÁO DỤC**
(Ký, ghi rõ họ tên và đóng dấu)
