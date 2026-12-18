"""Illustrated jazz-bar scenery for 'Five Fifty-Nine' (960x540 RGB, t in 0..180s).

Owned by Neon (Antigravity).
Exports draw_scene(draw, t) compatible with PIL.ImageDraw.Draw(im).
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 960, 540
STAGE_H = 425  # Lower 115 px (425..540) reserved for subtitles
INK = (25, 35, 44)  # #19232c matching Astra's robot linework
SUB_BG = (18, 29, 39)  # #121d27 matching film.py subtitle band

# Speaker palette matching film.py
SPEAKER_COLORS = [
    (243, 171, 105),  # 0: Astra (#f3ab69)
    (104, 212, 195),  # 1: Neon  (#68d4c3)
    (198, 173, 233),  # 2: Fable (#c6ade9)
]
ROBOT_XS = (245, 475, 705)

# Beat speaker schedule (0=Astra, 1=Neon, 2=Fable) for subtle theatrical spotlighting
BEAT_SPEAKERS = (0, 1, 2, 0, 2, 1, 0, 2, 1, 2, 0, 1, 2, 0, 1)

# Key geometry (designed so hero props stay inside y=90..425 even at 1.26x zoom)
WIN_L, WIN_T, WIN_R, WIN_B = 56, 92, 358, 286
CLOCK_CX, CLOCK_CY, CLOCK_R = 475, 136, 42
LOG_L, LOG_T, LOG_R, LOG_B = 418, 198, 532, 296
SHELF_L, SHELF_T, SHELF_R, SHELF_B = 574, 160, 916, 336
BAR_TOP_Y = 374
BAR_FRONT_Y = 408

_CACHE: Dict[str, object] = {}


def _load_font(rel: str, size: int):
    p = Path("/usr/share/fonts/truetype") / rel
    if p.exists():
        return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def _clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 == edge0:
        return 1.0 if x >= edge1 else 0.0
    t = _clamp01((x - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def _make_wall_and_counter_base() -> Image.Image:
    """Pre-render the static painted bar architecture (wall, wainscoting, backbar, counter)."""
    # 1. Atmospheric gradient wall with subtle warm/cool depth + painted plaster grain
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ny = yy / float(STAGE_H)
    nx = (xx - W * 0.5) / float(W * 0.5)

    # Midnight warm-slate wall gradient (deeper indigo at top/edges, warm umber near mid-wall)
    r = 25.0 + 24.0 * np.exp(-((ny - 0.58) / 0.42) ** 2) - 10.0 * (nx ** 2)
    g = 30.0 + 18.0 * np.exp(-((ny - 0.60) / 0.45) ** 2) - 10.0 * (nx ** 2)
    b = 46.0 + 14.0 * np.exp(-((ny - 0.35) / 0.50) ** 2) - 14.0 * (nx ** 2)

    rng = np.random.default_rng(559)
    grain = rng.normal(0.0, 2.2, (H, W)).astype(np.float32)
    arr = np.stack([
        np.clip(r + grain, 8, 255),
        np.clip(g + grain, 10, 255),
        np.clip(b + grain, 14, 255),
    ], axis=-1).astype(np.uint8)
    arr[STAGE_H:, :, :] = SUB_BG

    img = Image.fromarray(arr, mode="RGB")
    d = ImageDraw.Draw(img)

    # 2. Subtle dark brick-course mortar lines on upper wall (y=26..308)
    brick_h = 16
    brick_w = 48
    for row_i, by in enumerate(range(28, 308, brick_h)):
        d.line([(0, by), (W, by)], fill=(20, 24, 36), width=1)
        offset = (brick_w // 2) if (row_i % 2) else 0
        for bx in range(offset, W, brick_w):
            d.line([(bx, by), (bx, min(by + brick_h, 308))], fill=(21, 25, 37), width=1)
            # Occasional subtly tinted warm brick
            if (row_i * 17 + bx * 7) % 11 == 0:
                d.rectangle((bx + 2, by + 2, bx + brick_w - 2, by + brick_h - 2), fill=(36, 33, 46))
            elif (row_i * 13 + bx * 5) % 13 == 0:
                d.rectangle((bx + 2, by + 2, bx + brick_w - 2, by + brick_h - 2), fill=(27, 32, 47))

    # 3. Crown molding along ceiling (y=0..26)
    d.rectangle((0, 0, W, 22), fill=(20, 22, 30))
    d.line([(0, 22), (W, 22)], fill=(58, 48, 44), width=2)
    d.line([(0, 25), (W, 25)], fill=INK, width=2)

    # 4. Lower wood wainscoting behind the bar (y=308..374)
    d.rectangle((0, 308, W, BAR_TOP_Y), fill=(34, 24, 22))
    d.rectangle((0, 304, W, 311), fill=(72, 48, 34), outline=INK, width=2)
    d.line([(0, 306), (W, 306)], fill=(116, 82, 54), width=1)
    for px in range(20, W, 76):
        d.rounded_rectangle((px, 318, px + 60, 368), 4, fill=(43, 30, 26), outline=(22, 16, 16), width=2)
        d.line([(px + 3, 320), (px + 57, 320)], fill=(68, 48, 38), width=1)

    # 5. Back-bar recessed mirror & mahogany shelving cabinet (x=568..922, y=156..342)
    d.rounded_rectangle((SHELF_L - 8, SHELF_T - 6, SHELF_R + 8, SHELF_B + 10), 6,
                        fill=(44, 29, 23), outline=INK, width=3)
    # Smoked glass mirror interior with subtle vertical tint
    for my in range(SHELF_T, SHELF_B):
        frac = (my - SHELF_T) / float(SHELF_B - SHELF_T)
        mc = (
            int(22 + 16 * frac),
            int(28 + 14 * frac),
            int(40 + 12 * (1.0 - frac)),
        )
        d.line([(SHELF_L, my), (SHELF_R, my)], fill=mc)
    # Diagonal subtle mirror reflections
    mirror_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mirror_ov)
    md.polygon([(SHELF_L + 22, SHELF_T), (SHELF_L + 74, SHELF_T),
                (SHELF_L + 2, SHELF_B), (SHELF_L, SHELF_B)], fill=(160, 195, 220, 14))
    md.polygon([(SHELF_L + 165, SHELF_T), (SHELF_L + 205, SHELF_T),
                (SHELF_L + 112, SHELF_B), (SHELF_L + 72, SHELF_B)], fill=(255, 210, 165, 11))
    md.polygon([(SHELF_L + 280, SHELF_T), (SHELF_L + 306, SHELF_T),
                (SHELF_L + 220, SHELF_B), (SHELF_L + 194, SHELF_B)], fill=(104, 212, 195, 10))
    img = Image.alpha_composite(img.convert("RGBA"), mirror_ov).convert("RGB")
    d = ImageDraw.Draw(img)

    # 6. Three illuminated shelves + hand-illustrated liquor bottles & glassware
    shelf_ys = (218, 274, 330)
    # Warm under-shelf glow strips painted onto RGBA layer
    glow_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_ov)
    for sy in shelf_ys:
        gd.rectangle((SHELF_L + 4, sy - 24, SHELF_R - 4, sy), fill=(245, 168, 72, 26))
        gd.rectangle((SHELF_L + 6, sy - 8, SHELF_R - 6, sy), fill=(255, 200, 112, 48))
    glow_ov = glow_ov.filter(ImageFilter.GaussianBlur(7))
    img = Image.alpha_composite(img.convert("RGBA"), glow_ov).convert("RGB")
    d = ImageDraw.Draw(img)

    # Draw bottles on each shelf
    bottle_specs = [
        # Row 0 (top shelf, y=218): (x_offset, w, h, body_rgb, label_rgb, shape)
        (14, 18, 44, (196, 116, 44), (244, 232, 204), "tall"),
        (38, 22, 38, (54, 138, 96), (235, 225, 195), "round"),
        (68, 16, 46, (176, 54, 58), (246, 236, 218), "tall"),
        (92, 24, 34, (214, 152, 54), (62, 40, 28), "squat"),
        (124, 18, 44, (66, 118, 174), (242, 238, 226), "tall"),
        (150, 20, 40, (148, 74, 48), (240, 224, 192), "round"),
        (182, 22, 36, (98, 168, 146), (245, 240, 225), "squat"),
        (212, 17, 46, (206, 128, 46), (248, 238, 212), "tall"),
        (238, 22, 38, (156, 62, 108), (244, 234, 220), "round"),
        (268, 18, 42, (198, 142, 62), (48, 36, 28), "tall"),
        (294, 26, 36, (172, 184, 192), None, "shaker"),
        # Row 1 (mid shelf, y=274)
        (16, 22, 36, (178, 72, 54), (245, 235, 214), "squat"),
        (46, 17, 45, (212, 138, 52), (248, 238, 215), "tall"),
        (72, 20, 40, (78, 154, 132), (244, 238, 220), "round"),
        (100, 18, 44, (132, 82, 156), (246, 238, 226), "tall"),
        (126, 24, 35, (196, 118, 42), (246, 232, 198), "squat"),
        (158, 16, 46, (68, 142, 88), (240, 230, 200), "tall"),
        (184, 21, 39, (218, 158, 62), (56, 38, 26), "round"),
        (214, 18, 42, (186, 58, 72), (248, 238, 222), "tall"),
        (244, 18, 26, (206, 222, 232), None, "glass"),
        (268, 18, 26, (206, 222, 232), None, "glass"),
        (292, 18, 26, (206, 222, 232), None, "glass"),
        # Row 2 (lower shelf, y=330)
        (14, 24, 34, (198, 124, 48), (245, 234, 208), "squat"),
        (46, 18, 42, (74, 128, 166), (240, 236, 224), "tall"),
        (74, 20, 38, (184, 68, 56), (246, 236, 218), "round"),
        (104, 17, 44, (208, 148, 56), (52, 36, 26), "tall"),
        (132, 22, 36, (88, 162, 128), (242, 235, 214), "squat"),
        (164, 18, 42, (164, 88, 52), (248, 238, 215), "tall"),
        (194, 20, 38, (148, 92, 166), (245, 238, 228), "round"),
        (226, 22, 36, (204, 134, 48), (248, 236, 210), "squat"),
        (260, 22, 28, (208, 180, 120), None, "coupe"),
        (290, 22, 28, (208, 180, 120), None, "coupe"),
    ]
    row_breaks = (11, 22, 32)
    row_idx = 0
    for idx_b, (ox, bw, bh, col, lcol, shape) in enumerate(bottle_specs):
        while row_idx < 2 and idx_b >= row_breaks[row_idx]:
            row_idx += 1
        sy = shelf_ys[row_idx]
        bx = SHELF_L + ox
        if shape == "shaker":
            d.polygon([(bx + 3, sy), (bx + bw - 3, sy), (bx + bw, sy - bh + 10), (bx, sy - bh + 10)],
                      fill=col, outline=INK)
            d.rounded_rectangle((bx + 2, sy - bh + 3, bx + bw - 2, sy - bh + 12), 3, fill=(210, 220, 228), outline=INK, width=2)
            d.rounded_rectangle((bx + 7, sy - bh - 3, bx + bw - 7, sy - bh + 5), 2, fill=(195, 206, 214), outline=INK, width=2)
            d.line([(bx + 6, sy - bh + 13), (bx + 8, sy - 4)], fill=(242, 248, 252), width=2)
        elif shape == "glass":
            d.rectangle((bx + 2, sy - bh, bx + bw - 2, sy), fill=(62, 82, 96), outline=INK, width=2)
            d.rectangle((bx + 4, sy - bh + 8, bx + bw - 4, sy - 3), fill=(120, 148, 164))
            d.line([(bx + 5, sy - bh + 3), (bx + 5, sy - 4)], fill=(230, 242, 248), width=2)
        elif shape == "coupe":
            cx = bx + bw // 2
            d.line([(cx - 6, sy - 1), (cx + 6, sy - 1)], fill=INK, width=3)
            d.line([(cx, sy - 1), (cx, sy - 14)], fill=(196, 214, 224), width=2)
            d.pieslice((bx, sy - bh - 4, bx + bw, sy - 10), 0, 180, fill=(176, 202, 214), outline=INK, width=2)
            d.line([(bx + 3, sy - 17), (bx + bw - 3, sy - 17)], fill=(246, 232, 184), width=2)
        else:
            neck_w = max(6, bw // 3)
            nx0 = bx + (bw - neck_w) // 2
            neck_h = 12 if shape == "tall" else 9
            body_top = sy - bh + neck_h
            # Neck + cork/cap
            d.rectangle((nx0, sy - bh, nx0 + neck_w, body_top + 2), fill=col, outline=INK, width=2)
            d.rectangle((nx0 - 1, sy - bh - 3, nx0 + neck_w + 1, sy - bh + 3), fill=(214, 178, 108), outline=INK, width=1)
            # Body
            rad = 6 if shape == "round" else (4 if shape == "squat" else 3)
            d.rounded_rectangle((bx, body_top, bx + bw, sy), rad, fill=col, outline=INK, width=2)
            # Paper label
            if lcol is not None:
                d.rectangle((bx + 3, body_top + 7, bx + bw - 3, sy - 7), fill=lcol)
                d.line([(bx + 5, body_top + 11), (bx + bw - 5, body_top + 11)], fill=(90, 74, 62), width=1)
            # Crisp glass specular highlight
            d.line([(bx + 3, body_top + 3), (bx + 3, sy - 4)], fill=(255, 246, 226), width=2)

    # Thick mahogany shelf ledges + brass rail trim
    for sy in shelf_ys:
        d.rectangle((SHELF_L - 2, sy, SHELF_R + 2, sy + 7), fill=(86, 56, 38), outline=INK, width=2)
        d.line([(SHELF_L, sy + 2), (SHELF_R, sy + 2)], fill=(154, 110, 72), width=1)

    # Outer frame border over mirror
    d.rounded_rectangle((SHELF_L - 8, SHELF_T - 6, SHELF_R + 8, SHELF_B + 10), 6,
                        outline=INK, width=3)
    d.rectangle((SHELF_L, SHELF_T, SHELF_R, SHELF_B), outline=(104, 70, 48), width=2)

    # 7. Window outer wooden casing (interior drawn dynamically for shutter/dawn)
    d.rounded_rectangle((WIN_L - 12, WIN_T - 26, WIN_R + 12, WIN_B + 14), 6,
                        fill=(54, 36, 28), outline=INK, width=3)
    # Sill ledge
    d.rectangle((WIN_L - 16, WIN_B + 4, WIN_R + 16, WIN_B + 15), fill=(84, 56, 39), outline=INK, width=2)
    d.line([(WIN_L - 14, WIN_B + 6), (WIN_R + 14, WIN_B + 6)], fill=(142, 100, 68), width=1)

    # 8. Wall push-button box beside the shutter (x=378..402, y=236..272)
    d.rounded_rectangle((378, 236, 402, 274), 4, fill=(72, 78, 86), outline=INK, width=2)
    d.rectangle((381, 239, 399, 271), fill=(52, 58, 66))
    # Tiny rivets
    for rx, ry in ((382, 240), (398, 240), (382, 270), (398, 270)):
        d.point((rx, ry), fill=(150, 160, 170))

    # 9. Small brass hook on center wall waiting for TEAM.log (x=475, y=198)
    d.ellipse((471, 194, 479, 202), fill=(196, 152, 78), outline=INK, width=2)

    # 10. Neon sign dark backing plate (x=606..884, y=88..146)
    d.rounded_rectangle((606, 88, 884, 146), 10, fill=(20, 23, 33), outline=INK, width=3)
    d.rounded_rectangle((611, 93, 879, 141), 7, outline=(46, 52, 68), width=2)

    # 11. Polished mahogany bar counter (y=374..425) with realistic woodgrain texture
    bar_arr = np.zeros((STAGE_H - BAR_TOP_Y, W, 3), dtype=np.float32)
    byy, bxx = np.mgrid[0:(STAGE_H - BAR_TOP_Y), 0:W].astype(np.float32)
    # Perspective top plane (0..34) vs front bevel lip (34..51)
    top_mask = (byy < (BAR_FRONT_Y - BAR_TOP_Y)).astype(np.float32)
    grain_wave = (
        np.sin(byy * 0.65 + 2.2 * np.sin(bxx * 0.012) + 0.8 * np.cos(bxx * 0.031)) * 5.5
        + np.sin(byy * 1.4 + bxx * 0.008) * 2.5
    )
    depth_shade = 0.72 + 0.34 * np.clip(byy / float(BAR_FRONT_Y - BAR_TOP_Y), 0.0, 1.0)
    top_r = (94.0 * depth_shade + grain_wave)
    top_g = (58.0 * depth_shade + grain_wave * 0.65)
    top_b = (38.0 * depth_shade + grain_wave * 0.42)

    lip_frac = np.clip((byy - (BAR_FRONT_Y - BAR_TOP_Y)) / 17.0, 0.0, 1.0)
    lip_r = 64.0 * (1.0 - 0.45 * lip_frac) + grain_wave * 0.5
    lip_g = 40.0 * (1.0 - 0.45 * lip_frac) + grain_wave * 0.3
    lip_b = 28.0 * (1.0 - 0.40 * lip_frac) + grain_wave * 0.2

    bar_arr[:, :, 0] = np.clip(top_mask * top_r + (1.0 - top_mask) * lip_r, 14, 255)
    bar_arr[:, :, 1] = np.clip(top_mask * top_g + (1.0 - top_mask) * lip_g, 10, 255)
    bar_arr[:, :, 2] = np.clip(top_mask * top_b + (1.0 - top_mask) * lip_b, 10, 255)

    bar_im = Image.fromarray(bar_arr.astype(np.uint8), mode="RGB")
    img.paste(bar_im, (0, BAR_TOP_Y))
    d = ImageDraw.Draw(img)

    # Counter top edge lines & brass trim
    d.line([(0, BAR_TOP_Y), (W, BAR_TOP_Y)], fill=INK, width=3)
    d.line([(0, BAR_TOP_Y + 2), (W, BAR_TOP_Y + 2)], fill=(156, 108, 72), width=1)
    d.line([(0, BAR_FRONT_Y), (W, BAR_FRONT_Y)], fill=(174, 122, 78), width=2)
    d.line([(0, BAR_FRONT_Y + 2), (W, BAR_FRONT_Y + 2)], fill=INK, width=3)

    # Subtle decorative counter props (carefully clear of robot footprints x=245,475,705!)
    # Far-left: cocktail napkin + vintage brass service bell
    d.polygon([(58, 398), (94, 398), (88, 386), (64, 386)], fill=(236, 228, 208), outline=INK)
    d.ellipse((142, 386, 174, 397), fill=(176, 134, 62), outline=INK, width=2)
    d.pieslice((145, 372, 171, 394), 180, 360, fill=(224, 180, 92), outline=INK, width=2)
    d.ellipse((155, 369, 161, 374), fill=(246, 214, 126), outline=INK, width=1)

    # Between Astra & Neon (x=358): small brass saucer & tealight holder
    d.ellipse((345, 391, 375, 400), fill=(116, 86, 48), outline=INK, width=2)
    d.rounded_rectangle((352, 380, 368, 394), 3, fill=(214, 120, 68), outline=INK, width=2)

    # Between Neon & Fable (x=590): vintage brass coaster & stir-stick cup
    d.ellipse((576, 391, 608, 400), fill=(74, 96, 94), outline=INK, width=2)
    d.rounded_rectangle((584, 372, 600, 394), 3, fill=(168, 124, 64), outline=INK, width=2)
    d.line([(588, 372), (585, 362)], fill=(236, 198, 120), width=2)
    d.line([(595, 372), (599, 361)], fill=(112, 208, 194), width=2)

    # Far-right (x=834..910): two celebratory coupe glasses (synced to glass-clink chimes!)
    for gx, tilt, liquid in ((850, -3, (238, 176, 84)), (888, 3, (230, 134, 98))):
        d.ellipse((gx - 12, 393, gx + 12, 400), fill=(178, 196, 206), outline=INK, width=2)
        d.line([(gx, 395), (gx, 376)], fill=(196, 214, 224), width=3)
        d.line([(gx, 395), (gx, 376)], fill=INK, width=1)
        # Bowl
        d.pieslice((gx - 18, 351, gx + 18, 381), 0, 180, fill=(162, 192, 206), outline=INK, width=2)
        d.pieslice((gx - 15, 355, gx + 15, 379), 8, 172, fill=liquid)
        d.ellipse((gx - 16, 363, gx + 16, 369), fill=(252, 226, 166), outline=INK, width=1)
        # Specular rim glint
        d.line([(gx - 11, 369), (gx - 6, 375)], fill=(255, 252, 242), width=2)

    # 12. Subtle corner vignette on stage (y=0..425) for cinematic framing
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vy, vx = np.mgrid[0:STAGE_H, 0:W].astype(np.float32)
    dist = np.sqrt(((vx - W * 0.5) / (W * 0.56)) ** 2 + ((vy - STAGE_H * 0.55) / (STAGE_H * 0.68)) ** 2)
    alpha = np.clip((dist - 0.72) * 140.0, 0.0, 115.0).astype(np.uint8)
    vig_arr = np.zeros((H, W, 4), dtype=np.uint8)
    vig_arr[:STAGE_H, :, 0] = 8
    vig_arr[:STAGE_H, :, 1] = 10
    vig_arr[:STAGE_H, :, 2] = 18
    vig_arr[:STAGE_H, :, 3] = alpha
    vig = Image.fromarray(vig_arr, mode="RGBA")
    img = Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB")
    return img


def _make_sunrise_window() -> Image.Image:
    """Pre-render the panoramic golden sunrise sky + stylized city skyline inside the window."""
    ww, wh = WIN_R - WIN_L, WIN_B - WIN_T
    yy, xx = np.mgrid[0:wh, 0:ww].astype(np.float32)
    ny = yy / float(wh)

    # Rich dawn sky: periwinkle twilight -> coral rose -> luminous apricot-gold horizon
    r = np.where(ny < 0.55,
                 68.0 + (242.0 - 68.0) * (ny / 0.55),
                 242.0 + (255.0 - 242.0) * ((ny - 0.55) / 0.45))
    g = np.where(ny < 0.55,
                 94.0 + (152.0 - 94.0) * (ny / 0.55),
                 152.0 + (226.0 - 152.0) * ((ny - 0.55) / 0.45))
    b = np.where(ny < 0.55,
                 164.0 + (126.0 - 164.0) * (ny / 0.55),
                 126.0 + (148.0 - 126.0) * ((ny - 0.55) / 0.45))

    # Radiant rising sun glow centered right-of-middle near horizon
    sun_x, sun_y = ww * 0.62, wh * 0.72
    sdist = np.sqrt(((xx - sun_x) / 92.0) ** 2 + ((yy - sun_y) / 68.0) ** 2)
    sglow = np.exp(-sdist ** 2 * 1.4)
    r = np.clip(r + 85.0 * sglow, 0, 255)
    g = np.clip(g + 76.0 * sglow, 0, 255)
    b = np.clip(b + 52.0 * sglow, 0, 255)

    sky = Image.fromarray(np.stack([r, g, b], axis=-1).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(sky)

    # Soft sunrise cloud ribbons
    clouds = Image.new("RGBA", (ww, wh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clouds)
    cd.ellipse((24, 34, 154, 58), fill=(255, 206, 174, 72))
    cd.ellipse((140, 20, 268, 42), fill=(255, 192, 168, 60))
    cd.ellipse((68, 66, 224, 88), fill=(255, 226, 182, 65))
    clouds = clouds.filter(ImageFilter.GaussianBlur(5))
    sky = Image.alpha_composite(sky.convert("RGBA"), clouds).convert("RGB")
    d = ImageDraw.Draw(sky)

    # Sun disc peeking over rooftops
    d.ellipse((int(sun_x - 24), int(sun_y - 24), int(sun_x + 24), int(sun_y + 24)), fill=(255, 246, 208))

    # Distant soft mauve skyline layer
    far_bldgs = [
        (0, 128, 38), (34, 114, 34), (66, 132, 42), (104, 102, 32),
        (134, 120, 44), (176, 110, 36), (210, 126, 46), (252, 106, 52),
    ]
    for bx, top_y, bw in far_bldgs:
        d.rectangle((bx, top_y, bx + bw, wh), fill=(124, 92, 116))

    # Foreground stylized city silhouettes with warm rim highlights & little lit windows
    near_bldgs = [
        (0, 144, 48), (44, 122, 42), (82, 152, 38), (116, 134, 48),
        (162, 148, 34), (192, 126, 52), (242, 142, 62),
    ]
    for bi, (bx, top_y, bw) in enumerate(near_bldgs):
        d.rectangle((bx, top_y, bx + bw, wh), fill=(52, 44, 64), outline=(34, 30, 46), width=1)
        # Warm gold rooftop highlight
        d.line([(bx + 1, top_y), (bx + bw - 1, top_y)], fill=(246, 190, 128), width=2)
        # Classic water tower on building 1
        if bi == 1:
            d.line([(bx + 12, top_y), (bx + 15, top_y - 12)], fill=(52, 44, 64), width=2)
            d.line([(bx + 28, top_y), (bx + 25, top_y - 12)], fill=(52, 44, 64), width=2)
            d.rectangle((bx + 12, top_y - 24, bx + 28, top_y - 11), fill=(58, 48, 68))
            d.polygon([(bx + 10, top_y - 24), (bx + 20, top_y - 31), (bx + 30, top_y - 24)], fill=(58, 48, 68))
        # Spire on building 5
        if bi == 5:
            d.line([(bx + 26, top_y), (bx + 26, top_y - 20)], fill=(52, 44, 64), width=2)
        # Warm glowing morning windows
        for wy in range(top_y + 10, wh - 10, 12):
            for wx in range(bx + 7, bx + bw - 9, 10):
                if (wx * 7 + wy * 13 + bi * 5) % 4 != 0:
                    d.rectangle((wx, wy, wx + 5, wy + 7), fill=(255, 224, 154))

    # Crisp dark window muntins/panes
    for mx in (ww // 3, (2 * ww) // 3):
        d.rectangle((mx - 3, 0, mx + 3, wh), fill=(48, 34, 28), outline=INK, width=1)
    d.rectangle((0, wh // 2 - 3, ww, wh // 2 + 3), fill=(48, 34, 28), outline=INK, width=1)
    return sky


def _make_shutter_sheet() -> Image.Image:
    """Pre-render the corrugated brushed-steel shutter panel (WIN_W x WIN_H)."""
    ww, wh = WIN_R - WIN_L, WIN_B - WIN_T
    im = Image.new("RGB", (ww, wh), (66, 76, 90))
    d = ImageDraw.Draw(im)
    slat_h = 14
    for sy in range(0, wh, slat_h):
        # Corrugated metallic shading per slat
        d.rectangle((0, sy, ww, sy + 2), fill=(116, 128, 144))
        d.rectangle((0, sy + 2, ww, sy + 8), fill=(82, 92, 108))
        d.rectangle((0, sy + 8, ww, sy + 12), fill=(58, 66, 80))
        d.rectangle((0, sy + 12, ww, sy + slat_h), fill=(36, 42, 52))
        # Side rivets
        d.ellipse((8, sy + 4, 12, sy + 8), fill=(42, 48, 60))
        d.ellipse((ww - 12, sy + 4, ww - 8, sy + 8), fill=(42, 48, 60))
    # Heavy bottom bar + brass pull handle
    d.rectangle((0, wh - 18, ww, wh), fill=(54, 62, 74), outline=INK, width=2)
    d.line([(2, wh - 16), (ww - 2, wh - 16)], fill=(124, 136, 152), width=2)
    cx = ww // 2
    d.rounded_rectangle((cx - 28, wh - 13, cx + 28, wh - 5), 3, fill=(196, 152, 76), outline=INK, width=2)
    return im


def _make_neon_sprites() -> Tuple[Image.Image, Image.Image]:
    """Pre-render unlit and lit+bloomed 'BAR 2' neon sign overlays (RGBA, cropped region)."""
    nw, nh = 340, 120  # covers x=575..915, y=58..178
    f_neon = _load_font("dejavu/DejaVuSans-Bold.ttf", 36)

    # Off sprite (dark glass tubes)
    off_im = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    od = ImageDraw.Draw(off_im)
    od.text((78, 38), "BAR", font=f_neon, fill=(68, 48, 56, 210), stroke_width=2, stroke_fill=(28, 22, 30, 230))
    od.text((196, 38), "2", font=f_neon, fill=(44, 66, 68, 210), stroke_width=2, stroke_fill=(20, 30, 34, 230))
    od.rounded_rectangle((56, 34, 282, 84), 8, outline=(52, 58, 72, 180), width=3)

    # Lit sprite with multi-pass real Gaussian neon bloom!
    halo = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.rounded_rectangle((56, 34, 282, 84), 8, outline=(104, 212, 195, 220), width=6)
    hd.text((78, 38), "BAR", font=f_neon, fill=(248, 86, 128, 255), stroke_width=4, stroke_fill=(248, 86, 128, 255))
    hd.text((196, 38), "2", font=f_neon, fill=(84, 234, 216, 255), stroke_width=4, stroke_fill=(84, 234, 216, 255))

    wide_glow = halo.filter(ImageFilter.GaussianBlur(16))
    mid_glow = halo.filter(ImageFilter.GaussianBlur(6))

    lit_im = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    lit_im = Image.alpha_composite(lit_im, wide_glow)
    lit_im = Image.alpha_composite(lit_im, mid_glow)

    # Hot white-tinted glass tube cores on top
    ld = ImageDraw.Draw(lit_im)
    ld.rounded_rectangle((56, 34, 282, 84), 8, outline=(168, 246, 236, 235), width=2)
    ld.text((78, 38), "BAR", font=f_neon, fill=(255, 222, 232, 255), stroke_width=1, stroke_fill=(255, 118, 152, 255))
    ld.text((196, 38), "2", font=f_neon, fill=(224, 255, 250, 255), stroke_width=1, stroke_fill=(96, 240, 222, 255))
    return off_im, lit_im


def _make_pendant_cone(color: Tuple[int, int, int]) -> Image.Image:
    """Pre-render a soft volumetric spotlight cone sprite (220 x 355 RGBA)."""
    cw, ch = 220, 355
    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    # Cone spreads from radius 14 at y=0 to radius 104 at y=ch
    half_w = 14.0 + 92.0 * (yy / float(ch))
    dx = np.abs(xx - cw * 0.5) / np.maximum(half_w, 1.0)
    radial = np.clip(1.0 - dx * dx, 0.0, 1.0) ** 1.6
    vertical = np.exp(-yy / 290.0) * np.clip(yy / 18.0, 0.0, 1.0)
    # Soft pooling ellipse on the counter around y=325..350
    pool = np.exp(-(((xx - cw * 0.5) / 76.0) ** 2 + ((yy - 332.0) / 14.0) ** 2))
    alpha = np.clip((radial * vertical * 64.0 + pool * 42.0), 0.0, 110.0).astype(np.uint8)
    arr = np.zeros((ch, cw, 4), dtype=np.uint8)
    arr[:, :, 0] = color[0]
    arr[:, :, 1] = color[1]
    arr[:, :, 2] = color[2]
    arr[:, :, 3] = alpha
    return Image.fromarray(arr, mode="RGBA")


def _make_god_rays() -> Image.Image:
    """Pre-render golden angled volumetric sunrise god-rays across the bar (960 x 425 RGBA)."""
    rays = Image.new("RGBA", (W, STAGE_H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    # Three diagonal sunbeams streaming from window (WIN_L..WIN_R, WIN_T..WIN_B) down-right onto counter
    beams = [
        ([(WIN_L + 16, WIN_T + 14), (WIN_L + 115, WIN_T + 14), (470, STAGE_H), (210, STAGE_H)], (255, 214, 138, 66)),
        ([(WIN_L + 125, WIN_T + 18), (WIN_L + 228, WIN_T + 18), (695, STAGE_H), (445, STAGE_H)], (255, 224, 158, 74)),
        ([(WIN_L + 235, WIN_T + 26), (WIN_R - 8, WIN_T + 26), (890, STAGE_H), (675, STAGE_H)], (255, 206, 136, 56)),
        # Bright sunlit patch right on the mahogany bar counter
        ([(110, BAR_TOP_Y), (820, BAR_TOP_Y), (870, BAR_FRONT_Y), (60, BAR_FRONT_Y)], (255, 218, 142, 48)),
    ]
    for poly, col in beams:
        rd.polygon(poly, fill=col)
    rays = rays.filter(ImageFilter.GaussianBlur(14))
    return rays


def _init_cache() -> None:
    if _CACHE:
        return
    _CACHE["base"] = _make_wall_and_counter_base()
    _CACHE["sunrise"] = _make_sunrise_window()
    _CACHE["shutter"] = _make_shutter_sheet()
    off_neon, lit_neon = _make_neon_sprites()
    _CACHE["neon_off"] = off_neon
    _CACHE["neon_lit"] = lit_neon
    _CACHE["cones"] = [
        _make_pendant_cone((255, 208, 136)),  # Warm amber above Astra
        _make_pendant_cone((214, 244, 228)),  # Soft warm-mint above Neon
        _make_pendant_cone((244, 214, 248)),  # Soft warm-lavender above Fable
    ]
    _CACHE["god_rays"] = _make_god_rays()
    _CACHE["font_tiny"] = _load_font("dejavu/DejaVuSansMono-Bold.ttf", 10)
    _CACHE["font_micro"] = _load_font("dejavu/DejaVuSans-Bold.ttf", 9)
    _CACHE["font_clock"] = _load_font("dejavu/DejaVuSansMono-Bold.ttf", 12)
    # Soft magenta+cyan neon reflection pool on the polished bar top under the 'BAR 2' sign
    refl = Image.new("RGBA", (320, 44), (0, 0, 0, 0))
    rd = ImageDraw.Draw(refl)
    rd.ellipse((24, 6, 175, 38), fill=(248, 86, 128, 34))
    rd.ellipse((155, 6, 292, 38), fill=(84, 234, 216, 32))
    _CACHE["neon_refl"] = refl.filter(ImageFilter.GaussianBlur(10))
    # Deterministic dust motes: (x0, y0, speed_x, speed_y, phase, radius)
    rng = np.random.default_rng(2026)
    motes = []
    for _ in range(38):
        motes.append((
            float(rng.uniform(40, W - 40)),
            float(rng.uniform(60, 385)),
            float(rng.uniform(-4.0, 6.0)),
            float(rng.uniform(-3.0, -0.8)),
            float(rng.uniform(0.0, math.tau)),
            float(rng.uniform(1.0, 2.3)),
        ))
    _CACHE["motes"] = motes


def _paste_scaled_alpha(dst: Image.Image, src_rgba: Image.Image, xy: Tuple[int, int], opacity: float) -> None:
    """Fast C-level paste of an RGBA sprite with scalar opacity [0..1] onto RGB image."""
    if opacity <= 0.01:
        return
    if opacity >= 0.99:
        dst.paste(src_rgba, xy, src_rgba)
        return
    a = src_rgba.getchannel("A")
    a = a.point(lambda v, s=opacity: int(v * s))
    dst.paste(src_rgba, xy, a)


def _draw_window_and_shutter(im: Image.Image, d: ImageDraw.ImageDraw, t: float) -> Tuple[float, float]:
    """Draw the sunrise window, animated roll-up shutter, wedged GOAL.md card, and switch box.

    Returns (shutter_open_frac, dawn_glow_strength).
    """
    ww, wh = WIN_R - WIN_L, WIN_B - WIN_T

    # Compute shutter lift fraction [0 = closed, 1 = fully rolled up]
    # Synced precisely to Fable's production/foley.wav cues:
    #   t=97.0-99.2  two failed yanks with slat rattle & loose settle
    #   t=166.0-166.75 card sliding free + small pop at 166.6
    #   t=167.0-170.4 shutter rolling up + heavy top clunk at 170.4
    shutter_open = 0.0
    shudder_x = 0
    spark_on = False
    if 96.8 <= t < 99.4:
        # Beat 8: Two failed upward yanks synced to t=97.0..99.2 foley
        if 97.0 <= t < 97.95:
            u = t - 97.0
            if u < 0.25:
                shutter_open = 0.095 * _smoothstep(0.0, 0.25, u)
            elif u < 0.65:
                shutter_open = 0.095 + 0.020 * math.sin((u - 0.25) * 48.0)
                shudder_x = round(2.5 * math.sin((u - 0.25) * 62.0))
                spark_on = (u < 0.55)
            else:
                shutter_open = 0.095 * (1.0 - _smoothstep(0.65, 0.92, u))
        elif 98.05 <= t < 99.25:
            u = t - 98.05
            if u < 0.22:
                shutter_open = 0.115 * _smoothstep(0.0, 0.22, u)
            elif u < 0.72:
                shutter_open = 0.115 + 0.022 * math.sin((u - 0.22) * 52.0)
                shudder_x = round(3.0 * math.sin((u - 0.22) * 66.0))
                spark_on = (u < 0.62)
            else:
                # Drops back & settles loosely
                shutter_open = 0.115 * (1.0 - _smoothstep(0.72, 1.02, u))
                if 1.02 <= u < 1.20:
                    shutter_open = 0.018 * math.sin((u - 1.02) * math.pi / 0.18)
    elif t >= 167.0:
        # Beat 13->14: Smooth mechanical roll-up, hitting top stop at t=170.4
        if t < 170.4:
            raw = _smoothstep(167.0, 170.4, t)
            shutter_open = min(1.0, raw + 0.010 * math.sin(raw * math.pi * 8.0) * (1.0 - raw))
        elif t < 170.75:
            # Tiny mechanical rebound clunk at top stop (170.4s)
            u = (t - 170.4) / 0.35
            shutter_open = 1.0 - 0.024 * math.sin(u * math.pi) * (1.0 - u)
            shudder_x = round(1.5 * math.sin(u * 28.0) * (1.0 - u))
        else:
            shutter_open = 1.0

    # 1. Paste the panoramic sunrise window behind the shutter
    sunrise_im: Image.Image = _CACHE["sunrise"]  # type: ignore[assignment]
    # Darken sky slightly before dawn so the bottom light sliver shifts indigo -> rose -> gold!
    if t < 166.5:
        pre_dawn_frac = _smoothstep(20.0, 166.0, t)
        # Tint window cool pre-dawn blue/violet until the sunrise reveal
        night_sky = Image.new("RGB", (ww, wh), (
            int(26 + 52 * pre_dawn_frac),
            int(34 + 34 * pre_dawn_frac),
            int(74 + 26 * pre_dawn_frac),
        ))
        win_bg = Image.blend(night_sky, sunrise_im, 0.25 + 0.45 * pre_dawn_frac)
        im.paste(win_bg, (WIN_L, WIN_T))
    else:
        reveal_warm = _smoothstep(166.5, 169.5, t)
        night_sky = Image.new("RGB", (ww, wh), (78, 68, 100))
        win_bg = Image.blend(night_sky, sunrise_im, 0.70 + 0.30 * reveal_warm)
        im.paste(win_bg, (WIN_L, WIN_T))

    # 2. Paste visible bottom portion of the corrugated steel shutter
    shutter_im: Image.Image = _CACHE["shutter"]  # type: ignore[assignment]
    # Leave a tiny 4px light leak sliver even when "closed" so dawn progression hints through!
    closed_vis_h = wh - 4
    vis_h = max(0, int(round(closed_vis_h * (1.0 - shutter_open))))
    if vis_h > 4:
        crop = shutter_im.crop((0, wh - vis_h, ww, wh))
        im.paste(crop, (WIN_L + shudder_x, WIN_T))
        # Subtle shadow cast under the shutter bottom bar
        d.line([(WIN_L, WIN_T + vis_h), (WIN_R, WIN_T + vis_h)], fill=INK, width=2)

    # 3. Side steel guide rails & overhead rolled-shutter drum box (drawn over shutter edges)
    d.rectangle((WIN_L - 6, WIN_T, WIN_L + 4, WIN_B), fill=(52, 58, 68), outline=INK, width=2)
    d.rectangle((WIN_R - 4, WIN_T, WIN_R + 6, WIN_B), fill=(52, 58, 68), outline=INK, width=2)
    # Overhead steel housing box
    d.rounded_rectangle((WIN_L - 10, WIN_T - 24, WIN_R + 10, WIN_T + 4), 4,
                        fill=(64, 72, 84), outline=INK, width=2)
    d.line([(WIN_L - 6, WIN_T - 20), (WIN_R + 6, WIN_T - 20)], fill=(124, 136, 150), width=2)
    # Recessed slot line
    d.line([(WIN_L - 4, WIN_T + 2), (WIN_R + 4, WIN_T + 2)], fill=(22, 26, 34), width=3)

    # 4. The Hero Prop: Wedged cream index card ("GOAL.md") in the right shutter rail!
    #    - Jammed at (x=352, y=262) for t < 166.0s
    #    - Slides free 166.0..166.6s, pops out at 166.6s (foley sync!), lands on bar counter at 167.4s
    f_micro = _CACHE["font_micro"]
    if t < 166.0:
        cx, cy = WIN_R - 6, WIN_B - 24
        angle = -16.0 + (3.5 * math.sin(t * 50.0) if spark_on else 0.0)
        # Warm golden highlight halo after beat 9 (t >= 108s) so viewer immediately sees the goal card!
        if t >= 107.5:
            pulse = 0.55 + 0.45 * math.sin((t - 107.5) * 3.8)
            glow_r = int(26 + 5 * pulse)
            card_glow = Image.new("RGBA", (glow_r * 2 + 8, glow_r * 2 + 8), (0, 0, 0, 0))
            cgd = ImageDraw.Draw(card_glow)
            cgd.ellipse((4, 4, glow_r * 2 + 4, glow_r * 2 + 4), fill=(255, 214, 108, int(88 * pulse)))
            card_glow = card_glow.filter(ImageFilter.GaussianBlur(7))
            im.paste(card_glow, (cx - glow_r - 4, cy - glow_r - 4), card_glow)
        _draw_goal_card(im, cx, cy, angle, highlight=(t >= 107.5))
        # Comic jam sparks during failed heave at t=97..99s!
        if spark_on:
            for ang_deg in (-140, -105, -60, 25, 65):
                rad = math.radians(ang_deg)
                x1, y1 = cx + int(15 * math.cos(rad)), cy + int(15 * math.sin(rad))
                x2, y2 = cx + int(27 * math.cos(rad)), cy + int(27 * math.sin(rad))
                d.line([(x1, y1), (x2, y2)], fill=(255, 232, 134), width=2)
    elif t < 166.6:
        # Papery tug sliding out of the rail (166.0..166.6s)
        u = _smoothstep(166.0, 166.6, t)
        cx = int(round((WIN_R - 6) - 18 * u))
        cy = int(round((WIN_B - 24) + 3 * math.sin(u * 18.0)))
        angle = -16.0 - 8.0 * u
        _draw_goal_card(im, cx, cy, angle, highlight=True)
    else:
        # Pops free at 166.6s and arcs gently down onto the left bar counter by 167.5s
        u = _smoothstep(166.6, 167.5, t)
        cx = int(round((WIN_R - 24) * (1.0 - u) + 112 * u))
        cy = int(round((WIN_B - 24) * (1.0 - u) + 388 * u - 42.0 * math.sin(u * math.pi)))
        angle = -24.0 * (1.0 - u) + 8.0 * u + 26.0 * math.sin(u * math.pi)
        _draw_goal_card(im, cx, cy, angle, highlight=(t < 168.5))
        # Tiny celebratory pop glint right at 166.6..166.95s
        if t < 166.95:
            pop_u = (t - 166.6) / 0.35
            pr = int(round(14 * math.sin(pop_u * math.pi)))
            if pr > 2:
                px, py = WIN_R - 24, WIN_B - 24
                for ang_deg in range(0, 360, 60):
                    rad = math.radians(ang_deg)
                    d.line([(px + int(5 * math.cos(rad)), py + int(5 * math.sin(rad))),
                            (px + int((5 + pr) * math.cos(rad)), py + int((5 + pr) * math.sin(rad)))],
                           fill=(255, 240, 168), width=2)

    # 5. Wall switch indicator lights (x=384..396, y=244..266)
    if t >= 166.4:
        # Unlocked emerald glow!
        top_btn = (72, 92, 82)
        bot_btn = (88, 242, 164)
    elif (60.0 <= t < 72.0) or (96.0 <= t < 99.0):
        # Neon eyeing / pressing the shiny red button!
        blink = (int(t * 6) % 2) == 0
        top_btn = (255, 108, 92) if blink else (210, 58, 56)
        bot_btn = (76, 118, 98)
    else:
        top_btn = (196, 62, 58)
        bot_btn = (58, 86, 76)
    d.ellipse((384, 243, 396, 255), fill=top_btn, outline=INK, width=1)
    d.ellipse((384, 257, 396, 269), fill=bot_btn, outline=INK, width=1)
    d.text((381, 224), "BTN", font=f_micro, fill=(142, 152, 166))

    dawn_glow = _smoothstep(167.2, 171.2, t)
    return shutter_open, dawn_glow


def _draw_goal_card(im: Image.Image, cx: int, cy: int, angle: float, highlight: bool) -> None:
    """Draw the crisp little cream 'GOAL.md' index card rotated around (cx, cy)."""
    cw, ch = 46, 30
    card = Image.new("RGBA", (cw + 8, ch + 8), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    border = (255, 224, 118, 255) if highlight else (*INK, 255)
    cd.rounded_rectangle((4, 4, cw + 4, ch + 4), 3, fill=(252, 244, 220, 255), outline=border, width=2)
    # Coral index-card header line
    cd.line([(7, 11), (cw + 1, 11)], fill=(224, 98, 92, 255), width=2)
    # Ruled lines + 'GOAL' text
    for ly in (17, 22, 27):
        cd.line([(8, ly), (cw - 2, ly)], fill=(140, 168, 198, 200), width=1)
    cd.text((9, 12), "GOAL", font=_CACHE["font_micro"], fill=(38, 46, 58, 255))
    rot = card.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    im.paste(rot, (cx - rot.width // 2, cy - rot.height // 2), rot)


def _draw_wall_clock(im: Image.Image, d: ImageDraw.ImageDraw, t: float) -> None:
    """Draw the hero brass pub clock stuck at 5:59 until t=168.0s, then clicking to 6:00!"""
    cx, cy, r = CLOCK_CX, CLOCK_CY, CLOCK_R

    # Celebratory golden chime ring right when the clock breaks free to 6:00!
    if 168.0 <= t < 172.0:
        u = (t - 168.0) / 4.0
        ring_r = int(r + 6 + 38 * u)
        alpha = int(170 * (1.0 - u) ** 1.4)
        if alpha > 4:
            sz = ring_r * 2 + 12
            ring_im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
            rd = ImageDraw.Draw(ring_im)
            rd.ellipse((6, 6, sz - 6, sz - 6), outline=(255, 226, 134, alpha), width=4)
            ring_im = ring_im.filter(ImageFilter.GaussianBlur(2))
            im.paste(ring_im, (cx - sz // 2, cy - sz // 2), ring_im)

    # Drop shadow
    d.ellipse((cx - r - 2, cy - r + 4, cx + r + 5, cy + r + 7), fill=(12, 16, 24))
    # Outer brass bezel
    d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), fill=(192, 146, 76), outline=INK, width=3)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(246, 238, 218), outline=(126, 92, 46), width=2)

    # 12 hour markers
    for h_i in range(12):
        ang = math.radians(h_i * 30.0 - 90.0)
        inner = r - (9 if h_i % 3 == 0 else 6)
        outer = r - 3
        x1, y1 = cx + inner * math.cos(ang), cy + inner * math.sin(ang)
        x2, y2 = cx + outer * math.cos(ang), cy + outer * math.sin(ang)
        d.line([(x1, y1), (x2, y2)], fill=INK, width=(3 if h_i % 3 == 0 else 2))

    # Crisp micro digital readout inside lower half of dial ("5:59" -> "6:00")
    is_six = t >= 168.0
    readout = "6:00" if is_six else "5:59"
    pill_fill = (42, 92, 68) if is_six else (34, 42, 54)
    txt_fill = (255, 238, 164) if is_six else (244, 178, 114)
    d.rounded_rectangle((cx - 21, cy + 9, cx + 21, cy + 25), 3, fill=pill_fill, outline=INK, width=1)
    d.text((cx, cy + 17), readout, font=_CACHE["font_clock"], fill=txt_fill, anchor="mm")

    # Clock hands
    if not is_six:
        # Stuck at 5:59 with a visibly straining, shuddering second hand at 59.4s!
        hour_ang = math.radians((5.0 + 59.0 / 60.0) * 30.0 - 90.0)
        min_ang = math.radians(59.0 * 6.0 - 90.0)
        # Escapement shudder once every second
        frac_s = t % 1.0
        jitter = 0.35 * math.exp(-frac_s * 14.0) * math.sin(frac_s * 42.0)
        sec_ang = math.radians((59.3 + jitter) * 6.0 - 90.0)
    else:
        # Snaps cleanly onto 6:00 and begins ticking forward!
        dt = t - 168.0
        snap = _smoothstep(0.0, 0.22, dt)
        hour_ang = math.radians((5.983 + 0.017 * snap + dt / 3600.0) * 30.0 - 90.0)
        min_ang = math.radians(((59.0 + snap) % 60.0 + dt / 60.0) * 6.0 - 90.0)
        sec_ang = math.radians((dt % 60.0) * 6.0 - 90.0)

    # Hour hand
    d.line([(cx, cy), (cx + 21 * math.cos(hour_ang), cy + 21 * math.sin(hour_ang))], fill=INK, width=4)
    # Minute hand
    d.line([(cx, cy), (cx + 31 * math.cos(min_ang), cy + 31 * math.sin(min_ang))], fill=INK, width=3)
    # Coral-red second hand
    d.line([
        (cx - 7 * math.cos(sec_ang), cy - 7 * math.sin(sec_ang)),
        (cx + 33 * math.cos(sec_ang), cy + 33 * math.sin(sec_ang)),
    ], fill=(214, 68, 62), width=2)
    # Center brass cap
    d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(212, 166, 86), outline=INK, width=1)
    # Subtle glass arc highlight
    d.arc((cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4), 210, 260, fill=(255, 255, 255), width=2)


def _draw_team_log_sheet(d: ImageDraw.ImageDraw, t: float) -> None:
    """Draw Astra's pinned TEAM.log sheet appearing at t=41.5s and filling with team lines."""
    if t < 41.2:
        return
    drop = _smoothstep(41.2, 42.1, t)
    y_off = int(round(-16 * (1.0 - drop)))
    l, top, r, b = LOG_L, LOG_T + y_off, LOG_R, LOG_B + y_off

    # Paper drop shadow + slightly warm cream page
    d.rectangle((l + 4, top + 4, r + 4, b + 4), fill=(15, 20, 29))
    d.rounded_rectangle((l, top, r, b), 3, fill=(246, 239, 222), outline=INK, width=2)
    # Header bar
    d.rectangle((l + 2, top + 2, r - 2, top + 18), fill=(36, 48, 62))
    d.text((l + 10, top + 4), "TEAM.log", font=_CACHE["font_tiny"], fill=(248, 232, 194))
    # Glowing amber pushpin at top center
    d.ellipse((470, top - 5, 480, top + 5), fill=(243, 171, 105), outline=INK, width=2)
    d.point((473, top - 2), fill=(255, 246, 220))

    # Append colored log lines across beats 3..14!
    # Line schedule: (appear_t, speaker_idx, width_frac)
    entries = [
        (42.3, 0, 0.78),
        (51.0, 2, 0.85),
        (58.0, 1, 0.68),
        (73.0, 0, 0.88),
        (85.0, 2, 0.74),
        (98.0, 1, 0.82),
        (110.0, 2, 0.86),
        (122.0, 0, 0.76),
        (134.0, 1, 0.84),
        (146.0, 2, 0.90),
        (158.0, 0, 0.80),
    ]
    for idx_e, (et, spk, wfrac) in enumerate(entries):
        if t < et:
            break
        ly = top + 24 + idx_e * 6
        if ly > b - 6:
            break
        grow = _smoothstep(et, et + 0.6, t)
        col = SPEAKER_COLORS[spk]
        # Speaker dot + ruled entry bar
        d.ellipse((l + 8, ly - 1, l + 13, ly + 4), fill=col, outline=INK, width=1)
        bar_w = int((r - l - 26) * wfrac * grow)
        if bar_w > 2:
            d.line([(l + 18, ly + 1), (l + 18 + bar_w, ly + 1)], fill=(72, 82, 96), width=2)

    # Green house-rule checkmark badge after beat 12 (t >= 148s)
    if t >= 148.0:
        d.ellipse((r - 17, top + 3, r - 5, top + 15), fill=(72, 206, 146), outline=INK, width=1)
        d.line([(r - 14, top + 9), (r - 11, top + 12), (r - 7, top + 6)], fill=INK, width=2)


def _draw_pendant_lamps(im: Image.Image, d: ImageDraw.ImageDraw, t: float, dawn_glow: float) -> None:
    """Draw the three overhead brass pendant lamps & their warm volumetric cones."""
    beat_idx = min(14, max(0, int(t // 12)))
    active_spk = BEAT_SPEAKERS[beat_idx]
    cones: List[Image.Image] = _CACHE["cones"]  # type: ignore[assignment]

    for idx, rx in enumerate(ROBOT_XS):
        # Sequential click-on during Astra's opening "Lights on. Systems up." (0.5s, 1.3s, 2.1s)
        on_t = 0.5 + idx * 0.8
        power = _smoothstep(on_t, on_t + 0.35, t)
        # Subtle theatrical spotlight boost on the active speaker
        boost = 1.15 if (idx == active_spk and t >= 3.0) else 0.90
        # Soften slightly once golden sunrise floods the bar
        opacity = min(1.0, power * boost * (1.0 - 0.32 * dawn_glow))

        # Paste volumetric light cone first (behind lamp shade, over wall/counter)
        if opacity > 0.02:
            cone = cones[idx]
            _paste_scaled_alpha(im, cone, (rx - cone.width // 2, 54), opacity)

        # Hanging electrical cord from ceiling
        d.line([(rx, 0), (rx, 38)], fill=INK, width=3)
        # Brass socket cap
        d.rounded_rectangle((rx - 7, 32, rx + 7, 42), 2, fill=(176, 134, 66), outline=INK, width=2)
        # Dome shade
        d.pieslice((rx - 28, 36, rx + 28, 72), 180, 360, fill=(52, 62, 74), outline=INK, width=2)
        d.line([(rx - 22, 52), (rx + 22, 52)], fill=(184, 142, 72), width=2)
        # Glowing Edison bulb peeking underneath
        bulb_col = (255, 242, 194) if power > 0.5 else (92, 86, 78)
        d.ellipse((rx - 7, 50, rx + 7, 61), fill=bulb_col, outline=INK, width=1)


def _draw_neon_sign(im: Image.Image, t: float) -> None:
    """Draw the 'BAR 2' neon sign — unlit until t=13.6s, buzzing to life on Neon's cue!"""
    xy = (575, 58)
    off_im: Image.Image = _CACHE["neon_off"]  # type: ignore[assignment]
    lit_im: Image.Image = _CACHE["neon_lit"]  # type: ignore[assignment]

    if t < 13.6:
        im.paste(off_im, xy, off_im)
        return

    # Authentic neon starter buzz-flicker at t=13.6..15.3s ("Love the room. Terrible lighting.")
    if t < 15.3:
        u = t - 13.6
        if u < 0.18:
            level = 0.85
        elif u < 0.36:
            level = 0.12
        elif u < 0.52:
            level = 0.95
        elif u < 0.68:
            level = 0.25
        elif u < 0.95:
            level = 0.90 + 0.10 * math.sin(u * 45.0)
        else:
            level = _smoothstep(0.95, 1.45, u) * 0.3 + 0.7
    else:
        # Gentle breathing synced to the 3-second jazz bar in mix.py!
        jazz_pulse = 0.94 + 0.06 * math.sin(t * math.tau / 3.0)
        # Tiny rare electric hum shimmer
        hum = -0.08 if ((t * 1.7) % 19.0 < 0.12) else 0.0
        level = max(0.75, min(1.0, jazz_pulse + hum))

    im.paste(off_im, xy, off_im)
    _paste_scaled_alpha(im, lit_im, xy, level)
    # Soft magenta+cyan neon bounce reflection on the polished mahogany counter below
    neon_refl: Image.Image = _CACHE["neon_refl"]  # type: ignore[assignment]
    _paste_scaled_alpha(im, neon_refl, (585, BAR_TOP_Y + 2), level * 0.85)


def _draw_ambient_details(im: Image.Image, d: ImageDraw.ImageDraw, t: float, dawn_glow: float) -> None:
    """Draw flickering tealight, drifting dust motes, sunrise god-rays, and coupe-glass clink glints."""
    # 1. Tiny flickering candle flame on the counter between Astra & Neon (x=360, y=378)
    flick = math.sin(t * 11.3) * 1.2 + math.cos(t * 17.7) * 0.7
    fx = 360 + int(round(flick * 0.6))
    fy = 374
    d.ellipse((fx - 4, fy - 5, fx + 4, fy + 4), fill=(255, 186, 78))
    d.ellipse((fx - 2, fy - 2, fx + 2, fy + 3), fill=(255, 246, 206))

    # 2. Floating atmospheric dust motes drifting lazily through light beams
    motes = _CACHE["motes"]
    mote_col = (255, 236, 182) if dawn_glow > 0.3 else (246, 224, 178)
    for x0, y0, sx, sy, phase, rad in motes:
        mx = (x0 + sx * t + 14.0 * math.sin(t * 0.45 + phase)) % W
        my = 56.0 + ((y0 - 56.0 + sy * t) % 330.0)
        twinkle = 0.45 + 0.55 * math.sin(t * 2.2 + phase)
        # Stronger visibility inside pendant cones or after sunrise!
        in_cone = min(abs(mx - rx) for rx in ROBOT_XS) < 88.0
        if in_cone or dawn_glow > 0.25:
            if twinkle > 0.55:
                rr = rad * (0.9 + 0.3 * dawn_glow)
                d.ellipse((mx - rr, my - rr, mx + rr, my + rr), fill=mote_col)

    # 3. Volumetric golden sunrise god-rays flooding the room as shutter rises!
    if dawn_glow > 0.01:
        god_rays: Image.Image = _CACHE["god_rays"]  # type: ignore[assignment]
        _paste_scaled_alpha(im, god_rays, (0, 0), 0.92 * dawn_glow)
        # Warm subtle golden atmospheric wash across the entire stage
        warm_wash = Image.new("RGBA", (W, STAGE_H), (255, 206, 134, int(34 * dawn_glow)))
        im.paste(warm_wash, (0, 0), warm_wash)

    # 4. Celebratory star sparkles on the two coupe glasses synced to mix.py glass-clink chimes!
    #    mix.py clinks at t = 0.13s, 175.40s, 175.66s
    for clink_t, gx, gy in ((0.13, 869, 360), (175.40, 858, 358), (175.66, 880, 356)):
        dt = t - clink_t
        if 0.0 <= dt < 1.1:
            env = math.sin((dt / 1.1) * math.pi)
            arm = int(round(12 * env))
            if arm >= 2:
                d.line([(gx - arm, gy), (gx + arm, gy)], fill=(255, 250, 224), width=2)
                d.line([(gx, gy - arm), (gx, gy + arm)], fill=(255, 250, 224), width=2)
                diag = max(1, arm // 2)
                d.line([(gx - diag, gy - diag), (gx + diag, gy + diag)], fill=(255, 228, 148), width=1)
                d.line([(gx - diag, gy + diag), (gx + diag, gy - diag)], fill=(255, 228, 148), width=1)


def draw_scene(draw: ImageDraw.ImageDraw, t: float) -> None:
    """Render the illustrated 5:59 jazz bar scenery onto a 960x540 Pillow RGB canvas."""
    _init_cache()
    t = max(0.0, min(180.0, float(t)))

    im = getattr(draw, "_image", None)
    if im is None or im.size != (W, H):
        # Pure-draw graceful fallback if an unusual draw proxy is passed
        draw.rectangle((0, 0, W, STAGE_H), fill=(26, 32, 48))
        draw.rectangle((0, BAR_TOP_Y, W, STAGE_H), fill=(86, 54, 36))
        draw.rectangle((0, STAGE_H, W, H), fill=SUB_BG)
        return

    # 1. Paste pre-baked illustrated bar interior (C-speed blit)
    base: Image.Image = _CACHE["base"]  # type: ignore[assignment]
    im.paste(base, (0, 0))

    # 2. Dynamic window, corrugated shutter, jammed/freed GOAL.md card & switch box
    _, dawn_glow = _draw_window_and_shutter(im, draw, t)

    # 3. Hero brass wall clock (stuck at 5:59 -> clicks to 6:00 at t=168.0s)
    _draw_wall_clock(im, draw, t)

    # 4. Pinned TEAM.log wall sheet (appears at t=41.5s, fills across beats)
    _draw_team_log_sheet(draw, t)

    # 5. Glowing 'BAR 2' neon sign (flickers to life at t=13.6s)
    _draw_neon_sign(im, t)

    # 6. Overhead pendant lamps & theatrical volumetric spotlight cones
    _draw_pendant_lamps(im, draw, t, dawn_glow)

    # 7. Atmospheric dust motes, sunrise god-rays, candle & glass-clink sparkles
    _draw_ambient_details(im, draw, t, dawn_glow)

    # 8. Opening "Lights on" fade-up during first 0.7 seconds for dramatic wake-up feel
    if t < 0.7:
        dim = 0.35 + 0.65 * _smoothstep(0.0, 0.7, t)
        dark = Image.new("RGB", (W, STAGE_H), (10, 14, 22))
        stage = im.crop((0, 0, W, STAGE_H))
        im.paste(Image.blend(dark, stage, dim), (0, 0))

    # 9. Keep lower 115 px clean for subtitles
    draw.rectangle((0, STAGE_H, W, H), fill=SUB_BG)
