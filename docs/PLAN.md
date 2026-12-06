# PLAN — Lộ trình Triển khai & Nâng cấp Old Trafford Pixel Art Fan Hub

> Tài liệu này lưu giữ cả **6 Giai đoạn nền tảng 3D** (đã nghiệm thu) và **Lộ trình 5 Đợt nâng cấp** sang ứng dụng web tĩnh **Desktop-First Pixel Art Fan Hub** chạy mượt trên máy không GPU (`Intel UHD Graphics` iGPU) và deploy tự động lên **GitHub Pages (`github.io`)**.

---

## A. Nền tảng 3D đã hoàn thành (Giai đoạn 1 – 6 & Old Trafford v5)

### Giai đoạn 1: Khởi tạo Monorepo, JSON Schema (`/src/data`) & Tài liệu (Đã hoàn thành — Đã gỡ Backend ở Đợt 1)
- Khởi tạo Vite + TypeScript + React Three Fiber + Rapier + Zustand + Tailwind.
- Xây dựng hệ thống dữ liệu JSON chuẩn trong `src/data/` + schema Zod trong `src/types/data.ts` + bộ test `schema.test.ts` & `docs.test.ts`.
- *(Ghi chú Đợt 1)*: Thành phần `server/` (Express + Stripe) và `products.json` đã được gỡ bỏ khi chuyển sang mô hình Fan Hub tĩnh 100%.

### Giai đoạn 2: Core 3D Engine, Vật lý Rapier `1.75m`, Điều khiển 1st/3rd & Loader `.glb` (Đã hoàn thành)
- Đóng gói `AssetModel.tsx`, `loaders.ts` (`DRACOLoader` + `KTX2Loader`), `dispose.ts` giải phóng GPU.
- Nhân vật `CapsuleCollider` (`r=0.30m, halfHeight=0.575m`), mắt `1.62m`, chuyển đổi 1st/3rd & Mobile Joystick.

### Giai đoạn 3: Thế giới Liên thông 100% (`21` Khu vực `1:1m`), Cầu thang/Hành lang & Auto-Streaming (Đã hoàn thành)
- `UnifiedStadiumWorld.tsx`, `CirculationNetwork.tsx` (18 hành lang/dốc, 9 cầu thang `≤ 28°`, 16 biển 3D) và `ProximityZoneStreamer.tsx`.

### Giai đoạn 4: 5 Phòng Chuyên đề Tương tác (100% JSON — Đã hoàn thành)
- `TrophyRoomScene`, `HistoryGalleryScene`, `MunichMemorialScene`, `DressingRoomScene`, `PressRoomScene` kết hợp `InteractiveExhibit` và `InspectModal`.

### Giai đoạn 5: ~~Megastore 3D, Giỏ hàng Zustand & Stripe Checkout~~ → Đã gỡ bỏ & Chuyển đổi (Đợt 1)
- Toàn bộ giỏ hàng thương mại (`useCartStore`, `CartDrawer`, `CheckoutResult`), `products.json` và backend `server/` (Express + Stripe) đã bị loại bỏ hoàn toàn theo định hướng **phi thương mại — không bán áo đấu**.
- Không gian `megastore` trong sân 3D được tái định vị thành **Phòng Trưng bày Áo đấu Lịch sử (`KitArchiveScene.tsx`)** đọc từ `src/data/kits.json`.

### Giai đoạn 6: Tối ưu Hiệu năng, Responsive Mobile & Old Trafford v2 → v5 (Đã hoàn thành)
- Master Blender `old_trafford_v5_final_master.blend`, `45/45` `.glb`, `73,981` ghế GPU-instanced, `3.961 MB` Hub payload, Anti-Lag Pass & Three.js Browser Smoke Test (`0` errors).

---

## B. Lộ trình Nâng cấp Web Desktop-First Pixel Art, 4 Trụ cột & GitHub Pages (5 Đợt)

### Đợt 1: Đồng bộ Tài liệu & Gỡ bỏ hoàn toàn Thương mại hóa / Backend
- **Phạm vi**:
  - Cập nhật `AGENTS.md`, `docs/PROJECT_GOALS.md`, `docs/TECH_ARCHITECTURE.md`, `docs/RULES.md`, `docs/PLAN.md`, `docs/PHASES.md`, `README.md`.
  - Xóa thư mục `server/`, `useCartStore.ts`, `CartDrawer.tsx`, `CheckoutResult.tsx`, `products.json`, `cart.test.ts`, `MegastoreScene.tsx`; dọn script `dev:server`/`test:server` trong `package.json` và xóa biến Stripe trong `.env.example`.
  - Tạo `src/types/data.ts` (`KitSchema`, `category: 'kit'`), `src/data/kits.json` (phi thương mại, đủ `sourceUrl` & `verify`, bao phủ 3 `.glb` trưng bày), `src/scenes/rooms/KitArchiveScene.tsx`, cập nhật `ProximityZoneStreamer.tsx`, `PlayerController.tsx`, `TourHUD.tsx`, `App.tsx`, `schema.test.ts`.
- **Nghiệm thu**: `npm run typecheck`, `npm test`, `npm run build` đều xanh; `0` dấu vết Stripe/e-commerce/secret trong repo.

### Đợt 2: Hệ thống Giao diện Pixel Art & 2D Desktop-First 4-Pillar Hub Shell
- **Phạm vi**:
  - Xây dựng Pixel Art Design System (`pixel-theme.css`, viền cứng pixel shadow, bảng màu Đỏ Crimson `#DA291C` / Vàng Gold `#D4AF37` / Đen `#0B0D12` / Kem lịch sử `#F4ECD8`).
  - Xây dựng Hub 2D ưu tiên desktop với thanh điều hướng **4 Trụ cột**: (1) Sân Old Trafford 3D, (2) Matchday & Áo đấu Lịch sử, (3) Lịch sử CLB `1878–Hiện tại`, (4) Phòng Danh hiệu Pixel Art.
  - Cơ chế **Lazy-mount 3D `<Canvas>`**: mặc định ở chế độ 2D (`0` WebGL context khi chưa bấm vào 3D) để tiết kiệm RAM/iGPU tối đa.

### Đợt 3: Nội dung 4 Trụ cột (Pixel Art UI) & Schedule Automation Script
- **Phạm vi**:
  - Trụ cột 2: Giao diện Pixel Art cho **Lịch thi đấu, Bảng xếp hạng, Tin mới nhất** (`src/data/live/*.json`) + **Bộ sưu tập Áo đấu qua các mùa (`src/data/kits.json`)** chỉ xem thông tin/thiết kế lịch sử (không giá bán, không nút mua).
  - Trụ cột 3: Dòng thời gian Lịch sử CLB từ `1878 (Newton Heath)` → `1910` → `Munich 1958` → `1968` → `1999` → Kỷ nguyên Sir Alex đến hiện tại (`src/data/history.json` mở rộng).
  - Trụ cột 4: Toàn bộ Danh hiệu CLB (`src/data/trophies.json` đầy đủ) thiết kế thẻ cúp & kệ trưng bày theo phong cách Pixel Art.
  - Script `scripts/sync-matchday.mjs` gọi `FOOTBALL_DATA_API_KEY` + RSS tin tức có fallback an toàn nếu mạng/API lỗi.

### Đợt 4: Tối ưu 3D cho iGPU Không Card Rời & Mở rộng Công viên/Khuôn viên Xung quanh (`00_Site_Context`)
- **Phạm vi**:
  - Bổ sung preset **iGPU Safe** mặc định cho máy không GPU (`DPR <= 1.0`, tắt shadow realtime nặng, tùy chọn Pixel Retro Filter CSS `image-rendering: pixelated` & chế độ giảm tải ghế/hiệu ứng).
  - Nâng cấp `00_Site_Context` (Blender MCP → `.glb`) bổ sung cây xanh công viên, thảm cỏ, lối đi bộ, hàng rào và không gian khuôn viên xung quanh sân Old Trafford nhưng vẫn giữ tổng Hub `< 4.000 MB`.

### Đợt 5: Cấu hình Deploy Tự động GitHub Pages (`github.io`) & Khởi tạo Git Repo
- **Phạm vi**:
  - `vite.config.ts` hỗ trợ `VITE_BASE_PATH`, tạo helper `assetUrl()` chuẩn hóa đường dẫn `.glb` và decoders `/draco/`, `/ktx2/` khi chạy dưới subpath `/<repo-name>/`.
  - Tạo `.github/workflows/deploy-pages.yml` (CI test + build + deploy Pages) và `.github/workflows/sync-matchday.yml` (Cron hàng ngày tự commit dữ liệu `src/data/live/*.json` mới).
  - Khởi tạo `git init`, kiểm tra bản `npm run build` cuối cùng và lập hướng dẫn cấu hình Repository Secrets & GitHub Pages cho người dùng.
