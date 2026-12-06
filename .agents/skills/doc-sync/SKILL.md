---
name: doc-sync
description: >-
  Checklist cập nhật đồng bộ tài liệu bắt buộc ngay sau khi hoàn tất mỗi task
  hoặc mỗi phase của dự án Old Trafford 3D Tour.
---

# Doc Sync — Đồng bộ Tài liệu Liên tục

## Khi nào sử dụng
Bắt buộc chạy ngay sau khi hoàn thành **mỗi Task hoặc mỗi Phase** (trước khi xuất báo cáo cho người dùng).

## Checklist bắt buộc

1. **Cập nhật `docs/PHASES.md`**:
   - Chuyển checkbox các task vừa xong từ `[ ]` sang `[x]`.
   - Cập nhật trạng thái tổng thể của Phase (ví dụ `HOÀN THÀNH` hoặc `CHỜ DUYỆT`).
   - Thêm 1 dòng mới vào bảng **`## Nhật ký cập nhật`** gồm: Ngày (ISO), Giai đoạn/Task, Thay đổi & Kết quả kiểm thử thực tế, và Tài liệu đã đồng bộ.

2. **Cập nhật `README.md`**:
   - Đồng bộ cột trạng thái và ghi chú trong bảng `## Tiến độ Triển khai`.
   - Bổ sung lệnh chạy hoặc route mới nếu có.

3. **Cập nhật `ASSETS_TODO.md` & `ASSETS_LICENSES.md`** *(khi có thay đổi asset)*:
   - Thêm hoặc cập nhật trạng thái các file `.glb` (từ `TODO (placeholder)` sang `READY` nếu đã nạp file thật).
   - Ghi rõ nguồn, giấy phép mọi thư viện, decoder, ảnh hoặc âm thanh mới vào `ASSETS_LICENSES.md`.

4. **Cập nhật `docs/TECH_ARCHITECTURE.md` / `docs/PLAN.md`** *(khi có thay đổi kiến trúc)*:
   - Đồng bộ lại sơ đồ hoặc đường dẫn file nếu có thay đổi so với thiết kế ban đầu.

5. **Kiểm chứng đồng bộ tự động**:
   - Chạy `npm test` và xác nhận cả `src/data/__tests__/schema.test.ts` lẫn `src/data/__tests__/docs.test.ts` đều pass 100%.
