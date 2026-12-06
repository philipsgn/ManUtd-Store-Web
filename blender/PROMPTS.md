# PROMPTS — Bộ Lệnh Kỹ thuật Chi tiết Dựng Old Trafford 3D (Blender MCP)

> Tài liệu chuẩn hóa **Prompt Kỹ thuật (`1 unit = 1 meter`)** cho mọi khu vực từ **`00_Site_Context`** → **`07_Stadium_Interiors`** + **Finetune** + **Dual Lighting** + **Exploded 4-Layer Inspection**, đối chiếu trực tiếp với **30 bảng ảnh tham chiếu (`ref_01`..`ref_30`)** trong `blender/references/` và bảng thông số `blender/SPEC.md`.
>
> ## v2 Clean Rebuild Master Rules (`M01 → M11`)
> - Toàn bộ công trình v2 được dựng mới liền khối trong **`blender/scenes/old_trafford_v2_master.blend`**, khóa chặt tọa độ `SEAM_*` tại Phần 0 của [SPEC.md](file:///c:/Users/TanPhat/Documents/DATA_ANALYST/manutd/blender/SPEC.md).
> - Tổng tam giác vỏ sân (`00..06`) khống chế **`≤ 120,000` tris** để đạt `60 FPS` trên web; mọi cửa hầm, *vomitory* (`BLOCK 140`), cầu thang bộ & ban công VIP phải **cắt rỗng xuyên tường thật trong Blender** (thay thế hoàn toàn các khối cầu thang/hành lang hộp đắp vá trong Three.js).
> - Dừng xuất 3–4 ảnh QA + đo bbox `≤ 2%` sau **từng mô-đun (`M01 → M11`)** để nghiệm thu trực tiếp.
>
> **Nguyên tắc bắt buộc khi thực thi qua Blender MCP**:
> 1. Khóa hệ tọa độ thực `1:1 m` (`Scale = 1.0`, `+Y Up` khi export `.glb` nén Draco).
> 2. Giữ tổng tam giác renderable (không tính `COL_*`) **≤ 150,000 tris / file `.glb`** (và tổng vỏ `00..06` **`≤ 120,000` tris** ở bản v2).
> 3. **Quy tắc 4 (Bản quyền)**: Không gắn huy hiệu CLB, quỷ đỏ, Adidas hay logo nhà tài trợ bản quyền lên sàn, tường hoặc màn hình; dùng khung khiên/họa tiết hình học trung tính và giữ nguyên chữ kiến trúc sân (`MANCHESTER UNITED`, `STRETFORD END`, `SIR ALEX FERGUSON STAND`, `MEGASTORE`, `MUNICH 1958`).

### Nguyên tắc Bám sát Thực tế (Anti-Hallucination Ground-Truth Rules — Old Trafford `1910–2006`)
- **KHÔNG dựng thang cuốn khổng lồ đại trà hay đại sảnh sân hiện đại thênh thang**: Old Trafford được nâng cấp nối tiếp từ năm `1910` (mở rộng lớn cuối `2006`), hành lang dịch vụ (*concourse*) thực tế **hẹp (`~3.8–4.5 m`) và cổ**, trần thấp lộ dầm bê tông dốc & dầm thép I đỏ (`ref_27`, `ref_28`), đặc biệt chật ở góc Đông-Nam CĐV đội khách. Khán giả phổ thông leo **cầu thang bộ bê tông nhiều nhịp & đường dốc hẹp (`BLOCK 205 ->`)**; thang máy chỉ đặt cho xe lăn (`AE1`, `AE2`, `Ability Suite`) và khu VIP/Hospitality.
- **Số hàng ghế thực tế chuẩn hóa (`Ticket Compare` / `3D Digital Venue`)**:
  - Bắc (`Sir Alex Ferguson Stand`, 3 tầng): **`102` hàng** (`Lower 17` + `Tier 1 32` + `Tier 2 34` + `Tier 3 19`).
  - Tây (`Stretford End`, 2 tầng): **`89` hàng** (`Lower 17` + `Upper 32` + `Tier 2 40`) — hành lang tầng trên có tượng **Denis Law (2002)**.
  - Đông (`East Stand`, 2 tầng): **`89` hàng** (`Lower 17` — khu xe lăn lớn nhất sân + góc SE CĐV khách & `Ability Suite`).
  - Nam (`Sir Bobby Charlton Stand`, 1 tầng chính sát đường sắt): **`48` hàng** (`Lower 11` + `Upper 37`).
- **Nguồn đối chiếu chính chủ**:
  - 3D Digital Venue (CLB): `https://3ddigitalvenue.com/3dmap/clients/manutd/`
  - Số hàng ghế: `https://ticket-compare.com/stadiums/old-trafford/seating-plan/`
  - Lối vào & Khu khuyết tật/Khách: `https://footballgroundguide.com/leagues/england/premier-league/old-trafford-manchester-united.html`
  - Kho >1.700 ảnh nội thất thực: `https://www.gettyimages.co.uk/photos/old-trafford-interior`
>
> **Nguyên tắc bắt buộc khi thực thi qua Blender MCP**:
> 1. Khóa hệ tọa độ thực `1:1 m` (`Scale = 1.0`, `+Y Up` khi export `.glb` nén Draco).
> 2. Giữ tổng tam giác renderable (không tính `COL_*`) **≤ 150,000 tris / file `.glb`**.
> 3. **Quy tắc 4 (Bản quyền)**: Không gắn huy hiệu CLB, quỷ đỏ, Adidas hay logo nhà tài trợ bản quyền lên sàn, tường hoặc màn hình; dùng khung khiên/họa tiết hình học trung tính và giữ nguyên chữ kiến trúc sân (`MANCHESTER UNITED`, `STRETFORD END`, `SIR ALEX FERGUSON STAND`, `MEGASTORE`, `MUNICH 1958`).

---

## 0. System Prompt Chuẩn Hóa Toàn Dự Án (Khóa Tọa độ & Vật liệu PBR)

```text
Operate strictly in real-world metric units (1 Blender unit = 1 meter) in Blender 5.3 via Blender MCP (`bpy`), using Pitch Center `(0, 0, 0)` as world origin (+X = East / Plaza, -X = West / Stretford End, +Y = North / Sir Alex Ferguson Stand, -Y = South / Sir Bobby Charlton Stand & Railway).
Organize geometry cleanly into root Collections:
`00_Site_Context`, `01_Pitch`, `02_North_Stand`, `03_South_Stand`, `04_West_East_Stands`, `05_Roof_Trusses`, `06_Exterior_Plaza`, and `07_Stadium_Interiors`.
Use `FastMeshBuilder` (pure-Python `mesh.from_pydata` + `polygons.foreach_set`) instead of `bmesh.ops` loops, procedural PBR materials (`MAT_ManUtd_Red #DA291C`, `MAT_Concrete_Grey`, `MAT_Dark_Steel`, `MAT_Brushed_Steel`, `MAT_White_Truss`, `MAT_Silver_Cladding`, `MAT_Brick_Industrial`, `MAT_Glass_East_Green`, `MAT_Glass_North_Dark`, `MAT_Pitch_Grass_Dark/Light`, `MAT_Bronze_Statue`, `MAT_Granite_Plinth`), Geometry Nodes / single-mesh instancing for stadium seats (never duplicate individual seat objects), `COL_*` invisible wire colliders (`hide_render=True`), and `SPAWN_*` / `INT_*` / `LIGHT_*` marker nodes.
Export active collection cleanly to `.glb` (`export_yup=True`, `export_apply=True`, Draco level 6, `≤ 150,000` tris/GLB). Do NOT embed copyrighted crests or sponsor logos.
```

---

## 1. Prompt Mô-đun `00_Site_Context` *(Cảnh quan tổng thể, Fan Zone, Kênh đào, CĐV Khách & Tượng Jimmy Murphy — Chờ dựng tiếp theo)*

- **Đầu ra quy ước**: `/public/models/stadium/00_site_context.glb` (`260.0 × 12.0 × 210.0 m` `"giả định"`, ngân sách `≤ 80,000` tris).
- **Tham chiếu**: `ref_11`, `ref_16`, `ref_18`, `ref_19`, `ref_21`, `ref_22`, `ref_25`.

```text
Build `00_Site_Context` surrounding Old Trafford (`X: [-125m, +135m]`, `Y: [-95m, +115m]`, `Z: [-3.0m, +9.0m]`) cleanly outside the completed `01..06` footprint with zero overlapping ground faces:
1. Perimeter Roads & Asphalt Aprons (`ref_11`, `ref_19`): Surrounding multi-lane ring roads (`Sir Matt Busby Way` at East `X = +140..+152m`), curbed concrete sidewalks lined with pedestrian U-rail bollards (`every 3.5m`), and continuous asphalt perimeter parking aprons.
2. North Canal-Side Perimeter, Retaining Wall & Coach Plaza (`Y = +86m to +115m`, `ref_18`): Heavy concrete Bridgewater Canal retaining wall along `Y = +110m` with stepped embankment terraces descending to water plane (`Z = -2.2m`), an elevated steel/concrete pedestrian footbridge with switchback approach steps spanning the retaining wall, and `Team Coach Parking Bays` (`4` large coach stalls + perimeter car markings) at `Y = +95m`.
3. Fan Zone Pavilion, Ticket Kiosks & Merchandising Plaza (East-North forecourt beside Sir Matt Busby Way, `ref_19` panel 3): Row of `3` perimeter ticket booths (each with `4` recessed service windows), one tensile-membrane open Fan Zone pavilion tent (`12m × 10m`, steel frame corners + tensioned canopy roof), and `5` merchandising/catering trailer vans enclosed inside low tubular barrier rails.
4. South Dual-Track Railway Corridor Extension (`Y = -65m`, `ref_11`, `ref_16`): Extend continuous crushed-ballast bed, dual steel I-rails, concrete sleepers, acoustic concrete track walls, and South pedestrian underpass bridge cleanly to `X = ±125m`.
5. South-East Away Fans Segregated Entry Compound (`X = +72m to +98m`, `Y = -62m to -45m`, `ref_21` panel 4): Galvanized mesh perimeter security fencing enclosing the dedicated SE pen, compact 6-lane brick/steel away turnstile block, and an exterior steel/concrete switchback access stair rising to the SE upper concourse doorway.
6. West Forecourt & Jimmy Murphy Monument (`X = -88m to -118m`, `Y = -40m to +40m`, `ref_22`, `ref_25`): West asphalt forecourt, `6`-turnstile brick gatehouse on the SW wing beside wide concrete approach stairs to Stretford End concourse, and the sculpted bronze `Jimmy Murphy` statue (overcoat, pointing outward) standing at `(-94.0m, 0.0m, Z=0.0..5.2m)` atop a dressed granite plinth ringed by low chain-link security bollards (`INT_statue_murphy`, `SPAWN_west_plaza`).
7. Include `COL_Site_Ground` wireframe collider (`hide_render=True`), verify `≤ 80,000` tris and bbox dev `≤ 2%`.
```

---

## 2. Prompt Baseline & Finetune Cho 6 Mô-đun Đã Hoàn Tất (`01_Pitch` → `06_Exterior_Plaza`)

> **Trạng thái**: 6 mô-đun này đã được dựng, nghiệm thu `≤ 2%` bbox và xuất `.glb` Draco hoàn chỉnh. Các prompt **Finetune** dưới đây dùng khi muốn nâng cấp chi tiết bổ sung theo Bộ ảnh mới (`ref_18`–`ref_25`).

### 2.1. `01_Pitch` → `/public/models/stadium/01_pitch.glb` *(Đã xuất `37.7 KB`, `3,444` tris)*
```text
[Finetune Backlog — ref_18, ref_22, ref_23]:
1. Historical 1910 Central Tunnel (South Touchline Center `X = 0.0m`, `Y = -36.0m`): Construct the iconic exposed red-brick semicircular arched central tunnel entrance (`width = 2.8m`, stone keystone & tablet plaque reading `MUNICH TUNNEL / PLAYERS' TUNNEL 1910`) with open black wrought-iron double gates, concrete stairs flanked by red tubular steel handrails, and position directly between the left & right red-brick-walled Technical Dugouts (`8` bucket seats each under curved plexiglass canopies). Remove any copyrighted club crests/sponsor ads along pitch boards.
2. Subsurface Pitch Drainage & Undersoil Heating Cross-Section Cutaway (`ref_18` panel 2, optional inspection edge): Add recessed perimeter drainage grates and exposed U-bracket stainless steel manifold header pipes along the South-East technical perimeter apron.
```

### 2.2. `02_North_Stand` → `/public/models/stadium/02_north_stand.glb` *(Đã xuất `366.7 KB`, `142,372` tris)*
```text
[Finetune Backlog — ref_22, ref_24, Ticket Compare]:
Enhance the North Stand central entrance bay (`X = [-18m, +18m]`, `Y = +82.5m..+85.0m`) by adding the twin ground-to-canopy bright Manchester Red cylindrical structural columns flanking the recessed `Sir Alex Ferguson` atrium niche (`Z = 0..7.0m`), and update the granite statue plinth with engraved chamfer bevels (`MANAGER 1986-2013` detail block) plus the multi-flight precast concrete stairwell shaft behind left-wing glazing (`ref_24`, `ref_27`; true total North rows reference: `102` = `17+32+34+19`). Keep renderable tris strictly `≤ 150,000`.
```

### 2.3. `03_South_Stand` → `/public/models/stadium/03_south_stand.glb` *(Đã xuất `182.8 KB`, `68,116` tris)*
```text
[Finetune Backlog — ref_19 panel 2, ref_16]:
Add detailed `South Stand Press Box & Media Workroom` interior strip behind the upper pitch-facing panoramic glass bay (`Y = -46m..-50m`, `Z = +12.5m..+16.5m`): two stepped tiers of continuous laminated oak/grey press desks paired with repeating media swivel chairs, angled knee partitions, overhead acoustic soffit ducting, and unobstructed sightline down to the center pitch spot.
```

### 2.4. `04_West_East_Stands` → `/public/models/stadium/04_west_east_stands.glb` *(Đã xuất `308.6 KB`, `100,044` tris)*
```text
[Finetune Backlog — ref_16 panel 1, ref_24]:
Connect the NW and NE curved exterior perforated red spiral stair towers directly to the upper concourse level via enclosed concrete-and-steel elevated pedestrian skybridges (`width = 3.2m`, `height = 3.0m`, glazed ribbon slot) spanning cleanly across the outer forecourt perimeter.
```

### 2.5. `05_Roof_Trusses` → `/public/models/stadium/05_roof_trusses.glb` *(Đã xuất `226.2 KB`, `48,604` tris)*
```text
[Finetune Backlog — ref_18 panel 4, ref_21 panel 3]:
1. Deep Rear Siphonic Gutter & Pier Heads (`ref_21`): Replace thin outer box gutters with heavy chamfered industrial trough profiles (`0.65m × 0.55m`) joined directly into reinforced exterior concrete buttress pier heads (`1.4m × 1.6m`) via twin circular siphonic drop tubes and bolted gusset anchor plates for diagonal tension tie rods.
2. Catwalk & Floodlight Bracket Detailing (`ref_18`): Upgrade catwalk walkways with anti-slip steel diamond-grate ribbing and twin tubular angled mounting frames carrying the `2×6` LED projector heads.
```

### 2.6. `06_Exterior_Plaza` → `/public/models/stadium/06_exterior_plaza.glb` *(Đã xuất `81.9 KB`, `16,168` tris)*
```text
[Baseline Completed + Finetune Thực tế — ref_17, ref_19 panel 1, ref_29, ref_30]:
1. Completed Baseline: Sloped green East Stand curtain glass facade (`Y = -30..+30m`, `Z = 4.5..29.0m`), lit red `MANCHESTER UNITED` sign, `MEGASTORE`/`EXIT` & North `TURNSTILES` entrance banks, SE corner `1958` Munich Memorial Clock tower & arched brick screen wall, wide plaza steps, bollards, concrete tree planters, lamp posts, Sir Matt Busby & sculpted United Trinity (`+125m, 0m`).
2. [Finetune Thực tế — ref_29, ref_30]:
   - Reposition the `Sir Matt Busby` bronze monument ON TOP of the projecting white tubular-steel entrance canopy plinth (`X ≈ +93.2m, Y = 0.0m, Z ≈ 5.0m`, `ref_30`) right above the slate-stone ground facade featuring labeled double exit doors `EX11` & `EX12` (with U-rail door guards) and walk-through metal-detector security portals at Gate `E3`.
   - Upgrade `East_Forecourt_Plaza` paving into large geometric light-cream concrete slabs inlaid with diagonal red herringbone brick bands, flanked along `Sir Matt Busby Way` by low brick perimeter walls with spherical-capped stone piers and neutral heritage frame bays (`ref_29`).
```

---

## 3. Prompt Chi tiết Cho `07_Stadium_Interiors` *(14 Gói `.glb` Lazy-Load & Tuyến Fly-Through Liên Thông)*

> **Quy tắc chung cho `07_Stadium_Interiors`**: Tạm ẩn vỏ ngoài (`hide viewport`) của `02_North_Stand` và `03_South_Stand`; đặt từng phòng đúng tọa độ thực `(X, Y, Z)` bên dưới lòng khán đài; cắt *boolean cutout* sạch (manifold) cho cửa ra sân & ban công VIP để camera bay xuyên thông từ `Home Dressing Room → Players' Tunnel → Pitch Center → East Plaza`.

### 3.1. Nhóm Cầu thủ & Trọng tài (Dưới góc Tây Nam Khán đài Nam `Z = -1.5m..0m`)
- **`07_Home_Dressing_Room`** → `/models/dressing/dressing_room_shell.glb` (`X=-45m, Y=-45m, Z=-1.5m`, `16×12m`, `ref_05`, `ref_13`):
  ```text
  Build the U-shaped Manchester United Home Dressing Room (`16m × 12m × 3.6m`) at `(-45m, -45m, -1.5m)`: continuous curved charcoal acoustic timber wall bays holding `24` recessed individual player lockers (upper lit shelf, hanging shirt bay with neutral geometric crest placeholder, red padded leather seat pan, pull-out boot drawer), central curved marble/resin equipment island, suspended ceiling soffit with perimeter recessed LED strip lighting, wall-mounted `85"` tactical display screen, and neutral dark rubber floor inlay (strictly NO club devil crest or Adidas stripes per Rule 4). Connect direct exit corridor doorway (`1.8m × 2.4m`) on North-West side to `07_Players_Tunnel`. Include `SPAWN_dressing_room` and `INT_tactics_table`.
  ```
- **`07_Warmup_Hydro_Suite`** → `/models/stadium/07_warmup_hydro.glb` (`X=-32m, Y=-48m, Z=-1.5m`, `18×12m`, `ref_08`, `ref_14`):
  ```text
  Build the combined Players' Warm-up Zone & Hydrotherapy Suite at `(-32m, -48m, -1.5m)`:
  - Warm-up Bay (`18m × 8m × 4.0m`): Green artificial sprint turf floor with crisp white 2m/5m sprint lines, coffered concrete ceiling grid, red padded impact wall mats (NO club crest), wall benches along perimeter, `3` multi-rack cable/squat gym rigs, and architecture sign `OLD TRAFFORD` above end doors connecting to Home Dressing Room.
  - Hydrotherapy & Recovery Suite (`8m × 6m`): Slate-tiled plunge cold ice-bath & recessed whirlpool spa with stainless steel handrails, frosted glass partition dividing two medical treatment couches, and neatly rolled towel niche. Include `SPAWN_warmup_hydro` and `INT_hydro_pool`.
  ```
- **`07_Away_Dressing_Medical`** → `/models/stadium/07_away_dressing_medical.glb` (`X=-58m, Y=-45m, Z=-1.5m`, `16×10m`):
  ```text
  Build the Away Team Dressing Room & adjoining Medical Examination Room at `(-58m, -45m, -1.5m)` (`16m × 10m × 3.6m`): compact perimeter wooden lockers (`20` stalls) with flat laminated bench, rolling white magnetic tactical board, central physio prep table, and separate `Medical Room` bay containing `2` padded treatment/physio exam beds, stainless medical cabinetry, and emergency access door (`1.6m × 2.4m`) aligned toward Players' Tunnel vestibule. Include `SPAWN_away_dressing`.
  ```
- **`07_Officials_Doping_Suite`** *(Mới Bộ 11 — `ref_20`)* → `/models/stadium/07_officials_doping_suite.glb` (`X=-45m, Y=-58m, Z=-1.5m` `"giả định"`, `18×12m`):
  ```text
  Build the Referees' Dressing Room & Doping Control Station side-by-side at `(-45m, -58m, -1.5m)` (`18m × 12m × 3.6m`, matching `ref_20` top panels):
  - Referees' & Match Officials Suite (`9m × 10m`): `4` tall vertical referee lockers on slatted bench, central communal dressing bench, wall tactics whiteboard, partition leading into `2` tiled shower cubicles + twin ceramic sink vanity with illuminated mirrors.
  - Doping Control Station (`9m × 10m`): Visitor waiting area (`7` cantilevered chairs against wall + entry doorframe), official sign-in reception desk, adjacent medical testing lab (countertop sink, upper storage shelves, sample refrigerator, specimen prep table), and `2` private enclosed sample collection toilet cubicles. Include `SPAWN_officials_doping`.
  ```
- **`07_Players_Tunnel`** → `/models/stadium/07_players_tunnel.glb` (`(-45,-45,-1.5)` → `(-52.5,-34,0)` + Flash Interview `(-50,-38,0)`, `25×4.5m`, `ref_05`, `ref_13`, `ref_17`):
  ```text
  Build the sloped Players' Tunnel (`25m × 4.5m × 3.2m`) connecting Home & Away Dressing Rooms up to the SW Pitch Portal `(-52.5, -34, 0)` cleanly flush with `01_Pitch`: glossy black glass & red acoustic ribbed side walls, ceiling strip LEDs, red illuminated text `"THE THEATRE OF DREAMS"` & `"THIS IS THE THEATRE OF DREAMS"` over the pitch exit portal, plus the adjoining `Flash Interview Zone` alcove at `(-50m, -38m, 0m)` (`ref_17` panel 1) framed by heavy structural columns, a neutral matte backdrop board (zero sponsor logos), broadcast camera tripod, and `3` tripod LED studio key-lights. Include `SPAWN_players_tunnel` and `INT_flash_interview`.
  ```

### 3.2. Nhóm Báo chí, Phát sóng & Hạ tầng Kỹ thuật Ngầm (Dưới Khán đài Nam)
- **`07_Press_Conference_Room`** → `/models/press/press_room_shell.glb` (`X=-15m, Y=-48m, Z=0.0m`, `16×12m`, `ref_05`, `ref_13`):
  ```text
  Build the Press Conference Auditorium (`16m × 12m × 3.8m`) at `(-15m, -48m, 0m)`: timber-slat acoustic walls, raised wooden stage dais (`6.0m × 2.5m × 0.45m`), curved matte white-and-red backdrop panel (neutral pattern, ZERO sponsor logos), `3`-seat press table with tabletop mics & water bottles, `6` stepped auditorium tiers with `60` fold-up press desks/chairs, and rear elevated TV camera riser with tripod broadcast cameras & studio ceiling grid. Include `SPAWN_press_room` and `INT_press_podium`.
  ```
- **`07_TV_Broadcast_Studio`** → `/models/stadium/07_tv_studio.glb` (`X=0.0m, Y=-50m, Z=+12.0m`, `12×8m`, `ref_08`, `ref_15`):
  ```text
  Build the South Stand upper-deck TV Broadcast Studio at `(0m, -50m, +12.0m)` (`12m × 8m × 4.2m`): dark ceiling truss rig studded with matte black Fresnel broadcast studio spotlights, curved semi-elliptical presenter anchor desk on shaped studio floor riser (dual dark monitors integrated in desk fascia, NO club logos), `3` wheeled pedestal tripod studio cameras, angled rear LED studio wall, and sloped wraparound panoramic viewing glass framing a crisp sightline down to Old Trafford's center circle. Include `SPAWN_tv_studio`.
  ```
- **`07_OB_Van_Loading_Bay`** → `/models/stadium/07_ob_van_loading_bay.glb` (`X=+10m, Y=-52m, Z=-2.0m`, `32×18×5.5m`, `ref_14` panel 4):
  ```text
  Build the Underground Outside Broadcast (OB) Van Loading Bay beneath the South Stand at `(+10m, -52m, -2.0m)` (`32m × 18m × 5.5m`): industrial reinforced concrete coffered waffle ceiling & grid columns, `3` recessed sectional steel roll-up loading dock doors with concrete dock bumpers, stacked studio flight-case crates, and `3` low-poly articulated OB Broadcast Trucks parked inside service lanes. Include `SPAWN_ob_van_bay`.
  ```
- **`07_Pitch_Pump_Room`** → `/models/stadium/07_pitch_pump_room.glb` (`X=+30m, Y=-48m, Z=-2.5m` `"giả định"`, `14×10×4.0m`, `ref_15` panel 2):
  ```text
  Build the Pitch Heating & Irrigation Pump Room at `(+30m, -48m, -2.5m)` (`14m × 10m × 4.0m`): reinforced underground plant concrete vault holding `3` large vertical cylindrical thermal/water storage tanks, `3` heavy industrial centrifugal motor pumps bolted onto raised concrete plinths, and `3` parallel steel manifold header pipes running toward pitch perimeter service conduits. Include `SPAWN_pump_room`.
  ```
- **`07_Basement_Substation`** *(Mới Bộ 11 — `ref_20`)* → `/models/stadium/07_basement_substation.glb` (`X=+48m, Y=-50m, Z=-2.5m` `"giả định"`, `20×14×4.5m`):
  ```text
  Build the Basement Electrical Substation & Backup Generator Room at `(+48m, -50m, -2.5m)` (`20m × 14m × 4.5m`, matching `ref_20` bottom-left): long concrete service vault with central square support pillar, `2` facing rows of high-voltage metal switchgear & control breaker cabinets with dial gauges, `2` floor-mounted step-down transformer blocks, `2` massive inline industrial diesel backup generator sets (`V16 engine block, radiator grille, top exhaust muffler pipe rising to bulkhead`), and dual suspended ceiling perforated cable trays routing neatly overhead. Include `SPAWN_substation`.
  ```

### 3.3. Nhóm Bảo tàng, Bán lẻ, Khách sạn & Sự kiện (Khán đài Bắc, Đông & Ngầm)
- **`07_East_Megastore_Interior`** → `/models/megastore/megastore_shell.glb` (`X=+82m, Y=0m, Z=0m`, `20×16×4.2m`, `ref_15` panel 1):
  ```text
  Build the ground-floor East Stand Megastore Retail Interior at `(+82m, 0m, 0m)` (`20m × 16m × 4.2m`, aligned behind East Stand glazing & `SPAWN_megastore_ext`): exposed structural grid ceiling baffles & track lights, square concrete columns, multi-aisle tubular steel garment hanging rails stocked with stylized low-poly home/away shirts, central tiered display tables (scarf/mug/jersey props matching `display_*.glb`), wall perimeter merchandise bays, and `4` point-of-sale checkout counters with dual monitors near the exit bay. Include `SPAWN_megastore_int` and `INT_checkout_desk`.
  ```
- **`07_Museum_Lobby_Atrium`** → `/models/stadium/07_museum_lobby_atrium.glb` (`X=0m, Y=+76m, Z=0m`, `24×14×8.0m`, `ref_18` panel 3):
  ```text
  Build the ground-floor North Stand Museum Lobby & Ticketing Atrium at `(0m, +76m, 0m)` (`24m × 14m × 8.0m`): double-height entrance hall directly behind North Stand glazing (`ref_02`, `ref_24`), elongated L-shaped ticket reception desk with glass screens, `8` sleek automated access turnstile barrier lanes spaced across the lobby floor, an internal double-flight switchback concrete staircase rising cleanly toward `Z = +8.0m` Trophy Museum mezzanine, and tall structural storefront columns. Include `SPAWN_museum_lobby`.
  ```
- **`07_Museum_Red_Cafe`** → `/models/trophy/trophy_room_shell.glb` & `/models/history/history_gallery_shell.glb` (`X=0m, Y=+65m, Z=+8.0m`, `ref_06`, `ref_13`, `ref_14`):
  ```text
  Build the North Stand Museum Trophy Rotunda, Hall of Fame & Red Café Bistro at `(0m, +65m, +8.0m)`:
  - Trophy Room Rotunda (`Ø 16m × 4.5m`, `ref_06`, `ref_13`): Circular matte-charcoal architectural drum with coffered glowing oculus dome ceiling, perimeter recessed wall arches for illuminated heritage plaques, and `8` tall tempered-glass pedestal vitrines (central feature trophy case + flanking cylindrical & rectangular glass cases for Premier League, UCL & FA Cup silhouettes).
  - Red Café Bistro (`18m × 12m × 4.5m`, `ref_14` panel 01): Corner mezzanine bistro overlooked by full-height curtain mullion glazing facing North Plaza (`ref_02`), featuring a sleek curved dark-wood espresso bar counter + stools on left terrace, `6` twin red leather booth banquette seating sets with marble tabletops, square bistro tables along perimeter, and hanging pendant warm lamps. Include `SPAWN_trophy_room`, `SPAWN_history_gallery`, `SPAWN_red_cafe`.
  ```
- **`07_VIP_Catering_Kitchen`** → `/models/stadium/07_vip_catering_kitchen.glb` (`X=+25m, Y=+65m, Z=+14.0m` `"giả định"`, `18×12×3.8m`, `ref_17` panel 2):
  ```text
  Build the Central VIP Catering Kitchen at `(+25m, +65m, +14.0m)` (`18m × 12m × 3.8m`) directly backing hospitality suites: brushed stainless-steel perimeter prep counters, double-door commercial fridges, `4` central stainless cooking & plating island tables, overhead pyramidal stainless exhaust extractor canopies connected to suspended rectangular HVAC ductwork risers, and multi-tier wire storage racking along side walls. Include `SPAWN_vip_kitchen`.
  ```
- **`07_VIP_Suites_Control`** → `/models/stadium/07_vip_suites_control.glb` (`Z=+18..+28m`, North VIP & NW Control Box, `ref_05`, `ref_07`, `ref_14`, `ref_15`):
  ```text
  Build the Executive VIP Hospitality Suite & NW Corner Stadium Control Box:
  - Executive Hospitality Suite (`10m × 6m × 4.5m`, North VIP deck `Z = +18m`): Structural pillars, back walnut & mirror cocktail bar with glassware shelves, `6` round banquet dining tables dressed in white tablecloths + red upholstered dining chairs, and wide sliding glass partition opening directly onto private padded balcony stadium seats overlooking the pitch.
  - Stadium Control Box (`8m × 6m × 3.8m`, high NW corner `X = -56m, Y = +36m, Z = +28m`, `ref_07`, `ref_15`): Angled outward mullioned observation glass corner, bespoke L-shaped operator desk console with `6` widescreen CCTV/floodlight control monitors, mixing keyboard, and `2` high-back rolling task chairs surveying the bowl. Include `SPAWN_vip_suite` and `SPAWN_control_box`.
  ```
- **`07_Family_Lounge_Events`** *(Mới Bộ 11 & Bộ 13 — `ref_20`, `ref_22`, `ref_26`)* → `/models/stadium/07_family_lounge_events.glb` (`X=-28m, Y=+65m, Z=+14.0m` `"giả định"`, `32×18×4.8m`):
  ```text
  Build the Players' Family Lounge & The Manchester Suite Corporate Events Hall (`32m × 18m × 4.8m` total footprint in North Stand Level 2, matching `ref_20` bottom-right & `ref_22` bottom-right / `ref_26`):
  - Players' Family Lounge Wing (`14m × 14m`): Partitioned cozy sofa/armchair TV lounge zone beside informal round post-match family dining tables (`6` round tables × `4` chairs), coffee beverage credenza, and self-serve buffet warming counter.
  - The Manchester Suite Events Hall (`18m × 18m`, `ref_26`): Expansive corporate hospitality atrium featuring recessed stepped perimeter ceiling coffers with warm cove lighting (`2700K`), structural columns clad in neutral red-and-charcoal architectural trim, long twin dark-wood & red-inlay cocktail bars with backlit bottle shelves and monochrome match-history photo panels (zero club badges), `10+` round white-clothed gala dining tables (`8` crimson upholstered banquet chairs each), and tall exterior glass facade windows. Include `SPAWN_family_lounge` and `SPAWN_manchester_suite`.
  ```
- **`07_Concrete_Stairs_Circulation`** *(Chống ảo giác AI — `ref_27`, `ref_28`)* → `/models/stadium/07_concrete_stairs_circulation.glb` (`Lõi góc NW/NE/SW/SE` & Hành lang trên Stretford End `(-78m, 0m, +10m)` `"giả định"`):
  ```text
  Build the authentic concrete multi-flight circulation stairwells, narrow ramps, accessible lifts, and Stretford End Denis Law gallery (STRICTLY NO futuristic mass public escalators; `ref_27`, `ref_28`):
  - Precast Concrete Switchback Stairwells (`NW/NE/SW/SE corners`): Multi-level bare concrete stair flights tucked behind glazed external curtain shafts & sloping seating undersides, fitted with galvanized tubular steel safety handrails (`1.0m` high) carrying upper-tier spectators to Level 2 & Tier 3 (`102` total North rows / `89` West-East rows).
  - Narrow Interior Ramps (`BLOCK 205 ->`, `ref_27` top-right): Bare precast concrete sloped walkway corridors (`width ~2.6m`) with dual steel handrails and linear ceiling fluorescent battens.
  - Wheelchair Gates `AE1` (SE Corner), `AE2` (East Stand Tunnel), `Ability Suite` & VIP Lift Shafts: Dedicated accessible routes serving the East Lower (`17` rows) wheelchair deck and SE accessible platform + compact glazed passenger lifts exclusively for wheelchair users & VIP Hospitality suites.
  - Stretford End Upper Concourse & `Denis Law` Statue (`(-78m, 0m, +10.0m)` `"giả định"`): Place the sculpted bronze `Denis Law` (2002) statue inside the Stretford End Upper Concourse walkway (`INT_statue_denis_law`) so visitors experience the real detail that Denis Law is honored both outside (United Trinity) and inside Stretford End, alongside the Press Box tiered media desks & Sir Matt Busby Way corporate reception vestibule. Include `SPAWN_stretford_upper` and `INT_statue_denis_law`.
  ```
- **`07_Concourse_Corridors`** → `/models/stadium/07_concourse.glb` (`Dưới lòng bậc ghế Bắc/Nam/Tây/Đông`, `110×4.2×3.8m`, `ref_09`, `ref_27`, `ref_28`):
  ```text
  Build the authentic, tight, industrial Internal Concourse & Vomitory Mouths beneath the seating bowls (`width ~3.8–4.5m`, tightest in SE Away corner, `ref_27`, `ref_28`):
  - Structure: Aged concrete floor with white crowd-flow striping, exposed sloped precast seating undersides overhead, bright red diagonal steel I-beams bracing piers, and exposed galvanized overhead cable trays & conduit runs (`ref_27` top-left).
  - Concourse Amenities: Built-in concession booths (`PIES & BEERS` counters), restroom doorways, wall/ceiling-hung TV monitors showing match feeds, and suspended illuminated red directional signs (`TO SEATS / BLOCKS 120-125`).
  - Vomitory Entry Portals (`BLOCK 140`, `ref_27` bottom-left & `ref_28` bottom-right): Moody dark grey painted blockwork recessed rectangular tunnels (`red plaque BLOCK 140` + safety rail barrier opening straight into stepped concrete seat aisles so a walkthrough camera bursts from dim industrial concrete out onto the bright green pitch & red stands). Include `SPAWN_concourse_north` and `SPAWN_vomitory_140`.
  ```

---

## 4. Prompt Hoàn thiện Cuối Scene: Dual Lighting & Exploded 4-Layer Inspection

### 4.1. Dual Lighting Setups (`Light_Overcast_Matchday` & `Light_Night_Floodlit`)
```text
Create two isolated lighting Collections / World states in the master `.blend` scene so the stadium toggles cleanly between matchday daylight and floodlit European nights:
1. `Light_Overcast_Matchday`: Bright, diffused overcast Manchester daylight world shader (`ShaderNodeTexSky` Nishita soft cloud turbidity or warm-cool gradient `~6200K`, world strength `0.95`), primary low-contrast directional `SUN` (`energy = 2.8`, `angle = 12°` for soft architectural penumbra), emissive signs dimmed (`strength = 2.0`), pitch turf crisp natural green.
2. `Light_Night_Floodlit`: Deep dusk/night sky world shader (`(0.015, 0.025, 0.055)`, strength `0.15`), activate all `LIGHT_floodlight_NW/NE/SW/SE` high-intensity `SPOT` beams aimed sharply across `(0, 0, 0)` pitch center (`MAT_Floodlight_LED` strength `22.0`), turn up interior warm `2800K` emissive ceilings inside East Green Glass Atrium / North Glass Wall / VIP Suites / Red Café / Press Box, and add upward Manchester Red architectural facade grazers along the North & East wing piers.
```

### 4.2. Chế độ Kiểm tra Bóc tách 4 Lớp (`Exploded Isometric 4-Layer Diagram` — `ref_19` panel 4)
```text
Optional architectural QA presentation toggle script (`blender/scripts/toggle_exploded_view.py`): non-destructively offset collection root transforms/visual copies vertically along `+Z` without overwriting the saved `1:1m` export coordinates:
- Layer 1 (Base, `ΔZ = 0m`): `00_Site_Context`, `01_Pitch`, `06_Exterior_Plaza` (Pitch & Foundation Base).
- Layer 2 (`ΔZ = +32m`): `07_Stadium_Interiors` (Interior Rooms & Concourse Ring).
- Layer 3 (`ΔZ = +68m`): `02_North_Stand`, `03_South_Stand`, `04_West_East_Stands` (Raked Seating Bowl).
- Layer 4 (Top, `ΔZ = +108m`): `05_Roof_Trusses` (Roof Space-Frame, Red Spine Trusses & Lighting Gantries).
Render orthographic isometric view (`lens = 50mm` or `ORTHO`) to audit zero geometry overlap between structural raked concrete stands and interior room shells before final glTF export.
```

### 4.3. Prompt Camera Walkthrough 4 Chặng Thực tế (`Circulation Flow`: Outside -> Concourse -> Vomitory -> Pitch)
```text
Animate or interactively route the `1.62m` eye-level walkthrough camera along Old Trafford's authentic 4-stage spectator circulation sequence:
1. Stage 1 — Exterior & Turnstiles (`ref_29`, `ref_30`): Start on `Sir Matt Busby Way` geometric plaza -> pass security arches `E3` / `AE1` (`SE Corner`) / `AE2` (`East Tunnel`) -> scan ticket at brick-recessed Turnstiles.
2. Stage 2 — Tight Industrial Concourse & Concrete Stairs (`ref_27`, `ref_28`): Traverse narrow low-ceiling concrete concourse under exposed red steel I-beams (`PIES & BEERS`, ceiling TVs), climb precast concrete multi-flight stairs & narrow ramp (`BLOCK 205 ->`), passing the `Denis Law` (2002) bronze statue on the Stretford End upper concourse.
3. Stage 3 — Dark Blockwork Vomitory Tunnel (`BLOCK 140`, `ref_27` bottom-left): Enter the dimly lit painted concrete vomitory aperture framed in safety railings.
4. Stage 4 — Stadium Bowl Reveal: Step straight out onto the stepped seating aisle and sweep smoothly over the `105×68m` grass pitch, surrounded by 102/89/89/48 real seating rows and translucent polycarbonate roofs.
```
