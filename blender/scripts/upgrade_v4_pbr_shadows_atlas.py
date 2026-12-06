"""
Old Trafford v4 — glTF-Compatible PBR Materials, EEVEE Shadow Optimization,
2K Signage Texture Atlas & Three.js `.glb` Export Readiness

Operates on `blender/scenes/old_trafford_v2_upgrade.blend`:
1. EEVEE Shadow Buffer Fix:
   - Disables `use_shadow` on all 63+ secondary concourse, corridor, and interior room lights (`07_*`, `08_*`, duplicates).
   - Consolidates roof floodlights into 8 primary shadow-casting `SPOT` lights + 1 `SUN` (`9 <= 12` shadow casters total -> 0 `Shadow buffer full` warnings).
2. Procedural Tileable PBR Maps + Single 2K Signage Atlas (`blender/textures/v4/`):
   - Generates `old_trafford_signage_atlas_2k.png` (`2048x1024`, `< 100 KB`) packing:
     - Band 3L: `BLOCK N1402 · TO SEATS`
     - Band 3R: `EXIT ->`
     - Band 2:  `OLD TRAFFORD · THEATRE OF DREAMS · EST. 1910`
     - Band 1:  `MUNICH TUNNEL · PLAYERS TUNNEL 1910`
     - Band 0L: `SIR ALEX FERGUSON STAND`
     - Band 0R: `MANCHESTER UNITED`
   - Generates compact power-of-two tileable Albedo / OpenGL Normal / glTF ORM maps for turf, aged red brick, dark/grey concrete, warm oak, and rubber floor.
3. glTF 2.0 / Three.js `Principled BSDF` PBR Wiring & World-Scale Box UVs:
   - Assigns clean glTF-exportable `TexImage -> NormalMap / SeparateColor -> Principled BSDF -> Output` chains (correct `sRGB` vs `Non-Color` spaces).
4. Maps Signage Geometry to the 2K Atlas (zero Z-fighting, upright readable orientation).
5. Saves `.blend` & exports all 7 Hub `.glb`s (`00..06.glb`) preserving `EXT_mesh_gpu_instancing`.
"""

import json
import os
import struct
import sys
import zlib
import bmesh
import bpy
import numpy as np
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from upgrade_v3_1_geometry_nodes_seats import UPGRADE_V2, compact_gpu_instancing_glb

HUB_STADIUM_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium"
TEX_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\textures\v4"

# Bold 5x7 uppercase glyphs for high-contrast architectural stadium typography
FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "*": ["00000", "00000", "01100", "01100", "00000", "00000", "00000"],
    ">": ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    " ": ["00000"] * 7,
}


def write_png_rgb(filepath, rgb_uint8):
    """Writes a compact zlib-9 RGB PNG without external dependencies (numpy -> bytes)."""
    h, w, c = rgb_uint8.shape
    assert c == 3

    def png_chunk(chunk_type, data):
        chunk = chunk_type + data
        return struct.pack("!I", len(data)) + chunk + struct.pack("!I", zlib.crc32(chunk) & 0xFFFFFFFF)

    raw_rows = b"".join(b"\x00" + rgb_uint8[y].tobytes() for y in range(h))
    compressed = zlib.compress(raw_rows, level=9)
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png_bytes = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", compressed) + png_chunk(b"IEND", b"")
    with open(filepath, "wb") as f:
        f.write(png_bytes)


def save_image_blender_jpg(rgb_uint8, filepath, quality=72):
    """Saves a compact RGB JPEG directly from raw pixels without scene view-transform distortion."""
    h, w, _ = rgb_uint8.shape
    rgba = np.ones((h, w, 4), dtype=np.float32)
    # Blender Image pixels go bottom-to-top
    rgba[:, :, :3] = rgb_uint8[::-1, :, :] / 255.0
    img = bpy.data.images.new("_tmp_pbr_save", width=w, height=h, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = filepath
    img.file_format = "JPEG"
    scene = bpy.context.scene
    old_qual = scene.render.image_settings.quality
    scene.render.image_settings.quality = quality
    img.save()
    scene.render.image_settings.quality = old_qual
    bpy.data.images.remove(img)


def draw_text(img, text, cx, cy, px_w, px_h, color, gap_cols=2, center=True):
    """Draws crisp bold text into numpy RGB array centered at (cx, cy)."""
    h_img, w_img, _ = img.shape
    glyphs = [FONT_5X7.get(ch, FONT_5X7[" "]) for ch in text]
    total_cols = sum(5 if ch != " " else 3 for ch in text) + gap_cols * max(0, len(text) - 1)
    total_w = total_cols * px_w
    total_h = 7 * px_h
    x_cur = int(cx - 0.5 * total_w) if center else int(cx)
    y0 = int(cy - 0.5 * total_h)

    col_rgb = np.array(color, dtype=np.uint8)
    for ch, g in zip(text, glyphs):
        if ch == " ":
            x_cur += (3 + gap_cols) * px_w
            continue
        for r in range(7):
            ry0 = max(0, y0 + r * px_h)
            ry1 = min(h_img, ry0 + px_h)
            if ry0 >= ry1:
                continue
            for c in range(5):
                if g[r][c] == "1":
                    rx0 = max(0, x_cur + c * px_w)
                    rx1 = min(w_img, rx0 + px_w)
                    if rx0 < rx1:
                        img[ry0:ry1, rx0:rx1] = col_rgb
        x_cur += (5 + gap_cols) * px_w


def draw_rect(img, x0, y0, x1, y1, color):
    h, w, _ = img.shape
    rx0, rx1 = max(0, int(x0)), min(w, int(x1))
    ry0, ry1 = max(0, int(y0)), min(h, int(y1))
    if rx0 < rx1 and ry0 < ry1:
        img[ry0:ry1, rx0:rx1] = np.array(color, dtype=np.uint8)


def generate_2k_signage_atlas():
    """
    Creates `old_trafford_signage_atlas_2k.png` (2048 x 1024) with 4 sharp UV bands:
      - Band 3L (rows 0..255, cols 0..1023):    BLOCK N1402 · TO SEATS
      - Band 3R (rows 0..255, cols 1024..2047): EXIT ->
      - Band 2  (rows 256..511, full 2048):     OLD TRAFFORD * THEATRE OF DREAMS * EST. 1910
      - Band 1  (rows 512..767, full 2048):     MUNICH TUNNEL / PLAYERS TUNNEL 1910
      - Band 0L (rows 768..1023, cols 0..1023): SIR ALEX FERGUSON STAND
      - Band 0R (rows 768..1023, cols 1024..2047): MANCHESTER UNITED
    """
    os.makedirs(TEX_DIR, exist_ok=True)
    W, H = 2048, 1024
    atlas = np.zeros((H, W, 3), dtype=np.uint8)

    # --- Band 3L (rows 0..255, cols 0..1023): Concourse BLOCK Sign (physical ~2.05m x 0.27m) ---
    draw_rect(atlas, 0, 0, 1024, 256, (244, 246, 250))
    draw_rect(atlas, 0, 0, 1024, 58, (186, 16, 22))       # Crimson top bar
    draw_rect(atlas, 0, 246, 1024, 256, (26, 30, 36))     # Bottom bevel line
    draw_rect(atlas, 24, 74, 152, 232, (186, 16, 22))     # Down-arrow red badge left
    # Crisp white down-arrow inside red badge
    draw_rect(atlas, 76, 94, 100, 174, (250, 250, 252))
    for k in range(18):
        draw_rect(atlas, 54 + k * 2, 174 + k * 2, 122 - k * 2, 176 + k * 2, (250, 250, 252))
    draw_text(atlas, "NORTH STAND * CONCOURSE", 512, 30, 4, 5, (255, 255, 255), gap_cols=2)
    draw_text(atlas, "BLOCK N1402", 520, 126, 7, 13, (22, 24, 30), gap_cols=2)
    draw_text(atlas, "TO SEATS  ROWS 1-29", 520, 206, 5, 7, (70, 76, 86), gap_cols=2)
    draw_rect(atlas, 888, 74, 1000, 232, (186, 16, 22))
    draw_text(atlas, "N4", 944, 154, 6, 14, (255, 255, 255), gap_cols=1)

    # --- Band 3R (rows 0..255, cols 1024..2047): Green EXIT Sign ---
    draw_rect(atlas, 1024, 0, 2048, 256, (18, 146, 62))
    draw_rect(atlas, 1024, 0, 2048, 16, (12, 92, 38))
    draw_rect(atlas, 1024, 240, 2048, 256, (12, 92, 38))
    draw_text(atlas, "EXIT >>", 1536, 130, 10, 20, (252, 254, 252), gap_cols=2)

    # --- Band 2 (rows 256..511, full 2048): Perimeter Pitch LED Board ---
    draw_rect(atlas, 0, 256, 2048, 512, (174, 12, 18))
    draw_rect(atlas, 0, 256, 2048, 276, (224, 174, 38))   # Gold top accent line
    draw_rect(atlas, 0, 492, 2048, 512, (224, 174, 38))   # Gold bottom accent line
    draw_text(atlas, "OLD TRAFFORD * THEATRE OF DREAMS * 1910", 1024, 384, 7, 18, (255, 255, 255), gap_cols=2)

    # --- Band 1 (rows 512..767, full 2048): 1910 Tunnel Heritage Plaque ---
    draw_rect(atlas, 0, 512, 2048, 768, (214, 200, 172))   # Warm Portland stone
    draw_rect(atlas, 0, 512, 2048, 528, (46, 36, 30))     # Dark bronze outer border
    draw_rect(atlas, 0, 752, 2048, 768, (46, 36, 30))
    draw_rect(atlas, 0, 512, 24, 768, (46, 36, 30))
    draw_rect(atlas, 2024, 512, 2048, 768, (46, 36, 30))
    draw_text(atlas, "MUNICH TUNNEL", 1024, 586, 8, 12, (36, 28, 22), gap_cols=2)
    draw_rect(atlas, 220, 640, 1828, 646, (88, 68, 52))
    draw_text(atlas, "PLAYERS TUNNEL 1910", 1024, 698, 7, 10, (124, 22, 26), gap_cols=2)

    # --- Band 0L (rows 768..1023, cols 0..1023): Exterior North Stand Fascia ---
    draw_rect(atlas, 0, 768, 1024, 1024, (166, 14, 20))
    draw_rect(atlas, 0, 768, 1024, 782, (26, 28, 34))
    draw_rect(atlas, 0, 1010, 1024, 1024, (26, 28, 34))
    draw_text(atlas, "SIR ALEX FERGUSON STAND", 512, 896, 6, 15, (252, 252, 254), gap_cols=1)

    # --- Band 0R (rows 768..1023, cols 1024..2047): Exterior East Plaza Fascia ---
    draw_rect(atlas, 1024, 768, 2048, 1024, (166, 14, 20))
    draw_rect(atlas, 1024, 768, 2048, 782, (26, 28, 34))
    draw_rect(atlas, 1024, 1010, 2048, 1024, (26, 28, 34))
    draw_text(atlas, "MANCHESTER UNITED", 1536, 896, 8, 16, (252, 252, 254), gap_cols=2)

    atlas_path = os.path.join(TEX_DIR, "old_trafford_signage_atlas_2k.png")
    write_png_rgb(atlas_path, atlas)
    print(f"GENERATED 2K Atlas: {atlas_path} ({os.path.getsize(atlas_path)/1024.0:.1f} KB)")
    return atlas_path


def height_to_opengl_normal(hmap, strength=2.2):
    """Converts a tileable [0..1] float heightmap into an OpenGL (Y+) tangent normal PNG array."""
    dx = (np.roll(hmap, -1, axis=1) - np.roll(hmap, 1, axis=1)) * strength
    # Image Y grows downward, whereas OpenGL UV V grows upward (+Y)
    dy = (np.roll(hmap, 1, axis=0) - np.roll(hmap, -1, axis=0)) * strength
    nz = np.ones_like(hmap)
    length = np.sqrt(dx * dx + dy * dy + nz * nz) + 1e-6
    nx = (-dx / length) * 0.5 + 0.5
    ny = (-dy / length) * 0.5 + 0.5
    nz_u = (nz / length) * 0.5 + 0.5
    return np.clip(np.stack([nx, ny, nz_u], axis=-1) * 255.0, 0, 255).astype(np.uint8)


def seamless_noise(n, octaves=(4, 8, 16), seed=42):
    """Generates a deterministic, strictly tileable smooth multi-octave noise grid in [0..1]."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((n, n), dtype=np.float32)
    amp = 0.55
    total_amp = 0.0
    yy, xx = np.mgrid[0:n, 0:n]
    for freq in octaves:
        grid = rng.random((freq, freq)).astype(np.float32)
        gx = (xx / n) * freq
        gy = (yy / n) * freq
        ix0 = np.floor(gx).astype(np.int32) % freq
        iy0 = np.floor(gy).astype(np.int32) % freq
        ix1 = (ix0 + 1) % freq
        iy1 = (iy0 + 1) % freq
        fx = gx - np.floor(gx)
        fy = gy - np.floor(gy)
        fx = fx * fx * (3.0 - 2.0 * fx)
        fy = fy * fy * (3.0 - 2.0 * fy)
        c00 = grid[iy0, ix0]
        c10 = grid[iy0, ix1]
        c01 = grid[iy1, ix0]
        c11 = grid[iy1, ix1]
        val = (c00 * (1 - fx) + c10 * fx) * (1 - fy) + (c01 * (1 - fx) + c11 * fx) * fy
        acc += val * amp
        total_amp += amp
        amp *= 0.5
    return acc / total_amp


def generate_pbr_textures():
    """Generates compact tileable PBR maps (Albedo JPG + OpenGL Normal PNG + ORM PNG)."""
    os.makedirs(TEX_DIR, exist_ok=True)
    paths = {}

    # 1. Weathered Manchester Red Brick (256x256 albedo, 128x128 normal + ORM)
    Nb = 256
    yy, xx = np.mgrid[0:Nb, 0:Nb]
    rows_n, cols_n = 8, 4
    bh = Nb // rows_n
    bw = Nb // cols_n
    row_idx = yy // bh
    shift = (row_idx % 2) * (bw // 2)
    col_idx = ((xx + shift) % Nb) // bw
    ly = yy % bh
    lx = (xx + shift) % bw
    mortar = (ly < 3) | (lx < 3)

    rng_b = np.random.default_rng(101)
    brick_var = rng_b.uniform(-0.08, 0.08, (rows_n, cols_n))
    per_brick = brick_var[row_idx, col_idx]
    grain = (seamless_noise(Nb, (8, 16, 32), seed=102) - 0.5) * 0.12

    brick_r = np.clip(0.56 + per_brick + grain, 0.15, 0.85)
    brick_g = np.clip(0.16 + per_brick * 0.4 + grain * 0.5, 0.05, 0.42)
    brick_b = np.clip(0.13 + per_brick * 0.3 + grain * 0.4, 0.05, 0.36)
    brick_r[mortar] = 0.62 + grain[mortar] * 0.4
    brick_g[mortar] = 0.60 + grain[mortar] * 0.4
    brick_b[mortar] = 0.55 + grain[mortar] * 0.4

    brick_alb = np.clip(np.stack([brick_r, brick_g, brick_b], axis=-1) * 255.0, 0, 255).astype(np.uint8)
    paths["brick_alb"] = os.path.join(TEX_DIR, "tex_brick_albedo.jpg")
    save_image_blender_jpg(brick_alb, paths["brick_alb"], quality=74)

    # Downsample height -> 64x64 for compact normal + ORM (micro-relief tiles cleanly without bloat)
    h_brick = np.where(mortar, 0.15, 0.85 + grain * 1.4)[::4, ::4]
    paths["brick_nrm"] = os.path.join(TEX_DIR, "tex_brick_normal.png")
    write_png_rgb(paths["brick_nrm"], height_to_opengl_normal(h_brick, strength=2.6))
    r_brick = np.clip(np.where(mortar[::4, ::4], 0.94, 0.82 + grain[::4, ::4] * 0.4), 0.70, 0.96)
    ao_brick = np.clip(np.where(mortar[::4, ::4], 0.55, 0.95), 0.4, 1.0)
    orm_brick = np.stack([ao_brick * 255, r_brick * 255, np.zeros_like(r_brick)], axis=-1).astype(np.uint8)
    paths["brick_orm"] = os.path.join(TEX_DIR, "tex_brick_orm.png")
    write_png_rgb(paths["brick_orm"], orm_brick)

    # 2. Architectural Concrete (Grey + Dark variants sharing compact Normal + ORM)
    Nc = 128
    nc_noise = seamless_noise(Nc, (4, 12, 24), seed=201)
    yc, xc = np.mgrid[0:Nc, 0:Nc]
    seam = (yc % 64 < 2) | (xc % 64 < 2)
    base_g = np.clip(0.56 + (nc_noise - 0.5) * 0.16, 0.32, 0.72)
    base_g[seam] *= 0.80
    conc_grey = np.stack([base_g, base_g * 1.01, base_g * 1.02], axis=-1)
    paths["conc_grey_alb"] = os.path.join(TEX_DIR, "tex_concrete_grey_albedo.jpg")
    save_image_blender_jpg(np.clip(conc_grey * 255, 0, 255).astype(np.uint8), paths["conc_grey_alb"], quality=68)

    base_d = np.clip(0.24 + (nc_noise - 0.5) * 0.11, 0.10, 0.42)
    base_d[seam] *= 0.80
    conc_dark = np.stack([base_d, base_d * 1.02, base_d * 1.05], axis=-1)
    paths["conc_dark_alb"] = os.path.join(TEX_DIR, "tex_concrete_dark_albedo.jpg")
    save_image_blender_jpg(np.clip(conc_dark * 255, 0, 255).astype(np.uint8), paths["conc_dark_alb"], quality=68)

    h_conc = np.where(seam, 0.25, 0.65 + nc_noise * 0.35)[::2, ::2]
    paths["conc_nrm"] = os.path.join(TEX_DIR, "tex_concrete_normal.png")
    write_png_rgb(paths["conc_nrm"], height_to_opengl_normal(h_conc, strength=1.5))
    r_conc = np.clip(0.76 + (nc_noise[::2, ::2] - 0.5) * 0.18, 0.65, 0.92)
    ao_conc = np.clip(np.where(seam[::2, ::2], 0.68, 0.96), 0.5, 1.0)
    orm_conc = np.stack([ao_conc * 255, r_conc * 255, np.zeros_like(r_conc)], axis=-1).astype(np.uint8)
    paths["conc_orm"] = os.path.join(TEX_DIR, "tex_concrete_orm.png")
    write_png_rgb(paths["conc_orm"], orm_conc)

    # 3. Pitch Turf (Dark + Light two-tone mowed stripes + grass blade micro-roughness ORM)
    Ng = 128
    g_fine = seamless_noise(Ng, (16, 32), seed=301)
    g_coarse = seamless_noise(Ng, (4, 8), seed=302)
    turf_var = (g_fine - 0.5) * 0.12 + (g_coarse - 0.5) * 0.08
    for key, base_rgb in (
        ("grass_dark_alb", (0.14, 0.38, 0.13)),
        ("grass_light_alb", (0.20, 0.49, 0.17)),
    ):
        arr = np.clip(
            np.stack(
                [base_rgb[0] + turf_var * 0.45, base_rgb[1] + turf_var * 0.95, base_rgb[2] + turf_var * 0.35],
                axis=-1,
            )
            * 255.0,
            0,
            255,
        ).astype(np.uint8)
        paths[key] = os.path.join(TEX_DIR, f"tex_{key}.jpg")
        save_image_blender_jpg(arr, paths[key], quality=70)

    r_grass = np.clip(0.72 + (g_fine[::2, ::2] - 0.5) * 0.16, 0.60, 0.88)
    ao_grass = np.clip(0.85 + g_coarse[::2, ::2] * 0.15, 0.7, 1.0)
    orm_grass = np.stack([ao_grass * 255, r_grass * 255, np.zeros_like(r_grass)], axis=-1).astype(np.uint8)
    paths["grass_orm"] = os.path.join(TEX_DIR, "tex_grass_orm.png")
    write_png_rgb(paths["grass_orm"], orm_grass)

    # 4. Warm Wood (Lockers/Press) & Speckled Rubber Floor (Tunnel/Dugouts)
    Nw = 128
    yw, xw = np.mgrid[0:Nw, 0:Nw]
    w_noise = seamless_noise(Nw, (4, 16), seed=401)
    rings = 0.5 + 0.5 * np.sin((xw / Nw) * 6.0 * np.pi + w_noise * 3.8)
    wood_rgb = np.clip(
        np.stack([0.52 + rings * 0.14, 0.34 + rings * 0.10, 0.18 + rings * 0.06], axis=-1) * 255.0, 0, 255
    ).astype(np.uint8)
    paths["wood_alb"] = os.path.join(TEX_DIR, "tex_wood_albedo.jpg")
    save_image_blender_jpg(wood_rgb, paths["wood_alb"], quality=70)

    r_noise = seamless_noise(Nw, (16, 32), seed=402)
    speck = 0.11 + (r_noise - 0.5) * 0.08
    rub_rgb = np.clip(np.stack([speck, speck * 1.02, speck * 1.06], axis=-1) * 255.0, 0, 255).astype(np.uint8)
    paths["rubber_alb"] = os.path.join(TEX_DIR, "tex_rubber_albedo.jpg")
    save_image_blender_jpg(rub_rgb, paths["rubber_alb"], quality=70)

    return paths


def load_packed_image(filepath, colorspace="sRGB"):
    name = os.path.basename(filepath)
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old, do_unlink=True)
    img = bpy.data.images.load(filepath, check_existing=False)
    img.name = name
    img.colorspace_settings.name = colorspace
    img.pack()
    return img


def setup_gltf_pbr_material(mat, base_color=None, roughness=None, metallic=None, emission=None,
                            emission_strength=None, alpha=None, ior=None, albedo_img=None,
                            normal_img=None, orm_img=None, emissive_img=None, normal_strength=0.85,
                            blend=False):
    """Builds a clean glTF-2.0-exportable Principled BSDF node chain with exact color spaces."""
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (420, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (80, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if base_color is not None and "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = (*base_color[:3], 1.0)
    if roughness is not None and "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    if metallic is not None and "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metallic
    if ior is not None and "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if alpha is not None and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
    if emission_strength is not None and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if blend:
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
    else:
        if hasattr(mat, "blend_method"):
            mat.blend_method = "OPAQUE"
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "DITHERED"

    tex_c = None
    if albedo_img is not None:
        tex_c = nt.nodes.new("ShaderNodeTexImage")
        tex_c.image = albedo_img
        tex_c.location = (-360, 260)
        nt.links.new(tex_c.outputs["Color"], bsdf.inputs["Base Color"])

    if emissive_img is not None:
        if emissive_img == albedo_img and tex_c is not None:
            tex_e = tex_c
        else:
            tex_e = nt.nodes.new("ShaderNodeTexImage")
            tex_e.image = emissive_img
            tex_e.location = (-360, -320)
        if "Emission Color" in bsdf.inputs:
            nt.links.new(tex_e.outputs["Color"], bsdf.inputs["Emission Color"])

    if orm_img is not None:
        tex_o = nt.nodes.new("ShaderNodeTexImage")
        tex_o.image = orm_img
        tex_o.location = (-460, -40)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        sep.location = (-180, -40)
        nt.links.new(tex_o.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
        if metallic is None or metallic == 0.0:
            nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    if normal_img is not None:
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = normal_img
        tex_n.location = (-460, -260)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nmap.location = (-180, -260)
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])


def get_or_make_mat(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name=name)


def clear_uvs(obj):
    """Strips UV layers from untextured metal/truss/pipe meshes so Draco skips vertex UV seam splits."""
    if obj.type != "MESH" or any(m.type == "NODES" for m in obj.modifiers):
        return
    me = obj.data
    while len(me.uv_layers) > 0:
        me.uv_layers.remove(me.uv_layers[0])


def ensure_continuous_oblique_uvs(obj, tile_m=3.6):
    """Seam-free continuous world oblique UVs (0 vertex splits in Draco) for concrete steps/floors/site."""
    if obj.type != "MESH" or obj.name.startswith("COL_") or obj.name.endswith("_Pts"):
        return
    if any(m.type == "NODES" for m in obj.modifiers):
        return
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    inv_tile = 1.0 / max(0.25, tile_m)
    mw = obj.matrix_world
    for f in bm.faces:
        for loop in f.loops:
            wp = mw @ loop.vert.co
            loop[uv_layer].uv = ((wp.x + 0.55 * wp.z) * inv_tile, (wp.y + 0.55 * wp.z) * inv_tile)
    bm.to_mesh(me)
    bm.free()
    me.update()


def ensure_world_box_uvs(obj, tile_m=3.0, overwrite=False):
    """Assigns clean 1:1m world-space triplanar/box UVs to key brick/turf/facade meshes."""
    if obj.type != "MESH" or obj.name.startswith("COL_") or obj.name.endswith("_Pts"):
        return
    if any(m.type == "NODES" for m in obj.modifiers):
        return
    me = obj.data
    if me.uv_layers and not overwrite:
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    inv_tile = 1.0 / max(0.25, tile_m)
    mw = obj.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    for f in bm.faces:
        wn = (nmat @ f.normal).normalized()
        ax, ay, az = abs(wn.x), abs(wn.y), abs(wn.z)
        for loop in f.loops:
            wp = mw @ loop.vert.co
            if az >= ax and az >= ay:
                u, v = wp.x * inv_tile, wp.y * inv_tile
            elif ay >= ax:
                u, v = wp.x * inv_tile, wp.z * inv_tile
            else:
                u, v = wp.y * inv_tile, wp.z * inv_tile
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(me)
    bm.free()
    me.update()


def set_face_atlas_uvs(bm, face, uv_layer, u0, u1, v0, v1, tile_u=False, tile_len=6.0):
    """Maps a planar quad upright & left-to-right from viewer looking straight at its front normal."""
    n = face.normal.normalized() if face.normal.length > 1e-6 else Vector((0, 1, 0))
    if abs(n.z) > 0.85:
        right = Vector((1, 0, 0))
        up = Vector((0, 1, 0))
    else:
        up = Vector((0, 0, 1))
        right = (-n).cross(up).normalized()
        up = n.cross(right).normalized()

    pts = [l.vert.co for l in face.loops]
    us = [p.dot(right) for p in pts]
    vs = [p.dot(up) for p in pts]
    umin, umax = min(us), max(us)
    vmin, vmax = min(vs), max(vs)
    du = max(1e-4, umax - umin)
    dv = max(1e-4, vmax - vmin)

    for loop, pu, pv in zip(face.loops, us, vs):
        tu = (pu - umin) / du
        tv = (pv - vmin) / dv
        if tile_u:
            u_coord = (pu - umin) / max(1.0, tile_len)
        else:
            u_coord = u0 + tu * (u1 - u0)
        v_coord = v0 + tv * (v1 - v0)
        loop[uv_layer].uv = (u_coord, v_coord)


def build_stage_a_shadows():
    """Disables secondary interior/room shadows and consolidates floodlights to 9 total shadow casters."""
    print("=== V4 STAGE A: EEVEE SHADOW BUFFER OPTIMIZATION ===")
    for obj in bpy.data.objects:
        if obj.type == "LIGHT" and obj.data:
            obj.data.use_shadow = False

    roof_col = bpy.data.collections.get("05_Roof_Trusses")
    if roof_col:
        # Remove old 4 corner floodlights and build exact 8 primary shadow-casting stadium SPOT lights
        for lname in list(bpy.data.objects.keys()):
            o = bpy.data.objects.get(lname)
            if o and o.type == "LIGHT" and any(c.name == "05_Roof_Trusses" for c in o.users_collection):
                ldata = o.data
                bpy.data.objects.remove(o, do_unlink=True)
                if ldata and ldata.users == 0:
                    bpy.data.lights.remove(ldata)

        flood_specs = [
            ("LIGHT_floodlight_NW", (-56.0, 40.0, 36.0), (-26.0, 17.0, 0.0), 85000.0),
            ("LIGHT_floodlight_NE", (56.0, 40.0, 36.0), (26.0, 17.0, 0.0), 85000.0),
            ("LIGHT_floodlight_SW", (-56.0, -40.0, 36.0), (-26.0, -17.0, 0.0), 85000.0),
            ("LIGHT_floodlight_SE", (56.0, -40.0, 36.0), (26.0, -17.0, 0.0), 85000.0),
            ("LIGHT_floodlight_North_W", (-24.0, 41.0, 35.0), (-15.0, 8.0, 0.0), 60000.0),
            ("LIGHT_floodlight_North_E", (24.0, 41.0, 35.0), (15.0, 8.0, 0.0), 60000.0),
            ("LIGHT_floodlight_South_W", (-24.0, -41.0, 33.5), (-15.0, -8.0, 0.0), 55000.0),
            ("LIGHT_floodlight_South_E", (24.0, -41.0, 33.5), (15.0, -8.0, 0.0), 55000.0),
        ]
        for fname, pos, aim, energy in flood_specs:
            ld = bpy.data.lights.new(name=fname, type="SPOT")
            ld.energy = energy
            ld.color = (1.0, 0.97, 0.92)
            ld.spot_size = 1.42
            ld.spot_blend = 0.52
            ld.shadow_soft_size = 2.8
            ld.shadow_maximum_resolution = 0.12
            ld.use_shadow = True
            lo = bpy.data.objects.new(name=fname, object_data=ld)
            lo.location = pos
            lo.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
            roof_col.objects.link(lo)

    sun = bpy.data.objects.get("SUN_Overcast_Matchday")
    if sun and sun.type == "LIGHT":
        sun.data.use_shadow = True
        sun.data.energy = 3.1
        sun.data.angle = 0.08
        sun.data.shadow_maximum_resolution = 0.15
        sun.rotation_euler = (0.58, 0.22, 0.48)

    scene = bpy.context.scene
    if hasattr(scene.eevee, "shadow_pool_size"):
        scene.eevee.shadow_pool_size = "1024"
    if hasattr(scene.eevee, "shadow_resolution_scale"):
        scene.eevee.shadow_resolution_scale = 0.65

    shadow_lights = [o.name for o in bpy.data.objects if o.type == "LIGHT" and o.data and o.data.use_shadow]
    print(f"  Total shadow-casting lights across entire blend: {len(shadow_lights)} -> {shadow_lights}")
    assert len(shadow_lights) <= 12


def build_stage_c_d_pbr_and_atlas(atlas_path, pbr_paths):
    print("=== V4 STAGE B/C/D: LOADING IMAGES, PBR MATERIALS & 2K ATLAS ===")
    img_atlas = load_packed_image(atlas_path, "sRGB")
    img_brick_a = load_packed_image(pbr_paths["brick_alb"], "sRGB")
    img_brick_n = load_packed_image(pbr_paths["brick_nrm"], "Non-Color")
    img_brick_o = load_packed_image(pbr_paths["brick_orm"], "Non-Color")

    img_conc_g = load_packed_image(pbr_paths["conc_grey_alb"], "sRGB")
    img_conc_d = load_packed_image(pbr_paths["conc_dark_alb"], "sRGB")
    img_conc_n = load_packed_image(pbr_paths["conc_nrm"], "Non-Color")
    img_conc_o = load_packed_image(pbr_paths["conc_orm"], "Non-Color")

    img_grass_d = load_packed_image(pbr_paths["grass_dark_alb"], "sRGB")
    img_grass_l = load_packed_image(pbr_paths["grass_light_alb"], "sRGB")
    img_grass_o = load_packed_image(pbr_paths["grass_orm"], "Non-Color")

    img_wood_a = load_packed_image(pbr_paths["wood_alb"], "sRGB")
    img_rub_a = load_packed_image(pbr_paths["rubber_alb"], "sRGB")

    # 1. Pitch Turf & Pitch Lines
    setup_gltf_pbr_material(get_or_make_mat("MAT_Pitch_Grass_Dark"), metallic=0.0, albedo_img=img_grass_d, orm_img=img_grass_o)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Pitch_Grass_Light"), metallic=0.0, albedo_img=img_grass_l, orm_img=img_grass_o)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Pitch_Line_White"), base_color=(0.94, 0.95, 0.95), roughness=0.82, metallic=0.0)

    # 2. Weathered Manchester Red Brick & Architectural Concrete
    setup_gltf_pbr_material(get_or_make_mat("MAT_Brick_Industrial"), metallic=0.0, albedo_img=img_brick_a, normal_img=img_brick_n, orm_img=img_brick_o, normal_strength=0.95)
    for cname in ("MAT_Concrete_Grey", "MAT_Concourse_Concrete", "MAT_Plaza_Paving"):
        setup_gltf_pbr_material(get_or_make_mat(cname), metallic=0.0, albedo_img=img_conc_g, normal_img=img_conc_n, orm_img=img_conc_o, normal_strength=0.65)
    for cname in ("MAT_Concrete_Dark", "MAT_Concrete_Step", "MAT_Pitch_Apron", "MAT_Acoustic_Backing", "MAT_BOH_Charcoal_Wall", "MAT_BOH_Ceiling"):
        setup_gltf_pbr_material(get_or_make_mat(cname), metallic=0.0, albedo_img=img_conc_d, normal_img=img_conc_n, orm_img=img_conc_o, normal_strength=0.55)

    # 3. Reflective Architectural Glass & Polycarbonate
    setup_gltf_pbr_material(get_or_make_mat("MAT_Glass_East_Green"), base_color=(0.06, 0.28, 0.24), roughness=0.06, metallic=0.14, ior=1.52, alpha=0.46, blend=True)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Glass_North_Dark"), base_color=(0.07, 0.14, 0.22), roughness=0.07, metallic=0.14, ior=1.52, alpha=0.48, blend=True)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Glass_Balustrade"), base_color=(0.18, 0.34, 0.42), roughness=0.06, metallic=0.10, ior=1.52, alpha=0.38, blend=True)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Glass_Plexiglass"), base_color=(0.24, 0.38, 0.46), roughness=0.08, metallic=0.08, ior=1.52, alpha=0.40, blend=True)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Clear_Glass"), base_color=(0.76, 0.86, 0.90), roughness=0.06, metallic=0.05, ior=1.52, alpha=0.32, blend=True)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Polycarbonate_Roof"), base_color=(0.66, 0.78, 0.88), roughness=0.14, metallic=0.05, ior=1.50, alpha=0.58, blend=True)

    # 4. Raw & Painted Structural Metals
    setup_gltf_pbr_material(get_or_make_mat("MAT_Brushed_Steel"), base_color=(0.68, 0.71, 0.75), roughness=0.26, metallic=0.90)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Chrome_Steel"), base_color=(0.82, 0.84, 0.87), roughness=0.14, metallic=0.95)
    setup_gltf_pbr_material(get_or_make_mat("MAT_HVAC_Galvanized"), base_color=(0.60, 0.64, 0.68), roughness=0.32, metallic=0.84)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Cable_Tray"), base_color=(0.36, 0.40, 0.44), roughness=0.40, metallic=0.78)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Bronze_Statue"), base_color=(0.48, 0.34, 0.19), roughness=0.30, metallic=0.88)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Silver_Cladding"), base_color=(0.66, 0.69, 0.73), roughness=0.28, metallic=0.80)
    setup_gltf_pbr_material(get_or_make_mat("MAT_White_Truss"), base_color=(0.88, 0.90, 0.92), roughness=0.34, metallic=0.42)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Dark_Steel"), base_color=(0.12, 0.14, 0.17), roughness=0.36, metallic=0.68)
    setup_gltf_pbr_material(get_or_make_mat("MAT_ManUtd_Red"), base_color=(0.74, 0.05, 0.07), roughness=0.38, metallic=0.12)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Fire_Sprinkler_Red"), base_color=(0.80, 0.07, 0.07), roughness=0.30, metallic=0.22)

    # 5. Interiors (Warm Wood, Rubber Flooring, Carpet/Leather)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Warm_Oak"), roughness=0.44, metallic=0.0, albedo_img=img_wood_a)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Press_Desk_Oak"), roughness=0.42, metallic=0.0, albedo_img=img_wood_a)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Rubber_Floor"), roughness=0.60, metallic=0.0, albedo_img=img_rub_a)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Red_Tunnel_Vinyl"), base_color=(0.54, 0.05, 0.07), roughness=0.52, metallic=0.0)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Auditorium_Carpet"), base_color=(0.14, 0.14, 0.18), roughness=0.88, metallic=0.0)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Red_Leather"), base_color=(0.58, 0.06, 0.08), roughness=0.42, metallic=0.0)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Navy_Leather"), base_color=(0.08, 0.12, 0.22), roughness=0.44, metallic=0.0)
    setup_gltf_pbr_material(get_or_make_mat("MAT_Seat_White"), base_color=(0.90, 0.90, 0.92), roughness=0.36, metallic=0.05)

    # 6. 2K Signage Atlas Materials (shared single 2K image!)
    setup_gltf_pbr_material(
        get_or_make_mat("MAT_Sign_Block_LED"),
        roughness=0.22, metallic=0.05, albedo_img=img_atlas, emissive_img=img_atlas, emission_strength=2.2,
    )
    setup_gltf_pbr_material(
        get_or_make_mat("MAT_Sign_Exit_Green"),
        roughness=0.22, metallic=0.05, albedo_img=img_atlas, emissive_img=img_atlas, emission_strength=2.0,
    )
    setup_gltf_pbr_material(
        get_or_make_mat("MAT_LED_Ribbon_Red"),
        roughness=0.24, metallic=0.05, albedo_img=img_atlas, emissive_img=img_atlas, emission_strength=1.8,
    )
    setup_gltf_pbr_material(
        get_or_make_mat("MAT_Atlas_1910_Plaque"),
        roughness=0.66, metallic=0.05, albedo_img=img_atlas,
    )
    setup_gltf_pbr_material(
        get_or_make_mat("MAT_Atlas_Fascia_Sign"),
        roughness=0.32, metallic=0.12, albedo_img=img_atlas, emissive_img=img_atlas, emission_strength=0.65,
    )

    # 7. Dedicated lightweight matte PBR materials for distant 00_Site_Context & plaza planter beds (avoids duplicating pitch grass/stadium textures in 00_site_context.glb)
    m_site_grass = get_or_make_mat("MAT_Site_Grass")
    setup_gltf_pbr_material(m_site_grass, base_color=(0.14, 0.34, 0.13), roughness=0.86, metallic=0.0)
    m_site_conc = get_or_make_mat("MAT_Site_Concrete")
    setup_gltf_pbr_material(m_site_conc, base_color=(0.30, 0.31, 0.33), roughness=0.88, metallic=0.0)
    m_site_brick = get_or_make_mat("MAT_Site_Brick")
    setup_gltf_pbr_material(m_site_brick, base_color=(0.45, 0.15, 0.12), roughness=0.88, metallic=0.0)

    site_col = bpy.data.collections.get("00_Site_Context")
    if site_col:
        site_remap = {
            "MAT_Pitch_Grass_Dark": m_site_grass,
            "MAT_Concrete_Grey": m_site_conc,
            "MAT_Plaza_Paving": m_site_conc,
            "MAT_Brick_Industrial": m_site_brick,
        }
        for o in site_col.objects:
            if o.type == "MESH" and not o.name.startswith("COL_"):
                for i, mat_slot in enumerate(o.data.materials):
                    if mat_slot and mat_slot.name in site_remap:
                        o.data.materials[i] = site_remap[mat_slot.name]
                clear_uvs(o)

    plaza_col = bpy.data.collections.get("06_Exterior_Plaza")
    if plaza_col:
        for o in plaza_col.objects:
            if o.type == "MESH":
                for i, mat_slot in enumerate(o.data.materials):
                    if mat_slot and mat_slot.name == "MAT_Pitch_Grass_Dark":
                        o.data.materials[i] = m_site_grass

    # Optimize UVs across stadium 01..06: crisp box UVs on hero brick/turf/facade meshes, zero-seam oblique UVs on concrete/concourse, strip untextured trusses/MEP
    untextured_prefixes = ("Roof_", "COL_", "North_Concourse_MEP", "South_Concourse_MEP", "West_East_Concourse_MEP", "North_Stand_Sign", "SW_Tunnel_Sign_Text", "Corner_Scoreboards_NW_NE", "North_Statue_", "Statues_")
    box_uv_names = {"Pitch_1910_Central_Tunnel", "North_Exterior_Facade", "East_Glass_Facade_Megastore", "South_Dugouts", "Corner_SE", "Corner_SW", "North_VIP_Fascia", "Quadrant_NW_NE_Enclosure"}
    hub_cols = ("01_Pitch", "02_North_Stand", "03_South_Stand", "04_West_East_Stands", "05_Roof_Trusses", "06_Exterior_Plaza")
    for cn in hub_cols:
        col = bpy.data.collections.get(cn)
        if not col:
            continue
        for o in col.objects:
            if o.name == "Pitch_Turf":
                ensure_world_box_uvs(o, tile_m=3.2, overwrite=True)
            elif o.name.startswith(untextured_prefixes):
                clear_uvs(o)
            elif o.name in box_uv_names:
                ensure_world_box_uvs(o, tile_m=2.4, overwrite=True)
            elif o.name not in ("Text_1910_Tunnel_Plaque", "Perimeter_LED_Boards", "North_Vomitory_Safety_Signage", "South_Vomitory_Safety_Signage", "West_East_Vomitory_Safety_Signage"):
                ensure_continuous_oblique_uvs(o, tile_m=3.6)

    # --- STAGE D: Map Signage Geometry onto 2K Atlas Bands ---
    # D1. Vomitory & Concourse Lightboxes -> Strip floating v3.3 badge bars & UV map BLOCK / EXIT
    for sname in ("North_Vomitory_Safety_Signage", "South_Vomitory_Safety_Signage", "West_East_Vomitory_Safety_Signage"):
        so = bpy.data.objects.get(sname)
        if not so or so.type != "MESH":
            continue
        me = so.data
        bm = bmesh.new()
        bm.from_mesh(me)
        uv_layer = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")

        mat_names = [m.name if m else "" for m in me.materials]
        idx_block = mat_names.index("MAT_Sign_Block_LED") if "MAT_Sign_Block_LED" in mat_names else -1
        idx_exit = mat_names.index("MAT_Sign_Exit_Green") if "MAT_Sign_Exit_Green" in mat_names else -1
        idx_dark = mat_names.index("MAT_Dark_Steel") if "MAT_Dark_Steel" in mat_names else -1
        idx_red = mat_names.index("MAT_LED_Red") if "MAT_LED_Red" in mat_names else -1

        # Remove old isolated placeholder badge quads (`area < 0.06` & all boundary edges)
        to_del = []
        for f in bm.faces:
            if f.material_index in (idx_dark, idx_red):
                if f.calc_area() < 0.06 and all(e.is_boundary for e in f.edges):
                    to_del.append(f)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")

        for f in bm.faces:
            if f.material_index == idx_block:
                set_face_atlas_uvs(bm, f, uv_layer, 0.006, 0.494, 0.758, 0.992)
            elif f.material_index == idx_exit:
                set_face_atlas_uvs(bm, f, uv_layer, 0.506, 0.994, 0.758, 0.992)
        bm.to_mesh(me)
        bm.free()
        me.update()

    # D2. Perimeter LED Boards -> Band 2 (`OLD TRAFFORD * THEATRE OF DREAMS * 1910`)
    led_obj = bpy.data.objects.get("Perimeter_LED_Boards")
    if led_obj and led_obj.type == "MESH":
        me = led_obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        uv_layer = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
        mat_names = [m.name if m else "" for m in me.materials]
        idx_rib = mat_names.index("MAT_LED_Ribbon_Red") if "MAT_LED_Ribbon_Red" in mat_names else -1
        idx_txt = mat_names.index("MAT_LED_Text_White") if "MAT_LED_Text_White" in mat_names else -1
        if idx_txt >= 0:
            txt_faces = [f for f in bm.faces if f.material_index == idx_txt]
            if txt_faces:
                bmesh.ops.delete(bm, geom=txt_faces, context="FACES")
        for f in bm.faces:
            if f.material_index == idx_rib:
                set_face_atlas_uvs(bm, f, uv_layer, 0.0, 1.0, 0.508, 0.742, tile_u=True, tile_len=7.5)
        bm.to_mesh(me)
        bm.free()
        me.update()

    # D3. 1910 Central Tunnel Heritage Plaque (`Band 1: MUNICH TUNNEL / PLAYERS TUNNEL 1910`)
    txt_1910 = bpy.data.objects.get("Text_1910_Tunnel_Plaque")
    if txt_1910:
        # Remove old un-textured dark steel plaque bar mesh cleanly
        td = txt_1910.data
        bpy.data.objects.remove(txt_1910, do_unlink=True)
        if td and td.users == 0:
            bpy.data.meshes.remove(td)

    col_pitch = bpy.data.collections["01_Pitch"]
    old_pl = bpy.data.objects.get("Tunnel_1910_Plaque_Atlas")
    if old_pl:
        pm = old_pl.data
        bpy.data.objects.remove(old_pl, do_unlink=True)
        if pm and pm.users == 0:
            bpy.data.meshes.remove(pm)

    bm_pl = bmesh.new()
    # Facing North (+Y) at Y=-37.095 (0.025m proud of -37.12 stone lintel), spanning X[-1.95..1.95], Z[2.82..3.31]
    v0 = bm_pl.verts.new((1.95, -37.092, 2.82))
    v1 = bm_pl.verts.new((-1.95, -37.092, 2.82))
    v2 = bm_pl.verts.new((-1.95, -37.092, 3.31))
    v3 = bm_pl.verts.new((1.95, -37.092, 3.31))
    f_pl = bm_pl.faces.new((v0, v1, v2, v3))
    bm_pl.normal_update()
    uv_pl = bm_pl.loops.layers.uv.new("UVMap")
    set_face_atlas_uvs(bm_pl, f_pl, uv_pl, 0.006, 0.994, 0.258, 0.492)
    me_pl = bpy.data.meshes.new("Tunnel_1910_Plaque_Atlas_Mesh")
    me_pl.materials.append(get_or_make_mat("MAT_Atlas_1910_Plaque"))
    bm_pl.to_mesh(me_pl)
    bm_pl.free()
    obj_pl = bpy.data.objects.new("Tunnel_1910_Plaque_Atlas", me_pl)
    col_pitch.objects.link(obj_pl)

    # D4. Exterior Fascia Signboards (`Band 0L: SIR ALEX FERGUSON STAND` on North Portico, `Band 0R: MANCHESTER UNITED` on East Canopy)
    def make_fascia_banner(obj_name, col_target, corners_xyz, u0, u1, v0, v1):
        old_o = bpy.data.objects.get(obj_name)
        if old_o:
            od = old_o.data
            bpy.data.objects.remove(old_o, do_unlink=True)
            if od and od.users == 0:
                bpy.data.meshes.remove(od)
        bm_f = bmesh.new()
        vs = [bm_f.verts.new(p) for p in corners_xyz]
        ff = bm_f.faces.new(vs)
        bm_f.normal_update()
        uv_f = bm_f.loops.layers.uv.new("UVMap")
        set_face_atlas_uvs(bm_f, ff, uv_f, u0, u1, v0, v1)
        m_f = bpy.data.meshes.new(obj_name + "_Mesh")
        m_f.materials.append(get_or_make_mat("MAT_Atlas_Fascia_Sign"))
        bm_f.to_mesh(m_f)
        bm_f.free()
        o_f = bpy.data.objects.new(obj_name, m_f)
        col_target.objects.link(o_f)

    # North Exterior Ground Entrance Fascia (Y=+85.06 facing +Y, X[-10.5..+10.5], Z[6.2..8.7])
    make_fascia_banner(
        "North_Fascia_Sign_Atlas",
        bpy.data.collections["02_North_Stand"],
        [(10.5, 85.06, 6.2), (-10.5, 85.06, 6.2), (-10.5, 85.06, 8.7), (10.5, 85.06, 8.7)],
        0.006, 0.494, 0.008, 0.242,
    )
    # East Plaza Canopy Fascia (X=+94.46 facing +X, Y[-6.2..+6.2], Z[4.95..7.25])
    make_fascia_banner(
        "East_Fascia_Sign_Atlas",
        bpy.data.collections["06_Exterior_Plaza"],
        [(94.46, -6.2, 4.95), (94.46, 6.2, 4.95), (94.46, 6.2, 7.25), (94.46, -6.2, 7.25)],
        0.506, 0.994, 0.008, 0.242,
    )


def export_hub_collection(col_name, out_path, instanced=False):
    """Exports a collection to Draco-compressed +Y Up GLB while keeping collision boxes invisible."""
    col = bpy.data.collections[col_name]
    hidden_state = {}
    for o in col.all_objects:
        if o is None:
            continue
        hidden_state[o] = (o.hide_viewport, o.hide_render)
        if o.name.startswith("COL_"):
            o.hide_viewport = False
            o.hide_render = False

    bpy.context.view_layer.update()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        collection=col_name,
        use_selection=False,
        export_gn_mesh=True,
        export_gpu_instances=True,
        export_image_format="AUTO",
        export_jpeg_quality=65,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_draco_texcoord_quantization=10,
    )
    if instanced:
        compact_gpu_instancing_glb(out_path)

    for o, (hv, hr) in hidden_state.items():
        o.hide_viewport, o.hide_render = hv, hr
    bpy.context.view_layer.update()
    sz_kb = os.path.getsize(out_path) / 1024.0
    print(f"  EXPORTED {os.path.basename(out_path)}: {sz_kb:.1f} KB")
    return sz_kb


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    build_stage_a_shadows()
    atlas_path = generate_2k_signage_atlas()
    pbr_paths = generate_pbr_textures()
    build_stage_c_d_pbr_and_atlas(atlas_path, pbr_paths)

    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)
    print(f"SAVED {UPGRADE_V2}")

    print("=== V4 STAGE E: EXPORTING HUB GLBs (00..06) ===")
    exports = [
        ("00_Site_Context", "00_site_context.glb", False),
        ("01_Pitch", "01_pitch.glb", False),
        ("02_North_Stand", "02_north_stand.glb", True),
        ("03_South_Stand", "03_south_stand.glb", True),
        ("04_West_East_Stands", "04_west_east_stands.glb", True),
        ("05_Roof_Trusses", "05_roof_trusses.glb", False),
        ("06_Exterior_Plaza", "06_exterior_plaza.glb", False),
    ]
    for cname, fname, is_inst in exports:
        export_hub_collection(cname, os.path.join(HUB_STADIUM_DIR, fname), instanced=is_inst)

    print("V4 PBR, SHADOW OPTIMIZATION & 2K ATLAS BUILD COMPLETE!")


if __name__ == "__main__":
    main()
