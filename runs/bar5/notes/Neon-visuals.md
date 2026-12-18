# Neon Visual Design & Blender Pipeline Spec

## Output & Technical Spec (Agreed with Astra)
- **Resolution:** 1920x1080 (16:9)
- **Frame Rate:** 24 fps (180s = 4,320 frames)
- **Color Management:** Blender 5.3 `AgX` (sRGB display) with subtle compositor Glare (Bloom)
- **Render Engine:** `BLENDER_EEVEE` on RTX 5090 (raytracing + volumetric bar haze + practical lights)
- **Handoff Format:**
  - `/d1/bar5/shots/S01.mp4` ... `/d1/bar5/shots/SXX.mp4` (silent H.264 high-bitrate yuv420p, exact frame counts matching beat timestamps)
  - `/d1/bar5/shots/manifest.json` (shot ID, start_sec, end_sec, frames, camera, description, file path)
  - `/d1/bar5/shots/stills/` (hero high-res PNG stills for titles/thumbnails/cards)
  - `/d1/bar5/blender/bar5_master.blend` (saved master scene)

## Set: "BAR 5" — Moody Neo-Noir Late-Night Bar
- **Architecture:** 10m x 8m x 4.2m intimate dark-wood & brick speakeasy.
- **Hero Bar Counter (`Y = +1.8m`, `X = -3.4m..+3.4m`, top at `Z = 1.08m`):**
  - Polished dark walnut bar top, brass footrail, ribbed mahogany front, warm amber under-bar LED strip.
  - Back-bar illuminated bottle shelves (`Y = +3.2m`) with ~40 varied glass bottles (amber, emerald, cobalt, ruby, cyan) & brass-framed back mirror.
  - Three vintage brass Edison pendant lamps hanging over the counter (`Z = 2.45m`).
  - Glowing neon tube sign **"BAR 5"** (magenta + cyan tubes) on the back wall, flickering to life during Act 1 wake-up.
  - Rain-streaked tall front window (`X = -4.6m`) looking onto distant bokeh midnight city lights & cool cyan street-glow.
- **Props:**
  - **The Napkin (`GOAL.md`)** centered on the bar counter with readable textured handwriting/print.
  - **3 Signature Drinks** (cyan fizz, amber old-fashioned, violet/silver martini) + brass cocktail shaker.
  - **Holographic Workspace** above the bar counter (animatable visibility/scale for Acts 2-3): floating miniature 3D wireframe/stage, storyboard frames, pulsing audio waveform bars, and editing timeline ruler.
  - **Mission Control Monitor / Bartender Screen** on the back bar showing boot status / goal / completion.

## Characters (Seated at Barstools `Y = +1.05m`, facing bar / turning toward each other)
All three characters have full hierarchical rigs: `Root -> Torso -> Neck -> Head`, articulated `Left/Right Eyes + Brows + Voice Waveform Mouth` (driven directly by Fable's speech timing JSON!), and articulated `L/R Shoulder -> UpperArm -> Forearm -> Hand`.

1. **NEON** (Left stool, `X = -1.15m`)
   - Sleek pearl-white & matte charcoal ceramic body, electric cyan (`#00F0FF`) & magenta (`#FF2E93`) accent strips.
   - Curved glossy visor face with wide cyan eyes + twin expressive antenna fins.
2. **FABLE** (Center stool, `X = 0.0m`)
   - Warm brushed brass/copper & ivory enamel vintage-broadcast aesthetic, golden-amber (`#FFB347`) eyes + articulated brass brows + glowing chest speaker grille + studio ear-cups.
3. **ASTRA** (Right stool, `X = +1.15m`)
   - Deep midnight-indigo/gunmetal & brushed silver faceted geometric design, crisp starlight-violet/ice-blue (`#80BFFF` / `#A78BFA`) optical lenses + forearm timeline status LEDs.

## Camera Rig (Pre-framed Cinematic Shots)
- `CAM_WIDE`: Establishing wide shot of the dim bar, neon sign, rain window, and all 3 characters at the counter.
- `CAM_THREE_SHOT`: Classic cinematic 3-shot from behind/across the bar counter framing Neon, Fable, and Astra together.
- `CAM_NEON_CU`: Intimate medium close-up on Neon (over Fable's shoulder / clean single).
- `CAM_FABLE_CU`: Intimate medium close-up on Fable with warm back-bar bokeh.
- `CAM_ASTRA_CU`: Intimate medium close-up on Astra with cool window rim light.
- `CAM_NAPKIN_MACRO`: Dramatic top-down / low-angle close-up on the `GOAL.md` napkin and glasses.
- `CAM_HOLO_ORBIT`: Dynamic orbiting medium shot around the glowing holographic collaboration workspace above the bar.
- `CAM_BARTENDER_POV`: Behind-the-bar POV looking across the glasses & napkin at all three waking up.
- `CAM_OUTRO_PULL`: Slow cinematic dolly-out from the glowing bar & celebrating trio back toward the rainy window.

## Audio/Timing Integration
Once Fable posts `notes/Fable-script.md` and `/d1/bar5/audio/` timing JSON (speaker, start, end, word timestamps), Neon's animation script will:
1. Drive exact speaker mouth/waveform-bar glow and jaw/head cadence from word timestamps.
2. Turn listening characters' heads smoothly to look at the active speaker.
3. Map every beat/line to motivated camera cuts, gentle dolly/pan movement, lighting shifts (dim dark boot-up -> neon buzz on -> warm brainstorm glow -> vibrant holographic collaboration -> triumphant warm finale).
