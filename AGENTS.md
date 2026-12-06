# AGENTS.md — Hợp đồng Vận hành Bắt buộc cho AI Agent (Old Trafford Pixel Art Fan Hub & 3D Tour)

> **Dự án**: Old Trafford Pixel Art Fan Hub & 3D Tour — Dự án fan phi thương mại (không liên kết chính thức với Manchester United F.C., **tuyệt đối không bán hàng / không thương mại điện tử**), chạy Web Desktop-first trên **GitHub Pages (`github.io`)** và tối ưu cho máy không có GPU rời (`Intel UHD Graphics`, `8 GB RAM`).
> **Ngôn ngữ tài liệu**: Tiếng Việt chủ đạo, giữ nguyên thuật ngữ kỹ thuật Tiếng Anh.

---

## 1. CỔNG ĐỌC TRƯỚC KHI LÀM (MANDATORY READ-FIRST GATE)

**BẮT BUỘC**: Trước khi tạo, sửa mã nguồn hoặc đề xuất bất kỳ thay đổi nào, mọi AI Agent (và developer) **PHẢI đọc đầy đủ** các tài liệu nền tảng sau để nắm đúng kiến trúc, tiến độ hiện tại và ràng buộc:

1. `docs/PROJECT_GOALS.md` — Tầm nhìn Pixel Art Design, 4 Trụ cột nội dung (Old Trafford 3D + Công viên/Khuôn viên, Matchday & Áo đấu, Lịch sử 1878+, Toàn bộ Danh hiệu), Non-goals, KPI hiệu năng máy không GPU.
2. `docs/TECH_ARCHITECTURE.md` — Kiến trúc Static SPA cho `github.io`, Pixel Art 2D Hub + Lazy 3D Mount, GitHub Actions Schedule Automation (`src/data/live/*.json`), hệ tọa độ `1:1m`, `circulation.json`.
3. `docs/RULES.md` — Chi tiết **8 Quy tắc bất biến** và tiêu chí kiểm chứng.
4. `docs/WORKFLOW.md` — Quy trình 5 bước thực thi, nghiệm thu và đồng bộ tài liệu.
5. `docs/PLAN.md` — Lộ trình 6 giai đoạn nền tảng 3D & các Đợt nâng cấp Pixel Art / Automation / GitHub Pages.
6. `docs/PHASES.md` — Trạng thái sống (checkbox đã làm / đang làm / lỗi tồn đọng) và **Nhật ký cập nhật**.
7. `ASSETS_TODO.md` & `ASSETS_LICENSES.md` — Danh sách `.glb` quy ước và trạng thái bản quyền tài sản.
8. `docs/BLENDER_PIPELINE.md`, `blender/SPEC.md` & `blender/BUILD_LOG.md` — Quy chuẩn dựng 3D qua Blender MCP, bảng số đo `"giả định"` cần duyệt trước khi dựng và nhật ký thao tác.

**Không được phép** bỏ qua bước đọc `docs/PHASES.md` hoặc tự ý nhảy sang đợt tiếp theo khi đợt trước chưa được người dùng duyệt. Đối với Blender MCP, **không được dựng model** trước khi `blender/SPEC.md` được duyệt.

---

## 2. SỔ TAY QUY TRÌNH ANTIGRAVITY (SKILLS)

Khi thực thi công việc trong workspace này, hãy đọc và tuân thủ các skill tại:
- `.agents/skills/phase-execution/SKILL.md` — Runbook thực thi từng task/phase từ lúc đọc tài liệu tới khi dừng chờ duyệt.
- `.agents/skills/doc-sync/SKILL.md` — Runbook cập nhật đồng bộ tài liệu bắt buộc ngay sau khi hoàn tất mỗi task hoặc mỗi phase.
- `.agents/skills/blender-modeling/SKILL.md` — Runbook điều khiển Blender MCP dựng mô-đun `(a)–(f)`, kiểm chứng 3 góc + bbox `≤ 2%` và xuất `.glb`.

---

## 3. TÓM TẮT 8 QUY TẮC BẤT BIẾN (CHI TIẾT TẠI `docs/RULES.md`)

1. **Tỉ lệ thực `1:1` mét**: `1 unit = 1m`, sân cỏ `105 × 68 m`, người cao `1.75 m` (`CapsuleCollider r=0.30m, halfHeight=0.575m`, tầm mắt `1.62m`), mọi cửa rộng `≥ 1.0 m` (chuẩn `≥ 1.2 m`).
2. **Dữ liệu tập trung 100% ở `/src/data/*.json`**: Mọi nội dung (phòng, cúp, mốc lịch sử 1878+, tưởng niệm, tủ đồ, họp báo, bộ sưu tập áo đấu `kits.json`, dữ liệu tự động `src/data/live/*.json`, chuỗi `i18n.json`) nằm trong `src/data/*.json`; **tuyệt đối không hardcode** trong component.
3. **Mô hình 3D `.glb` chuẩn tối ưu & Blender MCP**: Tải từ `.glb` (nén Draco/Meshopt, texture KTX2/atlas 2K, `≤ 150k` tris/khu vực, `+Y Up`, gốc tâm chấm giữa sân). **KHÔNG tự dựng sân hay phòng bằng khối hộp (`BoxGeometry`)**. Khi chưa có `.glb`, dùng Placeholder wireframe `1:1m` đúng tên quy ước và ghi vào `ASSETS_TODO.md`.
4. **Kỷ luật bản quyền (IP Compliance)**: Không dùng bất kỳ logo, ảnh, model, âm thanh bản quyền nào nếu người dùng chưa xác nhận giấy phép. Ghi đầy đủ nguồn & giấy phép vào `ASSETS_LICENSES.md`.
5. **Trung thực dữ kiện lịch sử**: Chỉ ghi thông tin chắc chắn, mọi mục bắt buộc có `sourceUrl` trong JSON; số liệu chưa kiểm chứng chéo phải gắn `"verify": true`. Tuyệt đối không bịa số liệu.
6. **Bảo mật API Keys trên GitHub Actions Secrets**: Tuyệt đối không lộ `FOOTBALL_DATA_API_KEY` hay bất kỳ token/secret nào trong `src/`, `.env.example`, `dist/` hoặc commit tĩnh; mọi key phục vụ Schedule Automation chỉ lưu trong **GitHub Repository Secrets** cho workflow `.github/workflows/sync-matchday.yml`.
7. **Báo cáo & Dừng duyệt sau mỗi Đợt / Phase (Gate)**: Sau khi xong một Đợt/Phase, báo cáo đầy đủ: (a) file đã tạo/sửa, (b) cách chạy, (c) kết quả đối chiếu tiêu chí nghiệm thu, (d) lỗi còn tồn — rồi **DỪNG và chờ người dùng duyệt** trước khi sang đợt tiếp theo.
8. **Hiệu năng Desktop-First cho Máy Không GPU Rời**: Trang chủ Pixel Art 2D đạt `60 FPS` (`< 1 MB` UI/JS khởi tạo); chế độ 3D Old Trafford nạp lười (`Lazy Mount`), giải phóng WebGL khi thoát ra Hub 2D, gói Hub `.glb` `< 4.000 MB` (`< 15 MB` trần), hỗ trợ preset **iGPU (`Intel UHD`)** + **Pixel Art Retro Filter** và tự stream 20 khu nội thất theo khoảng cách.

---

## 4. CỔNG CẬP NHẬT TÀI LIỆU LIÊN TỤC (MANDATORY CONTINUOUS DOC-SYNC)

**Tài liệu là phần bắt buộc của Definition of Done — KHÔNG phải việc làm thêm.** Ngay sau khi hoàn tất **bất kỳ Task hoặc Phase nào**, Agent **PHẢI**:

1. Cập nhật `docs/PHASES.md`: đánh dấu `[x]` các task đã hoàn thành, ghi rõ kết quả verify thực tế, ghi nhận mọi lỗi/hạn chế còn tồn, và thêm một dòng mới vào bảng **`## Nhật ký cập nhật`** kèm ngày giờ + mô tả ngắn gọn.
2. Cập nhật `README.md`: đồng bộ bảng trạng thái, hướng dẫn deploy `github.io` và lệnh chạy.
3. Cập nhật `ASSETS_TODO.md` & `ASSETS_LICENSES.md`: bất cứ khi nào thêm/thay thế `.glb`, texture, font hoặc âm thanh. Cập nhật `blender/SPEC.md` và `blender/BUILD_LOG.md` sau mỗi mô-đun Blender MCP.
4. Cập nhật `docs/TECH_ARCHITECTURE.md` hoặc `docs/PLAN.md`: ngay khi có điều chỉnh kiến trúc, workflow automation hoặc schema dữ liệu.
5. Chạy bộ kiểm tra cuối cùng trước khi trả lời người dùng:
   - `npm run typecheck`
   - `npm test` (bao gồm cả `schema.test.ts` và `docs.test.ts`)
   - `npm run build`
