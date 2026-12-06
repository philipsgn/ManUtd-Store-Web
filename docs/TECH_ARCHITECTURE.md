# TECH_ARCHITECTURE — Kiến trúc Kỹ thuật Hệ thống

## 1. Tổng quan Kiến trúc
Dự án vận hành hoàn toàn dạng **Static Frontend SPA (Vite + React + TypeScript)** tối ưu **Desktop-first** cho **GitHub Pages (`github.io`)** và máy không có GPU rời (`Intel Core i3-1115G4 / 7.7 GB RAM / Intel UHD Graphics`):

1. **Pixel Art 2D Home Hub làm mặc định (`60 FPS`, `< 1 MB` RAM)**: Hiển thị 4 trụ cột nội dung bằng hệ thống UI Pixel Art nhẹ, **không tự động khởi tạo WebGL/Rapier** cho tới khi người dùng chọn vào chế độ tham quan Old Trafford 3D.
2. **Schedule Automation bằng GitHub Actions**: Workflow cron chạy định kỳ 6h/lần gọi script Node (`scripts/sync-matchday.mjs`) cập nhật `src/data/live/*.json` và tự động rebuild/deploy lên `github.io`.
3. **Old Trafford 3D Lazy-Mount + iGPU Optimization**: Khi mở tab 3D, thế giới **Unified `1:1m` Continuous World** tải `7` gói Hub `.glb` (`3.961 MB < 4.000 MB`) và tự stream `20` khu nội thất (`~42m`) kèm chế độ **iGPU Preset (`Intel UHD`)** + **Pixel Art Retro Filter**.

```mermaid
flowchart TB
    subgraph Automation ["GitHub Actions Schedule Automation (Cron 6h)"]
        Cron["sync-matchday.yml"] --> Script["scripts/sync-matchday.mjs"]
        Script -->|"football-data.org + RSS (Secrets)"| LiveJSON["src/data/live/<br/>fixtures.json | standings.json | news.json"]
        LiveJSON -->|"Auto commit"| PagesWF["deploy-pages.yml<br/>VITE_BASE_PATH=/&lt;repo&gt;/"]
    end

    subgraph StaticData ["Single Source of Truth (/src/data/*.json)"]
        CoreJSON["world.json | rooms.json (21 zones) | circulation.json | i18n.json"]
        ContentJSON["history.json | munich.json | trophies.json | kits.json | lockers.json | press.json"]
    end

    subgraph Frontend ["Pixel Art Desktop-First SPA (Vite + React + Tailwind)"]
        Hub2D["Pixel Art 2D Home Hub (60 FPS, không tải WebGL sẵn)"]
        TabMatch["Matchday & Kit Archive<br/>(Lịch/BXH/Tin + Áo đấu không bán hàng)"]
        TabHist["Biên niên sử 1878+ & Munich 1958"]
        TabHon["Toàn bộ Danh hiệu (Pixel Shelf)"]
        Lazy3D["Old Trafford 3D Tour (React.lazy Mount)<br/>R3F + Rapier 1.75m + iGPU Preset + Pixel Filter"]
    end

    LiveJSON --> TabMatch
    StaticData --> Frontend
    PagesWF -->|"Static dist/"| GHPages["https://&lt;username&gt;.github.io/&lt;repo&gt;/"]
```

---

## 2. Stack Công nghệ
- **Frontend SPA**: `vite` (`^6.x`), `typescript` (`^5.7`), `react` (`^18.3`), `tailwindcss` + Pixel Art Theme Tokens, `zustand` (`^5.0`), `zod` (`^3.24`), `lucide-react` (MIT).
- **3D Engine (Lazy-loaded khi vào Old Trafford 3D)**: `@react-three/fiber` (`^8.17`), `@react-three/drei` (`^9.120`), `three` (`^0.170`), `three-stdlib` (`^2.35`), `@react-three/rapier` (`^1.5`).
- **Automation & CI/CD**: Node.js (`>= 20`) + **GitHub Actions** (`sync-matchday.yml`, `deploy-pages.yml`). Không sử dụng backend runtime (Express/Stripe đã được gỡ bỏ hoàn toàn).
- **Kiểm thử**: `vitest` + Zod schema/invariant tests + `docs.test.ts` + `phase6.test.ts`.

---

## 3. Deploy Tĩnh trên GitHub Pages (`github.io`) & `assetUrl`
- `vite.config.ts` đọc `base: process.env.VITE_BASE_PATH ?? '/'` để hỗ trợ cả root (`'/'`) và Project Page (`'/<ten-repo>/'`).
- Mọi đường dẫn tài sản tĩnh (`/models/*.glb`, `/draco/*`, `/ktx2/*`) đi qua helper `assetUrl(relPath)` sử dụng `import.meta.env.BASE_URL` để không bao giờ lỗi 404 khi deploy dưới subpath.
- Dữ liệu `/models/` gồm `45/45` `.glb` (`3.539 MB` tổng toàn bộ ổ đĩa; gói tải Hub ban đầu gồm `00..06.glb` + `visitor_175cm.glb` + decoders đạt **`3.961 MB`**).

---

## 4. Hệ tọa độ & Tỉ lệ Vật lý 3D `1:1` mét
- **Đơn vị chuẩn**: `1 unit = 1.0 meter`, hệ trục `Y-up`, mặt cỏ tại `Y = 0`.
- **Sân cỏ**: `105.0 m` (`X ∈ [-52.5, +52.5]`) × `68.0 m` (`Z ∈ [-34.0, +34.0]`).
- **Người tham quan (`PlayerController`)**: `CapsuleCollider` tổng chiều cao `1.75 m` (`radius = 0.30 m`, `halfHeight = 0.575 m`), tầm mắt `1.62 m`; xử lý an toàn `requestPointerLock().catch(() => undefined)` cùng cơ chế kéo chuột fallback.
- **Khu vực Công viên & Khuôn viên (`00_Site_Context`)**: Kênh đào Bắc, cầu đi bộ, quảng trường Sir Matt Busby, Fan Zone, bãi xe buýt và mảng công viên cây xanh/đường dạo quanh sân.
- Xem đầy đủ quy trình dựng `.glb` tại [BLENDER_PIPELINE.md](./BLENDER_PIPELINE.md).

---

## 5. Tối ưu Hiệu năng cho Máy Không GPU Rời (`Intel UHD Graphics`)
- **Zero-WebGL on Home**: Trang chủ 2D không khởi tạo Three.js Canvas. Rời tab 3D tự unmount `<Canvas>` và dọn GPU/RAM.
- **iGPU Preset & Pixel Art Retro Mode**: Mặc định chọn mức nhẹ thân thiện iGPU (`DPR = 0.85`, tắt shadow map thời gian thực, `<Environment resolution={128} frames={1}>`, tắt `backdrop-blur`), kèm chế độ **Pixel Retro** (`DPR = 0.55` + `image-rendering: pixelated`) và tùy chọn giảm mật độ ghế hiển thị khi cần `40–60 FPS` trên CPU Intel i3 / Intel UHD.
- **Distance Streaming**: Giữ tối đa 4 khu nội thất gần nhất trong bán kính `42m` và gọi `disposeObject3D` khi đi xa.

---

## 6. Schedule Automation & Bảo mật API Key
- Script `scripts/sync-matchday.mjs` chạy trong GitHub Actions dùng `process.env.FOOTBALL_DATA_API_KEY` (từ GitHub Secrets) và RSS nguồn mở để ghi vào `src/data/live/{fixtures,standings,news}.json`.
- Mọi secret tuyệt đối **không tồn tại** trong `src/`, `.env.example`, hoặc `dist/`. Nếu không có API key hoặc lỗi mạng tạm thời, script giữ nguyên dữ liệu fallback hợp lệ hiện có để trang `github.io` luôn build xanh.
