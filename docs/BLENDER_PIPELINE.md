# BLENDER_PIPELINE — Quy chuẩn Dựng mô hình 3D "Old Trafford" qua Blender MCP

Tài liệu này quy định hợp đồng vận hành bắt buộc cho AI Agent khi điều khiển **Blender** qua **MCP** để dựng bộ tài sản `.glb` cho website **Old Trafford 3D Tour** (Three.js / React Three Fiber).

---

## 1. 7 Quy tắc Cứng (Hard Rules)

1. **Hệ tọa độ & Đơn vị**: Đơn vị **mét**, `scale = 1.0`, trục **Y của glTF hướng lên** (kiểm tra cờ `+Y Up` khi export). Gốc tọa độ `(0, 0, 0)` đặt tại **tâm chấm giao bóng giữa sân**.
2. **Kích thước bất biến**:
   - Sân cỏ thi đấu: **`105 × 68 m`**.
   - Người tham quan tham chiếu: cao **`1.75 m`** (tầm mắt `1.62 m`).
   - Cửa và lối đi: rộng **`≥ 1.0 m`**, cao **`≥ 2.1 m`** (khuyến nghị `1.2–1.6 m × 2.2–2.5 m`).
   - Bậc thang khán đài / lối đi: chiều cao bậc **`0.4 m`**.
3. **Minh bạch Giả định (`SPEC.md`)**: Mọi số đo chưa được chủ dự án cung cấp trực tiếp **phải** tra cứu hoặc ước lượng hợp lý, ghi rõ vào `blender/SPEC.md` kèm nhãn **`"giả định"`** và hỏi người dùng xác nhận. **Tuyệt đối không tự đoán rồi im lặng.**
4. **Dựng tuần tự từng Mô-đun (Mỗi lần MỘT mô-đun — khớp 7 Collections sân/cảnh quan + phòng nội thất)**:
   - `00_Site_Context`: Địa hình mặt bằng bao quanh, sân asphalt, đường vành đai, nền đường sắt đôi `Y = -65m`, kênh đào Bắc `Y = +110m`, cầu đi bộ & bãi đỗ xe buýt đội bóng `Y = +95m`.
   - `01_Pitch`: Sân cỏ `105×68m`, sọc `5.5m`, vạch FIFA, 2 khung thành (`7.32 × 2.44 m`), viền dốc LED, dugouts & đường hầm góc Tây Nam `(-52.5, -34)`.
   - `02_North_Stand`: Khán đài Bắc (Sir Alex Ferguson Stand) 3 tầng ghế + mặt tiền Bắc.
   - `03_South_Stand`: Khán đài Nam (Sir Bobby Charlton Stand) 1 tầng ghế + VIP/báo chí + đường sắt + hầm Munich.
   - `04_West_East_Stands`: Khán đài Tây (Stretford End) & Đông 2 tầng + 2 góc bo 3 tầng.
   - `05_Roof_Trusses`: Hệ giàn không gian mái vòm trắng + mái polycarbonate + 4 cụm đèn pha `LIGHT_*`.
   - `06_Exterior_Plaza`: Mặt tiền kính Đông, Megastore trệt, Đồng hồ Munich góc SE, bollards/bồn cây, dãy cửa soát vé (*turnstiles*), tượng Sir Matt Busby & United Trinity.
   - `07_Stadium_Interiors`: Hệ thống các phòng nội thất đặt đúng tọa độ 1:1 bên trong lòng khán đài (`07_Home_Dressing_Room`, `07_Warmup_Hydro_Suite`, `07_Away_Dressing_Medical`, `07_Players_Tunnel` + Flash Interview `(-50,-38,0)`, `07_Press_Conference_Room`, `07_OB_Van_Loading_Bay`, `07_Pitch_Pump_Room`, `07_East_Megastore_Interior`, `07_Museum_Lobby_Atrium`, `07_Museum_Red_Cafe`, `07_VIP_Catering_Kitchen`, `07_VIP_Suites_Control`, `07_TV_Broadcast_Studio`, `07_Concourse_Corridors`), xuất tách từng `.glb` riêng để web lazy-load.
   - **Dual Lighting Setups**: Chuẩn hóa 2 cấu hình chiếu sáng trong scene tổng: `Light_Overcast_Matchday` (ánh sáng ban ngày u ám Manchester) và `Light_Night_Floodlit` (đèn pha mái + phát sáng nội thất ấm + hắt sáng mặt tiền đỏ).
5. **Tổ chức Collections & Quy ước Đặt tên**:
   - Đặt vào Collections theo từng mô-đun/khu vực và dùng đúng tiền tố node để Three.js/Rapier tự động ánh xạ:
     - `COL_*`: collider vô hình (hộp đơn giản hoặc ramp sạch, không hiển thị trên vật liệu render).
     - `INT_<id>`: vật thể tương tác (khớp ID trong `/src/data/*.json`).
     - `SPAWN_*`: điểm xuất hiện nhân vật (`SPAWN_<roomId>` hoặc `SPAWN_door_<id>`).
     - `LIGHT_*`: nguồn sáng hoặc điểm gắn đèn chuẩn hóa.
   - Bắt buộc **Apply Transform** (`Location/Rotation/Scale` phù hợp, `Scale = (1, 1, 1)`), **không để scale âm**, **không để lỗi Boolean**.
6. **Tối ưu Hình học & Ngưỡng Tam giác**:
   - Low-poly sạch, có bevel nhẹ cho cạnh bắt sáng.
   - Ghế khán đài bắt buộc dùng **mesh lặp (Linked Duplicate / Geometry Nodes / Instancing)**, tuyệt đối không model rời từng ghế riêng lẻ.
   - Giới hạn mặc định: **`≤ 150,000` tam giác** cho mỗi khu vực xuất riêng *(có thể điều chỉnh khi chủ dự án chỉ định lại)*.
7. **Vật liệu PBR & Bản quyền**:
   - Dùng `Principled BSDF` với tên vật liệu rõ ràng theo ngữ nghĩa (ví dụ `MAT_Pitch_Turf`, `MAT_Seat_Crimson`).
   - UV unwrap đầy đủ cho mọi mặt phẳng lớn.
   - **Không** dùng texture hay logo có bản quyền nếu chủ dự án chưa cung cấp và xác nhận giấy phép trong `ASSETS_LICENSES.md`.

---

## 2. Vòng Kiểm chứng Bắt buộc sau mỗi Mô-đun

Sau khi hoàn thành **mỗi mô-đun**, Agent phải thực hiện đủ 4 bước sau trước khi báo cáo:

1. **Chụp ảnh Viewport 3 góc** (lưu vào `blender/renders/`):
   - Góc 1: **Trên cao** (toàn cảnh/isometric kiểm tra bố cục & vạch kẻ).
   - Góc 2: **Ngang tầm mắt** (`Z = 1.62 m` trong hệ Blender Z-up tương ứng `Y = 1.62 m` glTF).
   - Góc 3: **Cận cảnh** (kiểm tra khớp nối, bevel, lưới khung thành, bậc thang, cửa).
2. **Script Python đo Bounding Box**:
   - Đo kích thước thực tế từng Collection (`X, Y, Z`) và tổng số tam giác (`triangles`).
   - In bảng so sánh **`"Đo được vs. Spec"`**, tự động báo lỗi nếu sai lệch **`> 2%`**.
3. **Tự kiểm lỗi & Sửa lại**:
   - Liệt kê các lỗi quan sát được (xuyên mặt/Z-fighting, lệch tỉ lệ, scale âm, đối tượng thừa, hở khe sàn), tự sửa trong Blender rồi chạy lại bước 1 & 2.
4. **Báo cáo & Dừng chờ duyệt**:
   - Trình bày: 3 ảnh chụp, bảng đo bounding box + số tam giác, danh sách các mục `"giả định"`, và câu hỏi cần xác nhận.
   - **DỪNG** và chờ người dùng duyệt trước khi sang mô-đun tiếp theo.

---

## 3. Chốt Xuất File & Nhật ký Thao tác
- Xuất `.glb` từng khu vực riêng (bật nén **Draco** + `+Y Up`), lưu vào đúng đường dẫn trong `ASSETS_TODO.md` (`public/models/<room>/<asset>.glb`).
- Lưu file `.blend` checkpoint sau mỗi mô-đun vào `blender/scenes/`.
- Ghi đầy đủ nhật ký thao tác, thông số đo và tên file xuất vào `blender/BUILD_LOG.md`.

---

## 4. Kịch bản Lệnh Khởi động & Các Mô-đun

### Bước Khởi động (Bắt buộc làm trước tiên)
> Đọc ảnh tham chiếu trong `blender/references/` (hoặc do người dùng gửi) và viết `blender/SPEC.md` (gắn nhãn `"giả định"` cho các thông số ước lượng). **Chưa dựng bất kỳ khối hình 3D nào cho đến khi người dùng duyệt `blender/SPEC.md`.**

### Mô-đun 1 (`01_Pitch`): Sân cỏ, Đường hầm Tây Nam & Khu Kỹ thuật
- Mặt cỏ **`105 × 68 m`**, các sọc cắt cỏ rộng **`5.5 m`** xen kẽ hai tông xanh, viền cỏ dốc `5 m` kèm biển LED.
- Vạch kẻ theo luật FIFA, hai khung thành **`7.32 × 2.44 m`** có lưới, 2 khu kỹ thuật `South Stand Dugouts` (`Y = -36 m`) và đường hầm góc Tây Nam `(-52.5 m, -34 m)`.
- Xuất `/public/models/stadium/01_pitch.glb`, chạy script kiểm tra từng số đo, chụp 3 góc, báo cáo rồi **dừng**.

### Mô-đun 2–5 (`02_North_Stand` → `05_Roof_Trusses`): Khán đài & Hệ Mái
- `02_North_Stand` (`Y = +40..+85m`, `X = -65..+65m`): 3 tầng ghế + chữ trắng `MANCHESTER UNITED` + mặt tiền Bắc → `/models/stadium/02_north_stand.glb`.
- `03_South_Stand` (`Y = -40..-62m`, `X = -65..+65m`): 1 tầng + khu VIP/báo chí + đường sắt `Y = -65m` + hầm Munich → `/models/stadium/03_south_stand.glb`.
- `04_West_East_Stands`: Stretford End (`STRETFORD` / `END`) + East Stand + 2 góc bo 3 tầng → `/models/stadium/04_west_east_stands.glb`.
- `05_Roof_Trusses`: Mái giàn thép không gian trắng + polycarbonate + 4 đèn pha `LIGHT_*` → `/models/stadium/05_roof_trusses.glb`.

### Mô-đun 0 & 6–7 (`00_Site_Context`, `06_Exterior_Plaza` & `07_Stadium_Interiors` Fly-Through)
- `00_Site_Context`: Cảnh quan vành đai ngoài sân, nền đường sắt `Y = -65m`, kênh đào Bắc `Y = +110m`, cầu đi bộ & bãi đỗ xe buýt `Y = +95m` → `/models/stadium/00_site_context.glb`.
- `06_Exterior_Plaza` (`X = +88..+140m`): Mặt tiền kính Đông, Megastore trệt, Tháp Đồng hồ Munich góc SE, dãy *turnstiles*, bollards/bồn cây, tượng Busby & United Trinity → `/models/stadium/06_exterior_plaza.glb`.
- `07_Stadium_Interiors`: **Ẩn tạm phần vỏ ngoài** của `02_North_Stand` & `03_South_Stand` (chỉ giữ khung sàn/dầm), đặt đúng tọa độ các sub-collection (`Home Dressing`, `Warmup/Hydro`, `Away Dressing/Medical`, `Players Tunnel` + `Flash Interview`, `Press Conference`, `OB Van Loading Bay`, `Pitch Pump Room`, `East Megastore`, `Museum Lobby Atrium`, `Museum/Red Cafe`, `VIP Catering Kitchen`, `VIP Suites/Control Box`, `TV Broadcast Studio`, `Concourse`), tạo boolean cutout sạch để camera bay liên thông **`Home Dressing Room → Players' Tunnel → Pitch Center → Exterior East Plaza`**, rồi xuất tách từng `.glb` riêng & thiết lập `Light_Overcast_Matchday` / `Light_Night_Floodlit`.
