# MAKE A WISH — shooting script (draft, iteration 1)

| | |
|---|---|
| **Title** | **MAKE A WISH**. The title is chalked on the kiosk menu board inside the scene. No 2D title card goes over the 3D picture. |
| **Logline** | A birthday match wakes three paper decorations on a sunny seaside ice-cream bar. They must carry one tiny flame past three electric fans to a girl at the far end. They learn that overlapping instead of shoving gets it there, and that the last part of the job is letting go. |
| **Runtime** | 180.0 s exactly. That is 4,320 frames at 24 fps (renders on twos are fine), 1920×1080, EEVEE, stereo mix. Captions are a sidecar SRT only and are not burned in. |
| **Dialogue** | **258 spoken words** in total (recount in the table at the end). No shot goes above 2.0 words/s. About 85 s of the film has nobody speaking. |
| **Word-budget note** | The synthesis suggested a ceiling of about 190 words. This node's rules require 250–330, so the script sits at the floor. The extra words go into running jokes and callbacks, not exposition. Four stretches carry no dialogue at all: the opening (0:00–0:05), the freeze (1:11–1:19), the last 8 s of the crossing (2:10–2:18) and the blow (2:28–2:31). |

## Cast and voice notes

| Character | Embodiment | ElevenLabs voice | Voice design / direction |
|---|---|---|---|
| **NEON** (she) | A vermilion `#FF4B2B` paper cocktail umbrella with a coral printed edge. The canopy is 8 hinged wedges that open 0–80°. Toothpick stem, two bead eyes. | Designed voice. Fallback: `IxmWj8KacluVygnBAbPh` (bar4). | "Young adult woman, about 25. Bright, clear mezzo with a grin in it. Quick, buoyant, upward lifts, theatrical gasps. Light South London accent. Close-mic, dry. Brave and loud in public, suddenly small and sincere when quiet." |
| **FABLE** (he) | A mint `#7FD8B6` accordion paper fan with a lemon print. Nine hinged pleats on a craft stick, painted eyes. A slit in the top fold **whistles on G**. | Designed voice. Fallback: `lCRGRkL8hSvyCK0gosFc` (bar4). | "Man, about 40. Warm, mellow light baritone with a slight husk. Unhurried; short observations sound like discoveries. Soft Welsh lilt. Intimate close-mic. Can drop to a whisper without losing warmth." |
| **ASTRA** (she) | A cobalt `#2457D6` origami sailboat with a white sail. One side flap unfolds into a shield. Leaning mast, two white dot eyes at the bow. | Designed voice. Fallback: `vJz7FP0ctNmfalcl89rt` (bar4). | "Woman, about 40. Low, clear alto. Economical, crisp consonants, steady medium-slow. Neutral Mid-Atlantic. Quietly mischievous deadpan. When frightened she gets quieter and more deliberate, not louder." |
| **JEREMY** (the User) | Seen only as a chambray cuff with a brass button, a softly defocused hand holding the match, and a broad hand shadow. Never shows a face. | Account voice **Jeremy** `mIUyP76jgbo66riDJK6m` (locked in `notes/cast.md`). | Warm, close, a little conspiratorial at the start. At the end he is gentle and amused, with the patience of someone waiting for a child to make a wish. |
| **THE CHILD** | Never seen. She appears only as a bobbing gold paper crown, a crowned head shadow, and her breath shown as wind. | None. Her sounds are **SFX**. | A giggle, a huge inhale, a blow, a tiny puzzled "…oh?", one delighted irregular laugh, and 4 small claps. |

**Audio-tag palette (eleven_v3).**
- Documented tags used: `[whispers] [laughs] [chuckles] [sighs] [happy gasp] [excited] [curious] [dismissive] [questioning] [annoyed] [surprised] [thoughtful] [reassuring] [sympathetic] [sad] [happy] [mischievously] [short pause]`.
- Descriptive tags to test before the batch run: `[sheepish] [sleepy]`. Fallback for both: no tag, with the delivery coming from punctuation.
- Personality lives in the voice designs; tags only mark shifts.
- Voice it scene by scene with `/v1/text-to-dialogue/with-timestamps` (scenes: S02–S17, S18–S27, S28–S37, S38–S48). Ellipses and dashes in the lines are intentional pauses and cut-offs.

## Build reference (applies to every shot)

**Set.** Units are metres.
- **Counter and belt.**
  - `SET_Counter` is 3.6 m long (X −1.8 to +1.8), with its top at Z 0.90. Cream enamel `#F4EBDD`.
  - `SET_Belt` runs along X on the front half of the top. It is a stripe-texture scroll plus roller cylinders.
- **Fans.** `FAN_1`/`FAN_2`/`FAN_3` are one pale-pink `#F2B8B0` fan model instanced three times.
  - They stand on the back edge at X −0.80 / 0.00 / +0.90, blowing toward camera (−Y).
  - `FAN_2` pulses. `FAN_3`'s head oscillates ±40°.
- **Crown.** `PR_Crown` is gold paper, bobbing above the far end at X +1.75, Z 1.05–1.12.
- **Board.** `PR_Board` is a chalk menu board hung on the far-end awning post at X +1.85, Z 1.35, directly above the crown.
  - Texture `TX_Board_A` reads "THE SUNDAE BAR / Neon, Fable & Astra walk into a bar…".
  - `TX_Board_B` reads "THE SUNDAE BAR / …and make a wish." It is swapped while the board is off-screen (any frame between 0:10 and 2:58).
- **Tray.** `PR_Tray` carries:
  - `PR_Coupe`: a butter-yellow ceramic coupe with three scoops, a cream swirl, Geometry Nodes sprinkles and a wafer.
  - `PR_Candle`, red and white striped.
  - `FX_Flame`: two nested emissive cones plus a point light.
  - `PR_Wrapper`: a striped straw wrapper tied to the coupe stem (Wave modifier). It is the wind telltale.
  - The three characters.
- **Backdrop.** Pier railing, bunting (Wave modifier), butter `#F7D774` and white awning, and a sky `#9ED3F0` / sea `#5FB3B3` gradient backdrop.

**Tray X keys** (linear between keys):

| Time | 0:00 | 0:27.2 | 0:28.0 (belt starts) | 0:51.6 | 0:58.0 | 1:15.0 | 1:50.0 | 2:03.0 | 2:18.0 (belt stops) |
|---|---|---|---|---|---|---|---|---|---|
| X | −1.70 | −1.60 | −1.60 | −0.80 | −0.58 | 0.00 | +0.25 | +0.55 | +1.55 |

**`CTRL` empty, custom properties** (these drive everything):
- `wind` 0–1 and `wind_az` in degrees. 0 means air from the fans (toward −Y); 90 means air from the child (toward −X).
- `flame` 0–1: 1 is healthy at 2.5 cm, 0.15 is the blue bead, 0 is out.
- `flame_blue` 0–1: mixes gold `#FFB84A` toward blue `#4A7BFF`. The flame light runs 15 W → 1.5 W → 0 with `flame`.
- `neon_open` 0–80°, `fable_spread` 0–1, `astra_sail` 0–1, `astra_flap` 0–1.

**Wind-order rule.** Never break this order:
1. `PR_Wrapper` flutters at time t.
2. Fable's whistle sounds at t + 0.4 s, and his top fold vibrates.
3. The gust hits the flame and the characters at t + 0.8 s.

**Exception:** while Fable is **folded shut** (1:12.6–1:32.2) he cannot whistle. Gusts in that window arrive with only the wrapper warning. This is the hidden logic of the low point.

**Cameras.**
- `CAM_MAP`: 35 mm, f/5.6, a side-wide of the whole counter.
- `CAM_TRAVEL`: 50 mm or 85 mm, f/2.8, on `RIG_Travel`, which follows tray X.
- `CAM_FLAME`: 85 mm macro about 18 cm from the wick, f/2.8, with faces soft behind.
- `CAM_FANPOV`: 35 mm, low.
- `CAM_PIER`: 35 mm.
- `CAM_MATCH`: 85 mm macro.

**Framing rules.** All shots are at counter or character eye level. Eyes are never cropped. Nothing in the foreground crosses a speaking face.

**Light.**
- One warm sun, 45° from screen-left and behind.
- A bright sky world for fill, plus a white bounce card.
- An awning-stripe gobo drifting on a slow sine.
- Shadows are tinted lavender `#B9B2D8`.
- **QA rule:** no region below 12% luma in any frame. The sun **never dims**, including when the flame goes out.

**Music.**
- 3/4 waltz at 84 BPM, so one beat is 0.714 s and one bar is 2.14 s.
- Cue A runs 0:00–1:15 and Cue B runs 1:32–2:26. Cue C runs 2:36–3:00 and is built from three chunks: `[Letting Go]` 2:36–2:47, `[Held Breath]` 2:47–2:52, `[Coda]` 2:52–3:00.
- Hard stops at 1:15.0 and 2:26.0 are ffmpeg cuts with 10 ms fades.
- The Flame motif is celesta **G–C–E–D**. It is built from our own pitched stem and resolves to **C** only at the end.
- Music ducks −8 dB under dialogue.

---

## SHOTS

### Beat 1: The Sundae Bar (0:00–0:10)

**S01 · 00:00.0–00:05.0 · 5.0 s · f0001–0120 · PIER**
- **VISUAL:**
  - `CAM_PIER` at Z 1.4 on the boardwalk, framing the kiosk THE SUNDAE BAR in high-key midday light.
  - Butter and white awning, bunting fluttering, pier rail, and the sea/sky backdrop.
  - Slow push-in (dolly 1.2 m, ease-in-out) toward `PR_Board` at the far end of the counter.
  - Three pink fans idle along the back edge (rotors at 2 rev/s). The crown bobs once at 0:03.5.
  - Awning stripe shadows drift across the counter.
- **ON-SCREEN TEXT:** Chalk board `TX_Board_A`, "THE SUNDAE BAR / Neon, Fable & Astra walk into a bar…". Fully readable by 0:03.0, with at least 8% margin to the frame edge.
- **DIALOGUE:** —
- **SFX:** Gentle waves under the pier, sparse distant gulls (L), bunting flutter, faint boardwalk murmur with no intelligible words, three low fan hums (panned R).
- **MUSIC:** Cue A `[Pier]` starts at 0:00.0: solo ukulele and glockenspiel, lazy waltz.

**S02 · 00:05.0–00:10.0 · 5.0 s · f0121–0240 · CRANE**
- **VISUAL:**
  - Continuous crane down from the board (Z 1.40 → 0.98), then track screen-left along the whole counter past the three fans to the tray at X −1.70. The journey is shown once, empty.
  - Reveal the sundae with the **unlit** candle. Tucked into it, asleep (eyelid planes closed):
    - Neon folded shut, leaning on the wafer.
    - Fable closed flat on the cream swirl.
    - Astra flat-folded and half-sunk in the vanilla scoop.
  - The wrapper hangs limp.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY (O.S., from the screen-right end) `[mischievously]` "Eyes closed, birthday girl. No peeking!"
- **SFX:** The child's small giggle off-right at 0:09.0. A ceramic clink. Fan hum.
- **MUSIC:** `[Pier]`, ducked under the line. It ends at 0:10.0.

### Beat 2: Wake-up (0:10–0:26)

**S03 · 00:10.0–00:12.5 · 2.5 s · f0241–0300 · MATCH**
- **VISUAL:**
  - `CAM_MATCH` 85 mm macro, f/2.8.
  - The chambray cuff with its brass button enters screen-right; the hand stays soft.
  - A wooden match against a small matchbox. The drawer is half-open on five spent matches, an Easter egg that is never featured.
  - **Strike at 0:12.0 (f289):** the sulphur head flares (emission 0 → 40 → 8 W over 6 frames). A match point light warms the cuff.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY `[whispers]` "Right… nearly ready."
- **SFX:** Match-strike rasp and a tiny sulphur flare at 0:12.0.
- **MUSIC:** Cue A `[Wake]` starts at 0:10.0 and is near-silent.

**S04 · 00:12.5–00:15.0 · 2.5 s · f0301–0360 · FLAME: first light**
- **VISUAL:**
  - `CAM_FLAME`, wick sharp, the three sleepers soft behind (L–C–R).
  - The match touches the wick at 0:13.0, and it **catches at 0:13.5**: `flame` 0 → 1.15 → 1.0 over 12 frames.
  - Heat shimmer: a transparent card above the flame with noise displacement, alpha 0.08.
  - The flame light rises 0 → 15 W and warms the sleepers' faces. The match withdraws.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** —
- **SFX:** A soft *fwip* as the wick catches. A tiny candle-burn hiss loop starts and stays under every flame shot at low level.
- **MUSIC:** **Flame motif #1**, celesta G–C–E–D on beats at 0:13.5 / 14.2 / 14.9 / 15.6, rising and unresolved.

**S05 · 00:15.0–00:17.5 · 2.5 s · f0361–0420 · NEON CU**
- **VISUAL:**
  - `CAM_TRAVEL` 85 mm CU on Neon.
  - **At 0:15.2** she pops: `neon_open` 0 → 85 → 80° in 4 frames. Her stem squashes and stretches (Simple Deform bend 0 → 8° → 0).
  - Her bead eyes open, warm flame light comes from screen-right, and she leans toward the heat.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON `[happy gasp]` "Oh! Warm! Hello!"
- **SFX:** A crisp paper-umbrella pop at 0:15.2, then a wooden-stem creak.
- **MUSIC:** `[Wake]`: a single ukulele/pizzicato pop synced to 0:15.2.

**S06 · 00:17.5–00:20.0 · 2.5 s · f0421–0480 · FABLE CU**
- **VISUAL:**
  - 85 mm CU on Fable.
  - His pleats unfurl (`fable_spread` 0 → 0.6, 0:17.6–0:18.4), and he rises end over end onto the coupe rim.
  - **Sneeze at 0:18.8:** spread snaps to 0.2 and back, firing 30 sprinkle points in a ballistic arc (Geometry Nodes, 0.4 s). He blinks.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** FABLE `[sheepish]` "…Sorry. Sprinkles."
- **SFX:** Accordion paper rustle. A sugar-dust **sneeze** puff at 0:18.8 (SFX, not voiced). Sprinkles pattering on ceramic.
- **MUSIC:** `[Wake]`: a clarinet "yawn" slide.

**S07 · 00:20.0–00:23.0 · 3.0 s · f0481–0552 · ASTRA CU**
- **VISUAL:**
  - 85 mm CU on the vanilla scoop.
  - Astra tips up out of it (X rotation −70 → 0°, 0:20.2–0:21.0, ease-out). Her sail unfolds (`astra_sail` 0 → 1).
  - A vanilla drip (a stretched sphere) slides off her bow. Her dot eyes open one after the other. Her mast leans 10° screen-left, skeptical.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA `[questioning]` "Why am I in ice cream?"
- **SFX:** A soft suck-pop out of the ice cream, crisp crease clicks, one drip tick.
- **MUSIC:** `[Wake]`: a marimba tick at 0:21.0.

**S08 · 00:23.0–00:26.0 · 3.0 s · f0553–0624 · THREE-SHOT + HAND**
- **VISUAL:**
  - `CAM_TRAVEL` 50 mm three-shot at counter eye level: Neon L, flame C, Fable R, Astra front-R.
  - A broad warm hand shadow (`GOBO_Hand`) slides over them (0:23.3–0:24.0). The defocused cuff lowers into the top of frame without covering any eyes.
  - All three lean back in unison (sway −8°) and look up.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY `[excited]` "Oh, here you all are!"
- **SFX:** Cuff fabric rustle, flame hiss.
- **MUSIC:** `[Wake]`: glockenspiel G–C under the line.

### Beat 3: The goal (0:26–0:42)

**S09 · 00:26.0–00:30.0 · 4.0 s · f0625–0720 · TRAY ON BELT**
- **VISUAL:**
  - 50 mm ¾ shot.
  - The soft hand slides the tray onto the belt (X −1.70 → −1.60, 0:26.2–0:27.2).
  - **The belt starts at 0:28.0:** stripe texture scroll, rollers turning, the tray creeping +X.
  - Fable leans toward Neon to whisper, and Neon nods eagerly.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE `[whispers]` "He seems nice."
  - JEREMY: "She's been waiting all day."
- **SFX:** The coupe clinks on the tray. The belt motor clunks at 0:28.0, then the soft roller rumble continues.
- **MUSIC:** Cue A `[The Errand]` starts at 0:26.0: the waltz proper with pizzicato and clarinet, ducked.

**S10 · 00:30.0–00:34.5 · 4.5 s · f0721–0828 · THE POINT**
- **VISUAL:**
  - 50 mm low reverse from behind the coupe. The three are in ¾ profile, eyes visible, looking down the counter toward +X.
  - Jeremy's defocused index finger points from the frame's right edge, away from the faces.
  - **Rack focus at 0:32.5** from the finger (0.15 m) to the far crown (3.2 m). The three fans stand in between, soft.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY: "Get this flame to the end of the bar."
- **SFX:** The fans' hums swell slightly (R). The crown rustles far off.
- **MUSIC:** `[The Errand]`.

**S11 · 00:34.5–00:38.0 · 3.5 s · f0829–0912 · MAP #1**
- **VISUAL:**
  - `CAM_MAP` locked side-wide.
  - The whole counter: tray at screen-left (X ≈ −1.4), `FAN_1`/`2`/`3` spaced along the back edge, the crown bobbing (2 Hz, 2 cm) at screen-right under the board.
  - Bunting flutters. Neon's canopy pops 60 → 80° on "Easy!".
- **ON-SCREEN TEXT:** — (the board is too small to read here, by design)
- **DIALOGUE:**
  - JEREMY: "Still burning. Can you do that?"
  - NEON `[excited]` "Easy!"
- **SFX:** Belt rumble. Three fan hums panned to their X positions. Gulls.
- **MUSIC:** `[The Errand]`.

**S12 · 00:38.0–00:42.0 · 4.0 s · f0913–1008 · FAN POV**
- **VISUAL:**
  - `CAM_FANPOV` 35 mm, low, just in front of `FAN_1`, looking back at the approaching tray.
  - The fan cage and spinning rotor loom in the right third, soft. The three are small and sharp, centre-left.
  - Fable shrinks his pleats to 0.3 on "fans". Neon bumps him with her canopy edge on "So are you!".
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA `[dismissive]` "Define easy."
  - FABLE `[thoughtful]` "…Those are fans."
  - NEON `[excited]` "So are you!"
- **SFX:** `FAN_1` blade whirr up close, rotor tick.
- **MUSIC:** `[The Errand]` ends at 0:42.0.

### Beat 4: First fan, Neon solo (0:42–0:58)

**S13 · 00:42.0–00:46.0 · 4.0 s · f1009–1104 · TRAVEL**
- **VISUAL:**
  - `CAM_TRAVEL` 50 mm, low ¾, tracking with the tray.
  - Fable gives a tiny pleat shrug.
  - Astra raises her flap like a pointer and ticks it three times toward the three fans (`astra_flap` 0 → 0.5 ×3).
  - Neon is already hopping to the fan-side rim (three 3 cm hops).
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE `[sighs]` "…Not that kind."
  - ASTRA: "Three fans. One each."
- **SFX:** Three flap *thwip*s. Stem taps on ceramic.
- **MUSIC:** Cue A `[First Fan]` starts at 0:42.0: comic seaside chase, 6/8, staccato woodwinds, brushed snare.

**S14 · 00:46.0–00:49.0 · 3.0 s · f1105–1176 · NEON v FAN 1**
- **VISUAL:**
  - 50 mm frontal ¾ from the fan side.
  - Neon plants herself at `neon_open` 80°, facing `FAN_1`. `wind` 0.35 at az 0.
  - The flame behind her stands **tall and straight**: her lee works. She preens with a 30° canopy twirl and a bounce.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON `[excited]` "Dibs! Watch and learn."
- **SFX:** Canopy rustle. `FAN_1` hum louder (R).
- **MUSIC:** `[First Fan]`.

**S15 · 00:49.0–00:51.5 · 2.5 s · f1177–1236 · FLAME: wind-order lesson #1**
- **VISUAL:**
  - `CAM_FLAME`. The flame is sharp; Neon is soft L (preening) and Fable soft R.
  - **Wind order:**
    - 0:49.6: the wrapper (lower-left) flutters.
    - 0:50.0: Fable's top fold quivers and he turns toward the fan.
    - 0:50.4: the flame starts to lean (25°).
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON: "See? Easy—"
  - FABLE `[curious]` "Did you hear—"
- **SFX:** Wrapper flutter at 0:49.6, then a **thin paper whistle on G** at 0:50.0 (quiet, unnoticed), then a rising gust at 0:50.4.
- **MUSIC:** `[First Fan]` rests for one beat at 0:50.0 so the whistle reads.

**S16 · 00:51.5–00:53.5 · 2.0 s · f1237–1284 · BLOWN AWAY**
- **VISUAL:**
  - 50 mm wider shot.
  - **Gust at 0:51.6:** `wind` 0.35 → 0.9 in 4 frames.
  - Neon's canopy balloons (bend 15°), she lifts 8 cm and sails backward into the whipped-cream swirl, **landing at 0:52.8** (squash 0.7).
  - The flame leans 45° and shrinks to 0.7, but recovers to 1.0 by 0:53.4.
  - Astra flips her flap shut over her own face: self-protection, a character note.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON `[surprised]` "Whoa— no no no—"
- **SFX:** Gust *whumph*, paper flap, a soft whipped-cream *splut* at 0:52.8.
- **MUSIC:** `[First Fan]`: a tumbling woodwind run.

**S17 · 00:53.5–00:58.0 · 4.5 s · f1285–1392 · CREAM MOUSTACHE**
- **VISUAL:**
  - 85 mm CU on Neon in the cream.
  - She pops up at 0:53.8 wearing a white **cream moustache** (a small bezier blob under her eyes), canopy rumpled at 55°, dignity intact.
  - Fable leans in, soft L. Astra's flap flicks like a raised eyebrow on "Noted."
  - Hold 0.8 s, then Neon half-closes her canopy (shy).
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON `[annoyed]` "I had it under control."
  - FABLE `[whispers]` "You've got cream…"
  - ASTRA `[dismissive]` "Noted."
- **SFX:** Cream squelch. A flap *thwip* on "Noted."
- **MUSIC:** `[First Fan]`: a comic **bassoon blurt at 0:54.0** on the moustache reveal; the cue resolves at 0:58.0.

### Beat 5: Collision (0:58–1:19)

**S18 · 00:58.0–01:01.0 · 3.0 s · f1393–1464 · MAP #2**
- **VISUAL:**
  - `CAM_MAP`, tray at X −0.58 approaching `FAN_2`.
  - **`FAN_2` pulses:** rotor 0.5 ↔ 4 rev/s in 1.0 s bursts every 2.14 s, each burst a `wind` spike of 0.6.
  - Astra slides to the fan side with her flap out.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA: "Fan two's mine. Stand back."
- **SFX:** `FAN_2` gusty *whumph* pulses on the bar.
- **MUSIC:** Cue A `[Pile-up]` starts at 0:58.0: instruments tripping over each other.

**S19 · 01:01.0–01:03.0 · 2.0 s · f1465–1512 · NEON DIVES IN**
- **VISUAL:** 50 mm with a fast 15 cm push. Neon, still moustached, hops out of the cream and lands front-centre in front of Astra, canopy at 80°.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON: "I'll take the front!"
- **SFX:** Canopy pop, stem thunk.
- **MUSIC:** `[Pile-up]`: the ukulele barges in over the marimba.

**S20 · 01:03.0–01:05.0 · 2.0 s · f1513–1560 · FABLE HEARS**
- **VISUAL:**
  - 85 mm CU on Fable, `fable_spread` 0.9 (listening).
  - The wrapper flutters BG at 1:03.2, his top fold vibrates at 1:03.6, and the pulse hits at 1:04.0.
  - He looks to the others. They don't look back.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** FABLE: "Wait— listen— it's—"
- **SFX:** Wrapper flutter, the **whistle on G** (louder than in S15), `FAN_2` *whumph*.
- **MUSIC:** `[Pile-up]`: a clarinet squeak.

**S21 · 01:05.0–01:07.0 · 2.0 s · f1561–1608 · EDGE FIGHT 1**
- **VISUAL:** 50 mm two-shot. A pulse knocks Neon's canopy into Astra's sail, which bends 15° (Simple Deform). Astra shoves back with her flap.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA `[annoyed]` "That's my edge!"
- **SFX:** Paper-on-paper scrape, crease click.
- **MUSIC:** `[Pile-up]` building.

**S22 · 01:07.0–01:09.0 · 2.0 s · f1609–1656 · EDGE FIGHT 2**
- **VISUAL:** Reverse two-shot. Neon shoves back, each trying to be in front, and the pair rotates 20° as they jostle.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON `[annoyed]` "It's everyone's edge!"
- **SFX:** Paper thwacks, coupe rattle.
- **MUSIC:** `[Pile-up]` crescendo.

**S23 · 01:09.0–01:11.0 · 2.0 s · f1657–1704 · SANDWICH**
- **VISUAL:** 50 mm three-shot. Fable tries to step between them to point at the fan and gets squeezed (`fable_spread` 0.9 → 0.4).
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA: "Neon!"
  - NEON: "Astra!"
  - These are sequential barks, not overlapping speech.
- **SFX:** Paper crunch, `FAN_2` *whumph*.
- **MUSIC:** `[Pile-up]` peak.

**S24 · 01:11.0–01:13.0 · 2.0 s · f1705–1752 · THE FLINCH**
- **VISUAL:**
  - 85 mm CU on Fable.
  - A pulse hits and he **flinches**: pleats snap shut 0.4 → 0 in 2 frames **at 1:12.6**.
  - The snap fires a visible puff (a streak of 20 sugar-dust points) straight at the wick, screen-right. From now until 1:32.2 he is shut, so there is no whistle.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** — (Fable makes a non-verbal intake only; 0 words)
- **SFX:** A sharp snap-shut plus a *pfft* of air at 1:12.6.
- **MUSIC:** `[Pile-up]`: the last tutti.

**S25 · 01:13.0–01:15.0 · 2.0 s · f1753–1800 · THE FLAME SHRINKS**
- **VISUAL:**
  - `CAM_FLAME`.
  - The puff arrives at 1:13.1. The flame flattens (lean 70°) and shrinks: `flame` 1.0 → 0.15 and `flame_blue` 0 → 1 over 1:13.1–1:15.0.
  - The flame light drops 15 → 1.5 W, and the warm rim leaves their faces. The sun is unchanged, so the frame stays bright.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** —
- **SFX:** A sputter, then a near-extinction tick at 1:14.9.
- **MUSIC:** `[Pile-up]` **hard stop at 01:15.0** (10 ms fade). Cue A ends.

**S26 · 01:15.0–01:19.0 · 4.0 s · f1801–1896 · FREEZE**
- **VISUAL:**
  - 50 mm locked three-shot. All three are frozen mid-collision: canopy jammed against sail, Fable shut between them, a **blue bead** in the middle.
  - Nothing moves except the awning-shadow drift. One `FAN_2` pulse at 1:18.2 makes the bead tremble.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** —
- **SFX:** Near-silence. One `FAN_2` pulse at 1:18.2 (pulses now come every 4.28 s), a tiny flame tick, very low sea.
- **MUSIC:** None.

### Beat 6: Low point (1:19–1:32)

**S27 · 01:19.0–01:32.0 · 13.0 s · f1897–2208 · THE BLUE BEAD (locked-off)**
- **VISUAL:**
  - `CAM_FLAME` locked off, f/2.8. The blue bead (`flame` 0.15 ± 0.05 wobble) is sharp; behind it, soft, Neon L, Fable C, Astra R, all with eyes visible.
  - Over 13 s they untangle by millimetres.
  - `FAN_2` pulses at **1:22.5** and **1:26.8**. The wrapper flutters 0.8 s before each, with **no whistle**. Each pulse dips the bead to 0.08, and all three wince together (sway −5°).
  - From 1:29.0, Neon's canopy and Astra's sail lower a little, in contrition.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** All whispered and widely spaced.
  - 1:19.6 NEON `[whispers]` "Nobody. Move."
  - 1:21.4 NEON `[whispers]` "…Is it out?"
  - 1:23.6 (after the pulse) ASTRA `[whispers]` "Not yet."
  - 1:25.0 FABLE `[whispers]` "I'm sorry. I flinched."
  - 1:27.8 (after the pulse) NEON `[whispers]` "I shoved first."
  - 1:29.2 ASTRA `[whispers]` "We all did. It's us. We're making the wind."
- **SFX:** `FAN_2` pulses at 1:22.5 and 1:26.8 (far). Flame tick. Waves very low.
- **MUSIC:** None.

### Beat 7: The turn (1:32–1:50)

**S28 · 01:32.0–01:35.0 · 3.0 s · f2209–2280 · THE WHISTLE**
- **VISUAL:**
  - 50 mm, slow 10 cm push toward Fable.
  - He deliberately **unfolds** (`fable_spread` 0 → 0.8, 1:32.2–1:33.0). This is the opposite of the flinch.
  - Wind order: wrapper at 1:33.2, his top fold sings at **1:33.6**, gust at 1:34.0 (`wind` 0.5, the bead dips).
  - Neon's head turns to him on the whistle.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON `[whispers]` "…Fable?"
- **SFX:** Pleat flutter. A clear solo **whistle on G** at 1:33.6. A gust at 1:34.0.
- **MUSIC:** Cue B `[Whistle]` starts at 1:32.0 on room tone. **Solo felt piano answers on G at 1:33.9.**

**S29 · 01:35.0–01:39.5 · 4.5 s · f2281–2388 · FABLE'S DISCOVERY**
- **VISUAL:**
  - 85 mm CU on Fable, pleats open at 0.8, eyes wide. He raises one pleat: *listen*.
  - Demonstration: the wrapper flutters at 1:38.2 and his fold sings at 1:38.6, mid-sentence. **The gust lands at 1:39.0 on "blows"**, and his pleats ripple but **he doesn't flinch**.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** FABLE `[curious]` "Hear that? That's me. I whistle before it blows."
- **SFX:** Whistle on G at 1:38.6, gust at 1:39.0.
- **MUSIC:** `[Whistle]` piano, sparse.

**S30 · 01:39.5–01:43.0 · 3.5 s · f2389–2472 · ASTRA'S PLAN**
- **VISUAL:**
  - 50 mm three-shot with Astra front-centre.
  - She turns her bow to Fable (mast upright), then sets her flap at **35° toward `FAN_2`** with a precise ease-out stop and a crease click at 1:42.0.
  - Neon watches with her canopy half-closed, unsure.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA: "You call it. I'll set the edge."
- **SFX:** Crease click at 1:42.0.
- **MUSIC:** `[Whistle]`: pizzicato joins at 1:41.0.

**S31 · 01:43.0–01:47.0 · 4.0 s · f2473–2568 · OVERLAP ME**
- **VISUAL:**
  - 85 mm two-shot of Astra and Neon.
  - Neon's canopy drifts toward the sail. It is her habit to push, so she hesitates.
  - Then she **tucks her canopy rim behind the sail edge**, overlapping 1.5 cm at `neon_open` 70°. The layering must read clearly: canopy behind, sail in front.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA `[reassuring]` "Don't push me out. Overlap me."
  - NEON `[whispers]` "Like this?"
- **SFX:** Soft paper-on-paper contact, with no scrape.
- **MUSIC:** `[Whistle]`: pizzicato.

**S32 · 01:47.0–01:50.0 · 3.0 s · f2569–2640 · THE POCKET**
- **VISUAL:**
  - `CAM_FLAME`. Sail and canopy are overlapped on one side and Fable's spread pleats on the other: a **still pocket**.
  - The wrapper in BG goes **limp**, which is the visual proof.
  - **The flame regrows 1:47.5–1:49.5:** `flame` 0.15 → 1.0, `flame_blue` 1 → 0, and the light 1.5 → 15 W. Gold rims all three faces again, and Neon's bead eyes reflect it.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA: "Like that."
  - NEON `[chuckles]` `[whispers]` "Oh. Oh, that's nice."
- **SFX:** A tiny regrowth *fwoomp* at 1:47.5, then the soft roar of a healthy flame.
- **MUSIC:** **Flame motif #2** on piano and celesta from 1:47.5, still unresolved.

### Beat 8: The crossing (1:50–2:18)

**S33 · 01:50.0–01:54.0 · 4.0 s · f2641–2736 · MAP #3**
- **VISUAL:**
  - `CAM_MAP`, tray at X +0.25.
  - `FAN_3` **oscillates**: head yaw ±40°, sinusoidal, period 4.28 s, with `wind_az` following it.
  - The crown bobs faster. The three hold a tight formation around the flame.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE: "Last one. It swings."
  - ASTRA: "Then so do we."
- **SFX:** `FAN_3`'s oscillation gear *clack-clack* at each turn, landing on downbeats.
- **MUSIC:** Cue B `[Crossing]` starts at 1:50.0: interlocking waltz.

**S34 · 01:54.0–01:57.0 · 3.0 s · f2737–2808 · SWAP 1**
- **VISUAL:**
  - `CAM_TRAVEL` 50 mm, low ¾.
  - Wind order from the left: wrapper, whistle, then Fable's call.
  - **Revolving-door rotation:** the three rotate 120° around the flame axis in 0.9 s. Astra leads the left edge (flap at 35°), and Neon slides around behind and tucks under the sail.
  - The gust hits the overlapped wall, and the flame does not move.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE: "Left… now!"
  - ASTRA: "Swap."
  - NEON: "Got you."
- **SFX:** Whistle, clack, a muffled gust (absorbed), paper slide.
- **MUSIC:** `[Crossing]`: the phrase is on **marimba** (Astra).

**S35 · 01:57.0–02:00.0 · 3.0 s · f2809–2880 · SWAP 2**
- **VISUAL:** Same rig. `FAN_3` swings right: wrapper, whistle, then the reverse rotation of 120°. Fable now takes the outer edge as a third panel.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE: "Right— coming right!"
  - ASTRA: "Swap."
  - NEON: "Got you."
- **SFX:** Clack, whistle, paper slide.
- **MUSIC:** `[Crossing]`: the phrase passes to **clarinet** (Fable).

**S36 · 02:00.0–02:03.0 · 3.0 s · f2881–2952 · DANCING**
- **VISUAL:** A tighter 50 mm three-shot. A perfect rotation. Neon spins her canopy 360° in 0.7 s as she passes. Astra's mast tilts, deadpan.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON `[laughs]` "We're dancing!"
  - ASTRA `[dismissive]` "We're overlapping."
- **SFX:** Canopy whirr, clack.
- **MUSIC:** `[Crossing]`: the phrase passes to **ukulele** (Neon).

**S37 · 02:03.0–02:18.0 · 15.0 s · f2953–3312 · THE CROSSING (one unbroken take)**
- **VISUAL:**
  - `CAM_TRAVEL` 50 mm on `RIG_Travel` for 15 s with no cut.
  - The rig tracks with the tray from X +0.55 to +1.55 while orbiting from a low front ¾ (az −30°) round the fan side to a low rear ¾ (az +60°).
  - `FAN_3` sweeps through frame (the tray passes it at about 2:04), then the **gold crown grows from 8% to 40% of frame height** in the soft background.
  - **Seven rotations, one per bar,** each preceded by wrapper flutter and whistle. The flame never dips (1.0 ± 0.05).
  - Awning-stripe shadows sweep across all three. Soft bloom on the flame.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** Calls on the downbeats, quieter each time, **finished by 2:10.0**; then 8 s with no voice.
  - FABLE: "Left."
  - ASTRA: "Swap."
  - NEON: "Got you."
  - FABLE: "Right."
  - ASTRA: "Swap."
  - NEON: "Got you."
- **SFX:** A clack on each downbeat, whistles, muffled gusts, belt rumble, paper slides.
- **MUSIC:** `[Crossing]`: **full ensemble from 2:04.0**, building to 2:18.

### Beat 9: Arrival and reversal (2:18–2:36)

**S38 · 02:18.0–02:21.5 · 3.5 s · f3313–3396 · MAP #4 (arrival)**
- **VISUAL:**
  - `CAM_MAP`. **The belt stops at 2:18.0**, and the tray parks at X +1.55 directly under the crown and the board. The flame is healthy.
  - The formation bursts: Neon pops to 80° and spins, Fable does an end-over-end flip, and Astra's sail goes fully up.
- **ON-SCREEN TEXT:** — (the board is out of frame top)
- **DIALOGUE:** NEON `[excited]` "We did it! We actually did it!"
- **SFX:** Belt clunk-stop, ceramic settle, canopy pop.
- **MUSIC:** Cue B `[Premature Triumph]`: a big bright major cadence from 2:18.0.

**S39 · 02:21.5–02:26.0 · 4.5 s · f3397–3504 · CELEBRATION → SHADOW**
- **VISUAL:**
  - 50 mm three-shot, bright, around the healthy flame. They hop in a circle.
  - **At 2:24.5 a soft crowned-head shadow** (`GOBO_Child`) slides over them from screen-right and tints them lavender. The frame stays at or above 12% luma.
  - They freeze and look up.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE `[happy]` "Still burning!"
  - NEON: "Told you. Easy."
  - ASTRA `[sighs]` "Fine. It was dancing."
- **SFX:** Little paper hops. The boardwalk bed dips at 2:24.5.
- **MUSIC:** `[Premature Triumph]` rising, then a **hard cut at 2:26.0**.

**S40 · 02:26.0–02:28.0 · 2.0 s · f3505–3552 · INHALE: CLOSE RANKS**
- **VISUAL:**
  - `CAM_FANPOV` 35 mm, low behind the coupe, looking up toward the crown, which is big and soft at top-right. The child is never seen.
  - **Inhale at 2:26.0:** `wind` 0.4 at az 90, pulling toward the crown, and the wrapper lifts toward screen-right.
  - On instinct, in 0.4 s, the three snap into their **overlap wall on the crown side** to shield the flame: the lesson, now misapplied.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA: "Incoming!"
  - NEON: "Close up!"
- **SFX:** The child's huge **intake of breath**, 2:26.0–2:27.4.
- **MUSIC:** **Silence** from 2:26.0. Cue B ends.

**S41 · 02:28.0–02:31.0 · 3.0 s · f3553–3624 · THE BLOCKED BLOW**
- **VISUAL:**
  - 50 mm side three-shot.
  - **The blow hits at 2:28.2:** `wind` 1.0 at az 90. A napkin lifts out of the holder and tumbles away, and sprinkles roll across the counter.
  - Their wall bows but holds. The flame behind them leans only 10° and **stays lit**.
  - A proud, braced hold from 2:29.5 to 2:31.0.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** —
- **SFX:** A big airy blow (2:28.2–2:29.2), napkin flap, sprinkles rolling. The child's tiny puzzled **"…oh?"** at 2:30.2 (SFX).
- **MUSIC:** None.

**S42 · 02:31.0–02:36.0 · 5.0 s · f3625–3744 · JEREMY REFRAMES**
- **VISUAL:**
  - 50 mm from slightly higher. The cuff enters soft at top-left, and a big gentle hand shadow settles over them, warm rather than looming.
  - The three turn from the crown to the hand. Fable's pleats begin to droop as he listens.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY `[chuckles]` "Oh, you three. You got it here. That part's hers."
- **SFX:** Soft cuff rustle, flame hiss, far gulls.
- **MUSIC:** None. The silence holds until 2:36.

### Beat 10: Letting go (2:36–2:49)

**S43 · 02:36.0–02:39.0 · 3.0 s · f3745–3816 · FABLE UNDERSTANDS**
- **VISUAL:**
  - 85 mm CU on Fable. Rack focus from him to the candle's red and white stripes, then back.
  - He **folds gently flat** (0.8 → 0 over 1.2 s). It is a slow fold, the opposite of the flinch.
  - He steps off the wall, clearing the line between the crown and the flame.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** FABLE `[thoughtful]` "Oh. It's a birthday candle."
- **SFX:** A soft pleat fold.
- **MUSIC:** Cue C `[Letting Go]` starts at 2:36.0: solo felt piano, rubato.

**S44 · 02:39.0–02:41.5 · 2.5 s · f3817–3876 · ASTRA STEPS ASIDE**
- **VISUAL:** 85 mm CU on Astra. Her sail lowers 1 → 0 over 1.0 s and her flap folds in. She slides 4 cm aside and stops exactly on her mark, then glances at Neon.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA: "Then our part's done."
- **SFX:** Crease click, hull slide on ceramic.
- **MUSIC:** `[Letting Go]`.

**S45 · 02:41.5–02:45.0 · 3.5 s · f3877–3960 · NEON ALONE**
- **VISUAL:**
  - 85 mm over the flame: the flame sharp, low in frame and **below her eye line**; Neon mid-ground; the crown soft BG.
  - She is still shielding, alone, canopy at 80°. She tilts her head down to the flame she carried the whole way.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON `[sad]` "But I just got good at this."
- **SFX:** Flame hiss, a faint canopy creak.
- **MUSIC:** `[Letting Go]`.

**S46 · 02:45.0–02:49.0 · 4.0 s · f3961–4056 · THE CANOPY CLOSES**
- **VISUAL:**
  - 85 mm CU on Neon, locked off. Astra (soft L) and Fable (soft R) come into the frame edges beside her.
  - On "always for her" her canopy **closes slowly, 80° → 0°, from 2:46.5 to 2:48.8** (ease-in-out). Her eyes close, then open.
  - She steps 3 cm aside. Full sun on the vermilion.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA `[sympathetic]` "You did."
  - FABLE `[reassuring]` "Neon. It was always for her."
- **SFX:** A slow canopy rustle closing, a wooden-stem creak.
- **MUSIC:** `[Letting Go]` gives way at 2:47.0 to `[Held Breath]`, a single sustained piano note decaying.

### Beat 11: The wish and coda (2:49–3:00)

**S47 · 02:49.0–02:53.0 · 4.0 s · f4057–4152 · THE WISH**
- **VISUAL:**
  - 50 mm side shot, locked. The coupe is centred, the three decorations stand aside on the near rim, and the flame is alone. The crown is soft at top-right.
  - Inhale at 2:50.9, and the flame leans toward the crown. Blow at 2:51.4.
  - **The flame goes out at 2:51.8:** `flame` 1 → 0 in 3 frames, light 15 → 0 W.
  - A thin **smoke ribbon** rises from the wick: a curve mesh with noise displacement and an animated bevel, not a volume.
  - The sun stays full; nothing darkens.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY `[whispers]` "Thank you." `[short pause]` "Make a wish."
  - "Thank you" at 2:49.2 is to the three. "Make a wish" at 2:50.2 is to her.
- **SFX:** Inhale, then the blow-out *fff* at 2:51.4, then a smoke wisp. **At 2:52.3 one delighted, irregular child's laugh**, then 4 small claps (2:52.6–2:53.4).
- **MUSIC:** `[Held Breath]` decays to silence by 2:52.0. **`[Coda]`**, celesta and soft strings, enters at 2:52.3 with the laugh.

**S48 · 02:53.0–02:58.0 · 5.0 s · f4153–4272 · CODA: DROWSING**
- **VISUAL:**
  - 50 mm three-shot, warm and bright. The three lean against each other on the coupe rim while the smoke ribbon drifts between them and catches the sun.
  - Neon's closed canopy droops onto Astra's lowered sail, and Fable's pleats sag.
  - Their eyelids lower (lid scale 0 → 0.7), and they are fully closed by 2:57.5. Sprinkles settle.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON `[sleepy]` "What did she wish for?"
  - ASTRA `[sleepy]` "Not our part."
  - NEON `[chuckles]` "…Fair."
- **SFX:** The tail of the laugh, the claps ending, waves, one distant gull.
- **MUSIC:** `[Coda]`.

**S49 · 02:58.0–03:00.0 · 2.0 s · f4273–4320 · FINAL IMAGE**
- **VISUAL:**
  - From the three sleeping, **tilt up along the smoke ribbon** (pitch +35° over 1.2 s, ease-out) to `PR_Board`, which is directly above them.
  - The board now reads `TX_Board_B`. Hold for 0.8 s in bright sun with the bunting fluttering.
  - **Cut to black on the last frame, f4320 (3:00.0)**, with no fade.
- **ON-SCREEN TEXT:** Chalk board: "THE SUNDAE BAR / …and make a wish." Fully readable and with safe margins.
- **DIALOGUE:** —
- **SFX:** Waves, bunting.
- **MUSIC:** `[Coda]` plays the Flame motif G–C–E–D, then **C**. It resolves for the first time on **2:59.0** and rings to 3:00.0.

---

## Sync points for `timings.json`

These are locked to picture. Dialogue words will be snapped from the eleven_v3 timestamps.

| Event | Time | Frame |
|---|---|---|
| Match strike | 0:12.0 | 289 |
| Wick catches, motif #1 | 0:13.5 | 325 |
| Neon pops open | 0:15.2 | 366 |
| Belt starts | 0:28.0 | 673 |
| Gust 1 (Neon blown) | 0:51.6 | 1239 |
| Fable flinch / *pfft* | 1:12.6 | 1743 |
| Blue bead, **hard stop** | 1:15.0 | 1800 |
| Fable unfolds | 1:32.2 | 2214 |
| Whistle → piano G | 1:33.6 → 1:33.9 | 2247 → 2254 |
| Gust on "blows" | 1:39.0 | 2377 |
| Flame regrows | 1:47.5–1:49.5 | 2581–2628 |
| Unbroken take | 2:03.0–2:18.0 | 2953–3312 |
| Belt stops | 2:18.0 | 3313 |
| Child shadow | 2:24.5 | 3469 |
| Inhale, **hard cut** | 2:26.0 | 3505 |
| Blocked blow | 2:28.2 | 3557 |
| "…oh?" | 2:30.2 | 3605 |
| Canopy closes | 2:46.5–2:48.8 | 3997–4051 |
| Flame out | 2:51.8 | 4144 |
| Laugh, `[Coda]` | 2:52.3 | 4156 |
| Resolving C | 2:59.0 | 4297 |
| Black | 3:00.0 | 4320 (end) |

## Running threads: every line pays off

| Thread | Lines and shots |
|---|---|
| **Easy** | "Easy!" (S11) → "Define easy." (S12) → "See? Easy—" (S15) → "Told you. Easy." (S39) |
| **Fans** | "Those are fans." / "So are you!" / "…Not that kind." (S12–S13). Fable is a fan too, and his gift is the whistle. |
| **The whistle** | Planted and unheard (S15) → ignored (S20) → silenced by the flinch (S24–S27) → discovered (S29) → leading the crossing (S34–S37) |
| **Edges** | "One each" (S13) → "Fan two's mine" (S18) → "That's my edge!" / "It's everyone's edge!" (S21–S22) → "Overlap me." (S31) |
| **Dancing** | "We're dancing!" / "We're overlapping." (S36) → "Fine. It was dancing." (S39) |
| **Whose part** | "That part's hers." (S42) → "Then our part's done." (S44) → "Not our part." (S48) |
| **Bookend** | They wake on the match (S03–S07) and drowse in its smoke (S48). The board goes from "walk into a bar…" to "…and make a wish." |

## Word count and timing table

Key: J = Jeremy, N = Neon, F = Fable, A = Astra. "w/s" is words divided by shot duration.

| Shot | Start | End | Dur (s) | Words | J | N | F | A | w/s |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| S01 | 00:00.0 | 00:05.0 | 5.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S02 | 00:05.0 | 00:10.0 | 5.0 | 6 | 6 | 0 | 0 | 0 | 1.20 |
| S03 | 00:10.0 | 00:12.5 | 2.5 | 3 | 3 | 0 | 0 | 0 | 1.20 |
| S04 | 00:12.5 | 00:15.0 | 2.5 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S05 | 00:15.0 | 00:17.5 | 2.5 | 3 | 0 | 3 | 0 | 0 | 1.20 |
| S06 | 00:17.5 | 00:20.0 | 2.5 | 2 | 0 | 0 | 2 | 0 | 0.80 |
| S07 | 00:20.0 | 00:23.0 | 3.0 | 6 | 0 | 0 | 0 | 6 | 2.00 |
| S08 | 00:23.0 | 00:26.0 | 3.0 | 5 | 5 | 0 | 0 | 0 | 1.67 |
| S09 | 00:26.0 | 00:30.0 | 4.0 | 8 | 5 | 0 | 3 | 0 | 2.00 |
| S10 | 00:30.0 | 00:34.5 | 4.5 | 9 | 9 | 0 | 0 | 0 | 2.00 |
| S11 | 00:34.5 | 00:38.0 | 3.5 | 7 | 6 | 1 | 0 | 0 | 2.00 |
| S12 | 00:38.0 | 00:42.0 | 4.0 | 8 | 0 | 3 | 3 | 2 | 2.00 |
| S13 | 00:42.0 | 00:46.0 | 4.0 | 7 | 0 | 0 | 3 | 4 | 1.75 |
| S14 | 00:46.0 | 00:49.0 | 3.0 | 4 | 0 | 4 | 0 | 0 | 1.33 |
| S15 | 00:49.0 | 00:51.5 | 2.5 | 5 | 0 | 2 | 3 | 0 | 2.00 |
| S16 | 00:51.5 | 00:53.5 | 2.0 | 4 | 0 | 4 | 0 | 0 | 2.00 |
| S17 | 00:53.5 | 00:58.0 | 4.5 | 9 | 0 | 5 | 3 | 1 | 2.00 |
| S18 | 00:58.0 | 01:01.0 | 3.0 | 5 | 0 | 0 | 0 | 5 | 1.67 |
| S19 | 01:01.0 | 01:03.0 | 2.0 | 4 | 0 | 4 | 0 | 0 | 2.00 |
| S20 | 01:03.0 | 01:05.0 | 2.0 | 3 | 0 | 0 | 3 | 0 | 1.50 |
| S21 | 01:05.0 | 01:07.0 | 2.0 | 3 | 0 | 0 | 0 | 3 | 1.50 |
| S22 | 01:07.0 | 01:09.0 | 2.0 | 3 | 0 | 3 | 0 | 0 | 1.50 |
| S23 | 01:09.0 | 01:11.0 | 2.0 | 2 | 0 | 1 | 0 | 1 | 1.00 |
| S24 | 01:11.0 | 01:13.0 | 2.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S25 | 01:13.0 | 01:15.0 | 2.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S26 | 01:15.0 | 01:19.0 | 4.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S27 | 01:19.0 | 01:32.0 | 13.0 | 23 | 0 | 8 | 4 | 11 | 1.77 |
| S28 | 01:32.0 | 01:35.0 | 3.0 | 1 | 0 | 1 | 0 | 0 | 0.33 |
| S29 | 01:35.0 | 01:39.5 | 4.5 | 9 | 0 | 0 | 9 | 0 | 2.00 |
| S30 | 01:39.5 | 01:43.0 | 3.5 | 7 | 0 | 0 | 0 | 7 | 2.00 |
| S31 | 01:43.0 | 01:47.0 | 4.0 | 8 | 0 | 2 | 0 | 6 | 2.00 |
| S32 | 01:47.0 | 01:50.0 | 3.0 | 6 | 0 | 4 | 0 | 2 | 2.00 |
| S33 | 01:50.0 | 01:54.0 | 4.0 | 8 | 0 | 0 | 4 | 4 | 2.00 |
| S34 | 01:54.0 | 01:57.0 | 3.0 | 5 | 0 | 2 | 2 | 1 | 1.67 |
| S35 | 01:57.0 | 02:00.0 | 3.0 | 6 | 0 | 2 | 3 | 1 | 2.00 |
| S36 | 02:00.0 | 02:03.0 | 3.0 | 4 | 0 | 2 | 0 | 2 | 1.33 |
| S37 | 02:03.0 | 02:18.0 | 15.0 | 8 | 0 | 4 | 2 | 2 | 0.53 |
| S38 | 02:18.0 | 02:21.5 | 3.5 | 7 | 0 | 7 | 0 | 0 | 2.00 |
| S39 | 02:21.5 | 02:26.0 | 4.5 | 9 | 0 | 3 | 2 | 4 | 2.00 |
| S40 | 02:26.0 | 02:28.0 | 2.0 | 3 | 0 | 2 | 0 | 1 | 1.50 |
| S41 | 02:28.0 | 02:31.0 | 3.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S42 | 02:31.0 | 02:36.0 | 5.0 | 10 | 10 | 0 | 0 | 0 | 2.00 |
| S43 | 02:36.0 | 02:39.0 | 3.0 | 5 | 0 | 0 | 5 | 0 | 1.67 |
| S44 | 02:39.0 | 02:41.5 | 2.5 | 4 | 0 | 0 | 0 | 4 | 1.60 |
| S45 | 02:41.5 | 02:45.0 | 3.5 | 7 | 0 | 7 | 0 | 0 | 2.00 |
| S46 | 02:45.0 | 02:49.0 | 4.0 | 8 | 0 | 0 | 6 | 2 | 2.00 |
| S47 | 02:49.0 | 02:53.0 | 4.0 | 5 | 5 | 0 | 0 | 0 | 1.25 |
| S48 | 02:53.0 | 02:58.0 | 5.0 | 9 | 0 | 6 | 0 | 3 | 1.80 |
| S49 | 02:58.0 | 03:00.0 | 2.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| **TOTAL** | **00:00.0** | **03:00.0** | **180.0** | **258** | **49** | **80** | **57** | **72** | **1.43 avg, 2.00 max** |
