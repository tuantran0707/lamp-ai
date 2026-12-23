# Firmware ESP32-S3: điều khiển đèn APEX-01

Nạp bằng **Arduino IDE**:
- Board: **ESP32S3 Dev Module** (Arduino-ESP32 **core 3.x**).
- Với ESP32-S3 Super Mini dùng cổng USB trực tiếp, chọn **USB Mode → Hardware CDC and JTAG**, **USB CDC On Boot → Enabled** và **Flash Size → 4MB** cho bản flash 4 MB.
- Thư viện: **ArduinoJson 7.x** (cài từ Library Manager).
- Mở `lamp_controller/lamp_controller.ino`, chọn phương án trong `config.h`, rồi bấm Upload.

## Kết nối với Raspberry Pi

**Nên dùng cáp USB** nối ESP32 với Pi. Cáp này vừa cấp nguồn vừa truyền dữ liệu. Pi tự tìm `/dev/ttyUSB0` hoặc `/dev/ttyACM0` và kiểm tra firmware bằng lệnh `ping`. Khi chưa có ESP32, Pi chạy chế độ **giả lập**: giao diện vẫn hoạt động, chỉ là không có đèn thật.

Giao thức là JSON, mỗi dòng một lệnh, tốc độ 115200:

```
Pi  -> ESP32: {"cmd":"set","power":true,"bright":70,"mode":"warm"}   mode: warm | neutral | cool
ESP32 -> Pi : {"evt":"state","power":true,"bright":70,"mode":"warm","src":"touch","estimated":false}
```

LED ở `PIN_LED_WATCH` (GPIO2) sáng khi phụ huynh đang xem camera. Đây là đèn báo quyền riêng tư cho bé.

## Phương án A: `DRIVER_PWM` (khuyên dùng)

ESP32 thay mạch cảm ứng gốc: tự đọc lò xo cảm ứng và tự điều khiển LED.

```
Lò xo cảm ứng ──(dây ngắn < 15cm)── GPIO4 (T4)
GPIO6 ──[100Ω]── Gate MOSFET #1 (AO3400/IRLZ44N) ── Drain → (-) dải LED vàng
GPIO7 ──[100Ω]── Gate MOSFET #2                    ── Drain → (-) dải LED trắng
Gate ──[10kΩ]── GND (giữ tắt khi ESP32 khởi động);  Source MOSFET → GND chung
(+) dải LED → nguồn LED của đèn (giữ nguyên mạch dòng/điện trở hạn dòng gốc)
```

- **Chạm nhả:** vàng → trung tính → trắng → tắt. Có thể bỏ trạng thái "tắt" bằng `TAP_CYCLE_INCLUDES_OFF`.
- **Giữ:** tăng sáng; giữ lần sau thì giảm sáng, giống đèn gốc.
- PWM 20 kHz nên không nhấp nháy, an toàn cho mắt. Trạng thái được lưu lại khi mất điện.
- ⚠️ Cần đo điện áp và dòng của dải LED trước khi chọn MOSFET. Nếu mạch gốc dùng IC dòng không đổi, hãy giữ phần đó và chỉ đưa PWM vào chân điều khiển của IC.

## Phương án B: `DRIVER_TOUCHSIM` (mặc định, không can thiệp mạch đèn)

ESP32 "chạm hộ" vào vùng cảm ứng, giống như ngón tay.

> Đèn Sunhouse Apex APE-01LED chạy bằng **adapter 12V**, nên bên trong chỉ có điện áp thấp. Cả Cách 0 (không mở đèn) và Cách 1 (nối vào lò xo, GND lấy ở cực âm jack 12V) đều dùng được. Nên thử Cách 0 trước.
> ⚠️ Với đèn **cắm thẳng 220V** (không có adapter): chỉ dùng Cách 0, không mở đèn.
>
> **Module PC817 1 kênh mua sẵn:** chọn bản **3V–5V**; bản 12V cần tín hiệu 12V nên ESP32 (3.3V) không kích được. Chỉ dùng chân **OUT** và **GND** ở phía ra, **bỏ trống chân VCC** phía ra. Nếu module kích ở mức thấp (đèn báo sáng khi chân IN = GND), đặt `SIM_ACTIVE_LOW true`.

```
Cách 0 (cho đèn 220V, không mở đèn): miếng đồng dán ngoài + PC817
  GPIO4 ──[330Ω]── PC817 chân 1 ;  PC817 chân 2 ── GND ESP32 ;  GPIO4 ──[10k]── GND
  Miếng băng keo đồng (khoảng 1.5x1.5cm, dán đúng chỗ biểu tượng cảm ứng)
     ── dây ngắn ── PC817 chân 4 (C) ;  PC817 chân 3 (E) ── GND ESP32
  Không cần tụ: lớp vỏ nhựa chính là tụ. Cắm ESP32 vào Pi trước, rồi mới cắm điện đèn.
  Nếu đèn không nhận: tăng kích thước miếng đồng, ép sát hơn, hoặc nối GND ESP32 vào vật kim loại lớn.
```

Với đèn chạy nguồn thấp (USB hoặc adapter) có thể nối thẳng vào lò xo:

```
Cách 1: PhotoMOS TLP222A / AQY212 (hoặc PC817)
  GPIO4 ──[330Ω]── LED(+) ;  LED(−) ── GND ESP32 ;  GPIO4 ──[10k]── GND
  Lò xo ──[220pF..1nF]── chân ra 1 ;  chân ra 2 ── GND của đèn
Cách 2: MOSFET 2N7002 (cần chung GND với đèn)
  GPIO4 ── Gate (+10k xuống GND) ; Drain ──[tụ]── Lò xo ; Source ── GND
Cách 3 (test nhanh, không cần linh kiện, cần chung GND): GPIO4 ──[tụ]── Lò xo
  đặt SIM_OPEN_DRAIN true trong config.h
```

**Cân chỉnh** bằng Serial Monitor (115200, chế độ "Newline"):
- `{"cmd":"press","ms":150}`: chạm nhả một lần.
- `{"cmd":"press","ms":5000}`: giữ 5 giây. Dùng để đo `SIM_HOLD_DETECT_MS` và `SIM_RAMP_FULL_MS`.
- `{"cmd":"set","mode":"cool"}` và `{"cmd":"set","bright":30}`: thử lệnh thật.
- `{"cmd":"assume","power":true,"bright":100,"mode":"warm","next_up":false}`: báo lại trạng thái thật khi bé đã tự chạm vào đèn.

**Điểm chạm trên đế in 3D** (`PIN_PAD`, mặc định GPIO5): trong đế 3D, bo mạch đèn nằm bên trong nên lò xo gốc bị che. Dán mô-đun TTP223 dưới lõm chạm trên nóc đế:

```
TTP223: VCC ── 3V3 ESP32 ;  GND ── GND ESP32 ;  OUT ── GPIO5
```

Khi hàng đợi lệnh rảnh, ESP32 đóng PC817 suốt lúc ngón tay chạm, đèn phản ứng như được chạm trực tiếp. Khi nhả tay, ESP32 cập nhật trạng thái ước tính (chạm ngắn hơn `SIM_HOLD_DETECT_MS`: màu kế tiếp; giữ lâu hơn: đổi độ sáng) và gửi trạng thái với `"src":"touch"`. Chạm trong lúc đang chạy lệnh từ Pi bị bỏ qua. Mô-đun kích mức thấp thì đặt `PAD_ACTIVE_HIGH false`; không dùng thì đặt `PIN_PAD -1`.

Trạng thái đèn là **ước tính** (`estimated: true`). Hệ thống có cảm biến BH1750 GY-302 để đo độ rọi xung quanh; tuy nhiên firmware hiện tại chưa đọc cảm biến này. Số đo lux có thể bổ sung thông tin về ánh sáng môi trường sau khi tích hợp, nhưng không trực tiếp xác nhận màu hoặc trạng thái bật/tắt của đèn.
