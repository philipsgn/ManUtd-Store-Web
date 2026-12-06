# WORKFLOW — Quy trình Làm việc & Cập nhật Tài liệu Liên tục

Quy trình chuẩn gồm **5 bước bắt buộc** áp dụng cho mọi AI Agent và thành viên phát triển khi xử lý bất kỳ Task hoặc Phase nào.

---

## Bước 1: Cổng Đọc Trước Khi Làm (Read-First Gate)
Trước khi mở bất kỳ công cụ sửa/tạo code nào:
1. Đọc `AGENTS.md` và `docs/PHASES.md` để biết dự án đang ở giai đoạn nào, task nào đã xong và lỗi nào đang tồn.
2. Đọc `docs/RULES.md` và `docs/TECH_ARCHITECTURE.md` để nắm lại ràng buộc kỹ thuật cho phần sắp làm.
3. Kiểm tra `ASSETS_TODO.md` và `ASSETS_LICENSES.md` nếu task có đụng tới model `.glb`, ảnh, âm thanh hoặc thư viện UI mới.
4. Nạp runbook `.agents/skills/phase-execution/SKILL.md`.

## Bước 2: Chốt Phạm vi Task / Phase
- Xác định rõ task đang thực thi thuộc **đúng Phase hiện hành** trong `docs/PLAN.md` và `docs/PHASES.md`.
- Không tự ý nhảy sang Phase tiếp theo nếu Phase hiện tại chưa được người dùng duyệt theo Quy tắc 7.

## Bước 3: Thực thi Mã nguồn & Dữ liệu
- Nếu có nội dung mới (chữ hiển thị, sản phẩm, dữ kiện, tọa độ phòng), đưa vào `src/data/*.json` và cập nhật `src/types/data.ts` trước.
- Tuân thủ tỉ lệ `1:1` mét và cấu trúc lazy-load.
- Nếu thêm model `.glb` mới, cập nhật ngay vào `ASSETS_TODO.md` (và `ASSETS_LICENSES.md` nếu là tài sản bên ngoài đã được duyệt).

## Bước 4: Kiểm thử Tự động & Nghiệm thu
Chạy đầy đủ bộ lệnh kiểm chứng:
```bash
npm run typecheck
npm test
npm run build
```
*(Từ Giai đoạn 5 trở đi chạy thêm `npm --prefix server run build` và `npm run test:server`.)*

## Bước 5: Cập nhật Tài liệu Liên tục (Continuous Doc-Sync) & Dừng Duyệt
Ngay sau khi Bước 4 vượt qua 100%, nạp `.agents/skills/doc-sync/SKILL.md` và thực hiện:
1. Mở `docs/PHASES.md`:
   - Đánh dấu `[x]` các task đã xong.
   - Cập nhật mục tiêu/lỗi còn tồn của Phase.
   - Thêm dòng mới vào bảng **`## Nhật ký cập nhật`** ghi rõ ngày giờ, Phase/Task, kết quả lệnh verify và các file tài liệu đã sửa.
2. Cập nhật `README.md`: đồng bộ bảng trạng thái Phase và lệnh chạy mới (nếu có).
3. Cập nhật `docs/TECH_ARCHITECTURE.md` / `docs/PLAN.md` nếu có thay đổi về kiến trúc trong lúc làm.
4. Chạy lại `npm test` (xác nhận cả `schema.test.ts` và `docs.test.ts` đều xanh).
5. Trả báo cáo theo **Quy tắc 7** (file tạo/sửa, cách chạy, kết quả nghiệm thu, lỗi còn tồn) và **dừng chờ người dùng duyệt**.
