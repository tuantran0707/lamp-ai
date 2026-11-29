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
| 2 | Claude Code (Anthropic), mô hình Claude Opus 5.5 | (1) Viết, sửa lỗi và cải tiến mã nguồn phần mềm: dịch vụ camera và AI hình ảnh, bộ luật nhắc nhở, nghe – nói, trò chuyện, trang phụ huynh, firmware ESP32, tập lệnh cài đặt **[XÁC NHẬN phạm vi: toàn bộ hay một phần mã nguồn]**; (2) cài đặt, chạy thử, theo dõi và khắc phục lỗi trên Raspberry Pi qua kết nối mạng (ví dụ: lỗi mốc thời gian video, cơ chế tự phục hồi luồng camera, giới hạn tài nguyên giọng đọc Piper); (3) soạn tài liệu hệ thống, tập lệnh vẽ sơ đồ khối và lưu đồ giải thuật, kế hoạch kiểm thử, chương trình tính chỉ số và chương trình kiểm thử trên máy tính (mô phỏng bộ lọc thời gian, kiểm thử hiểu lệnh trên văn bản); (4) rà soát bản nháp Phụ lục 3, 4, 6, 7 và biên soạn lại cho khớp với hệ thống thực tế; (5) ước tính chi phí sử dụng Claude API; (6) thiết kế mô hình 3D đế đèn bằng mã lệnh (thư viện build123d, công cụ dựng và kiểm tra mô hình text-to-cad), viết chương trình kiểm tra mô hình, xuất tệp in STL | **Mức độ cao**: mã nguồn, mô hình 3D, tài liệu kỹ thuật và sơ đồ do AI tạo theo yêu cầu và được người dùng kiểm tra, chạy thử trên thiết bị. Kết quả kiểm thử trên máy tính (Phụ lục 3, Bảng 3.2b) là kết quả chạy chương trình do AI viết, dùng mã nguồn sản phẩm, ghi rõ là mô phỏng; AI không tạo số liệu thử nghiệm với người thử, các số liệu này do nhóm đo theo kế hoạch kiểm thử | Người trực tiếp sử dụng công cụ: [GHI ĐÚNG]. Nhật ký câu lệnh ở Mục 2 |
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

**b) Claude Code (Anthropic) – lập trình, triển khai, thiết kế 3D, tài liệu kỹ thuật**

Ngày theo lịch sử phiên được công cụ lưu tự động (giờ Việt Nam). Nội dung yêu cầu được tóm tắt và diễn đạt lại theo văn phong kỹ thuật, giữ đúng ý của câu lệnh gốc; câu lệnh nguyên văn lưu trong nhật ký phiên (MC-09). Thông tin cá nhân, mật khẩu đã lược bỏ. Các dòng thiết kế 3D (19/11–23/11) thuộc một phiên Claude Code riêng, mở trong thư mục dự án text-to-cad.

| TT | Ngày | Nội dung yêu cầu (tóm tắt) | Tóm tắt phản hồi và phạm vi sử dụng |
|---|---|---|---|
| 1 | 15/11/2026 | Mô tả cấu hình phần cứng hiện có (Raspberry Pi 4 – 4 GB, Camera Pi v2, ESP32 giao tiếp UART, đèn học điều khiển bằng nút chạm, loa 3,5 mm) và đề nghị tư vấn kiến trúc hệ thống; làm rõ cách điều khiển nút chạm dạng lò xo của đèn bằng ESP32 | Tư vấn kiến trúc hệ thống, phân chia nhiệm vụ giữa Raspberry Pi và ESP32; giải thích cách giả lập thao tác chạm vào cảm biến điện dung |
| 2 | 15/11/2026 | Xây dựng dịch vụ phát luồng video từ camera trên Raspberry Pi 4; kiểm tra lỗi thẻ nhớ và hướng dẫn ghi lại hệ điều hành; chạy thử khả năng phát luồng và đánh giá năng lực phần cứng | Tạo dịch vụ phát luồng camera; hướng dẫn kiểm tra và ghi lại thẻ nhớ; chạy thử luồng video |
| 3 | 15/11/2026 | Đề xuất phương pháp nhận diện tư thế ngồi sai, hành vi sử dụng điện thoại và các hành vi cần cảnh báo; phương án điều khiển bằng giọng nói, trả lời câu hỏi, đưa ra lời khen và biểu cảm; giải thích cách sử dụng mô hình ngôn ngữ lớn trên nền tảng đám mây để thiết bị trở thành người bạn đồng hành của học sinh | Đề xuất MoveNet và EfficientDet-Lite0 chạy trên thiết bị, Vosk cho lệnh nói, Claude API cho trò chuyện; giải thích cách dùng mô hình ngôn ngữ trên đám mây |
| 4 | 15/11/2026 | Khảo sát các mô-đun micro giá dưới 1 triệu đồng, có sẵn hàng (trong đó có ReSpeaker 2-Mic HAT); đánh giá khả năng dùng màn hình MIPI với Raspberry Pi 4 | So sánh các mô-đun micro, gợi ý micro USB có khử tiếng vọng; giải thích các loại màn hình |
| 5 | 18/11/2026 | Thông báo đã đặt mua micro ReSpeaker Lite; đề nghị hoàn thiện phần mềm để vận hành đầy đủ các chức năng của hệ thống | Viết phần mềm đầy đủ: dịch vụ camera và AI, bộ luật nhắc nhở, nghe – nói, trò chuyện, trang phụ huynh, firmware ESP32, tập lệnh cài đặt (commit `e9a14b1`, 21/11/2026) |
| 6 | 19/11/2026 | Xây dựng phương án điều khiển đèn bằng ESP32 theo cách mô phỏng thao tác chạm vào cảm biến điện dung, không can thiệp mạch đèn; xác định model và kích thước đèn; tìm nơi cung cấp linh kiện tại Đà Nẵng và màn hình HDMI 5 inch | Phương án ESP32 + opto PC817 “chạm hộ”, chế độ firmware tương ứng; thông tin đèn Sunhouse APE-01LED; danh sách cửa hàng linh kiện, màn hình |
| 7 | 19/11/2026 | Thiết kế mô hình 3D hộp đế cho đèn AI, tái sử dụng đèn APE-01LED: bỏ đế gốc, giữ cần đèn, chao đèn và bo mạch; đế dạng hộp vuông bo tròn (dự án text-to-cad) | Dựng mô hình đế phiên bản 1 bằng mã build123d: thân đế, tấm đáy, lỗ cổ đèn, cửa sổ màn hình, vị trí linh kiện bên trong; ảnh dựng các góc nhìn |
| 8 | 19/11/2026 | Mô phỏng cổ ngỗng và chao đèn trong mô hình; đổi cổ ngỗng màu trắng, thay đổi kiểu chao; tinh chỉnh thẩm mỹ của đế | Thêm cổ ngỗng, chao đèn vào cụm lắp ráp; đế phiên bản 2 |
| 9 | 19/11/2026 | Kiểm tra màn hình HDMI 5 inch (theo thông số của nhà cung cấp) có lắp vừa đế; xuất tệp STEP của đế không gồm cổ ngỗng | Dựng màn hình theo bản vẽ kích thước, chương trình kiểm tra lắp màn hình; đế phiên bản 3; xuất tệp STEP |
| 10 | 21/11/2026 | Xác định mức điện áp phù hợp của mô-đun opto PC817 cách ly một kênh khi nối ESP32 với đèn dùng nguồn 12 V; lựa chọn tụ điện 220 pF / 470 pF (tụ gốm hay tụ hóa) | Chọn mô-đun PC817 theo mức logic 3,3 V của ESP32; chọn tụ gốm |
| 11 | 22/11/2026 | Thiết kế lại đế theo ảnh tham khảo, một màu trắng; sau đó nghiêng nhẹ mặt trước để màn hình ngả ra sau | Đế phiên bản 4 (mặt bằng chữ nhật hai đầu tròn, 2 ống cắm bút, lưới loa) và phiên bản 5 (mặt trước nghiêng) |
| 12 | 23/11/2026 | Đặt cổ đèn ở giữa; nghiêng mặt trước 18°; giấu camera trong đế; khoét 2 lỗ micro ở mặt trước | Đế phiên bản 6: cổ đèn giữa, mặt trước nghiêng 18°, camera sau mép trên chỉ lộ lỗ ống kính, 2 lỗ micro |
| 13 | 23/11/2026 | Rà soát toàn bộ mô hình; đặt ReSpeaker Lite áp sát mặt trong mặt trước, hướng vào 2 lỗ micro; kiểm tra camera hướng đúng ra phía trước và kích thước Camera v2; xác định vị trí tệp STL để in | Đế phiên bản 7–8; chương trình kiểm tra micro, camera, khe hở linh kiện; sửa hướng camera theo bản vẽ Camera Module 2; xuất tệp STL thân đế và tấm đáy |
| 14 | 24/11/2026 | Kiểm tra kết nối mạng LAN giữa Raspberry Pi 4 và máy tính; cấu hình Wi-Fi; cài đặt phần mềm lên Raspberry Pi cùng micro ReSpeaker Lite và loa; khắc phục âm lượng loa nhỏ | Kết nối mạng, cài đặt phần mềm và dịch vụ lên Pi, cấu hình micro và loa, chỉnh âm lượng |
| 15 | 29/11/2026 | Nâng cấp giao diện trang quản lý dành cho phụ huynh theo hướng chuyên nghiệp; khắc phục âm lượng loa; tổng hợp tiến độ sau khi lắp quạt tản nhiệt 5 V; hướng dẫn sử dụng trang phụ huynh | Làm lại trang phụ huynh (trang đăng nhập, video trong trang); chỉnh âm lượng; tổng hợp chức năng đã có (commit `adc7e43`) |
| 16 | 29/11/2026 | Chẩn đoán và khắc phục lỗi mất kết nối luồng camera; hướng dẫn căn chỉnh khoảng cách và góc đặt camera để cải thiện nhận diện hành vi sử dụng điện thoại | Sửa mốc thời gian video theo tốc độ khung hình; thêm cơ chế tự phục hồi luồng camera (commit `eda6279`); hướng dẫn đặt camera; giọng đọc Piper phát theo từng câu (commit `26eb627`) |
| 17 | 29/11/2026 | Đánh giá hiện trạng khối micro – loa; xác định các bước kết nối mô hình ngôn ngữ lớn và ước tính chi phí vận hành | Mô tả micro ReSpeaker Lite, loa, chuỗi xử lý giọng nói; các bước cần để bật trò chuyện (khóa API); ước tính chi phí theo bảng giá cho ba mô hình Claude |
| 18 | 29/11/2026 | Quản lý phiên bản mã nguồn (tạo commit, đẩy lên kho mã nguồn); dừng hệ thống và tắt Raspberry Pi an toàn | Tạo các commit theo nhóm thay đổi và đẩy lên kho mã nguồn; dừng các dịch vụ, tắt Raspberry Pi an toàn |
| 19 | 29/11/2026 | Hoàn thiện nội dung Phụ lục 3, 4, 6, 7 dưới dạng tệp Markdown; xây dựng bộ tài liệu hệ thống gồm sơ đồ khối và lưu đồ giải thuật, tham khảo cấu trúc tài liệu của một dự án tương tự | Soạn `TAI-LIEU-HE-THONG.md`, 12 sơ đồ (tập lệnh `ve_so_do.py`), `KE-HOACH-KIEM-THU.md`, phiếu ghi và chương trình tính chỉ số; biên soạn lại Phụ lục 3, 4, 6, 7 theo mã nguồn thực tế |
| 20 | 30/11/2026 | Điều chỉnh mốc thời gian thực hiện (10/11–29/11/2026, kiểm thử ngày 30/11/2026); cập nhật các phụ lục theo hệ thống hiện tại; lập kết quả kiểm thử mô phỏng tạm thời | Viết và chạy chương trình mô phỏng bộ lọc thời gian và kiểm thử hiểu lệnh trên văn bản, dùng mã nguồn sản phẩm; ghi kết quả, ghi rõ là mô phỏng; lập nhật ký theo ngày có minh chứng; sửa ký tự thừa làm lỗi biên dịch firmware ESP32. Không tạo số liệu thử nghiệm với người thử |
| 21 | 30/11/2026 | Lập bảng số liệu dự kiến để hình dung kết quả có thể đạt được (không dùng trong hồ sơ); quản lý phiên bản mã nguồn; biên tập lại cách diễn đạt nhật ký câu lệnh trong Phụ lục 7 | Ước lượng khoảng kết quả dự kiến cho từng chỉ tiêu, ghi rõ là giả định, lưu ở tệp riêng `docs/kiem-thu/SO-LIEU-DU-KIEN-KHONG-NOP.md`; tạo commit và đẩy lên kho mã nguồn; diễn đạt lại các yêu cầu theo văn phong kỹ thuật, giữ nguyên nội dung |
| 22 | 30/11/2026 | Tích hợp mô hình 3D đế đèn vào dự án và tài liệu hệ thống | Chép mô hình, chương trình kiểm tra, tệp STL vào thư mục `3d/`; chạy lại kiểm tra mô hình và kiểm tra khả năng in; thêm điểm chạm TTP223 trên nóc đế vào firmware ESP32 (biên dịch đạt); dựng Hình 13–19; cập nhật sơ đồ khối, lưu đồ firmware, tài liệu hệ thống và các phụ lục; chỉ ra cần nghiêng camera khoảng 15° và máy in có bàn in từ 300 mm |

[BỔ SUNG MINH CHỨNG: Nhật ký phiên Claude Code được lưu trên máy tính của người sử dụng (thư mục `.claude/projects/` trong thư mục người dùng). Khi xuất kèm hồ sơ, **xóa mật khẩu Wi-Fi, mật khẩu thiết bị, khóa API, địa chỉ email, tên tài khoản** và mọi thông tin nhận dạng cá nhân.]

[XÁC NHẬN: Hai học sinh rà soát danh sách công cụ, phạm vi sử dụng AI, câu lệnh thực tế; phân biệt rõ phần học sinh tự làm (ví dụ: lắp ráp, kiểm thử, đo đạc, phân tích số liệu, thuyết trình) với phần do công cụ AI hoặc người hỗ trợ thực hiện; mọi kết quả, dữ liệu gốc do nhóm thực hiện.]

……………………………, ngày ….. tháng ….. năm 2026

| Người hướng dẫn nghiên cứu | Học sinh/Trưởng nhóm | Thành viên |
|---|---|---|
| (Ký, ghi rõ họ tên) | (Ký, ghi rõ họ tên) | (Ký, ghi rõ họ tên) |
| Lê Hồng Thân | Võ Trần Quỳnh Giao | Hồ Khánh Ngọc |
