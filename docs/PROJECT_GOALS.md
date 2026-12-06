# PROJECT_GOALS — Mục tiêu & Phạm vi Dự án

## 1. Tầm nhìn & Định vị
**Old Trafford Pixel Art Fan Hub & 3D Tour** là website fan phi thương mại (*unofficial fan project*, không liên kết, tài trợ hay đại diện chính thức cho Manchester United F.C.) deploy thuần tĩnh lên **GitHub Pages (`github.io`)**.

- **Định hướng giao diện**: **Pixel Art Design** đậm chất hoài cổ kết hợp **Web Desktop-First**, ưu tiên vận hành mượt mà trên **máy tính phổ thông không có GPU rời** (đã kiểm chứng phần cứng mục tiêu: `Intel Core i3-1115G4`, `7.7 GB RAM`, đồ họa tích hợp `Intel UHD Graphics`).
- **Kiến trúc tải nhẹ thông minh**: Vào trang mở ngay Hub Pixel Art 2D (`60 FPS`, không ngốn RAM/VRAM); mô hình 3D Old Trafford (`3.961 MB` Hub `.glb`, `73,981` ghế) chỉ nạp khi người dùng mở khu vực tham quan 3D, đi kèm chế độ **iGPU Lightweight** + **Pixel Art Retro Filter**.

---

## 2. Bốn Trụ cột Nội dung Chính

1. **Mô phỏng Sân vận động Old Trafford 3D *(Interior – Exterior – Sảnh lớn – Công viên & Khuôn viên xung quanh)***:
   - Mặt sân FIFA `105 × 68 m` tại tâm `(0, 0, 0)`, 4 khán đài `1:1m` nối thông liên tục, Hầm `1910`, Hầm cầu thủ `SW 45°`, 4 phòng hậu trường (`Home/Away Dressing`, `Mixed Zone`, `Press`), Đại sảnh Bảo tàng/VIP, Quảng trường Sir Matt Busby & **Công viên / Khuôn viên cây xanh đường dạo quanh sân** (`00_site_context.glb`).
   - Hỗ trợ đi bộ 1st/3rd person (`1.75m`, tầm mắt `1.62m`) và chế độ iGPU nhẹ + Pixel Filter cho máy không card rời.

2. **Matchday Hub *(Schedule Automation)* & Bảo tàng Áo đấu qua các mùa *(Không bán hàng)***:
   - **Lịch thi đấu, Bảng xếp hạng & Tin mới nhất**: Tự động cập nhật định kỳ qua **GitHub Actions Cron (`sync-matchday.yml`)** vào `src/data/live/*.json` và tự build lại lên `github.io` (luôn có fallback JSON tĩnh, 0 lộ key).
   - **Giới thiệu Áo đấu CLB (`src/data/kits.json` & Phòng trưng bày `KitArchiveScene`)**: Trưng bày các mẫu áo Home/Away/Third lịch sử qua sprite Pixel Art SVG và khu trưng bày 3D — **hoàn toàn phi thương mại, không giá bán, không giỏ hàng**.

3. **Lịch sử Đội bóng từ thời xa xưa (`1878 → nay`)**:
   - Biên niên sử tương tác dạng **Pixel Art Timeline** từ **Newton Heath (1878)**, khánh thành **Old Trafford (1910)**, thế hệ **Busby Babes & Thảm họa Munich (1958)**, **Vô địch châu Âu (1968)**, **Cú ăn ba (1999)**, kỷ nguyên **Sir Alex Ferguson** đến hiện đại (`src/data/history.json` & `src/data/munich.json`).

4. **Toàn bộ Danh hiệu đã đạt được (`Honours / Trophy Cabinet`)**:
   - Thư viện Pixel Art tổng hợp **toàn bộ danh hiệu CLB** (`src/data/trophies.json`: Giải VĐQG, FA Cup, League Cup, Champions League / C1, Europa League, C2, Club World Cup, Community Shield...), kèm số lần vô địch, năm đoạt cúp, nguồn đối chiếu và lối vào xem 3D trong Phòng Cúp.

---

## 3. Ngoài Phạm vi (Non-Goals)
- **Không bán hàng / Không E-commerce**: Không tích hợp giỏ hàng, không cổng thanh toán Stripe, không backend Node.js/Express riêng (chạy tĩnh 100% trên `github.io`).
- **Không** tự dựng sân vận động hay nội thất bằng khối hộp cơ bản (`BoxGeometry`) ghép nối thủ công.
- **Không** nhúng logo bản quyền, ảnh cầu thủ hay tài sản bên thứ ba khi chưa xác nhận giấy phép tại `ASSETS_LICENSES.md`.
- **Không** hardcode dữ liệu trận đấu, áo đấu, cúp hay cột mốc lịch sử trong `.tsx` — 100% đặt tại `/src/data/*.json`.

---

## 4. Chỉ số Mục tiêu (KPIs)
| Chỉ số | Mục tiêu bắt buộc |
|---|---|
| Nền tảng triển khai | 100% Static Web SPA trên GitHub Pages (`https://<username>.github.io/<repo>/`) |
| Hiệu năng Hub Pixel Art 2D | `60 FPS`, tiêu thụ RAM nhẹ cho máy `8 GB RAM` / không GPU rời |
| Hiệu năng Old Trafford 3D | Lazy-Mount theo yêu cầu; preset mặc định tối ưu `Intel UHD` (`DPR ≤ 1.0`, `Pixel Filter`, tùy chọn ẩn/hiện ghế instance) |
| Ngân sách tài sản 3D Hub | `3.961 MB` (`< 4.000 MB` giới hạn test, `< 15 MB` trần quy chuẩn); `45/45` `.glb` |
| Tỉ lệ không gian 3D | `1:1` mét (`1 unit = 1m`), sân `105×68m`, người `1.75m`, cửa `≥ 1.0m` |
| An toàn bí mật Automation | `0` API key / secret lộ ở frontend `src/` hoặc `dist/` |
| Độ tin cậy dữ kiện | `100%` mục lịch sử, cúp, áo đấu có `sourceUrl` và cờ `verify` |
