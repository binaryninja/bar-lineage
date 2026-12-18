# Media manifest

Every film and large binary. **The six films are assets of the [v1.0 release](https://github.com/binaryninja/bar-lineage/releases/tag/v1.0)** (they are too large for plain git); each link below downloads one. The release also has `SHA256SUMS`. Each film is the final deliverable of its run, copied byte for byte (the sha256 matches the source file in the run folder). The `.blend` scenes are in the repository itself.

## Films

| File | Size | sha256 | Duration | Video | Audio | Captions | Owner's cloned voice |
|---|---:|---|---:|---|---|---|---|
| [`bar1-last-call.mp4`](https://github.com/binaryninja/bar-lineage/releases/download/v1.0/bar1-last-call.mp4) | 3.6 MB | `ede01e5869416360bcdca6f00475af90df853c37c77700e473c21684cf2eae6a` | 180.000 s | h264 960x540 @ 8 fps | aac 24000 Hz, 1 ch | - | no |
| [`bar2-five-fifty-nine.mp4`](https://github.com/binaryninja/bar-lineage/releases/download/v1.0/bar2-five-fifty-nine.mp4) | 18.8 MB | `a900fa945615b32140f39ea77df6ab0186d054a18279bca966ff90fc86f376e4` | 180.000 s | h264 960x540 @ 12 fps | aac 32000 Hz, 2 ch | - | no |
| [`bar3-three-agents-walk-into-a-bar-feature.mp4`](https://github.com/binaryninja/bar-lineage/releases/download/v1.0/bar3-three-agents-walk-into-a-bar-feature.mp4) | 69.4 MB | `cadd075bc71f69e184ce7b532506991387b7d7a92147b6581a9a9ecf6445c46e` | 180.000 s | h264 1280x720 @ 24 fps | aac 48000 Hz, 2 ch | mov_text | no |
| [`bar4-walk-into-a-bar.mp4`](https://github.com/binaryninja/bar-lineage/releases/download/v1.0/bar4-walk-into-a-bar.mp4) | 167.5 MB **(>100 MB)** | `422a760802321ecbb55b0d1cc91b504e208a4ff0aacbf9293c14b4454dfccedd` | 180.000 s | h264 1920x1080 @ 24 fps | aac 48000 Hz, 2 ch | mov_text | yes |
| [`bar5-three-agents-walk-into-a-bar.mp4`](https://github.com/binaryninja/bar-lineage/releases/download/v1.0/bar5-three-agents-walk-into-a-bar.mp4) | 160.3 MB **(>100 MB)** | `3f573c8fc0bfcc420fa1c898c72e3998f41add6bbd3ea42ce285747b851a1cb9` | 180.000 s | h264 1920x1080 @ 24 fps | aac 48000 Hz, 2 ch | mov_text | yes |
| [`bar6-make-a-wish.mp4`](https://github.com/binaryninja/bar-lineage/releases/download/v1.0/bar6-make-a-wish.mp4) | 104.7 MB **(>100 MB)** | `b70f37101eae314209e05c99870900048e918a812cef61ca0d75a60bbb040c01` | 180.000 s | h264 1920x1080 @ 24 fps | aac 48000 Hz, 2 ch | mov_text | yes |

Film total: 524.2 MB (524211156 bytes). Three films are over 100 MB: bar4 (167.5 MB), bar5 (160.3 MB) and bar6 (104.7 MB, which is 99.8 MiB). bar5's sidecar captions are in `media/films/bar5 - Three Agents Walk Into a Bar.srt`.

## Blender scenes

| File | Size | sha256 |
|---|---:|---|
| `runs/bar3/visuals/bar_animated.blend` | 1.00 MB | `6b83360e15a7767011f98aa6e4f64314df6f497c7159231fcfc2ad9fcf5240df` |
| `runs/bar3/visuals/bar_set.blend` | 0.80 MB | `182838304cd8d6ead14aaa9ff29d5e7cbc9a2ff93f5e93dd647674c96dbd92b1` |
| `runs/bar4/blender/bar4_animated.blend` | 3.02 MB | `53ddeb9938a1c12ed9b21f438afde00c8bc097f75a23a6988417d6d598501668` |
| `runs/bar4/blender/bar4_master.blend` | 0.50 MB | `5d3f9b9e26a61db3e220f521d50ddda9668fc36fdc0baa1388efdf8ac9db3d22` |
| `runs/bar5/blender/bar5_animated.blend` | 6.27 MB | `eb556f6dc859c6408d6c0d134ba24417358c88b6c418ddc1037a629c308d46c0` |
| `runs/bar5/blender/bar5_master.blend` | 0.53 MB | `554663d17d4af9fb34cd091848fd3e6ac551af5aaf980f0cbc0ab78951f1f758` |
| `runs/bar6/blender/bar6_animated.blend` | 2.72 MB | `65b05a9e47a8f62e621ad03bec5ad2000cf849879873cb39ca8a1212f2f71006` |
| `runs/bar6/blender/bar6_master.blend` | 0.50 MB | `356d6b421adb7f7eb834c1ffaba0d36f8e57e3671ca3c5c585cb89ed0b405569` |

Blender total: 15.3 MB. The `.blend1` backups were left out.


## Left out

- Audio stems, voice takes, music and SFX renders (`*.wav`, `*.mp3`, `*.m4a`; about 1.6 GB), intermediate and review MP4s and `.mov` files, frame sequences (`frames/`, `frames_jpg/`: 4,320 frames per Blender run), and edit caches. The scripts that made them are all included.
- Images over 400 KB were not copied. A 1280-px JPEG (`*.preview.jpg`) took their place; `docs/excluded-files.txt` lists each one.
