# ASSETS_TODO — Danh sách Mô hình 3D (.glb) & Ngân sách Kỹ thuật

> **Quy tắc 3**: Mọi mô hình 3D phải tải từ file `.glb` (nén **Draco** hoặc **Meshopt**, texture nén **KTX2 / Basis Universal**), đúng tỉ lệ **1 đơn vị = 1 mét**, gốc tọa độ Y-up (`Y = 0` tại mặt sàn/chân đế). Không tự dựng sân hay phòng bằng các khối hộp ghép lại. Khi file chưa tồn tại, `AssetModel` sẽ hiển thị **Placeholder wireframe 1:1m** mang đúng tên quy ước.

## Ngân sách tổng thể
- **Tải lần đầu (`stadium-hub` + `avatar` + core JS/WASM)**: `< 15 MB`
- **Mỗi phòng lazy-loaded**: `< 4 MB`
- **Hiệu năng mục tiêu**: `≥ 60 FPS` (Desktop), `≥ 30 FPS` (Mobile tầm trung)

## Danh sách Asset 3D cần bổ sung

| # | Đường dẫn quy ước (`glbPath`) | Khu vực | Kích thước 1:1m (`W × H × D`) | Nén & Texture | Poly Budget (tris) | Trạng thái |
|---|---|---|---|---|---|---|
| 1 | `/models/stadium/01_pitch.glb` | Collection `01_Pitch` (`v5` PBR + 2K Atlas Anti-Aliased): Cỏ sọc 2 tông (`tex_grass_*` + ORM), vạch trắng matte, gạch/vữa Hầm `1910` + bảng `MUNICH TUNNEL / PLAYERS TUNNEL 1910`, Dugouts & viền LED `OLD TRAFFORD * THEATRE OF DREAMS * 1910` (`42` draw calls) | `119.0 × 3.9 × 82.0` | Draco (`+Y Up`) | `3,930` (`≤ 150,000`) | **READY v5 (`143.5 KB`)** |
| 2 | `/models/stadium/02_north_stand.glb` | Collection `02_North_Stand` (`v5` PBR + 2K Atlas Anti-Aliased): Gạch/bê tông PBR, kính xanh râm phản chiếu, hộp đèn `BLOCK N1402` + `EXIT >>`, bảng portico `SIR ALEX FERGUSON STAND` & **`24,886` ghế GN** (`68` draw calls) | `130.0 × 45.0 × 45.2` | Draco + GPU Inst (`+Y Up`) | `34,154` unique (`≤ 150,000`) | **READY v5 (`564.1 KB`)** |
| 3 | `/models/stadium/03_south_stand.glb` | Collection `03_South_Stand` (`v5` PBR + 2K Atlas Anti-Aliased): Bê tông & gạch PBR, sàn cao su/gỗ BOH, MEP + biển `BLOCK N1402` phát sáng & **`11,388` ghế GN** (`117` draw calls) | `130.0 × 31.3 × 27.2` | Draco + GPU Inst (`+Y Up`) | `30,744` unique (`≤ 150,000`) | **READY v5 (`467.1 KB`)** |
| 4 | `/models/stadium/04_west_east_stands.glb` | Collection `04_West_East_Stands` (`v5` PBR + 2K Atlas Anti-Aliased): Gạch ngang `Quadrant_NW_NE` + bảng cong `SIR ALEX FERGUSON STAND`, bê tông/kính/kim loại PBR, biển `BLOCK/EXIT` & **`37,707` ghế GN** (`87` draw calls) | `176.0 × 36.0 × 147.0` | Draco + GPU Inst (`+Y Up`) | `52,442` unique (`≤ 150,000`) | **READY v5 (`1004.2 KB`)** |
| 5 | `/models/stadium/05_roof_trusses.glb` | Collection `05_Roof_Trusses` (`v4` PBR + Shadow Opt): Giàn ống thép sơn/galvanized PBR, polycarbonate trong mờ, thoát nước siphonic & **`8` đèn SPOT chính đổ bóng** (`31` draw calls) | `180.0 × 46.0 × 150.0` | Draco (`+Y Up`) | `62,852` (`≤ 150,000`) | **READY v4/v5 (`301.6 KB`)** |
| 6 | `/models/stadium/06_exterior_plaza.glb` | Collection `06_Exterior_Plaza` (`v5` PBR + 2K Atlas Anti-Aliased): Kính rèm xanh phản chiếu, gạch đỏ, lát đá quảng trường, tượng đồng Busby/Trinity & bảng canopy `MANCHESTER UNITED` (`30` draw calls) | `52.0 × 36.0 × 90.0` | Draco (`+Y Up`) | `17,446` (`≤ 150,000`) | **READY v5 (`182.5 KB`)** |
| 7 | `/models/avatar/visitor_175cm.glb` | Nhân vật (Ngôi 3) | `0.60 × 1.75 × 0.45` | Draco (`+Y Up`) | `912` (`≤ 12,000`) | **READY (Batch 5B: `17.5 KB`)** |
| 8 | `/models/trophy/trophy_room_shell.glb` | Mô-đun (f) `07_Trophy_Room_Rotunda` (8 tủ kính, cúp vàng/bạc, vòm oculus) | `18.0 × 4.5 × 14.0` | Draco (`+Y Up`) | `4,756` (`≤ 40,000`) | **READY (`36.5 KB`)** |
| 9 | `/models/trophy/trophy_league.glb` | Mô-đun (f) Phòng Cúp | `0.9 × 1.1 × 0.9` | Draco (`+Y Up`) | `964` (`≤ 15,000`) | **READY (Batch 5A: `15.2 KB`)** |
| 10 | `/models/trophy/trophy_ucl.glb` | Mô-đun (f) Phòng Cúp | `0.9 × 1.1 × 0.9` | Draco (`+Y Up`) | `1,020` (`≤ 15,000`) | **READY (Batch 5A: `14.6 KB`)** |
| 11 | `/models/trophy/trophy_facup.glb` | Mô-đun (f) Phòng Cúp | `0.9 × 1.1 × 0.9` | Draco (`+Y Up`) | `788` (`≤ 15,000`) | **READY (Batch 5A: `14.1 KB`)** |
| 12 | `/models/history/history_gallery_shell.glb` | Mô-đun (f) `07_History_Red_Cafe` (5 mốc `1878–1999`, 2 kiosk, quầy Red Café & 6 booth) | `24.0 × 4.2 × 12.0` | Draco (`+Y Up`) | `6,112` (`≤ 40,000`) | **READY (`38.8 KB`)** |
| 13 | `/models/history/plaque_1878.glb` | Mô-đun (f) Phòng Lịch sử | `1.8 × 2.2 × 0.4` | Draco (`+Y Up`) | `1,148` (`≤ 5,000`) | **READY (Batch 5A: `15.3 KB`)** |
| 14 | `/models/history/plaque_1902.glb` | Mô-đun (f) Phòng Lịch sử | `1.8 × 2.2 × 0.4` | Draco (`+Y Up`) | `1,044` (`≤ 5,000`) | **READY (Batch 5A: `15.2 KB`)** |
| 15 | `/models/history/plaque_1910.glb` | Mô-đun (f) Phòng Lịch sử | `1.8 × 2.2 × 0.4` | Draco (`+Y Up`) | `888` (`≤ 5,000`) | **READY (Batch 5A: `13.8 KB`)** |
| 16 | `/models/history/plaque_1968.glb` | Mô-đun (f) Phòng Lịch sử | `1.8 × 2.2 × 0.4` | Draco (`+Y Up`) | `1,004` (`≤ 5,000`) | **READY (Batch 5A: `14.9 KB`)** |
| 17 | `/models/history/plaque_1999.glb` | Mô-đun (f) Phòng Lịch sử | `1.8 × 2.2 × 0.4` | Draco (`+Y Up`) | `960` (`≤ 5,000`) | **READY (Batch 5A: `14.0 KB`)** |
| 18 | `/models/munich/munich_memorial_shell.glb` | Mô-đun (f) Tưởng niệm Munich (`07_Munich_Memorial_Hall`) | `14.0 × 4.0 × 12.0` | Draco (`+Y Up`) | `2,012` (`≤ 35,000`) | **READY (Batch 5A: `26.0 KB`)** |
| 19 | `/models/munich/munich_clock_plaque.glb` | Mô-đun (f) Tưởng niệm Munich (`15:04`) | `2.2 × 2.5 × 0.5` | Draco (`+Y Up`) | `1,684` (`≤ 8,000`) | **READY (Batch 5A: `19.9 KB`)** |
| 20 | `/models/munich/munich_roll_plaque.glb` | Mô-đun (f) Tưởng niệm Munich (`23` thanh vinh danh `1958`) | `2.6 × 2.0 × 0.4` | Draco (`+Y Up`) | `1,136` (`≤ 6,000`) | **READY (Batch 5A: `10.3 KB`)** |
| 21 | `/models/dressing/dressing_room_shell.glb` | Mô-đun (f) `07_Home_Dressing_Room` (24 tủ, đảo đá + màn 85") | `16.0 × 3.6 × 12.0` | Draco (`+Y Up`) | `6,596` (`≤ 45,000`) | **READY (`46.3 KB`)** |
| 22 | `/models/dressing/locker_unit.glb` | Mô-đun (f) Phòng Thay đồ | `0.9 × 2.1 × 0.6` | Draco (`+Y Up`) | `308` (`≤ 6,000`) | **READY (Batch 5B: `12.5 KB`)** |
| 23 | `/models/dressing/tactics_table.glb` | Mô-đun (f) Phòng Thay đồ | `2.0 × 0.85 × 1.1` | Draco (`+Y Up`) | `444` (`≤ 8,000`) | **READY (Batch 5B: `9.9 KB`)** |
| 24 | `/models/press/press_room_shell.glb` | Mô-đun (f) `07_Press_Conference_Room` (bục 3 ghế, 60 ghế bậc thang, 3 camera) | `16.0 × 3.8 × 12.0` | Draco (`+Y Up`) | `5,076` (`≤ 40,000`) | **READY (`33.3 KB`)** |
| 25 | `/models/press/press_podium.glb` | Mô-đun (f) Phòng Họp báo | `2.4 × 1.2 × 0.9` | Draco (`+Y Up`) | `1,048` (`≤ 8,000`) | **READY (Batch 5B: `16.3 KB`)** |
| 26 | `/models/press/press_backdrop.glb` | Mô-đun (f) Phòng Họp báo | `4.5 × 2.6 × 0.25` | Draco (`+Y Up`) | `1,524` (`≤ 4,000`) | **READY (Batch 5B: `14.6 KB`)** |
| 27 | `/models/megastore/megastore_shell.glb` | Mô-đun (f) `07_East_Megastore_Interior` (6 giá áo, 3 đảo, 4 quầy POS `MEGASTORE`) | `20.0 × 4.2 × 16.0` | Draco (`+Y Up`) | `3,588` (`≤ 45,000`) | **READY (`30.4 KB`)** |
| 28 | `/models/megastore/display_scarf.glb` | Mô-đun (f) Megastore | `0.8 × 1.4 × 0.5` | Draco (`+Y Up`) | `272` (`≤ 6,000`) | **READY (Batch 5B: `8.4 KB`)** |
| 29 | `/models/megastore/display_jersey.glb` | Mô-đun (f) Megastore | `0.7 × 1.7 × 0.5` | Draco (`+Y Up`) | `240` (`≤ 10,000`) | **READY (Batch 5B: `10.1 KB`)** |
| 30 | `/models/megastore/display_mug.glb` | Mô-đun (f) Megastore | `0.5 × 1.1 × 0.5` | Draco (`+Y Up`) | `540` (`≤ 4,000`) | **READY (Batch 5B: `11.9 KB`)** |
| 31 | `/models/stadium/07_players_tunnel.glb` | `07_Players_Tunnel`: Hành lang dốc `25×4.5m` + Hốc Flash Interview `Y[-42.1,-37.5]` | `4.5 × 3.2 × 25.0` | Draco (`+Y Up`) | `5,256` (`≤ 150,000`) | **READY (`31.8 KB`)** |
| 32 | `/models/stadium/07_vip_suites_control.glb` | `07_VIP_Suites_Control`: Executive Suite `10×6m` + Control Box góc NW | `18.0 × 4.5 × 10.0` | Draco + KTX2 (1K) | `≤ 150,000` | READY (Batch 4A: 2,416 tris, 33.4 KB) |
| 33 | `/models/stadium/07_warmup_hydro.glb` | `07_Warmup_Hydro_Suite`: Khu khởi động cỏ nhân tạo + Phòng hồi phục Ice Bath (`X[-36.8,-18.8]`) | `18.0 × 4.0 × 12.0` | Draco (`+Y Up`) | `4,852` (`≤ 150,000`) | **READY (`45.2 KB`)** |
| 34 | `/models/stadium/07_tv_studio.glb` | `07_TV_Broadcast_Studio`: Studio truyền hình kính toàn cảnh Khán đài Nam (`X=0,Y=-50,Z=+12`) | `12.0 × 4.2 × 8.0` | Draco + KTX2 (1K) | `≤ 150,000` | READY (Batch 4A: 1,436 tris, 21.8 KB) |
| 35 | `/models/stadium/07_concourse.glb` | `07_Concourse_Corridors`: Hành lang bê tông hẹp (`~4.0m`), dầm thép đỏ, quầy `PIES & BEERS`, TV & cửa hầm tối `BLOCK 140` (`ref_27`, `ref_28`) | `110.0 × 3.8 × 4.2` | Draco + KTX2 (1K) | `≤ 150,000` | READY (Batch 4B: 6,056 tris, 36.1 KB) |
| 36 | `/models/stadium/00_site_context.glb` | Collection `00_Site_Context` (`v6` Công viên & Khuôn viên mở rộng): Đường sắt/kênh đào/Fan Zone/Murphy/Away Compound + Bãi cỏ công viên, đường dạo bộ, cây xanh low-poly, ghế đá & đèn công viên quanh 4 mặt sân | `304.0 × 12.0 × 228.0` | Draco (`+Y Up`) | `10,794` (`≤ 80,000`) | **READY v6 (`83.6 KB`)** |
| 37 | `/models/stadium/07_away_dressing_medical.glb` | `07_Away_Dressing_Medical`: Phòng thay đồ đội khách (20 hộc) & Phòng Y tế (`X[-73.5,-57.5]`) | `16.0 × 3.6 × 10.0` | Draco (`+Y Up`) | `3,008` (`≤ 45,000`) | **READY (`26.1 KB`)** |
| 38 | `/models/stadium/07_ob_van_loading_bay.glb` | `07_OB_Van_Loading_Bay`: Khoang bốc dỡ 3 xe truyền hình ngầm & 3 cửa cuốn (`X[-2.0,+30.0]`) | `32.0 × 5.5 × 18.0` | Draco (`+Y Up`) | `4,452` (`≤ 60,000`) | **READY (`32.1 KB`)** |
| 39 | `/models/stadium/07_vip_catering_kitchen.glb` | `07_VIP_Catering_Kitchen`: Bếp trung tâm phục vụ VIP (`X=+25,Y=+65,Z=+14` `"giả định"`) | `18.0 × 3.8 × 12.0` | Draco + KTX2 (1K) | `≤ 45,000` | READY (Batch 4A: 756 tris, 12.5 KB) |
| 40 | `/models/stadium/07_museum_lobby_atrium.glb` | `07_Museum_Lobby_Atrium`: Sảnh đón, quầy vé L, 8 turnstiles & thang bê tông 2 nhịp (`X[-12,+12]`) | `24.0 × 8.0 × 14.0` | Draco (`+Y Up`) | `2,040` (`≤ 50,000`) | **READY (`25.7 KB`)** |
| 41 | `/models/stadium/07_pitch_pump_room.glb` | `07_Pitch_Pump_Room`: Phòng bơm 3 bồn trụ, 3 bơm ly tâm & 3 ống góp (`X[+30.5,+44.5]`) | `14.0 × 4.0 × 10.0` | Draco (`+Y Up`) | `2,352` (`≤ 35,000`) | **READY (`24.7 KB`)** |
| 42 | `/models/stadium/07_officials_doping_suite.glb` | `07_Officials_Doping_Suite`: Phòng Trọng tài & Trạm Kiểm tra Doping (`X[-52.8,-34.8]`) | `18.0 × 3.6 × 12.0` | Draco (`+Y Up`) | `1,412` (`≤ 45,000`) | **READY (`25.6 KB`)** |
| 43 | `/models/stadium/07_basement_substation.glb` | `07_Basement_Substation`: Trạm điện ngầm, 2 biến áp & 2 máy phát V16 (`X[+45.0,+65.0]`) | `20.0 × 4.5 × 14.0` | Draco (`+Y Up`) | `2,536` (`≤ 50,000`) | **READY (`27.2 KB`)** |
| 44 | `/models/stadium/07_family_lounge_events.glb` | `07_Family_Lounge_Events`: Phòng chờ Gia đình Cầu thủ & Đại sảnh The Manchester Suite (`X=-28,Y=+65,Z=+14` `"giả định"`) | `32.0 × 4.8 × 18.0` | Draco + KTX2 (1K) | `≤ 70,000` | READY (Batch 4B: 9,304 tris, 59.4 KB) |
| 45 | `/models/stadium/07_concrete_stairs_circulation.glb` | `07_Concrete_Stairs_Circulation`: Cầu thang bộ bê tông đa tầng, đường dốc `BLOCK 205`, thang máy `AE1`/`AE2`/VIP, `Ability Suite`, **Tượng Denis Law (`-78,0,+10m`)** & Press Box | `30.0 × 18.0 × 16.0` | Draco + KTX2 (1K) | `≤ 75,000` | READY (Batch 4B: 3,628 tris, 40.3 KB) |
