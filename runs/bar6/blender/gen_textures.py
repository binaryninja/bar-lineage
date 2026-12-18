#!/usr/bin/env python3
"""Generate crisp procedural 2D textures for MAKE A WISH (The Sundae Bar) using PIL + numpy."""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = "/d1/bar6/blender/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(candidates, size):
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


FONT_SERIF_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
]
FONT_SERIF_ITALIC = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf",
]
FONT_SANS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def add_paper_grain(img, strength=7.0, seed=42):
    rng = np.random.default_rng(seed)
    arr = np.array(img, dtype=np.float32)
    noise = rng.normal(0.0, strength, arr.shape[:2] + (1,))
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def make_chalkboard(filename, subtitle_line):
    """High-contrast coastal slate chalkboard (never pure black, >=18% luminance!)."""
    W, H = 1600, 1000
    # Coastal teal-slate chalkboard base (#2F4B54 -> #3A5963 soft gradient)
    yy, xx = np.mgrid[0:H, 0:W]
    rad = np.sqrt(((xx - W * 0.5) / (W * 0.65)) ** 2 + ((yy - H * 0.45) / (H * 0.65)) ** 2)
    t = np.clip(rad, 0.0, 1.0)
    r = (62 * (1 - t) + 46 * t)
    g = (96 * (1 - t) + 74 * t)
    b = (108 * (1 - t) + 84 * t)
    rng = np.random.default_rng(101)
    chalk_dust = rng.normal(0, 6.0, (H, W))
    # Horizontal eraser streaks
    streaks = np.sin(yy * 0.045) * 2.5 + np.sin(xx * 0.015 + yy * 0.02) * 3.0
    arr = np.stack([
        np.clip(r + chalk_dust + streaks, 40, 255),
        np.clip(g + chalk_dust + streaks, 55, 255),
        np.clip(b + chalk_dust + streaks, 65, 255),
    ], axis=-1).astype(np.uint8)
    img = Image.fromarray(arr)
    draw = ImageDraw.Draw(img)

    # Decorative seaside border with generous 10% safe margin
    pad = 78
    cream = (252, 245, 228)
    butter = (250, 218, 120)
    coral = (255, 132, 105)
    mint = (146, 228, 198)

    draw.rounded_rectangle([pad, pad, W - pad, H - pad], radius=24, outline=butter, width=7)
    draw.rounded_rectangle([pad + 18, pad + 18, W - pad - 18, H - pad - 18], radius=18, outline=cream, width=3)

    # Cute little chalk ice-cream stars / sparkles in corners
    for cx, cy in [(pad + 56, pad + 56), (W - pad - 56, pad + 56),
                   (pad + 56, H - pad - 56), (W - pad - 56, H - pad - 56)]:
        draw.line([(cx - 16, cy), (cx + 16, cy)], fill=butter, width=4)
        draw.line([(cx, cy - 16), (cx, cy + 16)], fill=butter, width=4)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=coral)

    # Top banner: THE SUNDAE BAR
    f_title = get_font(FONT_SERIF_BOLD, 118)
    f_tag = get_font(FONT_SANS_BOLD, 38)
    f_sub = get_font(FONT_SERIF_ITALIC, 66)

    tag_text = "★  PIER 6 SEASIDE KIOSK  ★"
    tb = draw.textbbox((0, 0), tag_text, font=f_tag)
    draw.text(((W - (tb[2] - tb[0])) // 2, 155), tag_text, font=f_tag, fill=mint)

    title_text = "THE SUNDAE BAR"
    bb = draw.textbbox((0, 0), title_text, font=f_title)
    tx = (W - (bb[2] - bb[0])) // 2
    draw.text((tx + 4, 244), title_text, font=f_title, fill=(32, 54, 62))
    draw.text((tx, 240), title_text, font=f_title, fill=butter)

    # Wavy chalk divider
    pts = []
    for x in range(240, W - 240, 12):
        y = int(420 + 9 * math.sin((x - 240) * 0.032))
        pts.append((x, y))
    draw.line(pts, fill=coral, width=6)

    # Main story line (word-wrapped if needed for huge legibility)
    lines = subtitle_line.split("\n")
    y_cursor = 505 if len(lines) == 2 else 555
    for ln in lines:
        lb = draw.textbbox((0, 0), ln, font=f_sub)
        lx = (W - (lb[2] - lb[0])) // 2
        draw.text((lx + 3, y_cursor + 3), ln, font=f_sub, fill=(32, 54, 62))
        draw.text((lx, y_cursor), ln, font=f_sub, fill=cream)
        y_cursor += 96

    # Tiny chalk cone doodle at bottom center
    cx, cy = W // 2, H - 155
    draw.polygon([(cx - 22, cy), (cx + 22, cy), (cx, cy + 44)], outline=butter, width=4)
    draw.ellipse([cx - 24, cy - 30, cx + 24, cy + 12], outline=coral, width=4)

    img = add_paper_grain(img, strength=4.0, seed=7)
    img.save(os.path.join(OUT_DIR, filename))


def make_fable_lemon_paper():
    """Mint (#7FD8B6) paper with crisp sunny lemon motifs for Fable's accordion pleats."""
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), (127, 216, 182))
    draw = ImageDraw.Draw(img)

    # Subtle vertical paper fiber stripes
    for x in range(0, W, 6):
        c = (122, 210, 176) if (x // 6) % 2 == 0 else (133, 222, 188)
        draw.line([(x, 0), (x, H)], fill=c, width=2)

    # Cheerful repeating miniature lemons + mint leaves
    lemon_yellow = (252, 224, 96)
    lemon_hi = (255, 242, 165)
    lemon_outline = (212, 172, 42)
    leaf_green = (72, 164, 118)

    rows, cols = 6, 6
    step_x, step_y = W // cols, H // rows
    for r in range(rows + 1):
        for c in range(cols + 1):
            cx = c * step_x + (step_x // 2 if r % 2 == 1 else 0)
            cy = r * step_y + 42
            # Leaf
            draw.ellipse([cx + 12, cy - 34, cx + 44, cy - 14], fill=leaf_green)
            # Lemon body
            draw.ellipse([cx - 26, cy - 18, cx + 26, cy + 18], fill=lemon_yellow, outline=lemon_outline, width=3)
            # Lemon tips
            draw.ellipse([cx - 32, cy - 6, cx - 20, cy + 6], fill=lemon_yellow)
            draw.ellipse([cx + 20, cy - 6, cx + 32, cy + 6], fill=lemon_yellow)
            # Highlight dot
            draw.ellipse([cx - 12, cy - 10, cx + 2, cy - 2], fill=lemon_hi)

    # Delicate butter-cream border band at top & bottom edge
    draw.rectangle([0, 0, W, 28], fill=(248, 236, 188))
    draw.rectangle([0, H - 28, W, H], fill=(248, 236, 188))

    img = add_paper_grain(img, strength=5.0, seed=12)
    img.save(os.path.join(OUT_DIR, "fable_lemon_paper.png"))


def make_neon_canopy_paper():
    """Vermilion (#FF4B2B) paper with bright fluorescent-coral printed scalloped trim."""
    W, H = 1024, 1024
    # UV layout: V=0 center tip -> V=1 outer edge (we'll map radial UVs cleanly)
    img = Image.new("RGB", (W, H), (255, 75, 43))
    draw = ImageDraw.Draw(img)

    # Radial paper grain & subtle warm sunburst stripes
    for x in range(0, W, 16):
        draw.line([(x, 0), (x, H)], fill=(246, 66, 36), width=3)

    # Delicate cream + fluorescent-coral decorative bands near outer edge (bottom V=0.80..1.0)
    coral_neon = (255, 118, 92)
    cream = (255, 240, 214)
    gold = (255, 206, 92)

    draw.rectangle([0, int(H * 0.78), W, int(H * 0.82)], fill=cream)
    draw.rectangle([0, int(H * 0.82), W, int(H * 0.94)], fill=coral_neon)
    draw.rectangle([0, int(H * 0.94), W, H], fill=gold)

    # Crisp geometric dots along the coral band
    for x in range(32, W, 64):
        draw.ellipse([x - 12, int(H * 0.855), x + 12, int(H * 0.905)], fill=cream)

    img = add_paper_grain(img, strength=5.0, seed=21)
    img.save(os.path.join(OUT_DIR, "neon_canopy_paper.png"))


def make_belt_stripes():
    """Clean seaside conveyor belt texture (warm linen & soft slate-blue chevrons/stripes)."""
    W, H = 1024, 512
    img = Image.new("RGB", (W, H), (232, 224, 210))
    draw = ImageDraw.Draw(img)

    stripe_w = 64
    for i in range(0, W, stripe_w * 2):
        draw.rectangle([i, 0, i + stripe_w, H], fill=(196, 212, 220))
        # Subtle stitched edge groove
        draw.line([(i, 0), (i, H)], fill=(168, 184, 194), width=3)

    # Top and bottom rubber belt rails
    draw.rectangle([0, 0, W, 28], fill=(150, 166, 178))
    draw.rectangle([0, H - 28, W, H], fill=(150, 166, 178))

    img = add_paper_grain(img, strength=4.0, seed=31)
    img.save(os.path.join(OUT_DIR, "belt_stripes.png"))


def make_straw_wrapper():
    """Classic red-and-cream striped paper straw wrapper texture."""
    W, H = 512, 512
    img = Image.new("RGB", (W, H), (252, 246, 234))
    draw = ImageDraw.Draw(img)
    for y in range(-W, H + W, 48):
        draw.line([(0, y), (W, y + 180)], fill=(238, 86, 72), width=18)
    img = add_paper_grain(img, strength=4.0, seed=41)
    img.save(os.path.join(OUT_DIR, "straw_wrapper.png"))


def make_candle_stripes():
    """Crisp red-and-white spiral birthday candle texture."""
    W, H = 512, 512
    img = Image.new("RGB", (W, H), (252, 248, 240))
    draw = ImageDraw.Draw(img)
    # Diagonal spiral stripes that tile horizontally across U=[0,1]
    for offset in range(-W * 2, W * 3, 128):
        draw.line([(offset, 0), (offset + W, H)], fill=(235, 58, 52), width=46)
    img = add_paper_grain(img, strength=2.5, seed=51)
    img.save(os.path.join(OUT_DIR, "candle_stripes.png"))


def make_matchbox_label():
    """Charming vintage seaside matchbox label ('SUNDAE BAR · PIER 6')."""
    W, H = 1024, 640
    img = Image.new("RGB", (W, H), (247, 215, 116))  # butter yellow
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([32, 32, W - 32, H - 32], radius=24, fill=(244, 235, 221), outline=(36, 87, 214), width=14)
    draw.rounded_rectangle([58, 58, W - 58, H - 58], radius=16, outline=(255, 75, 43), width=6)

    f_big = get_font(FONT_SERIF_BOLD, 96)
    f_sm = get_font(FONT_SANS_BOLD, 42)
    t1 = "SUNDAE BAR"
    t2 = "SAFETY MATCHES · PIER 6"
    b1 = draw.textbbox((0, 0), t1, font=f_big)
    b2 = draw.textbbox((0, 0), t2, font=f_sm)
    draw.text(((W - (b1[2] - b1[0])) // 2, 165), t1, font=f_big, fill=(36, 87, 214))
    draw.text(((W - (b2[2] - b2[0])) // 2, 315), t2, font=f_sm, fill=(255, 75, 43))

    # Cute sun burst icon
    cx, cy = W // 2, 465
    draw.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], fill=(255, 184, 74))
    for a in range(0, 360, 30):
        rad = math.radians(a)
        draw.line([
            (cx + 48 * math.cos(rad), cy + 48 * math.sin(rad)),
            (cx + 72 * math.cos(rad), cy + 72 * math.sin(rad)),
        ], fill=(255, 184, 74), width=7)

    img = add_paper_grain(img, strength=5.0, seed=61)
    img.save(os.path.join(OUT_DIR, "matchbox_label.png"))


def make_seaside_backdrop():
    """Bright painterly daytime coastal sky (#9ED3F0) + soft teal sea (#5FB3B3) + sunlit clouds."""
    W, H = 2048, 1024
    yy, xx = np.mgrid[0:H, 0:W]
    horizon = int(H * 0.56)

    arr = np.zeros((H, W, 3), dtype=np.float32)

    # Sky: rich sunlit sky blue at top -> warm creamy coastal horizon glow
    sky_t = np.clip(yy / float(horizon), 0.0, 1.0)
    sky_top = np.array([128.0, 198.0, 238.0])
    sky_mid = np.array([158.0, 211.0, 240.0])  # #9ED3F0
    sky_hor = np.array([232.0, 244.0, 246.0])
    for ch in range(3):
        upper = sky_top[ch] * (1 - sky_t * 2) + sky_mid[ch] * (sky_t * 2)
        lower = sky_mid[ch] * (1 - (sky_t - 0.5) * 2) + sky_hor[ch] * ((sky_t - 0.5) * 2)
        arr[:, :, ch] = np.where(sky_t < 0.5, upper, lower)

    # Soft painterly fluffy clouds
    clouds = [
        (360, 220, 210, 62), (510, 200, 160, 58), (640, 235, 140, 48),
        (1180, 170, 250, 72), (1380, 190, 190, 56), (1740, 250, 220, 64),
        (920, 340, 170, 42), (1560, 350, 190, 46),
    ]
    cloud_mask = np.zeros((H, W), dtype=np.float32)
    for cx, cy, rx, ry in clouds:
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        cloud_mask = np.maximum(cloud_mask, np.clip(1.0 - d, 0.0, 1.0) ** 1.6)
    cloud_col = np.array([255.0, 252.0, 244.0])
    for ch in range(3):
        arr[:, :, ch] = arr[:, :, ch] * (1 - 0.78 * cloud_mask) + cloud_col[ch] * (0.78 * cloud_mask)

    # Sea below horizon: soft teal (#5FB3B3) with sunny sparkle bands
    sea_mask = yy >= horizon
    sea_t = np.clip((yy - horizon) / float(H - horizon), 0.0, 1.0)
    sea_far = np.array([112.0, 192.0, 196.0])
    sea_near = np.array([82.0, 168.0, 172.0])  # soft teal #5FB3B3 range
    wave_shimmer = (
        np.sin(yy * 0.22 + np.sin(xx * 0.012) * 2.5) * 6.0
        + np.sin(yy * 0.55 - xx * 0.008) * 3.5
    )
    # Sunlit specular sparkle path on the left-center water
    sun_path = np.exp(-((xx - W * 0.34) / (W * 0.14)) ** 2) * (1.0 - 0.4 * sea_t)
    sparkle = np.clip(np.sin(xx * 0.08 + yy * 0.35), 0.0, 1.0) ** 4 * sun_path * 42.0

    for ch in range(3):
        sea_col = sea_far[ch] * (1 - sea_t) + sea_near[ch] * sea_t + wave_shimmer + sparkle
        arr[:, :, ch] = np.where(sea_mask, sea_col, arr[:, :, ch])

    # Crisp soft horizon mist line
    hor_glow = np.exp(-((yy - horizon) / 10.0) ** 2) * 28.0
    for ch in range(3):
        arr[:, :, ch] = np.clip(arr[:, :, ch] + hor_glow, 0, 255)

    img = Image.fromarray(arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=1.2))
    img.save(os.path.join(OUT_DIR, "seaside_backdrop.png"))


def make_awning_stripes():
    """Butter yellow (#F7D774) and crisp warm white awning stripes."""
    W, H = 1024, 512
    img = Image.new("RGB", (W, H), (252, 249, 240))
    draw = ImageDraw.Draw(img)
    stripe_w = 128
    for x in range(0, W, stripe_w * 2):
        draw.rectangle([x, 0, x + stripe_w, H], fill=(247, 215, 116))
    img = add_paper_grain(img, strength=4.0, seed=71)
    img.save(os.path.join(OUT_DIR, "awning_stripes.png"))


def make_wafer_texture():
    """Warm crispy diamond-grid ice cream wafer texture."""
    W, H = 512, 512
    img = Image.new("RGB", (W, H), (218, 174, 112))
    draw = ImageDraw.Draw(img)
    for k in range(-H, W + H, 36):
        draw.line([(k, 0), (k + H, H)], fill=(182, 134, 72), width=6)
        draw.line([(k, H), (k + H, 0)], fill=(182, 134, 72), width=6)
    img = add_paper_grain(img, strength=6.0, seed=81)
    img.save(os.path.join(OUT_DIR, "wafer_grid.png"))


if __name__ == "__main__":
    make_chalkboard("tx_board_a.png", "Neon, Fable & Astra\nwalk into a bar…")
    make_chalkboard("tx_board_b.png", "…and make a wish.")
    make_fable_lemon_paper()
    make_neon_canopy_paper()
    make_belt_stripes()
    make_straw_wrapper()
    make_candle_stripes()
    make_matchbox_label()
    make_seaside_backdrop()
    make_awning_stripes()
    make_wafer_texture()
    print("Generated all textures in", OUT_DIR)
