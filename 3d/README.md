# Đế in 3D của LUMI LAMPS 2.0

Đế đèn in 3D chứa toàn bộ linh kiện điện tử, giữ lại cổ ngỗng và chao đèn của đèn Sunhouse APEX APE-01LED. Mô hình viết bằng mã Python (build123d) cho công cụ [text-to-cad](https://texttocad.dev) (`cad`), nên mọi kích thước là tham số sửa được ở đầu tệp `src/lamp_ai.py`.

Mô tả chi tiết, hình vẽ và hướng dẫn lắp: `docs/TAI-LIEU-HE-THONG.md`, mục 3.7.

## Tệp

| Tệp | Nội dung |
|---|---|
| `src/lamp_ai.py` | Mô hình: thân đế (`lamp_ai_body`), tấm đáy (`lamp_ai_bottom_plate`), đế không linh kiện (`lamp_ai_base`), cụm lắp ráp đầy đủ có linh kiện và đèn (`lamp_ai_assembly`) |
| `src/check_screen.py` | Kiểm tra màn hình 5 inch khớp mặt trước, không bị che vùng hiển thị, đủ chỗ cho đầu cắm |
| `src/check_sensors.py` | Kiểm tra 2 lỗ micro thông, camera không bị vỏ che, khe hở từng linh kiện tới vỏ |
| `STL/lamp_ai_body.stl` | Thân đế, để in |
| `STL/lamp_ai_bottom_plate.stl` | Tấm đáy, để in |

## Chạy mô hình và kiểm tra

Cài công cụ `cad` (một lần): `uv tool install cad`, rồi `cad server start`.

```bash
cd 3d
cad run src/lamp_ai.py          # dựng các mô hình, in ra mã tài liệu (id) và đường dẫn xem trên trình duyệt
cad run src/check_screen.py     # kiểm tra lắp màn hình
cad run src/check_sensors.py    # kiểm tra micro, camera, khe hở linh kiện
cad model dfm <id-thân-đế> --process printing --technology fdm --material petg   # kiểm tra khả năng in
cad model export <id-thân-đế> STL/lamp_ai_body.stl          # xuất lại STL sau khi sửa tham số
cad model export <id-tấm-đáy> STL/lamp_ai_bottom_plate.stl
```

## In

| Mục | Giá trị |
|---|---|
| Vật liệu | PETG trắng, FDM |
| Thân đế | In đứng trên miệng hở phía dưới; trần cần vật đỡ (support). Kích thước 290 × 149 × 152 mm: cần máy in có bàn in từ 300 × 300 mm, hoặc chia đôi thân |
| Tấm đáy | In nằm phẳng |
| Khối lượng nhựa ước tính (100% đặc theo thể tích mô hình, PETG 1,27 g/cm³) | Thân ≈ 573 g, tấm đáy ≈ 306 g, chưa tính vật đỡ |

## Trước khi in

- Đo linh kiện thật và sửa hằng số tương ứng (đầu tệp `src/lamp_ai.py`): mọi kích thước không ghi nguồn là giả định, ví dụ vỏ nhôm Pi (`PI_CASE`), lỗ cổ ngỗng (`LAMP_HOLE_D`), khoảng cách 2 micro ReSpeaker (`MIC_SPACING`), mạch nguồn (`DRIVER`).
- Góc ngẩng camera `CAM_ELEV` đang là 0° (nhìn ngang, ống kính cao 127,5 mm so với mặt bàn). Khi học sinh ngồi thẳng cách 40–50 cm, khung hình chỉ lên tới 31–35 cm trên mặt bàn, có thể mất phần đầu. Nên đặt `CAM_ELEV = 15` (khung hình 5–54 cm trên mặt bàn ở 50 cm), chạy lại `check_sensors.py` rồi xuất lại STL.
