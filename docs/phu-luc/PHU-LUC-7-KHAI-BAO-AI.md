# PHỤ LỤC 7. PHIẾU KHAI BÁO SỬ DỤNG CÔNG NGHỆ SỐ, TRÍ TUỆ NHÂN TẠO

(Kèm theo Công văn số 6068/SGDĐT-GDTrH&HSSV ngày 04/11/2026 của Sở GDĐT)

(Kê khai đối với các trường hợp sử dụng công nghệ số, trí tuệ nhân tạo thuộc diện phải khai báo theo Quy chế Cuộc thi)

## I. THÔNG TIN CHUNG

| Mục | Nội dung |
|---|---|
| Tên dự án dự thi | LUMI LAMPS 2.0 – Người bạn thông minh kết nối ánh sáng, trí tuệ và cảm xúc |
| Lĩnh vực dự thi | Kỹ thuật điện, điện tử và viễn thông |
| Học sinh/nhóm trưởng | Võ Trần Quỳnh Giao |
| Thành viên | Hồ Khánh Ngọc |
| Người hướng dẫn nghiên cứu | Lê Hồng Thân |
| Cơ sở giáo dục | Trường THCS Nguyễn Văn Linh |
| Đơn vị dự thi | [CẬP NHẬT THEO ĐƠN VỊ ĐƯỢC XÁC NHẬN] |

## II. KÊ KHAI SỬ DỤNG CÔNG NGHỆ SỐ, TRÍ TUỆ NHÂN TẠO

### 1. Công cụ sử dụng

**a) Công cụ AI hỗ trợ thực hiện dự án**

| TT | Tên công cụ công nghệ số, trí tuệ nhân tạo (AI) | Mục đích sử dụng; công việc/nội dung sử dụng | Mức độ sử dụng | Ghi chú |
|---|---|---|---|---|
| 1 | ChatGPT (OpenAI) | Hỗ trợ người hướng dẫn trao đổi cấu trúc, biên tập dự thảo Phụ lục 3, 4, 6; gợi ý kịch bản thuyết trình và rà soát cách trình bày | Hỗ trợ biên soạn và tổ chức nội dung; không thay thế dữ liệu gốc, thực nghiệm hoặc quyết định kỹ thuật của học sinh | Đã có trao đổi trong hội thoại; kiểm tra bản nộp cuối và kê khai phạm vi thật |
| 2 | Claude Code (Anthropic), mô hình Claude Opus 5.5 | (1) Viết, sửa lỗi và cải tiến mã nguồn phần mềm: dịch vụ camera và AI hình ảnh, bộ luật nhắc nhở, nghe – nói, trò chuyện, trang phụ huynh, firmware ESP32, tập lệnh cài đặt **[XÁC NHẬN phạm vi: toàn bộ hay một phần mã nguồn]**; (2) cài đặt, chạy thử, theo dõi và khắc phục lỗi trên Raspberry Pi qua kết nối mạng (ví dụ: lỗi mốc thời gian video, cơ chế tự phục hồi luồng camera, giới hạn tài nguyên giọng đọc Piper); (3) soạn tài liệu hệ thống, tập lệnh vẽ sơ đồ khối và lưu đồ giải thuật, kế hoạch kiểm thử và chương trình tính chỉ số; (4) rà soát bản nháp Phụ lục 3, 4, 6, 7 và biên soạn lại cho khớp với hệ thống thực tế; (5) ước tính chi phí sử dụng Claude API | **Mức độ cao**: mã nguồn, tài liệu kỹ thuật và sơ đồ do AI tạo theo yêu cầu và được người dùng kiểm tra, chạy thử trên thiết bị. AI không tạo số liệu kiểm thử; mọi số liệu đánh giá do nhóm đo theo kế hoạch kiểm thử | Người trực tiếp sử dụng công cụ: [GHI ĐÚNG]. Nhật ký câu lệnh ở Mục 2 |
| 3 | Công cụ AI khác (nếu có): [GHI TÊN] | [GHI MỤC ĐÍCH THỰC TẾ] | [GHI MỨC ĐỘ SỬ DỤNG] | Chỉ bổ sung khi có căn cứ |

**b) Công nghệ AI tích hợp trong sản phẩm** (mô hình đã huấn luyện sẵn, nhóm không tự huấn luyện)

| TT | Tên mô hình / dịch vụ | Chức năng trong sản phẩm | Chạy ở đâu; dữ liệu | Ghi chú |
|---|---|---|---|---|
| 4 | MoveNet SinglePose Lightning, int8 (Google) | Ước lượng 17 điểm mốc cơ thể để phân tích tư thế, phát hiện có mặt | Trên Raspberry Pi; ảnh không lưu, không gửi đi | Chạy bằng thư viện LiteRT (`ai-edge-litert`) |
| 5 | EfficientDet-Lite0, int8 (Google), huấn luyện trên COCO | Phát hiện điện thoại (lớp “cell phone”) | Trên Raspberry Pi; ảnh không lưu, không gửi đi | Chạy bằng LiteRT |
| 6 | Vosk, mô hình `vosk-model-small-vn-0.4` (Alpha Cephei) | Nhận dạng từ đánh thức, lệnh nói và câu nói tiếng Việt | Trên Raspberry Pi; âm thanh không lưu, không gửi đi | Không cần Internet |
| 7 | Piper, giọng `vi_VN-vais1000-medium` | Đọc câu trả lời, câu nhắc bằng tiếng Việt | Trên Raspberry Pi | Không cần Internet |
| 8 | Claude API (Anthropic), mặc định `claude-opus-5-5` | Trò chuyện với học sinh, gọi công cụ điều khiển đèn/giờ học, rút ghi nhớ ngắn | Máy chủ Anthropic; gửi văn bản câu nói, hồ sơ, ghi nhớ; không gửi hình ảnh, âm thanh | Tùy chọn, chỉ chạy khi có khóa API; giới hạn 80 lượt/ngày. [XÁC NHẬN đã bật hay chưa] |
| 9 | Azure Speech (Microsoft) | Giọng đọc, nhận dạng giọng nói chất lượng cao | Máy chủ Microsoft; gửi văn bản / âm thanh câu nói | Tùy chọn, chỉ chạy khi có khóa. [XÁC NHẬN có dùng hay không] |

Lưu ý kê khai: MediaPipe Pose/Face Landmarker và OpenCV được nêu trong đề cương ban đầu nhưng **không được dùng** trong nguyên mẫu, nên không kê khai. Không có mô hình nào được huấn luyện lại bằng hình ảnh của học sinh.

### 2. Minh chứng sử dụng trí tuệ nhân tạo

Theo mẫu Sở, nếu sử dụng AI hoặc công cụ chạy trên nền AI, nhóm cung cấp Nhật ký câu lệnh (Prompt Log) gồm câu lệnh và phản hồi; xóa thông tin nhận dạng cá nhân. Nếu không truy cập được nhật ký gốc, có thể cung cấp bản tóm tắt câu lệnh và phản hồi liên quan đến dự án.

**a) ChatGPT (OpenAI) – hỗ trợ trao đổi và biên tập hồ sơ với người hướng dẫn**

| TT | Câu lệnh/yêu cầu đã nêu (rút gọn) | Tóm tắt phản hồi và phạm vi sử dụng |
|---|---|---|
| 1 | “Viết mục 1 cho cô.”; yêu cầu bổ sung khoảng trống nghiên cứu, viết cô đọng và có trích dẫn | Gợi ý cấu trúc lập luận: tính cấp thiết – tổng quan – khoảng trống – mục tiêu – tiêu chí; các tài liệu trích dẫn cần được đối chiếu nguồn gốc trước khi nộp |
| 2 | “Em đọc qua rồi sau đó viết tiếp mục 2 nhé.” (kèm đề cương LUMI LAMPS 2.0) | Dự thảo nội dung so sánh giải pháp, kiến trúc Raspberry Pi, phương án nhận diện, bộ lọc 5 giây và phương pháp kiểm chứng; nhóm xác nhận thiết kế thực tế |
| 3 | “Viết hoàn chỉnh mục 3 cho cô.”; yêu cầu đánh dấu chỗ cần ảnh/số liệu | Soạn khung chế tạo – kiểm thử – cải tiến với vị trí [CHÈN ẢNH], [CẬP NHẬT SỐ LIỆU]; không tạo dữ liệu đo hay kết quả giả |
| 4 | “Em viết tiếp mục 4.”; “soạn nội dung để học sinh thuyết trình” | Gợi ý cấu trúc kết quả, kết luận, giới hạn, ứng dụng và kịch bản thuyết trình; học sinh phải tự đánh giá kết quả và trình bày theo hiểu biết thực tế |
| 5 | Yêu cầu tìm đúng Phụ lục 6, phân công nhiệm vụ và dự thảo nhật ký | Đối chiếu mẫu Sở, đề xuất phân vai Quỳnh Giao – Khánh Ngọc và các mốc cần xác minh; không coi ngày đề xuất là ngày nghiên cứu đã xác thực |

**b) Claude Code (Anthropic) – lập trình, triển khai, tài liệu kỹ thuật**

| TT | Câu lệnh/yêu cầu đã nêu (rút gọn) | Tóm tắt phản hồi và phạm vi sử dụng |
|---|---|---|
| 1 | [BỔ SUNG từ lịch sử phiên: các yêu cầu xây dựng phần mềm ban đầu, trước commit `e9a14b1` ngày 21/11/2026] | [BỔ SUNG] |
| 2 | [BỔ SUNG: yêu cầu khắc phục lỗi luồng camera, thêm giọng đọc Piper, làm lại trang phụ huynh] | Sửa mốc thời gian video theo tốc độ khung hình; thêm cơ chế tự phục hồi luồng camera; cài giọng Piper tiếng Việt chạy trên thiết bị, phát theo từng câu; trang phụ huynh có trang đăng nhập và video trong trang (commit `eda6279`, `26eb627`, `adc7e43`, ngày 29/11/2026) |
| 3 | “Phần micro và loa hiện tại đang có những gì? Hiện tại phần kết nối LLM cần làm những gì và sẽ tiêu tốn như thế nào?” | Mô tả micro ReSpeaker Lite, loa, chuỗi xử lý giọng nói; các bước cần để bật trò chuyện (khóa API); ước tính chi phí theo bảng giá cho ba mô hình Claude |
| 4 | “Tạm thời tạo các commit và push giúp tôi” | Tạo các commit theo nhóm thay đổi và đẩy lên kho mã nguồn |
| 5 | “Dừng hệ thống hiện tại ở pi giúp tôi, tôi sẽ rút nguồn cho pi…” | Dừng các dịch vụ và tắt Raspberry Pi an toàn |
| 6 | “Tôi cần hoàn thiện tài liệu docs của phụ lục 3-4-6-7, tạo các file .md để trả lời toàn bộ cho phụ lục 3-4-6-7. Đồng thời tạo bộ tài liệu về hệ thống, sơ đồ khối, sơ đồ giải thuật…” | Soạn `TAI-LIEU-HE-THONG.md`, 12 sơ đồ (tập lệnh `ve_so_do.py`), `KE-HOACH-KIEM-THU.md`, phiếu ghi và chương trình tính chỉ số; biên soạn lại Phụ lục 3, 4, 6, 7 theo mã nguồn thực tế: sửa tên công nghệ, giữ nguyên các chỗ chờ số liệu đo, không tạo số liệu kiểm thử |

[BỔ SUNG MINH CHỨNG: Nhật ký phiên Claude Code được lưu trên máy tính của người sử dụng (thư mục `.claude/projects/` trong thư mục người dùng). Khi xuất kèm hồ sơ, **xóa mật khẩu Wi-Fi, mật khẩu thiết bị, khóa API, địa chỉ email, tên tài khoản** và mọi thông tin nhận dạng cá nhân.]

[XÁC NHẬN: Hai học sinh rà soát danh sách công cụ, phạm vi sử dụng AI, câu lệnh thực tế; phân biệt rõ phần học sinh tự làm (ví dụ: lắp ráp, kiểm thử, đo đạc, phân tích số liệu, thuyết trình) với phần do công cụ AI hoặc người hỗ trợ thực hiện; mọi kết quả, dữ liệu gốc do nhóm thực hiện.]

……………………………, ngày ….. tháng ….. năm 2026

| Người hướng dẫn nghiên cứu | Học sinh/Trưởng nhóm | Thành viên |
|---|---|---|
| (Ký, ghi rõ họ tên) | (Ký, ghi rõ họ tên) | (Ký, ghi rõ họ tên) |
| Lê Hồng Thân | Võ Trần Quỳnh Giao | Hồ Khánh Ngọc |
