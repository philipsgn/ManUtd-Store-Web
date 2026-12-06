---
name: phase-execution
description: >-
  Runbook thực thi từng giai đoạn (Phase 1–6) cho dự án Old Trafford 3D Tour.
  Bắt buộc kích hoạt trước khi bắt đầu làm bất kỳ task hoặc phase mới nào để
  đảm bảo Agent đọc đủ tài liệu, tuân thủ 8 Quy tắc bất biến, verify và dừng duyệt đúng Quy tắc 7.
---

# Phase Execution — Quy trình Triển khai Giai đoạn

## Khi nào sử dụng
Kích hoạt skill này ở đầu mỗi Task hoặc mỗi Phase mới trong `docs/PHASES.md`.

## Các bước bắt buộc

### 1. Đọc tài liệu trước khi viết code (Read-First Gate)
1. Đọc `AGENTS.md` để xác nhận các cổng bắt buộc.
2. Đọc `docs/PHASES.md` để xác định chính xác Phase hiện tại, những task đã xong và lỗi còn tồn.
3. Đọc `docs/PLAN.md`, `docs/TECH_ARCHITECTURE.md`, `docs/RULES.md`, `docs/WORKFLOW.md`.
4. Kiểm tra `ASSETS_TODO.md` và `ASSETS_LICENSES.md` nếu công việc liên quan tới model `.glb`, texture, icon hoặc âm thanh.

### 2. Thực thi đúng phạm vi Phase
- Chỉ thực hiện các task thuộc Phase đang mở trong `docs/PHASES.md`.
- Không tự ý nhảy sang Phase tiếp theo khi người dùng chưa duyệt.
- Mọi nội dung chữ/số liệu/tọa độ/sản phẩm phải đặt trong `src/data/*.json` và kiểm chứng bởi `src/types/data.ts`.
- Giữ nguyên tỉ lệ `1:1` mét (`105×68m`, người `1.75m`, cửa `≥ 1.0m`), không tự dựng sân bằng khối hộp.

### 3. Kiểm thử & Nghiệm thu
Chạy đầy đủ:
```bash
npm run typecheck
npm test
npm run build
```
*(Giai đoạn 5–6 chạy thêm `npm --prefix server run build` và `npm run test:server`.)*

### 4. Kích hoạt `doc-sync`
Trước khi trả lời người dùng, đọc và thực hiện trọn vẹn checklist tại `.agents/skills/doc-sync/SKILL.md`.

### 5. Báo cáo & Dừng duyệt (Quy tắc 7)
Trình bày báo cáo rõ 4 mục:
1. Danh sách file đã tạo/sửa.
2. Cách chạy & lệnh kiểm thử.
3. Kết quả đối chiếu từng tiêu chí nghiệm thu của Phase.
4. Các lỗi hoặc hạn chế còn tồn.

Sau đó **DỪNG** và chờ người dùng duyệt trước khi bắt đầu Phase kế tiếp.
