# Kế hoạch kiểm thử LUMI LAMPS 2.0

Tài liệu hướng dẫn nhóm đo các chỉ số cần điền vào Phụ lục 3 (Bảng 3.2, Bảng 4.1) và Phụ lục 4. Mỗi thử nghiệm có: mục đích, cách làm, phiếu ghi và công thức tính. Phiếu ghi mẫu (CSV, mở bằng Excel) nằm trong `docs/kiem-thu/`; chương trình `docs/kiem-thu/tinh_chi_so.py` tính chỉ số từ phiếu. Các thử nghiệm TN10–TN14 (bổ sung ngày 06/12/2026 cho màn hình cảm ứng, Góc vui học, đèn học, loa) dùng bảng ghi ngay trong tài liệu này; mọi ô kết quả đang ghi “chưa đo” cho đến khi nhóm thực hiện.

## Nguyên tắc

1. **Trung thực.** Chỉ ghi điều quan sát được. Không sửa, không bỏ dòng “xấu”. Lượt nào làm hỏng (ví dụ quên bắt đầu giờ học) thì ghi lại và đánh dấu trong cột `ghi_chu`, không xóa.
2. **Ghi ngay.** Ghi phiếu trong lúc thử, ghi rõ ngày và người thực hiện. Lưu bản gốc (ảnh chụp phiếu giấy hoặc tệp CSV gốc) làm minh chứng cho Phụ lục 6.
3. **Lượt độc lập.** Mỗi lượt là một lần người thử vào tư thế, giữ, rồi trở lại bình thường. Các khung hình liên tiếp trong cùng một lần không phải là các lượt khác nhau.
4. **Người thử và quyền riêng tư.** Chỉ mời người thử tự nguyện, có đồng ý của phụ huynh. Ghi mã (HS01, HS02…), không ghi họ tên vào phiếu. Không chụp ảnh, quay video khuôn mặt người thử nếu chưa được đồng ý; khi cần đo thời gian bằng video, quay màn hình Lumi và loa thay vì quay người thử.
5. **Ghi điều kiện.** Ánh sáng phòng, vị trí và góc camera, khoảng cách ngồi, phiên bản phần mềm (mã commit `git log -1 --format=%h`).

## Chuẩn bị chung

- Đèn đặt cố định trên bàn, camera nhìn thấy đầu và hai vai người thử. Đánh dấu vị trí đèn và ghế trên bàn bằng băng dính để các lượt giống nhau.
- Mở trang phụ huynh trên một máy khác (thẻ **Tổng quan** → ô “Lumi đang thấy” hiện có người, các lỗi tư thế đang bật, điện thoại).
- Đồng hồ bấm giây (điện thoại). Bấm khi người thử bắt đầu tình huống, dừng khi Lumi bắt đầu nói.
- **Cài đặt khi thử** (trang phụ huynh → Cài đặt) để không phải chờ lâu giữa các lượt: “Khoảng cách tối thiểu giữa 2 lần nhắc” = 10 s; “Nhắc lại cùng lỗi sau” = 10 s; “Nhắc lại sau” (điện thoại) = 10 s. Ghi các giá trị đã đổi vào phiếu. **Đổi lại giá trị mặc định (60 s, 300 s, 180 s) sau khi thử xong.**
- Mỗi người thử: nói “Lu mi ơi, bắt đầu học”, ngồi thẳng 5 giây cho Lumi ghi nhớ tư thế chuẩn.
- Nhớ rằng giá trị đã lưu trên trang phụ huynh ghi đè giá trị trong tệp cấu hình TOML; vì vậy đổi và đổi lại các ngưỡng **trên trang phụ huynh**, không sửa tệp TOML.

### Kiểm tra trước khi thử (mỗi lần lắp hoặc di chuyển đèn)

| Mục kiểm tra | Cách làm | Đạt khi | Kết quả | Ngày, người kiểm tra |
|---|---|---|---|---|
| Hướng ảnh camera (`hflip`, `vflip`) | Theo `TAI-LIEU-HE-THONG.md` mục 9.6: người thử giơ tay phải, xem camera trực tiếp và khung xương trên trang phụ huynh | Đầu ở phía trên ảnh; tay phải hiện ở bên trái ảnh (không soi gương) | chưa đo | |
| Khung hình | Người thử ngồi thẳng ở vị trí học | Thấy đủ đầu và hai vai | chưa đo | |
| Đèn và ESP32 | Trang phụ huynh → Tổng quan → Thiết bị | ESP32 đã kết nối (không ở chế độ giả lập); bấm “Đèn học” thì đèn sáng trung tính | chưa đo | |
| Loa, micro | “Nghe thử” trong Cài đặt; gọi “Lu mi ơi” | Nghe rõ, không rè; Lumi bíp khi được gọi | chưa đo | |

## Điều kiện thử

| Mã | Điều kiện | Cách tạo |
|---|---|---|
| `sang` | Phòng sáng | Đèn trần + đèn học bật |
| `vua` | Sáng vừa | Chỉ đèn học |
| `toi` | Tối | Tắt đèn trần, đèn học mức thấp (luma gần 50) |
| `thang` | Camera chính diện | Camera đối diện người thử |
| `lech` | Camera lệch khoảng 30° | Xoay đèn sang một bên |

Đề xuất tối thiểu: 2 điều kiện ánh sáng × 2 góc camera, mỗi người thử làm đủ các tình huống ở mỗi điều kiện.

---

## TN1. Nhận diện tư thế

**Mục đích.** Đo độ chính xác nhận diện các loại tư thế và thời gian từ lúc ngồi sai đến lúc được nhắc.

**Tình huống** (ghi vào cột `tinh_huong` đúng mã):

| Mã | Tình huống | Cách làm |
|---|---|---|
| `dung` | Ngồi đúng | Ngồi thẳng như lúc ghi nhớ tư thế, đọc sách bình thường |
| `qua_gan` | Ngồi quá gần | Cúi sát xuống bàn, mặt gần camera hơn |
| `cui_dau` | Cúi đầu | Cúi gập đầu nhìn xuống vở, lưng giữ nguyên |
| `nghieng_dau` | Nghiêng đầu | Nghiêng đầu sang trái hoặc phải rõ rệt |
| `lech_vai` | Lệch vai | Tì một khuỷu tay, một vai thấp hẳn |
| `chong_cam` | Chống cằm | Tay chống cằm hoặc má |
| `roi_ban` | Rời bàn | Đứng dậy ra khỏi khung hình |

**Cách làm mỗi lượt.**

1. Người thử ngồi đúng 10 giây.
2. Người điều khiển hô “bắt đầu” và bấm đồng hồ; người thử vào tư thế, giữ 40 giây (riêng `rời bàn` giữ 70 giây).
3. Ghi `co_nhac` = 1 nếu Lumi nhắc trong lúc giữ, kèm `thoi_gian_nhac_s` (số giây trên đồng hồ khi Lumi bắt đầu nói).
4. Ghi `he_thong` = loại Lumi nhắc (nghe câu nhắc). Nếu Lumi không nhắc, ghi loại đang hiện trong ô “Lumi đang thấy” ở giây thứ 30; không có lỗi nào thì ghi `dung`. Với `rời bàn`, ghi `roi_ban` nếu ô “Lumi đang thấy” báo không có người.
5. Người thử về tư thế đúng, nghỉ ít nhất 15 giây trước lượt sau.

**Số lượt.** Mục tiêu theo đề cương: tối thiểu 50 lượt độc lập cho mỗi tình huống, chia cho các người thử và điều kiện. Nếu chưa đủ thời gian, ghi rõ số lượt thực tế trong báo cáo.

**Phiếu.** `docs/kiem-thu/phieu-tu-the.csv`

| luot | ngay | nguoi_thu | dieu_kien_sang | goc_camera | tinh_huong | he_thong | co_nhac | thoi_gian_nhac_s | ghi_chu |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | HS01 | sang | thang | | | | | |

**Tính chỉ số.**

```bash
python docs/kiem-thu/tinh_chi_so.py nhan-dien docs/kiem-thu/phieu-tu-the.csv --theo dieu_kien_sang
```

---

## TN2. Đối chứng bộ lọc thời gian

**Mục đích.** Trả lời câu hỏi: bộ lọc thời gian có giảm cảnh báo sai khi học sinh chỉ cử động ngắn không, và phải đổi lại bao nhiêu giây chậm hơn?

**Cấu hình so sánh** (đổi “Nhắc sau khi ngồi sai” trong trang phụ huynh, ghi vào cột `cau_hinh`):

| `cau_hinh` | Ý nghĩa |
|---|---|
| `0` | Gần như tức thời: nhắc ngay khi cờ sai tư thế bật (chỉ còn bước làm mượt khoảng 3 s) |
| `5` | Lọc 5 giây (giá trị trong đề cương ban đầu) |
| `20` | Lọc 20 giây (giá trị mặc định hiện tại) |

Lưu ý: bước làm mượt τ = 3 s luôn chạy, không tắt được từ trang phụ huynh; vì vậy cấu hình `0` không hoàn toàn là “tức thời”. Ghi rõ điều này trong báo cáo.

**Kịch bản.**

| `kich_ban` | `hanh_dong` (gợi ý) | Thời gian |
|---|---|---|
| `ngan` | Cúi nhặt bút, lật trang, quay sang nói chuyện, vươn vai, uống nước, gãi đầu | 2–8 giây rồi về tư thế đúng |
| `keo_dai` | Cúi đầu hoặc ngồi quá gần | Giữ 40 giây |

Mỗi cấu hình làm cùng một bộ kịch bản (ví dụ 20 lượt `ngan` và 10 lượt `keo_dai`), đổi thứ tự cấu hình giữa các người thử để công bằng.

**Ghi.** `co_nhac` = 1 nếu Lumi nhắc tư thế trong vòng 20 giây sau hành động ngắn (với `ngan`) hoặc trong lúc giữ (với `keo_dai`); `thoi_gian_nhac_s` cho `keo_dai`.

**Phiếu.** `docs/kiem-thu/phieu-bo-loc.csv`

**Tính chỉ số.**

```bash
python docs/kiem-thu/tinh_chi_so.py loc docs/kiem-thu/phieu-bo-loc.csv
```

Kết quả là bảng: tỉ lệ cảnh báo sai (lượt `ngan` có nhắc), tỉ lệ bỏ sót (lượt `keo_dai` không nhắc), độ trễ trung bình, cho từng cấu hình. Có thể vẽ biểu đồ cột cho Biểu đồ 3.1 của Phụ lục 3 từ bảng này.

**Dự đoán theo lý thuyết** (để so sánh với thực đo, không phải kết quả): thời gian tối thiểu đến lúc nhắc ≈ 2,75 s + `cau_hinh` (xem `TAI-LIEU-HE-THONG.md`, mục 7.4).

---

## TN3. Phát hiện sử dụng điện thoại

**Tình huống.**

| Mã | Tình huống |
|---|---|
| `dung_tay` | Cầm điện thoại trên tay, nhìn màn hình |
| `gan_mat` | Giơ điện thoại lên gần mặt |
| `de_ban` | Điện thoại để trên bàn, không chạm vào (không phải đang dùng) |
| `vat_khac` | Cầm vật khác giống điện thoại: máy tính bỏ túi, thước, hộp bút |
| `khong_co` | Không có điện thoại, học bình thường |

Mỗi lượt giữ 30 giây (phải bắt đầu giờ học trước). `he_thong` = `dien_thoai` nếu Lumi nhắc điện thoại hoặc ô “Lumi đang thấy” báo điện thoại; ngược lại `khong`. Khi tính chỉ số, nhãn thật của `dung_tay`, `gan_mat` là `dien_thoai`, các tình huống khác là `khong`: ghi cột `tinh_huong` bằng `dien_thoai` hoặc `khong`, còn mã chi tiết (`de_ban`, `vat_khac`…) ghi ở cột `vi_tri`.

Thay đổi: tay trái/tay phải, điện thoại màu sáng/tối, có ốp/không ốp, ánh sáng sáng/tối.

**Phiếu.** `docs/kiem-thu/phieu-dien-thoai.csv`. **Tính:** `python docs/kiem-thu/tinh_chi_so.py nhan-dien docs/kiem-thu/phieu-dien-thoai.csv --theo vi_tri`

---

## TN4. Có mặt, rời bàn, nghỉ giải lao

| Kiểm tra | Cách làm | Kết quả mong đợi theo thiết kế |
|---|---|---|
| Rời bàn | Đang học, rời khỏi khung hình 70 giây | Sau khoảng 60 s, nhật ký có sự kiện rời bàn, mặt Lumi buồn ngủ |
| Quay lại | Quay lại bàn | Lumi chào mừng quay lại |
| Nghỉ giải lao | Đặt “Nhắc nghỉ giải lao sau” = 5 phút, học liên tục 5 phút | Lumi nhắc nghỉ |
| Khen | Đặt “Khen khi ngồi đúng liên tục” = 2 phút, ngồi đúng 2 phút | Lumi khen |

Ghi: đạt / không đạt, thời gian thực tế. Đổi lại giá trị mặc định sau khi thử.

---

## TN5. Ánh sáng

**Dụng cụ.** Máy đo độ rọi (lux kế). Nếu chỉ có ứng dụng đo ánh sáng trên điện thoại, ghi rõ tên ứng dụng và lưu ý sai số lớn.

**Cách làm.** Tắt đèn trần, kéo rèm. Đo tại 5 điểm trên mặt bàn (giữa vùng đọc sách và 4 góc của một tờ A4 đặt trước đèn) cho mỗi chế độ màu (vàng, trung tính, trắng) ở độ sáng 100% và khoảng 50%.

| Chế độ | Độ sáng | Điểm giữa (lx) | Góc 1 | Góc 2 | Góc 3 | Góc 4 | Trung bình | Độ đồng đều (nhỏ nhất ÷ trung bình) |
|---|---|---|---|---|---|---|---|---|
| Vàng | 100% | | | | | | | |
| Trung tính | 100% | | | | | | | |
| Trắng | 100% | | | | | | | |

So sánh với mức tham khảo trong TCVN 7114-1:2008 (ISO 8995-1) cho lớp học và cho công việc đọc, viết (nhóm kiểm tra lại giá trị trong văn bản tiêu chuẩn trước khi trích dẫn).

**Tự tăng sáng.** Đang ngồi trước đèn, giảm ánh sáng phòng cho đến khi bàn tối. Bấm đồng hồ, ghi thời gian đến lúc đèn tự tăng sáng (theo thiết kế khoảng 24 s cho đến khi Pi ra lệnh, cộng thời gian ESP32 chạm/giữ, vài giây) và độ rọi trước/sau. Lặp 10 lần, trong đó một số lượt bắt đầu khi **đèn đang tắt** (thiết kế: đèn bật lên với màu đèn học, độ sáng ít nhất 70%) và một lượt khi đèn đã ≥ 90% (thiết kế: không đổi). Phần này cần khối điều khiển đèn (ESP32) đã lắp; trước đó chỉ kiểm tra được trên trạng thái đèn giả lập trong trang phụ huynh.

**Đèn học (trung tính 60%).** Đo độ rọi 5 điểm như bảng trên ở chế độ đèn học. So sánh với mức tham khảo đã dùng ở trên.

| Chế độ | Độ sáng | Điểm giữa (lx) | Góc 1 | Góc 2 | Góc 3 | Góc 4 | Trung bình | Độ đồng đều |
|---|---|---|---|---|---|---|---|---|
| Đèn học (trung tính) | 60% | chưa đo | chưa đo | chưa đo | chưa đo | chưa đo | chưa đo | chưa đo |

---

## TN6. Giọng nói

**Cách làm.** Mỗi nhóm lệnh trong bảng 26 nhóm lệnh (`TAI-LIEU-HE-THONG.md`, mục 7.7; nhóm 1–14 về đèn, giờ học, tư thế; nhóm 15–26 về Góc vui học) nói “Lu mi ơi, <lệnh>” 10 lần ở mỗi điều kiện. Nếu không đủ thời gian, ưu tiên 14 nhóm đầu và ghi rõ trong báo cáo các nhóm chưa thử. Với nhóm 15–26, ghi thêm trường hợp Lumi không nhận được câu vì từ không có trong từ điển Vosk (ví dụ “video”, “game”) và thử câu thay thế:

| Khoảng cách | Tiếng ồn |
|---|---|
| 0,5 m | `yen_tinh` |
| 1,5 m | `yen_tinh` |
| 0,5 m | `co_on` (quạt bật số lớn hoặc ti vi âm lượng vừa) |

Ghi `thuc_hien_dung` = 1 nếu Lumi làm đúng lệnh; `thoi_gian_phan_hoi_s` = từ lúc nói xong đến lúc Lumi phản hồi (đèn đổi hoặc Lumi bắt đầu nói). Có thể quay video màn hình Lumi rồi đếm thời gian trên video để chính xác hơn.

**Đánh thức nhầm.** Để Lumi chạy 30 phút cạnh ti vi hoặc khi mọi người nói chuyện bình thường (không gọi Lumi); đếm số lần Lumi tự “bíp” lắng nghe.

**Trò chuyện (nếu đã có khóa API).** Hỏi 20 câu, đo thời gian từ lúc nói xong đến lúc Lumi bắt đầu trả lời.

**Phiếu.** `docs/kiem-thu/phieu-giong-noi.csv`. **Tính:** `python docs/kiem-thu/tinh_chi_so.py giong-noi docs/kiem-thu/phieu-giong-noi.csv`. Với các lệnh mới, ghi mã lệnh theo số nhóm trong mục 7.7 của tài liệu hệ thống (ví dụ `nhom15_mo_nhac`).

---

## TN7. Trang phụ huynh và hoạt động khi mất Internet

Hệ thống không dùng dịch vụ đám mây cho dữ liệu học tập: thống kê, nhật ký và video được truyền trong mạng Wi-Fi của gia đình. Thử nghiệm này thay cho chỉ số “độ ổn định truyền dữ liệu IoT” trong đề cương.

| Kiểm tra | Cách làm | Chỉ số |
|---|---|---|
| Cập nhật sự kiện | Tạo 20 sự kiện (nhắc tư thế, rời bàn…), kiểm tra từng sự kiện có hiện trên trang phụ huynh | Số sự kiện hiện đúng / 20 |
| Mở video | Mở video trực tiếp 10 lần | Số lần thành công; thời gian đến khi thấy hình |
| Chỉ báo người xem | Mỗi lần mở video, kiểm tra màn hình Lumi hiện “Bố mẹ đang xem” | Số lần đúng / 10 |
| Mất Internet | Rút dây Internet của router (Wi-Fi vẫn bật); thử lệnh nói, nhắc tư thế, trang phụ huynh | Chức năng nào còn chạy |
| Bảo mật | Mở trang phụ huynh và địa chỉ video khi chưa đăng nhập | Phải bị yêu cầu đăng nhập |

---

## TN8. Vận hành liên tục

Chạy liên tục 2 giờ ở chế độ học (có người ngồi hoặc không), trong đó có 30 phút mở video trên trang phụ huynh. Nếu có thời gian, chạy thêm 30 phút ngoài giờ học có phát video trên màn hình Lumi hoặc phát nhạc, ghi riêng nhiệt độ và tốc độ AI tư thế (trang phụ huynh, ô Thiết bị) trong khoảng đó. Mỗi 10 phút ghi nhiệt độ CPU:

```bash
vcgencmd measure_temp
```

Sau khi chạy, đếm số lần dịch vụ camera tự phục hồi:

```bash
journalctl -u lamp-camera --since "2 hours ago" | grep -ci "restart"
```

Ghi: nhiệt độ cao nhất, số lần tự phục hồi, số lần mất hình người xem nhận thấy, các lỗi khác.

---

## TN9. Khảo sát người dùng (nếu thực hiện)

Sau khi học sinh dùng thử ít nhất 3 buổi, phát phiếu thang điểm 1–5 (1 = rất không đồng ý, 5 = rất đồng ý):

1. Lumi nhắc đúng lúc em ngồi sai.
2. Lumi nhắc không quá nhiều, không gây phiền.
3. Em hiểu Lumi nói gì.
4. Lumi giúp em ngồi đúng tư thế hơn.
5. Em muốn tiếp tục dùng Lumi.

Phụ huynh (nếu có): trang phụ huynh dễ dùng; thống kê hữu ích; yên tâm về quyền riêng tư.

Báo cáo: số người tham gia, điểm trung bình từng câu, ý kiến góp ý. Phiếu khảo sát không ghi họ tên.

Có thể bổ sung 2 câu cho Góc vui học (nếu học sinh đã dùng): 6. Em thích học từ mới và chơi trò chơi tiếng Anh cùng Lumi. 7. Giới hạn thời gian chơi mỗi ngày là hợp lý.

---

## TN10. Thao tác trên màn hình cảm ứng

**Mục đích.** Đo **tỉ lệ thao tác cảm ứng thành công** (chỉ tiêu trong mẫu Phụ lục 3, Bảng 3.2 và 4.1).

**Định nghĩa.** Một thao tác là một lần chạm có chủ đích vào một nút hoặc thẻ. Thao tác **thành công** khi màn hình phản hồi đúng chức năng của nút trong vòng 1 giây và chỉ một lần (không phải chạm lại, không kích hoạt nút bên cạnh).

**Cách làm.** Người thử (mã HSxx) làm lần lượt các thao tác dưới đây, mỗi thao tác 10 lần; người quan sát ghi số lần thành công. Ngồi ở tư thế học bình thường, chạm bằng ngón trỏ.

| Mã | Thao tác | Số lần thử | Thành công | Ghi chú |
|---|---|---|---|---|
| `den_bat_tat` | Nút bật/tắt đèn | 10 | chưa đo | |
| `den_sang` | Nút +, − độ sáng; kéo thanh độ sáng | 10 | chưa đo | |
| `den_mau` | Chọn màu ánh sáng; nút “Đèn học” | 10 | chưa đo | |
| `hoc` | Bắt đầu / kết thúc giờ học | 10 | chưa đo | |
| `noi` | Nút nói; bàn phím gõ câu | 10 | chưa đo | |
| `vui_hoc` | Mở Góc vui học, mở từng mục, nút quay lại | 10 | chưa đo | |
| `the_tu` | Lật thẻ từ, nút nghe lại, “Mình nhớ rồi” | 10 | chưa đo | |
| `tro_choi` | Chọn hình (Nghe và chọn hình), lật thẻ (Lật thẻ ghép cặp), chạm chữ cái (Xếp chữ thành từ) | 10 | chưa đo | Các nút sát mép màn hình ghi riêng |
| `phat` | Tạm dừng/phát tiếp, dừng, to/nhỏ khi nghe nhạc, truyện, video | 10 | chưa đo | |

**Tính.** Tỉ lệ thao tác cảm ứng thành công = tổng số lần thành công ÷ tổng số lần thử (ghi kèm n). Ghi riêng các thao tác dưới 90% để cải tiến giao diện.

---

## TN11. Chức năng Góc vui học

**Mục đích.** Xác nhận từng chức năng mới chạy đúng trên thiết bị thật (đạt / không đạt), ghi thời gian chờ.

| Mã | Kiểm tra | Kết quả mong đợi theo thiết kế | Kết quả | Thời gian chờ (s) |
|---|---|---|---|---|
| `sach_noi_1` | Mở một truyện đi kèm lần đầu sau khi cài | Lumi báo đang chuẩn bị (nếu chưa đọc sẵn), sau đó phát; chữ truyện hiện trên màn hình | chưa đo | chưa đo |
| `sach_noi_2` | Nghe một truyện có từ tiếng Anh `[[…]]` | Câu đang đọc được tô sáng đúng; từ tiếng Anh đọc bằng giọng Anh | chưa đo | – |
| `sach_noi_3` | Mở lại truyện đã nghe | Phát ngay (đã lưu đệm) | chưa đo | chưa đo |
| `nhac` | Nói “Lu mi ơi, mở nhạc”; “bài tiếp”; “tạm dừng”; “tiếp tục”; “tắt nhạc” | Lumi đọc tên bài rồi phát; các lệnh điều khiển đúng | chưa đo | – |
| `video` | Mở Xem video, chọn một video; nói “Lu mi ơi, tạm dừng” | Video phát trên màn hình có tiếng; lệnh tạm dừng có tác dụng; tên tác giả, giấy phép hiện dưới danh sách | chưa đo | – |
| `tu_moi` | Mở Học từ mới, chọn một chủ đề, xem 5 thẻ | Hình, từ, nghĩa, câu ví dụ đúng; Lumi đọc từ bằng giọng Anh, nghĩa bằng giọng Việt | chưa đo | – |
| `tro_choi_4` | Chơi đủ 4 trò: Nghe và chọn hình, Lật thẻ ghép cặp, Xếp chữ thành từ, Đố nhanh 60 giây | Mỗi trò kết thúc có điểm; kết quả hiện ở thẻ Giải trí & học của trang phụ huynh | chưa đo | – |
| `ky_luc` | Chơi lại một trò với điểm cao hơn | Kỷ lục được cập nhật; khuôn mặt Lumi ngạc nhiên | chưa đo | – |
| `da_thuoc` | Trả lời đúng một từ nhiều lần (đúng − sai ≥ 3), hoặc bấm “Mình nhớ rồi” | Từ được tính “đã thuộc” trên trang phụ huynh | chưa đo | – |
| `tai_len` | Phụ huynh tải lên một tệp nhạc, một truyện `.txt`, một video; rồi xóa | Xuất hiện trong danh sách trên màn hình; xóa được; nội dung đi kèm không xóa được | chưa đo | – |
| `khong_mang` | Rút Internet của router, mở lại màn hình và trang phụ huynh | Phông chữ tiếng Việt hiển thị đúng; Góc vui học vẫn dùng được | chưa đo | – |

---

## TN12. Chính sách sử dụng và ưu tiên giọng Lumi

| Mã | Cách làm | Kết quả mong đợi theo thiết kế | Kết quả |
|---|---|---|---|
| `chan_gio_hoc` | Bắt đầu giờ học (mặc định không cho phép), thử mở trò chơi, video, sách nói bằng màn hình và bằng lệnh nói | Ba mục bị khóa, Lumi giải thích; nghe nhạc và học từ mới vẫn mở được | chưa đo |
| `dang_choi_vao_hoc` | Đang chơi trò chơi thì bắt đầu giờ học | Góc vui học tự đóng, Lumi nhắc | chưa đo |
| `cho_phep` | Bật “Cho xem video, chơi game, nghe truyện trong giờ học”, thử lại | Mở được | chưa đo |
| `gioi_han` | Đặt giới hạn 5 phút, chơi trò chơi/xem video đến khi hết | Khi đủ 5 phút, Góc vui học đóng, Lumi nhắc; trò chơi và video bị khóa; số phút trên trang phụ huynh khớp đồng hồ bấm | chưa đo |
| `am_luong` | Nói “to lên”, “nhỏ lại” khi đang phát nhạc | Âm lượng tăng/giảm 15%, Lumi đọc mức âm lượng | chưa đo |
| `uu_tien_giong` | Đang phát nhạc/truyện/video thì gọi “Lu mi ơi” rồi hỏi một câu | Nội dung tạm dừng khi Lumi nghe; nhạc, truyện tạm dừng khi Lumi nói; phát tiếp sau đó | chưa đo |

Đổi lại giá trị mặc định (không cho phép trong giờ học, 45 phút) sau khi thử.

---

## TN13. Đèn học và điều khiển đèn qua ESP32

Cần khối điều khiển đèn đã lắp (đấu nối PC817 đang chờ xác nhận lắp đặt thực tế).

| Mã | Cách làm | Kết quả mong đợi theo thiết kế | Kết quả (đạt / không đạt, số lần) | Thời gian đến khi đèn ổn định (s) |
|---|---|---|---|---|
| `bat_tu_tat` | Đèn tắt, nói “Lu mi ơi, bật đèn” | Đèn bật màu trung tính, khoảng 60% | chưa đo | chưa đo |
| `den_hoc_noi` | Nói “Lu mi ơi, đèn học” từ các trạng thái khác nhau | Đèn về trung tính 60%, Lumi đọc màu và độ sáng | chưa đo | chưa đo |
| `den_hoc_nut` | Bấm nút “Đèn học” trên màn hình | Như trên | chưa đo | chưa đo |
| `vao_hoc` | Bắt đầu giờ học khi đèn đang vàng 100% | Đèn chuyển sang trung tính 60% | chưa đo | chưa đo |
| `tang_tu_tat` | Đèn tắt, nói “Lu mi ơi, tăng sáng” | Đèn bật đèn học (không phải trắng mờ) | chưa đo | chưa đo |
| `doi_mau` | Lần lượt “đèn vàng”, “đèn trắng”, “đèn trung tính”, “tắt đèn” (20 lượt) | Màu đèn thật khớp với trạng thái hiện trên trang phụ huynh | chưa đo | chưa đo |
| `bam_lien_tuc` | Bấm “+” trên màn hình 10 lần liên tiếp nhanh | Đèn không bị lệch trạng thái; ESP32 không bỏ lệnh (Pi chờ “done”) | chưa đo | chưa đo |
| `cham_de` | Chạm điểm chạm trên nóc đế 10 lần (chạm ngắn và giữ) | Đèn đổi theo vòng tắt → trắng → vàng → trung tính; trạng thái trên trang phụ huynh khớp | chưa đo | – |

**Tính.** Tỉ lệ trạng thái đèn khớp = số lượt màu/độ sáng thật khớp trạng thái hiển thị ÷ số lượt.

---

## TN14. Độ rõ giọng nói qua loa

**Mục đích.** Kiểm tra cách xử lý giọng mới (lọc thông cao, nâng vùng phụ âm, nén biên độ) với loa 8 Ω, 2 W.

**Cách làm.** Người nghe (mã) ngồi ở vị trí học, cách đèn khoảng 0,5 m. Lumi đọc 10 câu nhắc và 10 từ tiếng Anh ở mức tăng âm mặc định (12 dB) và mức cao nhất (18 dB). Người nghe viết lại câu/từ nghe được, đánh dấu nếu nghe thấy rè.

| Mức tăng âm | Số câu/từ | Số câu/từ nghe đúng | Số lần nghe rè | Mức âm đo tại vị trí ngồi (dB, nếu có máy đo) |
|---|---|---|---|---|
| 12 dB | 20 | chưa đo | chưa đo | chưa đo |
| 18 dB | 20 | chưa đo | chưa đo | chưa đo |

Ghi chú: ngày 06/12/2026 học sinh đã nghe thử loa sau khi đổi cách xử lý và nhận xét nghe được, không còn rè; đây là nhận xét định tính, chưa phải kết quả đo theo bảng trên.

---

## Kết quả kiểm thử trên máy tính (30/11/2026; KT-A chạy lại ngày 06/12/2026)

Ba phép kiểm thử dưới đây chạy trên máy tính, không cần Raspberry Pi và không có người thử, dùng đúng mã nguồn của sản phẩm (phiên bản tại commit `1d3a989`; riêng KT-A được chạy lại ngày 06/12/2026 với mã nguồn mới, xem bên dưới). Kết quả này **không thay thế** các thử nghiệm với người thật TN1–TN9: nó kiểm tra phần thuật toán, còn TN1–TN9 kiểm tra cả camera, mô hình AI, micro và người dùng thật. Chạy lại được bất cứ lúc nào bằng các lệnh ghi dưới mỗi mục.

### KT-A. Kiểm thử tự động

```bash
cd pi && python -m pytest -q
```

**Kết quả lần 1 (30/11/2026, commit `1d3a989`):** 16/16 bài đạt (thời gian chạy 12,9 s). Các bài kiểm tra lệnh nói, bộ luật nhắc nhở với đồng hồ giả lập, bộ trò chuyện (không gọi mạng) và các API web.

**Kết quả lần 2 (06/12/2026, mã nguồn sau commit `53d7730` cùng các thay đổi Góc vui học chưa commit):** 22/22 bài đạt (thời gian chạy 33,2 s, trên máy tính Windows). Thêm 6 bài so với lần 1: 5 bài của `test_media.py` (lệnh giải trí, đọc truyện, thư viện và sách nói, tiến độ tiếng Anh, chính sách trong giờ học và API) và 1 bài đèn học trong `test_web.py`.

### KT-B. Mô phỏng bộ lọc thời gian (bổ trợ cho TN2)

```bash
python docs/kiem-thu/mo_phong_bo_loc.py --luot 200 --seed 2026
```

**Cách làm.** Chương trình tạo chuỗi 17 điểm mốc cơ thể của một người ngồi trước camera (8 khung hình/giây, có rung nhẹ), gồm hai dáng: ngồi đúng và cúi đầu. Chuỗi được đưa vào đúng bộ luật nhắc nhở của Lumi (`pi/lamp_ai/rules.py`, `posture.py`) với tư thế chuẩn đã ghi nhớ. Để mô phỏng lỗi của mô hình AI, mỗi khung hình có xác suất *p* bị nhận diện nhầm (đúng thành sai hoặc ngược lại); thử với *p* = 0,05 và *p* = 0,15. Mỗi ô trong bảng là 200 lượt độc lập.

Các kịch bản:

- **Cúi ngắn d giây:** ngồi đúng 10 s, cúi d giây (1, 2, 3, 5, 8 s), rồi ngồi đúng 30 s. Có nhắc là **cảnh báo sai**.
- **Ngồi đúng 5 phút:** có nhắc là **báo nhầm**.
- **Ngồi sai kéo dài:** ngồi đúng 10 s rồi cúi 40 s. Không nhắc là **bỏ sót**; **độ trễ** là thời gian từ lúc bắt đầu cúi đến lúc nhắc.

**Bảng KT-B1.** *p* = 0,05 (mô hình nhận diện nhầm 5% số khung hình)

| T_sai (s) | Cúi 1 s | Cúi 2 s | Cúi 3 s | Cúi 5 s | Cúi 8 s | Báo nhầm khi ngồi đúng 5 phút | Bỏ sót | Độ trễ TB ± ĐLC (s) |
|---|---|---|---|---|---|---|---|---|
| 0 | 5,5% | 1,5% | 87,0% | 100% | 100% | 4,0% | 4,5% | 2,8 ± 0,3 |
| 5 | 0% | 0% | 0% | 4,0% | 100% | 0% | 0% | 7,9 ± 0,2 |
| 20 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 22,8 ± 0,2 |

**Bảng KT-B2.** *p* = 0,15 (mô hình nhận diện nhầm 15% số khung hình)

| T_sai (s) | Cúi 1 s | Cúi 2 s | Cúi 3 s | Cúi 5 s | Cúi 8 s | Báo nhầm khi ngồi đúng 5 phút | Bỏ sót | Độ trễ TB ± ĐLC (s) |
|---|---|---|---|---|---|---|---|---|
| 0 | 17,5% | 14,5% | 60,0% | 99,5% | 100% | 14,0% | 15,5% | 3,0 ± 0,5 |
| 5 | 1,0% | 0% | 0% | 22,0% | 99,5% | 0,5% | 0,5% | 8,1 ± 0,6 |
| 20 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 23,2 ± 0,6 |

*Các cột “Cúi d s” là tỉ lệ cảnh báo sai. T_sai là thời gian duy trì “Nhắc sau khi ngồi sai” (`posture_bad_seconds`).*

**Nhận xét.**

1. Không lọc (T_sai = 0), chỉ một lần cúi 3 giây đã bị nhắc ở 60–87% số lượt; khi mô hình nhận diện nhầm nhiều hơn (*p* = 0,15), Lumi báo nhầm cả khi học sinh ngồi đúng (14%).
2. Lọc 5 giây loại được các cử động dưới 3 giây nhưng vẫn nhắc khi cúi 8 giây (gần 100%).
3. Lọc 20 giây (mặc định) không có cảnh báo sai và không bỏ sót trong mọi kịch bản; đổi lại, độ trễ khoảng 23 giây.
4. Độ trễ đo được khớp với công thức lý thuyết: τ·ln 2,5 + T_sai ≈ 2,75 + T_sai (mục 7.4 của tài liệu hệ thống).
5. Ở T_sai = 0, “bỏ sót” không do thuật toán không thấy tư thế sai: một lần báo nhầm trước đó đã kích hoạt thời gian chờ giữa hai lần nhắc, nên lần nhắc đúng bị chặn.

### KT-C. Kiểm thử phần hiểu lệnh tiếng Việt trên văn bản (bổ trợ cho TN6)

```bash
python docs/kiem-thu/kiem_thu_lenh_van_ban.py
```

**Cách làm.** Mỗi câu thử đi qua đúng hai hàm của sản phẩm: bỏ câu gọi (“lu mi ơi”, “đèn ơi”) và nhận ra lệnh hay chuyển sang trò chuyện (`pi/lamp_ai/commands.py`). Bộ câu thử gồm 58 câu: 38 câu theo mẫu lệnh của 13 nhóm lệnh có tại thời điểm chạy (30/11/2026), 10 câu nói tự nhiên khác mẫu, 10 câu trò chuyện (không được hiểu nhầm thành lệnh). Phép thử không đo nhận dạng giọng nói (micro, khoảng cách, tiếng ồn); phần đó thuộc TN6. Các nhóm lệnh thêm sau ngày 30/11/2026 (đèn học và 12 nhóm của Góc vui học, nay tổng cộng 26 nhóm) **chưa có trong bộ câu thử này**: kết quả cho các nhóm mới là “chưa đo” (các lệnh giải trí có bài kiểm thử tự động riêng trong `test_media.py`, xem KT-A).

**Bảng KT-C1.** Kết quả

| Nhóm câu | Số câu | Đúng | Tỉ lệ |
|---|---|---|---|
| Câu lệnh theo mẫu | 38 | 38 | 100% |
| Câu lệnh nói tự nhiên, khác mẫu | 10 | 2 | 20% |
| Câu trò chuyện không bị hiểu nhầm thành lệnh | 10 | 10 | 100% |
| **Tổng** | **58** | **50** | **86,2%** |

Các câu chưa được nhận là lệnh: “Lumi ơi bật đèn lên giúp mình với”, “bật cái đèn lên”, “tăng độ sáng lên một chút nữa đi”, “tối quá lu mi ơi”, “đèn chói quá giảm sáng xuống giúp mình”, “tắt cái đèn đi”, “thôi lu mi im lặng đi”, “đổi sang đèn vàng cho dịu mắt”.

**Nhận xét.** Lệnh nói đúng mẫu được hiểu chính xác và câu trò chuyện không bị nhầm thành lệnh. Câu nói tự nhiên dài hoặc chen thêm từ (“cái”, “lên”, “giúp mình với”) được chuyển sang trò chuyện. Khi có Internet, bộ trò chuyện Claude vẫn điều khiển được đèn qua công cụ `set_lamp`; khi mất Internet, các câu này chưa được thực hiện. Hướng cải tiến: bỏ các từ đệm thường gặp trước khi so khớp, nới giới hạn độ dài câu, thêm mẫu câu.

---

## Công thức tính chỉ số

Với một loại tình huống X (ví dụ “cúi đầu”):

| Ký hiệu | Ý nghĩa |
|---|---|
| TP | Thật là X, hệ thống báo X (đúng) |
| FP | Thật không phải X, hệ thống báo X (báo nhầm) |
| FN | Thật là X, hệ thống không báo X (bỏ sót) |

| Chỉ số | Công thức | Ý nghĩa dễ hiểu |
|---|---|---|
| Accuracy | Số lượt đúng ÷ tổng số lượt | Tỉ lệ đoán đúng chung |
| Precision | TP ÷ (TP + FP) | Khi Lumi báo X, bao nhiêu phần đúng là X |
| Recall | TP ÷ (TP + FN) | Trong các lần thật sự là X, Lumi phát hiện được bao nhiêu phần |
| F1 | 2 × Precision × Recall ÷ (Precision + Recall) | Cân bằng giữa báo nhầm và bỏ sót |
| F1 trung bình | Trung bình cộng F1 của các loại | Chỉ số chung, dùng cho Bảng 3.2 |
| Tỉ lệ cảnh báo sai | Số lượt `ngan` có nhắc ÷ số lượt `ngan` | Dùng cho TN2 |
| Độ trễ trung bình | Trung bình `thoi_gian_nhac_s` các lượt nhận diện đúng | Thời gian phản hồi cảnh báo |
| Tỉ lệ thao tác cảm ứng thành công | Số lần chạm thành công ÷ tổng số lần chạm (TN10) | Dùng cho Bảng 3.2, 4.1 |
| Số tình huống AI nhận diện thành công | Số tình huống (trong 7 tình huống tư thế của TN1 và 5 tình huống điện thoại của TN3) đạt Recall ≥ ngưỡng nhóm chọn | Dùng cho Phụ lục 4; ghi rõ ngưỡng đã chọn |

Khi báo cáo, ghi kèm số lượt (n) và điều kiện thử; nếu số lượt ít (dưới 20 mỗi loại), nêu rõ kết quả chỉ mang tính sơ bộ.
