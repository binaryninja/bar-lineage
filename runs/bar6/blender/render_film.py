#!/usr/bin/env python3
"""
Hybrid-cadence 1920x1080 @ 24fps (4,320 contiguous Q96 JPEG frames) headless renderer for MAKE A WISH:
- Renders FULL 24fps ONES on key fast/emotional shots (S03-S05, S16, S24-S25, S34-S37, S40-S41, S46-S49)
- Renders boundary-snapped TWOS (12 unique fps -> 24fps, NEVER crossing shot boundaries) on calm coverage
- Supports --worker IDX --num-workers N for parallel RTX 5090 rendering!
"""
import bpy
import json
import os
import shutil
import sys
import time

ANIM_BLEND = "/d1/bar6/blender/bar6_animated.blend"
MANIFEST = "/d1/bar6/shots/manifest.json"
OUT_DIR = "/d1/bar6/shots/frames_jpg"

ONES_SHOTS = {
    "S03", "S04", "S05",
    "S16",
    "S24", "S25",
    "S34", "S35", "S36", "S37",
    "S40", "S41",
    "S46", "S47", "S48", "S49",
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    worker = 0
    num_workers = 1
    force = False
    i = 0
    while i < len(argv):
        if argv[i] == "--worker" and i + 1 < len(argv):
            worker = int(argv[i + 1])
            i += 2
        elif argv[i] == "--num-workers" and i + 1 < len(argv):
            num_workers = int(argv[i + 1])
            i += 2
        elif argv[i] == "--force":
            force = True
            i += 1
        else:
            i += 1
    return worker, num_workers, force


def main():
    worker, num_workers, force = parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ANIM_BLEND)

    with open(MANIFEST) as fp:
        man = json.load(fp)

    s = bpy.context.scene
    s.render.resolution_x = 1920
    s.render.resolution_y = 1080
    s.render.resolution_percentage = 100
    s.eevee.taa_render_samples = 10
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96

    # Build shot assignments partitioned cleanly by worker index (round-robin by shot for balanced load)
    my_shots = [sh for idx, sh in enumerate(man["shots"]) if idx % num_workers == worker]

    total_unique = 0
    for sh in my_shots:
        step = 1 if sh["shot"] in ONES_SHOTS else 2
        total_unique += len(range(sh["frame_start"], sh["frame_end"] + 1, step))

    done_unique = 0
    t0 = time.time()
    print(f"[W{worker}/{num_workers}] Starting {len(my_shots)} shots ({total_unique} unique 1080p frames)", flush=True)

    for sh in my_shots:
        sid = sh["shot"]
        fs, fe = sh["frame_start"], sh["frame_end"]
        step = 1 if sid in ONES_SHOTS else 2
        ts = time.time()

        for f in range(fs, fe + 1, step):
            p1 = os.path.join(OUT_DIR, f"f_{f:04d}.jpg")
            if force or not os.path.exists(p1):
                s.frame_set(f)
                s.render.filepath = p1
                bpy.ops.render.render(write_still=True)

            if step == 2 and f + 1 <= fe:
                p2 = os.path.join(OUT_DIR, f"f_{f+1:04d}.jpg")
                if force or not os.path.exists(p2):
                    try:
                        if os.path.exists(p2):
                            os.remove(p2)
                        os.link(p1, p2)
                    except OSError:
                        shutil.copy2(p1, p2)
            done_unique += 1

        elapsed = time.time() - t0
        rate = done_unique / max(elapsed, 0.001)
        rem_m = (total_unique - done_unique) / max(rate, 0.001) / 60.0
        mode_tag = "1s" if step == 1 else "2s"
        print(
            f"[W{worker}] {sid} ({mode_tag}, f{fs:04d}-{fe:04d}) done in {time.time()-ts:.1f}s | "
            f"{done_unique}/{total_unique} ({100*done_unique/total_unique:.1f}%) | "
            f"{rate:.2f} uf/s | ETA {rem_m:.1f}m",
            flush=True,
        )

    print(f"[W{worker}/{num_workers}] COMPLETE in {(time.time()-t0)/60:.2f} min!", flush=True)


if __name__ == "__main__":
    main()
