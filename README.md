# Old Trafford Pixel Art Fan Hub & 3D Tour (Unofficial Fan Project)

> **Tuyên bố phi thương mại**: Đây là dự án fan (*unofficial fan project*), phi thương mại 100%, **không bán áo đấu/sản phẩm**, không liên kết hay đại diện chính thức cho Manchester United F.C. Mọi nội dung dữ kiện tuân thủ kỷ luật bản quyền (`ASSETS_LICENSES.md`) và trích dẫn nguồn kiểm chứng (`sourceUrl` + `"verify"`).

---

## Kiến trúc 4 Trụ cột (Web Desktop-First · Pixel Art Design · GitHub Pages)
Ứng dụng web tĩnh chạy hoàn toàn trên trình duyệt (tối ưu cho **Desktop** không cần GPU rời & có sẵn giao diện **Mobile** gọn nhẹ):
1. **Mô phỏng Sân vận động Old Trafford 3D (`1:1` mét)**: Sân cỏ `105 × 68 m`, nội–ngoại thất, sảnh chính, `73,981` ghế GPU-instanced, khu vực xung quanh & khuôn viên (`00_Site_Context` → `07_Stadium_Interiors`), đi bộ 1st/3rd `1.75 m` và chuyển đổi **Phòng Trưng bày Áo đấu Lịch sử** phi thương mại.
2. **Matchday Hub (Schedule Automation) & Bộ sưu tập Áo đấu qua các mùa**: Tự động cập nhật **Lịch thi đấu, Bảng xếp hạng, Tin mới nhất** qua GitHub Actions Cron (`src/data/live/*.json`) và trưng bày mẫu áo đấu lịch sử (`src/data/kits.json`) theo phong cách Pixel Art (**không mua bán**).
3. **Lịch sử CLB (`1878 – Hiện tại`)**: Dòng thời gian tương tác từ Newton Heath 1878, khai trương Old Trafford 1910, Munich 1958, Cúp C1 1968, Treble 1999 đến kỷ nguyên hiện đại.
4. **Phòng Danh hiệu Toàn tập (Pixel Art Trophy Cabinet)**: Toàn bộ các danh hiệu lớn nhỏ của CLB thiết kế thẻ & kệ cúp Pixel Art kèm nguồn đối chiếu.

---

## Công nghệ & Tối ưu phần cứng (iGPU Ready)
- **Frontend SPA tĩnh (`github.io`)**: Vite + TypeScript + React 18 + Pixel Art Design CSS + React Three Fiber + `@react-three/drei` + `three-stdlib` (Draco / Meshopt / KTX2) + Rapier (`@react-three/rapier`) + Zustand + Tailwind CSS + Lucide React.
- **Schedule Automation**: Node.js script chạy qua GitHub Actions (`sync-matchday.yml`) cập nhật JSON tĩnh hàng ngày (không cần backend runtime).
- **Kiểm thử**: Vitest + Zod schema/invariant tests (`schema.test.ts`, `docs.test.ts`, `phase3/4/6.test.ts`).

---

## Bản đồ Tài liệu Dự án (Đọc trước khi triển khai)

| Tài liệu | Mục đích |
|---|---|
| [AGENTS.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/AGENTS.md) | Hợp đồng vận hành tự động nạp mỗi phiên: Read-First Gate & Continuous Doc-Sync |
| [docs/PROJECT_GOALS.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/docs/PROJECT_GOALS.md) | Mục tiêu 4 trụ cột, Pixel Art Desktop-First, Non-goals và KPI hiệu năng iGPU |
| [docs/TECH_ARCHITECTURE.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/docs/TECH_ARCHITECTURE.md) | Kiến trúc tĩnh GitHub Pages, lazy-mount 3D, Schedule Automation & `.glb` pipeline |
| [docs/RULES.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/docs/RULES.md) | Đặc tả chi tiết 8 Quy tắc bất biến và tiêu chí kiểm chứng |
| [docs/WORKFLOW.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/docs/WORKFLOW.md) | Quy trình 5 bước thực thi và cập nhật tài liệu sau mỗi task/phase |
| [docs/PLAN.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/docs/PLAN.md) | Lộ trình 6 giai đoạn 3D nền tảng & 5 đợt nâng cấp Pixel Art Fan Hub |
| [docs/PHASES.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/docs/PHASES.md) | Tài liệu sống theo dõi tiến độ từng task/đợt và Nhật ký cập nhật |
| [ASSETS_TODO.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/ASSETS_TODO.md) | Danh sách 45 file `.glb` quy ước, kích thước `1:1m` và ngân sách poly/texture |
| [ASSETS_LICENSES.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/ASSETS_LICENSES.md) | Nhật ký nguồn và giấy phép mọi tài sản sử dụng trong dự án |
| [docs/BLENDER_PIPELINE.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/docs/BLENDER_PIPELINE.md) | Quy chuẩn điều khiển Blender MCP dựng mô-đun `(a)–(f)`, kiểm chứng 3 góc & đo bbox `≤ 2%` |
| [blender/SPEC.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/blender/SPEC.md) | Bảng thông số đo đạc 3D & danh sách `"giả định"` chờ duyệt trước khi dựng |
| [blender/PROMPTS.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/blender/PROMPTS.md) | Bộ prompt kỹ thuật chi tiết cho từng khu vực (`00_Site_Context` → `07_Stadium_Interiors`, Finetune & Dual Lighting) |
| [blender/BUILD_LOG.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/blender/BUILD_LOG.md) | Nhật ký thao tác Blender MCP, `.blend` checkpoint và xuất `.glb` |
| [.agents/skills/phase-execution/SKILL.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/.agents/skills/phase-execution/SKILL.md) | Skill quy trình triển khai từng giai đoạn cho Antigravity |
| [.agents/skills/doc-sync/SKILL.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/.agents/skills/doc-sync/SKILL.md) | Skill đồng bộ tài liệu bắt buộc sau mỗi task/phase |
| [.agents/skills/blender-modeling/SKILL.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/.agents/skills/blender-modeling/SKILL.md) | Skill điều khiển Blender MCP và vòng kiểm chứng sau mỗi mô-đun |

---

## Tiến độ Triển khai

| Hạng mục / Đợt | Trạng thái | Ghi chú |
|---|---|---|
| **GĐ 1–4 & GĐ 6 (Nền tảng 3D 21 Khu vực)** | **Hoàn thành** | `UnifiedStadiumWorld`, `21/21` khu nối thông, `InspectModal` 5 phòng, Anti-Lag Pass |
| **Nâng cấp Old Trafford v2 → v5 (Blender + `.glb`)** | **Hoàn thành (Khóa v5)** | `old_trafford_v5_final_master.blend`, `45/45` `.glb`, `73,981` ghế GN, Hub `3.961 MB < 4.0 MB`, Browser Smoke Test `0` lỗi |
| **GĐ 5 (Cũ)**: ~~Megastore & Stripe Backend~~ | **Đã gỡ bỏ (Đợt 1)** | Chuyển hoàn toàn sang web tĩnh phi thương mại + Phòng Trưng bày Áo đấu (`KitArchiveScene`) |
| **Đợt 1**: Đồng bộ tài liệu 4 trụ cột & gỡ e-commerce/Stripe | **Hoàn thành (Đã duyệt)** | Đã gỡ `server/`, `useCartStore`, `CartDrawer`, `products.json`; thêm `kits.json` & `KitArchiveScene.tsx`; `23/23` tests pass |
| **Đợt 2**: Pixel Art Design System & Hub 2D Lazy-mount 3D | **Hoàn thành (Đã duyệt)** | `pixel-theme.css`, Hub 2D 4 Trụ cột, tách lazy `Stadium3DExperience`, tải đầu `210.99 kB` (`0` preload 3D) |
| **Đợt 3**: Nội dung 4 Trụ cột Pixel Art & Schedule Automation | **Hoàn thành (Đã duyệt)** | `sync-matchday.mjs` (`--dry-run` OK), `10` cúp / `12` mốc `1878+` / `8` áo đấu, `Matchday/History/Honours` Pixel UI, tải đầu `243.01 kB` |
| **Đợt 4**: Tối ưu iGPU (`Intel UHD`) & Công viên/Khuôn viên `00_Site_Context` | **Hoàn thành (Đã duyệt)** | Pixel Retro (`DPR 0.55`), Seat LOD `45%/100%`, `00_site_context.glb` `83.6 KB` (`3.985 MB < 4.0 MB`), `28/28` tests pass |
| **Đợt 5**: Cấu hình Vite `github.io` & GitHub Actions Workflows | **Hoàn thành (Đã duyệt)** | `VITE_BASE_PATH`, `assetUrl()`, `deploy-pages.yml`, `sync-matchday.yml`, `.gitignore` sạch & `git init -b main` |

---

## Cài đặt & Kiểm thử nhanh
```bash
npm install
npm run typecheck
npm test
npm run build
npm run dev
```

## Biến môi trường
- Sao chép `.env.example` thành `.env` để tùy chỉnh `VITE_BASE_PATH` (mặc định `/`, hoặc `/<tên-repo>/` trên GitHub Pages) và `VITE_DEFAULT_LANG`. Tuyệt đối không đặt khóa API bí mật (`FOOTBALL_DATA_API_KEY`, Stripe, v.v.) vào file phía client; mọi API token chỉ cấu hình trong GitHub Repository Secrets.

---

## Hướng dẫn Deploy GitHub Pages (`github.io`) & Cấu hình Secret

1. **Đẩy mã nguồn lên GitHub Repository** (đã chạy sẵn `git init -b main` tại gốc workspace):
   ```bash
   git add .
   git commit -m "feat: Old Trafford Pixel Art Fan Hub & 3D Tour"
   git remote add origin https://github.com/<username>/<repo>.git
   git push -u origin main
   ```
2. **Bật GitHub Pages bằng Actions**:
   - Vào **Settings → Pages → Build and deployment → Source** → chọn **GitHub Actions**.
   - Workflow [deploy-pages.yml](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/.github/workflows/deploy-pages.yml) sẽ tự chạy `typecheck`, `npm test`, tự gán `VITE_BASE_PATH=/<repo>/` (hoặc `/` nếu repo là `<username>.github.io`) và xuất bản lên `https://<username>.github.io/<repo>/`.
3. **Cấu hình Schedule Automation cập nhật Lịch thi đấu & BXH (tùy chọn)**:
   - Vào **Settings → Secrets and variables → Actions → New repository secret**, thêm `FOOTBALL_DATA_API_KEY` (khóa miễn phí từ `football-data.org`).
   - Vào **Settings → Actions → General → Workflow permissions**, chọn **Read and write permissions** để [sync-matchday.yml](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/.github/workflows/sync-matchday.yml) có thể auto-commit dữ liệu `src/data/live/*.json` mỗi 6 giờ (nếu chưa gắn key, RSS BBC vẫn tự đồng bộ và bảng đấu giữ nguyên fallback hợp lệ).
