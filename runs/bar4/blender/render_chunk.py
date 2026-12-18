#!/usr/bin/env python3
"""Render a frame range from bar4_animated.blend to high-quality 1080p JPEG frames."""
import os
import sys
import time
import bpy

argv = sys.argv
args = argv[argv.index("--") + 1:] if "--" in argv else []
f_start = int(args[0])
f_end = int(args[1])
out_dir = args[2]
samples = int(args[3]) if len(args) > 3 else 16

os.makedirs(out_dir, exist_ok=True)
scene = bpy.context.scene
scene.frame_start = f_start
scene.frame_end = f_end
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.eevee.taa_render_samples = samples
scene.eevee.use_raytracing = True
scene.eevee.use_shadows = True

scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 96
scene.render.image_settings.color_mode = 'RGB'
scene.render.filepath = os.path.join(out_dir, "f_")

t0 = time.time()
bpy.ops.render.render(animation=True)
dt = time.time() - t0
n = f_end - f_start + 1
print(f"RENDER_DONE range={f_start}..{f_end} frames={n} elapsed={dt:.2f}s ({dt/n:.3f}s/frame)", flush=True)
