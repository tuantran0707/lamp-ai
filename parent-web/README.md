# Lumi · Trang phụ huynh

Ứng dụng Next.js và cơ sở dữ liệu PostgreSQL chạy trên máy chủ riêng. Pi tiếp tục chạy giao diện Lumi trên màn hình cảm ứng, nhận diện và điều khiển ESP32 qua USB. Máy chủ không cần biết IP của Pi.

```mermaid
flowchart LR
    Parent[Trình duyệt phụ huynh] <-->|HTTPS| Web[Next.js]
    Web <--> DB[(PostgreSQL)]
    Pi[Raspberry Pi] <-->|HTTPS do Pi khởi tạo| Web
    ESP[ESP32] <-->|USB serial| Pi
```

## Khởi chạy

1. Dùng Node.js 22+ và tạo một cơ sở dữ liệu PostgreSQL. Sao chép `.env.example` thành `.env.local` hoặc khai báo các biến tương ứng trên máy chủ.
2. Đặt `LUMI_WEB_ORIGIN` là địa chỉ HTTPS của web. Khi chạy thử tại máy, dùng `http://127.0.0.1:3000`. Đặt mật khẩu phụ huynh tối thiểu 12 ký tự. Tạo riêng `LUMI_SESSION_SECRET` và `LUMI_DEVICE_TOKEN` với `node -e "console.log(require('node:crypto').randomBytes(32).toString('hex'))"` cho mỗi khóa.
3. Trong thư mục `parent-web`, chạy `npm ci`, `npm run setup`, `npm run build` rồi `npm start`. Với Docker, chạy lệnh setup một lần có cùng biến môi trường trước khi đưa web vào sử dụng. Đặt HTTPS tại dịch vụ lưu trữ hoặc reverse proxy.
4. Trên Pi chạy bản ứng dụng mới, đặt `LUMI_CLOUD_URL=https://...` và `LUMI_DEVICE_TOKEN` trong `/etc/lamp-ai/secrets.env`. Token phải trùng với máy chủ. Sau đó chạy `sudo systemctl restart lamp-brain`. Trang `/parent/` trên Pi chuyển sang địa chỉ web. Kết nối đến máy chủ chỉ cần chiều đi qua HTTPS.

Mỗi cấu hình phục vụ một gia đình và một Pi. ESP32 tiếp tục gửi trạng thái hiện tại qua Pi. Nếu firmware chỉ ước tính trạng thái đèn, dashboard hiển thị nhãn tương ứng.

Mục Cài đặt có bốn nhóm. Hồ sơ và giọng nói có ba lựa chọn, Nhắc nhở khi học có bốn, Đèn học có bốn và Vui học có ba. Mỗi nhóm lưu riêng, Pi xác nhận sau khi ghi cấu hình.

## Vercel

Khi import toàn bộ repo, để **Root Directory** là thư mục gốc. Cấu hình `vercel.json` ở gốc chọn **Next.js** và build ứng dụng trong `parent-web`. Nếu dự án Vercel đã chọn `parent-web` làm Root Directory, cấu hình trong thư mục đó cũng hoạt động. Để **Output Directory** ở mặc định của Next.js. Nhánh `main` dùng cho Production, nhánh `development` dùng cho Preview.

Bật **Automatically expose System Environment Variables** để web nhận địa chỉ Vercel mặc định. Nếu dùng tên miền riêng, đặt `LUMI_WEB_ORIGIN` theo địa chỉ HTTPS đó.

Trong môi trường **Production** hoặc **Preview**, đặt `DATABASE_URL` trỏ đến PostgreSQL của môi trường đó và khai báo `LUMI_PARENT_PASSWORD`, `LUMI_SESSION_SECRET`, `LUMI_DEVICE_TOKEN`. Chạy `npm run setup` một lần với URL cơ sở dữ liệu tương ứng để tạo bảng trước khi đăng nhập. Nếu dùng Deployment Protection, cấu hình quyền truy cập phù hợp để Pi gọi được `/api/device/sync`. Pi nên dùng địa chỉ cố định để tiếp tục đồng bộ sau lần deploy tiếp theo.

Sau khi cập nhật tính năng thư viện, chạy lại `npm run setup` với cùng `DATABASE_URL` để tạo bảng tải tệp. Có thể gửi truyện TXT UTF-8 hoặc audio cho Sách nói và Âm nhạc khi Pi trực tuyến, mỗi tệp tối đa 3 MB. Sau khi Pi báo nhận, bản tạm được xóa khỏi cơ sở dữ liệu. Mục Video hiện chỉ hiển thị thư viện. Web lưu bản sao hồ sơ và lịch gần nhất đã đồng bộ từ Pi. Nội dung cuộc trò chuyện và lời nhắn không xuất hiện trong mục hoạt động.

## Xem camera Raspberry Pi từ xa

Với một gia đình, dùng **MediaMTX HLS qua Tailscale Serve**. Cách này dùng luồng `cam` sẵn có của Pi và mở trang xem riêng qua HTTPS trong mạng Tailscale. HLS có độ trễ cao hơn WebRTC. Tách luồng camera khỏi Vercel để web phụ huynh không phải chuyển tiếp video liên tục.

1. Cài Tailscale trên Pi và thiết bị của phụ huynh. Đăng nhập vào cùng tailnet và giới hạn quyền truy cập Pi cho đúng người được xem.
2. Kiểm tra `systemctl is-active mediamtx`. Đặt `hlsAddress: 127.0.0.1:8888` trong cấu hình MediaMTX, sau đó khởi động lại MediaMTX. Địa chỉ này chỉ cho chương trình trên Pi kết nối trực tiếp.
3. Trên Pi chạy `sudo tailscale serve --bg 8888`. Proxy kết nối từ localhost, vốn đã được MediaMTX cho đọc luồng, nên kiểm tra quyền truy cập tailnet trước khi chia sẻ.
4. Trên điện thoại đã bật Tailscale, mở URL được in ra và thêm `/cam/`. Thử lại bằng 4G để xác nhận xem được từ xa.
5. Để thêm nút xem từ web Lumi, đặt `LUMI_CAMERA_URL` trên Vercel thành URL đầy đủ `https://<tên-pi>.<tailnet>.ts.net/cam/` rồi redeploy. Nút này mở trang camera riêng trong tab mới.

Xem [Tailscale Serve](https://tailscale.com/docs/reference/tailscale-cli/serve) và [MediaMTX trên trình duyệt](https://mediamtx.org/docs/read/web-browsers). Nếu cần độ trễ thấp và xem trực tiếp trong web mà không dùng Tailscale, dùng dịch vụ WebRTC hoặc MediaMTX riêng với HTTPS, xác thực người xem và cấu hình ICE/TURN.

## Đồng bộ qua HTTP

| Endpoint | Vai trò |
| --- | --- |
| POST /api/login | Xác thực mật khẩu, trả cookie phiên HTTP-only |
| GET /api/dashboard | Trạng thái thiết bị, thống kê 7 ngày và kết quả lệnh |
| POST /api/commands | Tạo lệnh điều khiển, nhận ID để theo dõi kết quả |
| POST /api/device/sync | Pi gửi nhanh trạng thái và xác nhận lệnh, máy chủ trả lệnh đang chờ |
| POST /api/logout | Xóa cookie phiên |

Pi gửi dữ liệu khoảng 2 giây một lần. Máy chủ ngừng nhận lệnh mới khi Pi ngoại tuyến. Lệnh đang chờ hết hạn sau 12 giây. Lệnh đã giao mà không có xác nhận hiển thị “chưa nhận được xác nhận” sau 20 giây, máy chủ không phát lại. Pi có thể báo kết quả khi mạng phục hồi trong cửa sổ 5 phút. Ảnh camera, âm thanh, video trực tiếp và nội dung trò chuyện được xử lý ở Pi. Web nhận tình trạng camera, micro, ESP32, nhật ký sự kiện đã lọc và tên gọi dùng trong Cài đặt.

## Pomodoro

Chế độ Khởi động học 15 phút và nghỉ 5 phút. Cân bằng học 25 phút và nghỉ 5 phút. Tập trung lâu học 40 phút và nghỉ 10 phút. Có thể đặt từ 1 đến 4 vòng, nghỉ giữa hai vòng. Lịch mới áp dụng từ buổi tiếp theo. Pi đếm giờ kể cả khi mạng mất và tạm ngưng tính phút học trong giờ nghỉ. Nếu Pi khởi động lại giữa buổi, phiên đang chạy kết thúc và lịch đã lưu vẫn còn.
