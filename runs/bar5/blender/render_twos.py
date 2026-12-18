#!/usr/bin/env python3
"""
Boundary-snapped animation-on-twos (12 unique fps -> contiguous 24fps) 1920x1080 Q96 JPEG renderer.
Run inside Blender:
  blender -b --python /d1/bar5/blender/render_twos.py -- --pass 1
  blender -b --python /d1/bar5/blender/render_twos.py -- --pass 2
"""
import bpy
import json
import os
import shutil
import sys
import time

ANIM_BLEND = "/d1/bar5/blender/bar5_animated.blend"
MANIFEST = "/d1/bar5/shots/manifest.json"
OUT_DIR = "/d1/bar5/shots/frames_jpg"
PROGRESS_JSON = "/d1/bar5/shots/render_progress.json"


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    mode_pass = None
    force = False
    i = 0
    while i < len(argv):
        if argv[i] == "--pass" and i + 1 < len(argv):
            mode_pass = int(argv[i + 1])
            i += 2
        elif argv[i] == "--force":
            force = True
            i += 1
        else:
            i += 1
    return mode_pass, force


def main():
    mode_pass, force = parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ANIM_BLEND)

    with open(MANIFEST) as fp:
        man = json.load(fp)

    shots = man["shots"]
    if mode_pass == 1:
        target_shots = [sh for sh in shots if sh["beat"] in (1, 2)]
    elif mode_pass == 2:
        target_shots = [sh for sh in shots if sh["beat"] >= 3]
    else:
        target_shots = shots

    s = bpy.context.scene
    s.render.resolution_x = 1920
    s.render.resolution_y = 1080
    s.render.resolution_percentage = 100
    s.eevee.taa_render_samples = 8
    if hasattr(s.eevee, "volumetric_samples"):
        s.eevee.volumetric_samples = 16
    if hasattr(s.eevee, "volumetric_tile_size"):
        s.eevee.volumetric_tile_size = "8"
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96

    total_unique = sum(((sh["frame_end"] - sh["frame_start"]) // 2) + 1 for sh in target_shots)
    done_unique = 0
    t_start = time.time()

    for sh in target_shots:
        fs, fe = sh["frame_start"], sh["frame_end"]
        t_shot = time.time()
        for f in range(fs, fe + 1, 2):
            p1 = os.path.join(OUT_DIR, f"f_{f:04d}.jpg")
            if force or not os.path.exists(p1):
                s.frame_set(f)
                s.render.filepath = p1
                bpy.ops.render.render(write_still=True)
            # Pair with f+1 strictly inside [fs, fe] — NEVER crossing shot boundary!
            if f + 1 <= fe:
                p2 = os.path.join(OUT_DIR, f"f_{f+1:04d}.jpg")
                if force or not os.path.exists(p2):
                    try:
                        if os.path.exists(p2):
                            os.remove(p2)
                        os.link(p1, p2)
                    except OSError:
                        shutil.copy2(p1, p2)
            done_unique += 1

        elapsed = time.time() - t_start
        rate = done_unique / max(elapsed, 0.001)
        rem_s = (total_unique - done_unique) / max(rate, 0.001)
        print(
            f"[PASS {mode_pass}] {sh['shot']} (B{sh['beat']}, f{fs}-{fe}) done in {time.time()-t_shot:.1f}s | "
            f"progress {done_unique}/{total_unique} ({100*done_unique/total_unique:.1f}%) | "
            f"rate {rate:.2f} unique_f/s | ETA {rem_s/60:.1f}m",
            flush=True,
        )
        # Update progress JSON for Astra/team visibility
        prog = {
            "pass": mode_pass,
            "last_shot": sh["shot"],
            "last_frame": fe,
            "done_unique": done_unique,
            "total_unique": total_unique,
            "eta_min": round(rem_s / 60.0, 2),
        }
        with open(PROGRESS_JSON, "w") as pf:
            json.dump(prog, pf, indent=2)

    print(f"PASS {mode_pass} COMPLETE in {(time.time()-t_start)/60:.2f} min!", flush=True)


if __name__ == "__main__":
    main()
