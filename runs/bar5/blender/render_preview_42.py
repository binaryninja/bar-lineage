#!/usr/bin/env python3
"""Render 1 midpoint preview frame for all 42 shots inside Blender."""
import bpy
import json
import os
import time

ANIM_BLEND = "/d1/bar5/blender/bar5_animated.blend"
MANIFEST = "/d1/bar5/shots/manifest.json"
OUT_DIR = "/d1/bar5/shots/preview_42"

os.makedirs(OUT_DIR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=ANIM_BLEND)

with open(MANIFEST) as fp:
    man = json.load(fp)

s = bpy.context.scene
s.render.resolution_x = 960
s.render.resolution_y = 540
s.render.resolution_percentage = 100
s.eevee.taa_render_samples = 8
if hasattr(s.eevee, "volumetric_samples"):
    s.eevee.volumetric_samples = 16
if hasattr(s.eevee, "volumetric_tile_size"):
    s.eevee.volumetric_tile_size = "8"
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 92

t0 = time.time()
for sh in man["shots"]:
    mid_f = (sh["frame_start"] + sh["frame_end"]) // 2
    s.frame_set(mid_f)
    out_p = os.path.join(OUT_DIR, f"{sh['shot']}_f{mid_f:04d}.jpg")
    s.render.filepath = out_p
    bpy.ops.render.render(write_still=True)

print(f"PREVIEW_42_DONE in {time.time()-t0:.1f}s")
