# SỐ LIỆU DỰ KIẾN – KHÔNG NỘP, KHÔNG CHÉP VÀO PHỤ LỤC

> Tệp này chỉ dùng để **hình dung kết quả có thể đạt được** trước khi thử thật, để lên kế hoạch kiểm thử và chuẩn bị cách cải tiến. Mọi con số dưới đây là **giả định**, ước lượng từ thông số cấu hình, công thức trong mã nguồn, kết quả mô phỏng ngày 30/11/2026 và hiểu biết chung về các mô hình đã dùng. **Không phải số đo.** Phụ lục 3, 4 chỉ được điền bằng số đo thật theo `docs/KE-HOACH-KIEM-THU.md`.

Cách đọc mỗi bảng:

- **Dự kiến:** giá trị hay gặp nhất.
- **Khoảng:** phạm vi kết quả thật nhiều khả năng rơi vào.
- **Căn cứ:** vì sao ước lượng như vậy.
- **Khi nào kém hơn:** điều kiện làm kết quả xấu đi.

---

## 1. Tổng hợp nhanh

| Chỉ tiêu (Bảng 3.2 / 4.1) | Mục tiêu | Dự kiến | Khoảng | Khả năng đạt mục tiêu |
|---|---|---|---|---|
| F1 trung bình nhận diện tư thế (7 tình huống) | ≥ 0,85 | 0,85 | 0,78 – 0,90 | Sát ngưỡng: phụ thuộc “chống cằm” và “lệch vai” |
| Thời gian từ lúc ngồi sai đến lúc nhắc (T_sai = 20 s) | ≈ 23 s | 24 s | 23 – 26 s | Đạt |
| Cảnh báo sai với chuyển động ngắn 2–8 s: 0 s / 5 s / 20 s | Giảm rõ khi có lọc | 55% / 20% / 2% | 35–75% / 10–30% / 0–5% | Đạt (điểm mạnh nhất của đề tài) |
| Bỏ sót khi ngồi sai kéo dài 40 s (T_sai = 20 s) | Thấp | 5% | 0 – 12% | Đạt |
| Phát hiện đúng việc dùng điện thoại | [nhóm chọn] | 65% | 45 – 80% | Rủi ro: điện thoại nhỏ trong ảnh 384×216 |
| Báo nhầm điện thoại khi không cầm | Thấp | 3% | 0 – 8% | Đạt |
| Độ rọi mặt bàn, mức sáng nhất, cách chân đèn 30 cm | ≥ 300–500 lx (TCVN 7114-1) | 600 lx | 400 – 900 lx | Nhiều khả năng đạt; phụ thuộc chiều cao đầu đèn |
| Lệnh nói đúng (0,5 m, yên tĩnh) | [nhóm chọn] | 92% | 85 – 97% | Đạt |
| Lệnh nói đúng (1,5 m, có quạt hoặc TV) | – | 75% | 60 – 88% | Trung bình |
| Thời gian phản hồi lệnh nói (từ lúc nói xong) | < 2 s | 1,5 s | 1,2 – 2,0 s | Đạt, sát ngưỡng |
| Thời gian Claude bắt đầu trả lời | – | 4 s | 3 – 7 s (Opus); 2 – 4 s (Haiku) | – |
| Sự kiện hiển thị đúng trên trang phụ huynh | 100% | 100% | 97 – 100% | Đạt |
| Hoạt động khi mất Internet | Lệnh nói, nhắc nhở, trang phụ huynh chạy | Đạt; chỉ trò chuyện ngừng | – | Đạt |
| Vận hành liên tục | ≥ 4 giờ | 4 giờ, 0–2 lần tự phục hồi camera | – | Đạt nếu cơ chế tự phục hồi chạy đúng |
| Mức hài lòng (khảo sát, thang 5) | – | 4,2 | 3,8 – 4,6 | Không dự đoán chắc được |

---

## 2. TN1 – Nhận diện tư thế: F1 dự kiến từng tình huống

| Tình huống | F1 dự kiến | Khoảng | Căn cứ | Khi nào kém hơn |
|---|---|---|---|---|
| Ngồi đúng | 0,88 | 0,82 – 0,93 | Có tư thế chuẩn riêng; làm mượt τ = 3 s | Chưa ghi nhớ tư thế; đổi ghế, đổi chỗ ngồi |
| Rời bàn | 0,98 | 0,95 – 1,00 | Chỉ cần không thấy đủ 3/5 điểm mũi, mắt, vai | Người khác đi ngang khung hình |
| Ngồi quá gần | 0,90 | 0,85 – 0,95 | Khoảng cách hai mắt tăng rõ (> 1,3 lần) | Camera lệch; người thử đeo kính phản quang |
| Cúi đầu | 0,85 | 0,78 – 0,92 | Mũi hạ gần vai rõ rệt | Cúi nhẹ; camera đặt thấp |
| Nghiêng đầu | 0,88 | 0,80 – 0,94 | Góc đường nối hai mắt thay đổi > 15° | Nghiêng kèm quay mặt (một mắt bị che) |
| Lệch vai | 0,75 | 0,62 – 0,85 | Điểm vai bị bàn, tay áo che; độ tin cậy thấp | Áo rộng; vai ra ngoài khung hình |
| Chống cằm | 0,70 | 0,55 – 0,82 | Cần thấy cổ tay; cổ tay hay bị che hoặc ngoài khung | Camera hẹp; chống bằng khuỷu tay xa mặt |
| **F1 trung bình** | **0,85** | **0,78 – 0,90** | | |

Cách tăng F1 nếu thử thật thấp: đặt camera cao hơn và lùi xa để thấy cả hai vai và cổ tay; ghi nhớ tư thế lại cho từng người; nới ngưỡng `shoulder_tilt_deg` (10° → 12°).

---

## 3. TN2 – Đối chứng bộ lọc thời gian (với người thật)

Mô phỏng ngày 30/11 cho kết quả lý tưởng; với người thật, nhận diện nhầm nhiều hơn, cử động đa dạng hơn (uống nước, vươn vai không làm bật cờ “cúi đầu”).

| Cấu hình | Cảnh báo sai (lượt ngắn 2–8 s) | Bỏ sót (giữ 40 s) | Độ trễ trung bình |
|---|---|---|---|
| 0 s | 55% (35–75%) | 5% (0–15%) | 3,5 s (3–5 s) |
| 5 s | 20% (10–30%) | 3% (0–10%) | 8,5 s (8–10 s) |
| 20 s | 2% (0–5%) | 5% (0–12%) | 24 s (23–26 s) |

Nhận xét dự kiến: bộ lọc 20 s giảm cảnh báo sai hơn 20 lần so với không lọc, đổi lại chậm hơn khoảng 20 s. Đây là kết quả nên làm nổi bật trong báo cáo, **nếu số thật xác nhận**.

---

## 4. TN3 – Điện thoại

| Vị trí điện thoại | Phát hiện đúng dự kiến | Căn cứ |
|---|---|---|
| Cầm ngang mặt (gọi, xem gần) | 80% (65–90%) | Điện thoại to trong ảnh, gần mũi |
| Cầm trước ngực, nhìn xuống | 65% (45–80%) | Gần cổ tay; điện thoại nhỏ, nghiêng |
| Đặt trên bàn, bấm bằng tay | 45% (25–65%) | Nhỏ, góc nhìn dẹt; hay bị tay che |
| Để dưới gầm bàn | 5% (0–15%) | Ngoài khung hình |
| **Trung bình** | **65%** | |

Thời gian từ lúc cầm đến lúc nhắc: 12–15 s (lý thuyết 11,8 s + dò mỗi 1 s).

---

## 5. TN5 – Ánh sáng (đèn Sunhouse APE-01LED, 3 chế độ màu)

| Chế độ | Độ rọi dự kiến ở mức sáng nhất, 30 cm | Nhiệt độ màu dự kiến |
|---|---|---|
| Vàng | 450 lx (300–700) | ≈ 3000 K |
| Trung tính | 550 lx (350–800) | ≈ 4000 K |
| Trắng | 600 lx (400–900) | ≈ 6000 K |

Tự tăng sáng khi bàn tối: bắt đầu tăng sau 20–25 s kể từ khi tắt đèn phòng.

---

## 6. TN6 – Giọng nói

| Điều kiện | Gọi “Lu mi ơi” được nhận | Lệnh thực hiện đúng |
|---|---|---|
| 0,5 m, yên tĩnh | 95% (88–99%) | 92% (85–97%) |
| 1,5 m, yên tĩnh | 88% (78–95%) | 85% (75–93%) |
| 1,5 m, có quạt hoặc TV | 75% (60–88%) | 75% (60–88%) |

- Gọi nhầm (Lumi tự thức khi không ai gọi): 0–2 lần mỗi giờ.
- Thời gian phản hồi: 0,9 s chờ im lặng + 0,2–0,5 s nhận dạng + 0,1–0,3 s phát câu đã đọc sẵn ≈ 1,2–1,7 s.

---

## 7. Kế hoạch thử thật vừa sức trong 1 buổi (gợi ý)

| Thử nghiệm | Số lượt gợi ý | Thời gian ước tính |
|---|---|---|
| TN1: 7 tình huống × 10 lượt × 2 người thử | 140 | 2,5 – 3 giờ |
| TN2: 3 cấu hình × (10 ngắn + 5 kéo dài) × 1 người | 45 | 45 phút |
| TN3: 4 vị trí × 10 lượt | 40 | 30 phút |
| TN5: 3 chế độ × 3 điểm đo (cần lux kế hoặc ứng dụng đo sáng) | 9 | 15 phút |
| TN6: 13 lệnh × 3 điều kiện × 2 lần | 78 | 45 phút |
| TN7: 20 sự kiện, rút dây mạng | 20 | 20 phút |

Số lượt ít hơn mục tiêu 50 lượt mỗi tình huống thì ghi rõ “kết quả sơ bộ” trong báo cáo, như hướng dẫn ở `KE-HOACH-KIEM-THU.md`.
