---
name: blender-modeling
description: >-
  Runbook điều khiển Blender qua MCP để dựng và kiểm chứng từng mô-đun 3D
  "Old Trafford" (SPEC.md, 7 quy tắc cứng, ảnh 3 góc, script đo <= 2%,
  xuất .glb nén Draco vào public/models/, ghi BUILD_LOG.md).
  Kích hoạt trước khi thực hiện bất kỳ thao tác Blender MCP nào.
---

# Blender MCP Modeling — Quy trình Dựng & Kiểm chứng 3D

## Cổng Đọc Trước Khi Làm
1. Đọc `AGENTS.md`, `docs/BLENDER_PIPELINE.md`, `blender/SPEC.md`, `blender/BUILD_LOG.md` và `ASSETS_TODO.md`.
2. **Tuyệt đối không dựng hình** nếu `blender/SPEC.md` chưa có trạng thái đã được người dùng duyệt cho mô-đun sắp làm.

## Quy trình Thực thi Từng Mô-đun (CHỈ 1 mô-đun / lượt)

1. **Kiểm tra kết nối Blender MCP**:
   - Gọi `get_addon_status` và `get_scene_info` để nắm trạng thái scene hiện tại.
2. **Chuẩn bị hoặc Cập nhật `blender/SPEC.md`**:
   - Nếu mới bắt đầu hoặc thiếu số đo cho mô-đun (ví dụ số tầng, số hàng ghế, độ dốc khán đài), đọc ảnh tham chiếu từ người dùng / `blender/references/`, điền bảng số đo vào `blender/SPEC.md` (gắn nhãn `"giả định"` cho phần ước lượng) rồi **DỪNG hỏi xác nhận**.
3. **Dựng mô-đun trong Blender (`execute_blender_code`)**:
   - Hệ tọa độ Blender `1 unit = 1 m`, gốc `(0, 0, 0)` ở tâm chấm giao bóng giữa sân; kiểm tra cờ glTF `+Y Up` khi export.
   - Tổ chức đúng 6 Collections chính (`01_Pitch`, `02_North_Stand`, `03_South_Stand`, `04_West_East_Stands`, `05_Roof_Trusses`, `06_Exterior_Plaza`) + `07_Stadium_Interiors` (5 sub-collections đặt đúng tọa độ thực, ẩn tạm vỏ khán đài & boolean cutout sạch khi ghép nội thất) và đặt tên node: `COL_*`, `INT_<id>`, `SPAWN_*`, `LIGHT_*`.
   - Apply Transform (`Scale = 1.0`), không scale âm, không lỗi Boolean.
   - Ghế khán đài dùng mesh lặp (instance/linked), mỗi khu vực `≤ 150,000` tam giác.
   - Vật liệu PBR (`Principled BSDF`) đặt tên rõ ràng, UV unwrap mặt phẳng lớn, không dùng asset/logo bản quyền khi chưa có trong `ASSETS_LICENSES.md`.
4. **Vòng Kiểm chứng Bắt buộc**:
   - Chụp viewport 3 góc (trên cao, ngang tầm mắt `1.62 m`, cận cảnh) lưu vào `blender/renders/` và xem lại bằng `look` / `read_file`.
   - Chạy script Python đo bounding box từng Collection & đếm triangles; in bảng **"Đo được vs. Spec"**, báo lỗi mọi sai lệch **`> 2%`**.
   - Tự kiểm tra lỗi xuyên mặt, lệch tỉ lệ, đối tượng thừa; sửa và chạy lại vòng kiểm chứng nếu có lỗi.
5. **Lưu Checkpoint & Xuất `.glb`**:
   - Lưu file `.blend` sau mô-đun vào `blender/scenes/`.
   - Xuất `.glb` nén Draco theo đúng đường dẫn `public/models/<room>/<asset>.glb` trong `ASSETS_TODO.md`.
6. **Đồng bộ Tài liệu (`doc-sync`) & Dừng Duyệt**:
   - Ghi chi tiết thao tác, kết quả bảng đo, số tam giác vào `blender/BUILD_LOG.md`.
   - Cập nhật trạng thái asset trong `ASSETS_TODO.md` và tiến độ trong `docs/PHASES.md`.
   - Báo cáo cho người dùng: **3 ảnh viewport, bảng đo bounding box, danh sách `"giả định"`, câu hỏi cần xác nhận** — rồi **DỪNG** chờ duyệt trước khi sang mô-đun kế tiếp.
