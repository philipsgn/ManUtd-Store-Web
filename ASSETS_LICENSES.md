# ASSETS_LICENSES — Nhật ký Nguồn & Giấy phép Tài sản

> **Quy tắc 4**: Tuyệt đối không đưa bất kỳ logo CLB, hình ảnh bản quyền, âm thanh hay model 3D bên ngoài nào vào dự án nếu chủ sở hữu chưa xác nhận rõ nguồn và giấy phép sử dụng.

## 1. Thư viện & Bộ giải mã Mã nguồn mở (được phép sử dụng)

| Tài sản / Thành phần | Loại | Nguồn | Giấy phép | Ghi chú |
|---|---|---|---|---|
| `lucide-react` | UI Icons | https://github.com/lucide-icons/lucide | ISC | Icon giao diện HUD/Store |
| `three` & `three-stdlib` | 3D Core & Loaders | https://github.com/mrdoob/three.js | MIT | Bao gồm GLTFLoader, Orbit/Pointer controls |
| `@react-three/fiber`, `drei`, `rapier` | R3F Ecosystem | https://github.com/pmndrs | MIT | Khung dựng 3D & vật lý Rapier (Apache-2.0) |
| Draco & Basis Universal Decoders | WASM/JS Decoders | https://github.com/google/draco & BinomialLLC | Apache-2.0 | Đã copy từ `three/examples/jsm/libs/` vào `public/draco/` & `public/ktx2/` để giải nén `.glb` & `.ktx2` trong Giai đoạn 2 |
| `EL4CTEO/blender-skills` (12 skills chọn lọc) | Agent Skills (`bpy` / Blender 5.3) | https://github.com/EL4CTEO/blender-skills | MIT | Cài tại `.agents/skills/` hỗ trợ dựng kiến trúc, PBR, GeoNodes, UV, tối ưu WebGL & QA |
| `DietrichGebert/ponytail` (6 skills) | Agent Skills (YAGNI / Minimal Diff) | https://github.com/DietrichGebert/ponytail | MIT | Cài tại `.agents/skills/ponytail*` (không ghi đè skill cũ) |
| `nextlevelbuilder/ui-ux-pro-max-skill` (7 skills) | Agent Skills (UI/UX Design & Data) | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill | MIT | Cài tại `.agents/skills/` (`ui-ux-pro-max`, `design-system`, `ui-styling`, `design`, `brand`, `banner-design`, `slides`) kèm `scripts/search.py` |
| `vercel-labs/agent-skills` (9 skills) | Agent Skills (React & Web Guidelines) | https://github.com/vercel-labs/agent-skills | MIT | Cài tại `.agents/skills/` (`react-best-practices`, `composition-patterns`, `web-design-guidelines`, `react-view-transitions`, v.v.) |

## 2. Tài sản Thương hiệu, Ảnh, Model 3D & Âm thanh

| Tên Asset | Đường dẫn | Nguồn | Giấy phép | Trạng thái phê duyệt |
|---|---|---|---|---|
| Logo / Huy hiệu CLB & Nhà tài trợ | N/A | Chưa đưa vào | Bản quyền thuộc chủ sở hữu tương ứng | **Chưa sử dụng** (chỉ giữ chữ kiến trúc 3D không gắn huy hiệu/logo Adidas) |
| 30 Bộ ảnh tham chiếu (`ref_01`..`ref_30`) + 4 Nguồn thực tế | `/blender/references/*.jpg` + Web URL chính chủ (`3D Digital Venue`, `Ticket Compare`, `Football Ground Guide`, `Getty`) | Người dùng cung cấp & dẫn nguồn công khai | Chỉ dùng đối chiếu dựng hình 3D nội bộ — **cấm** đóng gói vào `public/` hay `dist/` | **Chỉ tham khảo cục bộ** |
| File `.glb` (45 asset trong `ASSETS_TODO.md`) | `/public/models/...` | Tự dựng PBR thủ tục trong Blender MCP (không nhúng ảnh bản quyền) | Sạch bản quyền (fan project phi thương mại) | **HOÀN TẤT `45/45` `.glb` READY (`2.11 MB` Draco `+Y Up`)** |
| Âm thanh khán đài / hiệu ứng | N/A | Chưa đưa vào | Chờ xác nhận | **Chưa sử dụng** |
