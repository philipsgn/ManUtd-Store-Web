# RULES — 8 Quy tắc Bất biến & Chuẩn Kiểm chứng

Mọi đóng góp mã nguồn, tài liệu hay asset 3D vào dự án **Old Trafford Pixel Art Fan Hub & 3D Tour** đều phải tuân thủ tuyệt đối 8 quy tắc dưới đây.

---

## Quy tắc 1: Tỉ lệ thực `1:1` mét
- `1 Three.js unit = 1 mét`, trục `Y` hướng lên (`Y = 0` tại mặt sân).
- Sân cỏ bắt buộc đúng kích thước `105 × 68 m`.
- Chiều cao nhân vật bắt buộc `1.75 m` (`CapsuleCollider`: `radius = 0.30 m`, `halfHeight = 0.575 m`, mắt `1.62 m`).
- Mọi cửa và lối đi tối thiểu `≥ 1.0 m` (khuyến nghị `1.2 m – 1.6 m`).
- **Kiểm chứng**: Tự động trong `src/data/__tests__/schema.test.ts`.

## Quy tắc 2: Không hardcode nội dung — 100% JSON ở `/src/data`
- Toàn bộ cấu hình thế giới, phòng, hành lang, danh hiệu, mốc lịch sử từ 1878, tưởng niệm Munich, tủ đồ, họp báo, bộ sưu tập áo đấu (`kits.json`), dữ liệu tự động (`src/data/live/*.json`) và chuỗi giao diện VI/EN (`i18n.json`) nằm trong `src/data/`.
- Tuyệt đối không viết cứng văn bản lịch sử, danh hiệu, lịch thi đấu hay chi tiết áo đấu trực tiếp trong `.tsx`.
- **Kiểm chứng**: Zod schema validation tại `schema.test.ts`.

## Quy tắc 3: Mô hình `.glb` tối ưu & Placeholder đúng quy ước
- Mọi mô hình 3D tải từ file `.glb` (nén **Draco** hoặc **Meshopt**, texture **KTX2** hoặc Atlas 2K, `≤ 150,000` unique tris/khu).
- **KHÔNG** tự dựng sân vận động hay nội thất bằng các khối hộp cơ bản (`BoxGeometry`) ghép lại.
- Khi chưa có file `.glb`, dùng Placeholder kỹ thuật đúng tên quy ước (`/models/<room>/<asset>.glb`) và ghi đầy đủ vào `ASSETS_TODO.md`.
- Khi dựng trực tiếp trong Blender MCP, tuân thủ 7 quy tắc cứng và vòng kiểm chứng 3 góc + bbox `≤ 2%` tại [BLENDER_PIPELINE.md](./BLENDER_PIPELINE.md).
- **Kiểm chứng**: `schema.test.ts` đối chiếu 100% trường `glbPath` trong JSON với `ASSETS_TODO.md`.

## Quy tắc 4: Kỷ luật Bản quyền Tài sản & Phi thương mại
- Dự án **phi thương mại 100%**, không bán hàng/không dùng logo chính thức có bản quyền hay ảnh/âm thanh chưa được cấp phép.
- Mọi asset, font pixel, icon và nguồn dữ liệu đưa vào dự án phải ghi rõ nguồn và giấy phép vào `ASSETS_LICENSES.md`.

## Quy tắc 5: Trung thực Dữ kiện Lịch sử & Số liệu
- Chỉ ghi dữ kiện chắc chắn, mỗi mục trong JSON (`history.json`, `trophies.json`, `munich.json`, `kits.json`, `lockers.json`, `press.json`) bắt buộc kèm trường `sourceUrl` hợp lệ.
- Mọi số liệu chưa kiểm chứng chéo hoặc có thể thay đổi theo mùa giải bắt buộc gắn `"verify": true`. Tuyệt đối không bịa đặt số liệu.
- **Kiểm chứng**: `schema.test.ts`.

## Quy tắc 6: Bảo mật API Keys & Env cho GitHub Pages / Actions
- Tuyệt đối không lưu `FOOTBALL_DATA_API_KEY` hay bất kỳ token/khóa bí mật nào trong `src/`, `.env.example`, `vite.config.ts` hoặc bundle `dist/`.
- Mọi secret phục vụ **Schedule Automation** chỉ đặt trong **GitHub Repository Secrets** cho workflow `.github/workflows/sync-matchday.yml`. File `.env.example` chỉ chứa biến công khai không bí mật (`VITE_BASE_PATH`, `VITE_DEFAULT_LANG`).
- **Kiểm chứng**: `schema.test.ts` quét `.env.example` và mã nguồn `src/` đảm bảo `0` token/secret rò rỉ.

## Quy tắc 7: Báo cáo & Dừng duyệt sau mỗi Đợt / Giai đoạn
- Sau khi hoàn thành mỗi giai đoạn/đợt, Agent phải xuất báo cáo gồm:
  1. Danh sách file đã tạo/sửa.
  2. Cách chạy & lệnh kiểm thử.
  3. Kết quả đối chiếu từng tiêu chí nghiệm thu.
  4. Lỗi/hạn chế còn tồn.
- **Dừng và chờ người dùng duyệt** trước khi bắt đầu đợt tiếp theo.

## Quy tắc 8: Ngân sách Hiệu năng (Pixel Art 2D + iGPU 3D)
- **Hub 2D Pixel Art (Desktop-First)**: `60 FPS`, tiêu thụ RAM nhẹ cho máy không GPU rời (`Intel UHD`, `8 GB RAM`).
- **Old Trafford 3D (Lazy Mount)**: Nạp gói Hub `< 15 MB` (`3.961 MB` hiện tại), cung cấp chế độ mặc định tối ưu **iGPU (`DPR ≤ 1.0`, tắt shadow realtime, tùy chọn Pixel Filter & giảm tải ghế)** và tự giải phóng GPU khi thoát 3D hoặc đi xa quá `+10m` bán kính stream.
- **Kiểm chứng**: `phase3.test.ts` & `phase6.test.ts`.

---

## Quy tắc Vận hành Tài liệu (Bổ sung Bắt buộc)
- Agent **phải đọc** toàn bộ tài liệu trong `AGENTS.md`, `docs/*`, `ASSETS_*.md` trước khi triển khai.
- Agent **phải cập nhật liên tục** `docs/PHASES.md`, `README.md` và các tài liệu liên quan ngay sau khi hoàn tất mỗi task hoặc mỗi đợt, xác minh lại bằng `npm test` (gồm `docs.test.ts`).
