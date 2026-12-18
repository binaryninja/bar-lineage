#!/usr/bin/env python3
"""
Render all 49 shot midpoints + 5 bonus hero checkpoints (54 tiles @ 480x270) inside Blender,
then run `python3 /d1/bar6/blender/make_contact_sheet.py --stitch` in system Python to compute
luminance QA and build /d1/bar6/shots/preview_contact_sheet.jpg!
"""
import json
import math
import os
import sys
import time

ANIM_BLEND = "/d1/bar6/blender/bar6_animated.blend"
MANIFEST = "/d1/bar6/shots/manifest.json"
TMP_DIR = "/d1/bar6/shots/preview_tiles"
SAMPLES_JSON = "/d1/bar6/shots/preview_samples.json"
OUT_SHEET = "/d1/bar6/shots/preview_contact_sheet.jpg"
OUT_QA = "/d1/bar6/shots/preview_qa.json"


def build_sample_list():
    with open(MANIFEST) as fp:
        man = json.load(fp)
    samples = []
    for sh in man["shots"]:
        mid = (sh["frame_start"] + sh["frame_end"]) // 2
        if sh["shot"] == "S01":
            mid = sh["frame_start"] + 90
        elif sh["shot"] == "S03":
            mid = 290
        elif sh["shot"] == "S24":
            mid = 1744
        elif sh["shot"] == "S47":
            mid = 4135
        elif sh["shot"] == "S49":
            mid = 4310
        samples.append({"label": f"{sh['shot']} {sh['cam_type']}", "frame": mid})

    samples.extend([
        {"label": "S16 GUST", "frame": 1255},
        {"label": "S37 CROSS A", "frame": 3020},
        {"label": "S37 FAN3 2:08", "frame": 3080},
        {"label": "S37 CROWN", "frame": 3260},
        {"label": "S46 CLOSE", "frame": 4035},
    ])
    return samples


def render_tiles():
    import bpy
    os.makedirs(TMP_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ANIM_BLEND)
    samples = build_sample_list()
    with open(SAMPLES_JSON, "w") as fp:
        json.dump(samples, fp, indent=2)

    s = bpy.context.scene
    s.render.resolution_x = 480
    s.render.resolution_y = 270
    s.render.resolution_percentage = 100
    s.eevee.taa_render_samples = 8
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 90

    t0 = time.time()
    for idx, item in enumerate(samples):
        frame = item["frame"]
        s.frame_set(frame)
        p = os.path.join(TMP_DIR, f"tile_{idx:02d}_f{frame:04d}.jpg")
        s.render.filepath = p
        bpy.ops.render.render(write_still=True)
    return {"rendered_tiles": len(samples), "elapsed_s": round(time.time() - t0, 2)}


def stitch_sheet():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    with open(SAMPLES_JSON) as fp:
        samples = json.load(fp)

    qa_rows = []
    tile_imgs = []
    for idx, item in enumerate(samples):
        label, frame = item["label"], item["frame"]
        p = os.path.join(TMP_DIR, f"tile_{idx:02d}_f{frame:04d}.jpg")
        im = Image.open(p).convert("RGB")
        arr = np.asarray(im, dtype=np.float32) / 255.0
        luma = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
        rh, rw = luma.shape[0] // 4, luma.shape[1] // 6
        blocks = [luma[r * rh:(r + 1) * rh, c * rw:(c + 1) * rw].mean() for r in range(4) for c in range(6)]
        min_blk = float(min(blocks))
        mean_l = float(luma.mean())
        qa_rows.append({"label": label, "frame": frame, "mean_luma": round(mean_l, 3), "min_block_luma": round(min_blk, 3)})
        tile_imgs.append((label, frame, im, min_blk))

    cols, rows = 6, math.ceil(len(tile_imgs) / 6)
    tw, th = 480, 270
    sheet = Image.new("RGB", (cols * tw, rows * th), (30, 36, 44))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except Exception:
        font = ImageFont.load_default()

    for idx, (label, frame, im, min_blk) in enumerate(tile_imgs):
        r, c = divmod(idx, cols)
        x0, y0 = c * tw, r * th
        sheet.paste(im, (x0, y0))
        tag = f"{label} (f{frame}) L>={min_blk:.2f}"
        draw.rectangle([x0 + 4, y0 + 4, x0 + 360, y0 + 28], fill=(20, 28, 36))
        col_txt = (140, 255, 160) if min_blk >= 0.12 else (255, 110, 100)
        draw.text((x0 + 8, y0 + 6), tag, font=font, fill=col_txt)

    sheet.save(OUT_SHEET, quality=92)
    low_tiles = [r for r in qa_rows if r["min_block_luma"] < 0.12]
    summary = {
        "tiles": len(qa_rows),
        "min_block_luma_overall": round(min(r["min_block_luma"] for r in qa_rows), 3),
        "low_luma_tiles": low_tiles,
        "sheet": OUT_SHEET,
    }
    with open(OUT_QA, "w") as fp:
        json.dump({"summary": summary, "tiles": qa_rows}, fp, indent=2)
    print("CONTACT SHEET QA:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    if "--stitch" in sys.argv:
        stitch_sheet()
    else:
        print(render_tiles())
