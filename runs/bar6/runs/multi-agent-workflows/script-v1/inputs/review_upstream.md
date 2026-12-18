# Upstream Outputs for `review` (Adversarial cross-provider script review)

**Workflow Topic**: Brainstorm, draft and adversarially review the script for a 3-minute film about three AI agents (Neon, Fable, Astra) waking up and trying to solve a goal together

---

## Upstream Node `draft`: Full timed shooting script
- **Role**: `custom` | **Agent**: `claude` / `opus`

# MAKE A WISH: shooting script (iteration 2, revised)

| | |
|---|---|
| **Title** | **MAKE A WISH**. The title is chalked on the kiosk menu board inside the scene. No 2D title card goes over the 3D picture. |
| **Logline** | A birthday match wakes three paper decorations on a sunny seaside ice-cream bar. They have to carry one tiny flame past three electric fans to a girl at the far end. They learn that overlapping instead of shoving gets it there, and that the last part of the job is letting go. |
| **Runtime** | 180.000 s, which is 4,320 frames at 24 fps. 1920×1080, EEVEE, stereo mix. Captions go in a sidecar SRT only. Frame 4320 is the last picture frame, and the file ends at 180.000 s. |
| **Dialogue** | **250 spoken words**: Jeremy 49, Neon 77, Fable 51, Astra 73 (recounted in the final table). The highest rate in any shot is 2.00 words/s, and the film averages 1.39 words/s. Every explicitly timed line window is at or below 2.3 words/s. |
| **Silence** | At the 2.3 words/s ceiling, 250 words need at least 108.7 s of speech. That means at most about 71 s of the film can be free of dialogue, not the 85 s claimed before. The named stretches with no dialogue are 0:00.0–0:05.6, 0:11.8–0:15.4, 1:14.3–1:19.4, the whole crossing take 2:03.0–2:18.0, 2:28.0–2:29.4, and 2:57.2–3:00.0. Together they make about 33 s. |
| **Frame rule** | Shot timecodes are authoritative. A shot covers frames `round(start×24)+1` to `round(end×24)`, inclusive. An instant event at time *s* lands on frame `round(s×24)+1`. |

## Revision notes (how each blocking issue was resolved)

| # | Finding | Resolution |
|---|---|---|
| 1 | The sync frames were 20 frames late around the ending, and other frames were off by one. | Every event frame in the sync table was recomputed with `round(s×24)+1`: bead/stop **1801**, piano G **2255**, blocked blow **3558**, flame out **4124**, laugh/coda **4136**. The child's "…oh?" moved to 2:30.5 → **3613** (see 2e). The flame is keyed to reach 0 exactly on f4124. Frame 4320 is the last picture, and the cut is at the 180.000 s boundary. |
| 2a | S17 could not fit its dialogue. | Fable's "You've got cream…" is cut. The moustache gag is carried by the bassoon, a held beat and Astra's "Duly noted." Timing: 7 words between 54.6 and 57.9. Neon speaks 5 words in 2.2 s (2.27/s) and Astra 2 words in 0.9 s. |
| 2b | Astra's S27 line ran at 3.21 words/s. | The line is now "It's us. We're making the wind." That is 6 words from 1:29.0 to 1:31.8, or 2.14/s. Every S27 whisper has its own window, and none goes above 2.3/s. |
| 2c | The S37 calls could not fit into 7 s. | S37 is now **dialogue-free for its full 15 s**. The calls are taught in S34–S35 and fade out in S36, where the team rotates wordlessly on the second cycle. |
| 2d | "Make a wish" collided with the inhale. | "Thank you" starts at **2:49.0** and "Make a wish" runs **2:50.0–2:51.3**. The inhale runs 2:50.9–2:51.4, under "wish". The blow comes at 2:51.4 and the flame is out at 2:51.8. |
| 2e | Other line windows were too fast (proactive audit). | Several timed windows were fixed: S07 Astra now has 3.5 s; S08 Jeremy has "Here you all are!"; S15 Fable is cut to "Neon—"; S39 moves the shadow to 2:25.2 so the lines fit. The S41 order is now blow, then Neon's proud whisper, then the child's "…oh?", so the 2-word whisper gets 0.9 s. |
| 2f | The "85 s silent" claim was unsupported. | Removed. It is replaced by the honest bound and the measured list in the header. |
| 3 | The crossing contradicted the wind-warning order. | The crossing now runs on a **bar-locked cycle**. At downbeat *t* the wrapper flutters and the rotation starts (Astra: "Swap—"). At *t*+0.4 Fable whistles and calls the side mid-move. At *t*+0.8 the overlap edge is set as the gust lands. At *t*+0.9 the formation settles. Coverage stays continuous. The seven S37 rotations alternate direction with FAN_3's sweep. The fan pass is now **2:08.25** (tray X +0.90), and the camera orbit and crown reveal are timed from that point. |
| Non-blocking | Adopted suggestions. | Locked cast IDs are used directly. "Birthday candle" is replaced by "…Oh. We're in the way." "…Fair." is cut. The board is readable from 2:58.2 (1.8 s hold), with the tilt starting at 2:57.0. The 1.15 ignition overshoot and 85° canopy overshoot are now allowed in the control ranges. The inhale blows toward +X and the blow toward −X, and the child's breaths are exempt from the wind-order rule. The wrapper sits 4 cm from the wick so it is in every FLAME frame. |

**Word floor.** Fixes 2a–2c cut 14 words. This node's rules require 250–330 words, so 250 is restored with short character lines only, and no exposition was added:
- Astra blames Fable in the moment ("Fable—!" in S25), which sets up her own "It's us."
- Neon's oblivious "Still burning." lands just before the child's "…oh?".
- Astra's "Delivered." is the spec-minded half of the reversal.
- Fable's "…It's both." settles the dancing argument.

## Cast and voice notes

| Character | Embodiment | ElevenLabs voice (locked, `notes/cast.md`) | Voice design / direction |
|---|---|---|---|
| **NEON** (she) | A vermilion `#FF4B2B` paper cocktail umbrella with a coral printed edge. The canopy is 8 hinged wedges, `neon_open` 0–85°. She has a toothpick stem and two bead eyes. | `O85cwolMqldpIxQ9gM5f` "Neon (bar6)". Fallback: `IxmWj8KacluVygnBAbPh`. | Bright mezzo, about 25, light South London, with a grin in it. Buoyant, upward lifts, theatrical gasps. Loud in public; suddenly small and sincere when quiet. |
| **FABLE** (he) | A mint `#7FD8B6` accordion paper fan with a lemon print: 9 hinged pleats on a craft stick, painted eyes. A slit in his top fold **whistles on G**. | `oMeI7NKNwTGlYidyCor8` "Fable (bar6)". Fallback: `lCRGRkL8hSvyCK0gosFc`. | Warm, husky light baritone, about 40, soft Welsh lilt. Unhurried, so short observations sound like discoveries. Can whisper without losing warmth. |
| **ASTRA** (she) | A cobalt `#2457D6` origami sailboat with a white sail. One side flap unfolds into a shield. Her mast leans for expression; two white dot eyes at the bow. | `7lrkMTLmu7BHMd9P9CPt` "Astra (bar6)". Fallback: `vJz7FP0ctNmfalcl89rt`. | Low, clear alto, about 40, Mid-Atlantic. Economical, with crisp consonants. Quietly mischievous deadpan. Frightened means quieter and more deliberate, not louder. |
| **JEREMY** (the User) | A chambray cuff with a brass button, a defocused hand with the match, and a broad warm hand shadow. No face. | Account voice **Jeremy** `mIUyP76jgbo66riDJK6m`. | Warm, close, conspiratorial at the start. At the end, gentle and amused: someone waiting patiently for a child to make her wish. |
| **THE CHILD** | Never seen: a bobbing gold paper crown, a crowned head shadow, and breath shown as wind. | SFX only. | Giggle, huge inhale, blow, a tiny puzzled "…oh?", one irregular delighted laugh, 4 small claps. |

**Tags (eleven_v3).**
- Tags used: `[whispers] [laughs] [chuckles] [sighs] [happy gasp] [excited] [curious] [dismissive] [questioning] [annoyed] [surprised] [thoughtful] [reassuring] [sympathetic] [sad] [happy] [mischievously] [short pause] [deadpan]`.
- Test before the batch run: `[sheepish] [sleepy] [proud]`. If any fails, drop it and let punctuation carry the delivery.
- Voice the dialogue scene by scene with `/v1/text-to-dialogue/with-timestamps`, in four scenes: S02–S17, S18–S27, S28–S36, S38–S48.
- Verify every timed window against the generated word timestamps before animating. If a line overruns, re-generate it; don't squeeze it.

## Build reference (applies to every shot)

**Set** (metres).
- `SET_Counter`: 3.6 m, X −1.8 to +1.8, top at Z 0.90, cream enamel `#F4EBDD`.
- `SET_Belt`: along X on the front half, with a stripe scroll and rollers.
- `FAN_1`, `FAN_2`, `FAN_3`: one pale-pink `#F2B8B0` model instanced three times. They sit on the back edge (+Y) at X −0.80 / 0.00 / +0.90 and blow toward −Y.
- `PR_Crown`: gold paper at X +1.75, bobbing between Z 1.05 and 1.12.
- `PR_Board`: on the far-end awning post at X +1.85, Z 1.35, directly above the crown.
  - `TX_Board_A` reads "THE SUNDAE BAR / Neon, Fable & Astra walk into a bar…".
  - `TX_Board_B` reads "THE SUNDAE BAR / …and make a wish."
  - Swap the textures while the board is off-screen, at any frame between 0:10.0 and 2:57.0.
- `PR_Tray` carries:
  - `PR_Coupe`: butter-yellow ceramic, three scoops, a cream swirl, GN sprinkles and a wafer.
  - `PR_Candle`: red and white stripes.
  - `FX_Flame`: two nested emissive cones plus a point light.
  - **`PR_Wrapper`**: a striped straw wrapper tied to the wafer 4 cm from the wick (Wave modifier), so it is readable in every `CAM_FLAME` frame.
  - The three characters.
- Backdrop: pier railing, bunting (Wave), a butter `#F7D774` and white awning, and a sky `#9ED3F0` / sea `#5FB3B3` gradient.

**Tray X keys** (linear between keys):

| Time | 0:00 | 0:27.2 | 0:28.0 (belt starts) | 0:51.6 | 0:58.0 | 1:15.0 | 1:50.0 | 2:03.0 | 2:18.0 (belt stops) |
|---|---|---|---|---|---|---|---|---|---|
| X | −1.70 | −1.60 | −1.60 | −0.80 (FAN_1) | −0.58 | 0.00 (FAN_2) | +0.25 | +0.55 | +1.55 |

The tray passes **FAN_3 (X +0.90) at 2:08.25**. FAN_3's air reaches the tray while X is between +0.30 and +1.45, which is 1:52.2–2:16.5.

**`CTRL` empty, custom properties:**
- `wind` 0–1.
- `wind_az`: the direction the air travels, in degrees from −Y. 0 means straight off the fans; −90 means toward −X; +90 means toward +X.
  - FAN_3 yaw ±40° maps directly to `wind_az` ±40°.
  - The child's **inhale is +90** (air pulled toward the crown). Her **blow is −90**.
- `flame` 0–**1.15**: 1.15 is the ignition overshoot, 1.0 is healthy at 2.5 cm, 0.15 is the blue bead, 0 is out.
- `flame_blue` 0–1 mixes gold `#FFB84A` toward blue `#4A7BFF`. The flame light runs 15 W → 1.5 W → 0, tracking `flame`.
- `neon_open` 0–**85°**, `fable_spread` 0–1, `astra_sail` 0–1, `astra_flap` 0–1.

**Wind-order rule** (fans only):
1. At *t*, `PR_Wrapper` flutters.
2. At *t*+0.4 s, Fable's whistle sounds on G and his top fold vibrates.
3. At *t*+0.8 s, the gust hits the flame and the characters.

Exceptions:
- **(a)** While Fable is folded shut (1:12.6–1:32.2) he cannot whistle, so gusts in that window get only the wrapper warning.
- **(b)** The child's breaths are **exempt**: no wrapper and no whistle. The arrival is meant to surprise.

**FAN_2 pulses** are hand-keyed at these times only. Each is `wind` 0.6 for 1.0 s.
- 0:59.5, 1:01.8, 1:04.0, 1:06.2, 1:08.4, 1:10.4, 1:12.6 (full warning order).
- 1:18.2, 1:22.5, 1:26.8 (no whistle).
- 1:34.0, 1:39.0 (full order).
- None after 1:39.0: the tray has moved out of its throw.

**Crossing cycle** (FAN_3, locked to the 84 BPM bar grid that starts at 1:50.0, one bar = 2.143 s):
- Cycle *k* starts on downbeat *t* = 1:50.0 + *k* × 2.143 s.
- Direction alternates with the fan head: even *k* = Left (yaw −40), odd *k* = Right (yaw +40).
- **Every cycle runs the same way:**
  - *t*: the wrapper flutters and the 120° rotation **starts** (eased, 0.9 s).
  - *t*+0.4: whistle, and Fable's call if he makes one.
  - *t*+0.8: the overlapped edge is **set** on the incoming side as the gust lands, and the flame holds at 1.0 ± 0.05.
  - *t*+0.9: settled.
- Coverage never opens: at every frame, at least two panels overlap on the stream side.

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Wrapper *t* | 1:54.3 | 1:56.4 | 1:58.6 | 2:00.7 | 2:02.9 | 2:05.0 | 2:07.1 | 2:09.3 | 2:11.4 | 2:13.6 | 2:15.7 |
| Gust *t*+0.8 | 1:55.1 | 1:57.2 | 1:59.4 | 2:01.5 | 2:03.7 | 2:05.8 | 2:07.9 | 2:10.1 | 2:12.2 | 2:14.4 | 2:16.5 |
| Side | L | R | L | R | L | R | L | R | L | R | L |

**Cameras.**
- `CAM_MAP`: 35 mm, f/5.6, side-wide of the whole counter.
- `CAM_TRAVEL`: 50/85 mm, f/2.8, on `RIG_Travel`, which follows the tray's X.
- `CAM_FLAME`: 85 mm macro about 18 cm from the wick, faces soft behind.
- `CAM_FANPOV`: 35 mm, low.
- `CAM_PIER`: 35 mm.
- `CAM_MATCH`: 85 mm macro.
- Framing: always at eye level, eyes never cropped, nothing in the foreground crossing a speaking face.

**Light.**
- One warm sun, 45° from screen-left and behind.
- Sky world for fill, plus a white bounce card.
- Awning-stripe gobo drifting on a slow sine.
- Lavender `#B9B2D8` shadows.
- **QA:** no region below 12% luma. The sun **never dims**.

**Music.**
- 3/4 waltz at 84 BPM.
- **Cue A** 0:00–1:15: `[Pier]` 0–10, `[Wake]` 10–26, `[The Errand]` 26–42, `[First Fan]` 42–58, `[Pile-up]` 58–75.
- Silence 1:15–1:32.
- **Cue B** 1:32–2:26: `[Whistle]` 92–110, `[Crossing]` 110–138, `[Premature Triumph]` 138–146.
- Silence 2:26–2:36.
- **Cue C** 2:36–3:00: `[Letting Go]` 156–167, `[Held Breath]` 167–172, `[Coda]` 172–180.
- Hard stops are ffmpeg cuts with 10 ms fades.
- The Flame motif is a celesta stem, **G–C–E–D**, resolving to **C** only at 2:59.0.
- Music ducks −8 dB under dialogue.

---

## SHOTS

### Beat 1: The Sundae Bar (0:00–0:10)

**S01 · 00:00.0–00:05.0 · 5.0 s · f0001–0120 · PIER**
- **VISUAL:**
  - `CAM_PIER` at Z 1.4 on the boardwalk, framing the kiosk in high-key midday light: awning, bunting, rail, sea.
  - Slow 1.2 m push-in (ease-in-out) toward `PR_Board`.
  - The three fans idle at 2 rev/s. The crown bobs once at 0:03.5. Stripe shadows drift.
- **ON-SCREEN TEXT:** `TX_Board_A`, "THE SUNDAE BAR / Neon, Fable & Astra walk into a bar…". Readable by 0:03.0, with at least 8% margin from the frame edge.
- **DIALOGUE:** —
- **SFX:** Waves under the pier, distant gulls (L), bunting flutter, murmur with no intelligible words, three low fan hums (R).
- **MUSIC:** Cue A `[Pier]` at 0:00.0: solo ukulele and glockenspiel.

**S02 · 00:05.0–00:10.0 · 5.0 s · f0121–0240 · CRANE**
- **VISUAL:**
  - Continuous crane down from the board (Z 1.40 → 0.98), then track left along the whole counter, past the three fans, to the tray at X −1.70. The route is shown once, empty.
  - Reveal the **unlit** candle and the sleepers (eyelid planes closed):
    - Neon shut, leaning on the wafer.
    - Fable flat on the cream swirl.
    - Astra half-sunk in the vanilla scoop.
  - The wrapper hangs limp.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY (O.S., screen-right, 0:05.6–0:08.8) `[mischievously]` "Eyes closed, birthday girl. No peeking yet!"
- **SFX:** The child's giggle off-right at 0:09.0. A ceramic clink.
- **MUSIC:** `[Pier]`, ducked. It ends at 0:10.0.

### Beat 2: Wake-up (0:10–0:26)

**S03 · 00:10.0–00:12.5 · 2.5 s · f0241–0300 · MATCH**
- **VISUAL:**
  - `CAM_MATCH` macro. The cuff enters from the right, hand soft.
  - The matchbox drawer is half-open on five spent matches. This is incidental; never feature it.
  - **Strike at 0:12.0 (f289):** the sulphur head flares (emission 0 → 40 → 8 W over 6 frames).
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY (0:10.2–0:11.8) `[whispers]` "Right… nearly ready."
- **SFX:** Match rasp and flare at 0:12.0.
- **MUSIC:** `[Wake]`, near-silent.

**S04 · 00:12.5–00:15.0 · 2.5 s · f0301–0360 · FLAME: first light**
- **VISUAL:**
  - `CAM_FLAME`: the wick sharp, the sleepers soft behind (L–C–R), the wrapper visible lower-left.
  - **The wick catches at 0:13.5 (f325):** `flame` 0 → 1.15 → 1.0 over 12 frames.
  - Heat-shimmer card (noise, alpha 0.08). The flame light rises 0 → 15 W and warms their faces.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** —
- **SFX:** Wick *fwip*. A candle-hiss loop under every flame shot.
- **MUSIC:** **Motif #1**, celesta G–C–E–D at 0:13.5 / 14.2 / 14.9 / 15.6, left unresolved.

**S05 · 00:15.0–00:17.5 · 2.5 s · f0361–0420 · NEON CU**
- **VISUAL:**
  - 85 mm CU.
  - **Pop at 0:15.2 (f366):** `neon_open` 0 → 85 → 80° in 4 frames. The stem squashes (bend 0 → 8° → 0).
  - Her bead eyes open and she leans toward the heat.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON (0:15.4–0:17.3) `[happy gasp]` "Oh! Warm! Hello, hello!"
- **SFX:** Paper-umbrella pop at 0:15.2, stem creak.
- **MUSIC:** `[Wake]`: pizzicato pop on 0:15.2.

**S06 · 00:17.5–00:20.0 · 2.5 s · f0421–0480 · FABLE CU**
- **VISUAL:**
  - 85 mm CU. `fable_spread` 0 → 0.6 (0:17.6–0:18.4), and he rolls end over end onto the rim.
  - **Sneeze at 0:18.6:** spread snaps 0.6 → 0.2 → 0.6, firing 30 sprinkles in a 0.4 s arc (GN). He blinks.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** FABLE (0:18.9–0:19.9) `[sheepish]` "…Sorry. Sprinkles."
- **SFX:** Accordion rustle, sneeze puff at 0:18.6 (SFX), sprinkles pattering.
- **MUSIC:** `[Wake]`: clarinet "yawn".

**S07 · 00:20.0–00:23.5 · 3.5 s · f0481–0564 · ASTRA CU**
- **VISUAL:**
  - 85 mm CU on the vanilla scoop.
  - Astra tips up (X rotation −70 → 0°, 0:20.1–0:20.8, ease-out), and her sail unfolds.
  - Her eyes open at 0:20.4, one after the other. A vanilla drip slides off her bow. Her mast leans 10° left.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA (0:20.6–0:23.3) `[questioning]` "Why am I in ice cream?"
- **SFX:** Suck-pop out of the ice cream, crease clicks, drip tick.
- **MUSIC:** `[Wake]`: marimba tick at 0:21.0.

**S08 · 00:23.5–00:26.0 · 2.5 s · f0565–0624 · THREE-SHOT + HAND**
- **VISUAL:**
  - 50 mm three-shot: Neon L, flame C, Fable R, Astra front-R.
  - `GOBO_Hand`'s warm shadow slides over them (0:23.6–0:24.2). The cuff lowers at the top of frame, clear of their eyes.
  - All three lean back and look up.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY (0:23.8–0:25.7) `[excited]` "Here you all are!"
- **SFX:** Cuff rustle, flame hiss.
- **MUSIC:** `[Wake]`: glockenspiel G–C.

### Beat 3: The goal (0:26–0:42)

**S09 · 00:26.0–00:30.0 · 4.0 s · f0625–0720 · TRAY ON BELT**
- **VISUAL:**
  - 50 mm ¾ shot. The hand slides the tray onto the belt (X −1.70 → −1.60, 0:26.2–0:27.2).
  - **The belt starts at 0:28.0 (f673).**
  - Fable leans to whisper to Neon, and she nods.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE `[whispers]` "He seems nice."
  - JEREMY: "She's been waiting all day."
- **SFX:** Coupe clink, belt clunk at 0:28.0, roller rumble.
- **MUSIC:** `[The Errand]` at 0:26.0, ducked.

**S10 · 00:30.0–00:34.5 · 4.5 s · f0721–0828 · THE POINT**
- **VISUAL:**
  - 50 mm low reverse from behind the coupe. The three in ¾ profile look toward +X.
  - Jeremy's defocused finger points from the right edge.
  - **Rack focus at 0:32.5** from the finger to the far crown, with the fans soft in between.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY: "Get this flame to the end of the bar."
- **SFX:** Fan hums swell (R), the crown rustles far off.
- **MUSIC:** `[The Errand]`.

**S11 · 00:34.5–00:38.0 · 3.5 s · f0829–0912 · MAP #1**
- **VISUAL:**
  - `CAM_MAP` locked.
  - Tray at X ≈ −1.5, the three fans along the back, the crown bobbing (2 Hz, 2 cm) under the board.
  - Neon's canopy pops 60 → 80° on "Easy!".
- **ON-SCREEN TEXT:** — (the board is too small to read here, by design)
- **DIALOGUE:**
  - JEREMY: "Still burning. Can you do that?"
  - NEON `[excited]` "Easy!"
- **SFX:** Belt rumble, fan hums panned to their X positions, gulls.
- **MUSIC:** `[The Errand]`.

**S12 · 00:38.0–00:42.0 · 4.0 s · f0913–1008 · FAN POV**
- **VISUAL:**
  - `CAM_FANPOV` low in front of `FAN_1`. The cage and rotor loom soft in the right third; the three are small and sharp centre-left.
  - Fable shrinks to `fable_spread` 0.3 on "fans". Neon bumps him with her canopy on "So are you!".
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA `[dismissive]` "Define easy."
  - FABLE `[thoughtful]` "…Those are fans."
  - NEON `[excited]` "So are you!"
- **SFX:** `FAN_1` whirr up close.
- **MUSIC:** `[The Errand]` ends at 0:42.0.

### Beat 4: First fan, Neon solo (0:42–0:58)

**S13 · 00:42.0–00:46.0 · 4.0 s · f1009–1104 · TRAVEL**
- **VISUAL:**
  - `CAM_TRAVEL` 50 mm, low ¾.
  - Fable gives a pleat shrug. Astra ticks her flap at the three fans (`astra_flap` 0 → 0.5, three times).
  - Neon is already hopping to the fan-side rim.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE `[sighs]` "…Not that kind."
  - ASTRA: "Three fans. One each."
- **SFX:** Three flap *thwip*s, stem taps.
- **MUSIC:** `[First Fan]` at 0:42.0: 6/8 comic chase.

**S14 · 00:46.0–00:49.0 · 3.0 s · f1105–1176 · NEON v FAN 1**
- **VISUAL:**
  - 50 mm frontal ¾. Neon plants at 80° facing `FAN_1` (`wind` 0.35, az 0).
  - Behind her the flame stands **straight**. She twirls 30° and bounces.
  - Astra's mast tilts on "Watching."
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON `[excited]` "Dibs! Watch and learn."
  - ASTRA `[deadpan]` "Watching."
- **SFX:** Canopy rustle, `FAN_1` louder.
- **MUSIC:** `[First Fan]`.

**S15 · 00:49.0–00:51.5 · 2.5 s · f1177–1236 · FLAME: wind-order lesson #1**
- **VISUAL:**
  - `CAM_FLAME`: the flame sharp, Neon soft L, Fable soft R.
  - **Wind order:**
    - 0:50.3 the wrapper flutters (f1208).
    - 0:50.7 Fable's fold quivers and he turns toward Neon (f1218).
    - **0:51.1 the gust lands (f1227)**: the flame leans 45° and drops to 0.7.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON (0:49.1–0:50.0) "See? Easy—"
  - FABLE (0:50.7–0:51.1, cut off by the gust) `[curious]` "Neon—"
- **SFX:** Wrapper flutter, **thin whistle on G** (quiet), rising gust.
- **MUSIC:** `[First Fan]` rests a beat at 0:50.7 so the whistle reads.

**S16 · 00:51.5–00:53.5 · 2.0 s · f1237–1284 · BLOWN AWAY**
- **VISUAL:**
  - 50 mm wider. `wind` 0.9. Neon's canopy balloons (bend 15°), she lifts 8 cm at 0:51.6 and sails backward into the cream swirl, **landing at 0:52.8** (squash 0.7).
  - The flame recovers to 1.0 by 0:53.4.
  - Astra flips her flap over her own face.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON `[surprised]` "Whoa— no no no—"
- **SFX:** Gust *whumph*, paper flap, cream *splut* at 0:52.8.
- **MUSIC:** `[First Fan]`: tumbling woodwind run.

**S17 · 00:53.5–00:58.0 · 4.5 s · f1285–1392 · CREAM MOUSTACHE**
- **VISUAL:**
  - 85 mm CU. Neon pops up at 0:53.8 wearing a white **cream moustache** (a bezier blob), canopy rumpled to 55°.
  - Silent hold 0:54.0–0:54.6.
  - Astra's flap flicks on "Duly noted." At 0:57.9 Neon half-closes, shy.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON (0:54.6–0:56.8) `[annoyed]` "I had it under control."
  - ASTRA (0:57.0–0:57.9) `[deadpan]` "Duly noted."
- **SFX:** Cream squelch, flap *thwip*.
- **MUSIC:** **Bassoon blurt at 0:54.0** (f1297). The cue resolves at 0:58.0.

### Beat 5: Collision (0:58–1:19)

**S18 · 00:58.0–01:01.0 · 3.0 s · f1393–1464 · MAP #2**
- **VISUAL:**
  - `CAM_MAP`, tray at −0.58 nearing `FAN_2`.
  - Pulse at 0:59.5 (wrapper 0:58.7, whistle 0:59.1).
  - Astra slides to the fan side with her flap out.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA: "Fan two is mine. Stand back."
- **SFX:** `FAN_2` *whumph*, faint whistle.
- **MUSIC:** `[Pile-up]` at 0:58.0.

**S19 · 01:01.0–01:03.0 · 2.0 s · f1465–1512 · NEON DIVES IN**
- **VISUAL:** 50 mm with a fast 15 cm push. Neon, still moustached, lands front-centre in front of Astra at 80°. Pulse at 1:01.8.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON: "I'll take the front!"
- **SFX:** Canopy pop, thunk, *whumph*.
- **MUSIC:** Ukulele barges over the marimba.

**S20 · 01:03.0–01:05.0 · 2.0 s · f1513–1560 · FABLE HEARS**
- **VISUAL:**
  - 85 mm CU, `fable_spread` 0.9.
  - Wrapper 1:03.2 (BG), fold vibrates 1:03.6, pulse 1:04.0.
  - He looks to the others; they don't look back.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** FABLE: "Wait— listen— it's—"
- **SFX:** Wrapper, **whistle on G** (louder), *whumph*.
- **MUSIC:** Clarinet squeak.

**S21 · 01:05.0–01:07.0 · 2.0 s · f1561–1608 · EDGE FIGHT 1**
- **VISUAL:** 50 mm two-shot. The pulse at 1:06.2 knocks Neon's canopy into Astra's sail (Simple Deform 15°). Astra shoves back.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA `[annoyed]` "That's my edge!"
- **SFX:** Paper scrape, crease click.
- **MUSIC:** Building.

**S22 · 01:07.0–01:09.0 · 2.0 s · f1609–1656 · EDGE FIGHT 2**
- **VISUAL:** Reverse two-shot. Neon shoves back and the pair rotates 20°. Pulse at 1:08.4.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON `[annoyed]` "It's everyone's edge!"
- **SFX:** Paper thwacks, coupe rattle.
- **MUSIC:** Crescendo.

**S23 · 01:09.0–01:11.0 · 2.0 s · f1657–1704 · SANDWICH**
- **VISUAL:** 50 mm three-shot. Fable steps between them to point at the fan and is squeezed (`fable_spread` 0.9 → 0.4). Pulse at 1:10.4.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** Sequential barks, not overlapping:
  - ASTRA: "Neon!"
  - NEON: "Astra!"
  - FABLE: "…Ow."
- **SFX:** Paper crunch, *whumph*.
- **MUSIC:** Peak.

**S24 · 01:11.0–01:13.0 · 2.0 s · f1705–1752 · THE FLINCH**
- **VISUAL:**
  - 85 mm CU. Wrapper 1:11.8, whistle 1:12.2.
  - **At 1:12.6 (f1743)** the pulse hits and he **flinches**: pleats snap 0.4 → 0 in 2 frames.
  - The snap fires a 20-point sugar-dust puff at the wick. He stays shut until 1:32.2.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** — (a non-verbal intake only)
- **SFX:** Snap-shut plus *pfft* at 1:12.6.
- **MUSIC:** Last tutti.

**S25 · 01:13.0–01:15.0 · 2.0 s · f1753–1800 · THE FLAME SHRINKS**
- **VISUAL:**
  - `CAM_FLAME`. The puff arrives at **1:13.1 (f1755)**. The flame flattens (lean 70°) and goes `flame` 1.0 → 0.15, `flame_blue` 0 → 1 by f1800.
  - The light drops 15 → 1.5 W. The sun is unchanged.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA (1:13.2–1:13.6) `[annoyed]` "Fable—!"
  - NEON (1:13.9–1:14.3) `[gasps]` "No—"
- **SFX:** Sputter, near-extinction tick.
- **MUSIC:** `[Pile-up]` plays its last frame at f1800. **Silence from f1801 (1:15.0).**

**S26 · 01:15.0–01:19.0 · 4.0 s · f1801–1896 · FREEZE**
- **VISUAL:** 50 mm locked three-shot, frozen mid-collision, with a **blue bead** at the centre. Only the stripe shadows move. Pulse at 1:18.2 (wrapper 1:17.4, no whistle), and the bead trembles.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** —
- **SFX:** Near-silence, one pulse, flame tick, very low sea.
- **MUSIC:** None.

### Beat 6: Low point (1:19–1:32)

**S27 · 01:19.0–01:32.0 · 13.0 s · f1897–2208 · THE BLUE BEAD (locked-off)**
- **VISUAL:**
  - `CAM_FLAME` locked. The bead (`flame` 0.15 ± 0.05) is sharp; Neon L, Fable C, Astra R are soft, eyes visible.
  - They untangle by millimetres.
  - Pulses at **1:22.5** and **1:26.8**, each with the wrapper 0.8 s earlier and **no whistle**. Each dips the bead to 0.08, and all three wince.
  - From 1:29.0, Neon's canopy and Astra's sail lower in contrition.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** All whispered.
  - 1:19.4–1:20.4 NEON `[whispers]` "Nobody. Move."
  - 1:20.9–1:22.3 NEON `[whispers]` "…Is it out?"
  - 1:23.3–1:24.1 ASTRA `[whispers]` "Not yet."
  - 1:24.4–1:26.3 FABLE `[whispers]` "I'm sorry. I flinched."
  - 1:27.4–1:28.8 NEON `[whispers]` "I shoved first."
  - 1:29.0–1:31.8 ASTRA `[whispers]` "It's us. We're making the wind."
- **SFX:** Two far pulses, flame tick, low waves.
- **MUSIC:** None.

### Beat 7: The turn (1:32–1:50)

**S28 · 01:32.0–01:35.0 · 3.0 s · f2209–2280 · THE WHISTLE**
- **VISUAL:**
  - 50 mm, slow 10 cm push toward Fable.
  - He deliberately **unfolds** (`fable_spread` 0 → 0.8, 1:32.2–1:33.0, f2214), the opposite of the flinch.
  - Wrapper 1:33.2, **whistle 1:33.6 (f2247)**, gust 1:34.0 (the bead dips). Neon turns to him on the whistle.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON (1:32.0–1:33.4) `[whispers]` "…Fable? You okay?"
- **SFX:** Pleat flutter, a clear **whistle on G**, gust.
- **MUSIC:** Cue B `[Whistle]` at 1:32.0. **Solo piano answers on G at 1:33.9 (f2255).**

**S29 · 01:35.0–01:39.5 · 4.5 s · f2281–2388 · FABLE'S DISCOVERY**
- **VISUAL:**
  - 85 mm CU, pleats at 0.8, eyes wide. He raises one pleat: *listen*.
  - Wrapper 1:38.2, his fold sings 1:38.6 **under "before it"**, and **the gust lands at 1:39.0 (f2377) on "blows"**. His pleats ripple; he **doesn't flinch**.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** FABLE (1:35.0–1:39.2) `[curious]` "Hear that? That's me. I whistle before it blows."
- **SFX:** Whistle, gust.
- **MUSIC:** Sparse piano.

**S30 · 01:39.5–01:43.0 · 3.5 s · f2389–2472 · ASTRA'S PLAN**
- **VISUAL:**
  - 50 mm three-shot, Astra front-centre. She turns her bow to Fable, then sets her flap at **35° toward the fans** with a precise ease-out stop.
  - **Crease click at 1:42.6.** Neon watches, half-closed and unsure.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA (1:39.7–1:42.4) "You call it. I'm the edge."
- **SFX:** Crease click.
- **MUSIC:** Pizzicato joins at 1:41.0.

**S31 · 01:43.0–01:47.0 · 4.0 s · f2473–2568 · OVERLAP ME**
- **VISUAL:**
  - 85 mm two-shot. Neon's canopy drifts toward the sail, and she hesitates: pushing is her habit.
  - She **tucks her rim behind the sail edge** (1:45.6–1:46.4), overlapping 1.5 cm at 70°. Canopy behind, sail in front; this must read clearly.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA (1:43.0–1:45.7) `[reassuring]` "Don't push me out. Overlap me."
  - NEON (1:46.0–1:46.9) `[whispers]` "Like this?"
- **SFX:** Soft paper contact, no scrape.
- **MUSIC:** Pizzicato.

**S32 · 01:47.0–01:50.0 · 3.0 s · f2569–2640 · THE POCKET**
- **VISUAL:**
  - `CAM_FLAME`. Sail and canopy overlap on one side and Fable's pleats close the other: a **still pocket**. The wrapper goes **limp**.
  - **Regrowth 1:47.5–1:49.5 (f2581–2629):** `flame` 0.15 → 1.0, blue → gold, light 1.5 → 15 W. Gold rims all three faces.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA (1:47.1–1:47.9): "Like that."
  - NEON (1:48.1–1:49.9) `[whispers]` "Oh. Oh, that's nice."
- **SFX:** Regrowth *fwoomp*, then a healthy soft roar.
- **MUSIC:** **Motif #2** on piano and celesta from 1:47.5, unresolved.

### Beat 8: The crossing (1:50–2:18)

**S33 · 01:50.0–01:54.0 · 4.0 s · f2641–2736 · MAP #3**
- **VISUAL:**
  - `CAM_MAP`, tray at +0.25.
  - **`FAN_3` oscillates:** yaw ±40°, period 4.286 s (2 bars). It reverses on each downbeat; `wind_az` follows the yaw.
  - The crown bobs faster. The three hold a tight formation.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - FABLE: "Last one. It swings."
  - ASTRA: "Then so do we."
- **SFX:** Oscillation gear *clack* on each downbeat.
- **MUSIC:** Cue B `[Crossing]` at 1:50.0.

**S34 · 01:54.0–01:56.0 · 2.0 s · f2737–2784 · SWAP 1 (cycle k2, Left)**
- **VISUAL:** `CAM_TRAVEL` 50 mm, low ¾.
  - **1:54.3 (f2744):** the wrapper flutters and the 120° rotation **starts**. Astra leads to the left edge with her flap at 35°; Neon slides behind and tucks under the sail.
  - **1:54.7:** whistle and Fable's call, mid-move.
  - **1:55.1 (f2763):** the edge is set as the gust lands. The wall bows and the flame doesn't move.
  - **1:55.2:** settled.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA (1:54.3–1:54.6): "Swap—"
  - FABLE (1:54.7–1:55.0): "Left!"
  - NEON (1:55.2–1:56.1): "Got you."
- **SFX:** Clack, wrapper, whistle, muffled gust, paper slide.
- **MUSIC:** The phrase on **marimba** (Astra).

**S35 · 01:56.0–01:58.5 · 2.5 s · f2785–2844 · SWAP 2 (cycle k3, Right)**
- **VISUAL:** Same rig. The wrapper flutters and the reverse rotation starts at **1:56.4**, whistle at 1:56.8, edge set at the gust at **1:57.2**, settled at 1:57.3. Fable takes the outer edge as the third panel.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA (1:56.4–1:56.7): "Swap—"
  - FABLE (1:56.8–1:57.1): "Right!"
  - NEON (1:57.4–1:58.3): "Got you."
- **SFX:** Clack, whistle, muffled gust, slide.
- **MUSIC:** The phrase passes to **clarinet** (Fable).

**S36 · 01:58.5–02:03.0 · 4.5 s · f2845–2952 · DANCING (cycles k4 L, k5 R)**
- **VISUAL:**
  - Tighter 50 mm three-shot.
  - k4: wrapper 1:58.6, gust 1:59.4. Neon spins her canopy 360° in 0.7 s as she passes.
  - k5 (wrapper 2:00.7, gust 2:01.5) runs **with no calls**: they're in sync now. Astra's mast tilts, deadpan.
  - The k6 wrapper flutter starts at 2:02.9, across the cut.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON (1:58.6–1:59.5) `[laughs]` "We're dancing!"
  - ASTRA (1:59.7–2:01.0) `[deadpan]` "We are overlapping."
  - FABLE (2:01.7–2:02.6) `[chuckles]` "…It's both."
- **SFX:** Canopy whirr, clacks, whistles, muffled gusts.
- **MUSIC:** The phrase passes to **ukulele** (Neon).

**S37 · 02:03.0–02:18.0 · 15.0 s · f2953–3312 · THE CROSSING (one unbroken take, no dialogue)**
- **VISUAL:**
  - `CAM_TRAVEL` 50 mm on `RIG_Travel`, one 15 s take with no cut.
  - The rig tracks the tray from X +0.55 to +1.55. It orbits from a low front ¾ (az −30°) to **side-on at 2:08.25 (f3079)**, when the tray passes `FAN_3` and the fan sweeps through frame, then on to a low rear ¾ (az +60°) at 2:18.0.
  - **Seven rotations, cycles k6–k12**, each following the cycle rule. Directions alternate with the fan head: L, R, L, R, L, R, L. Gusts land at 2:03.7, 2:05.8, 2:07.9, 2:10.1, 2:12.2, 2:14.4 and 2:16.5.
  - The flame never dips (1.0 ± 0.05), and an overlap always faces the stream.
  - After the fan pass, the **crown grows from 8% of frame height (2:08.25) to 40% (2:18.0)**.
  - FAN_3's throw ends at 2:16.5 (tray X +1.45), and the last 1.5 s is a calm glide.
  - Stripe shadows sweep across all three. Soft bloom on the flame.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** — (Fable's whistles continue as SFX)
- **SFX:** A clack each downbeat, wrapper flutters, whistles, muffled gusts, belt rumble, paper slides.
- **MUSIC:** `[Crossing]` **full ensemble from 2:05.0**, building to 2:18.0.

### Beat 9: Arrival and reversal (2:18–2:36)

**S38 · 02:18.0–02:21.5 · 3.5 s · f3313–3396 · MAP #4 (arrival)**
- **VISUAL:**
  - `CAM_MAP`. **The belt stops at 2:18.0 (f3313)**, and the tray parks at +1.55 under the crown, with a healthy flame.
  - The formation bursts: Neon pops and spins, Fable flips, Astra's sail goes fully up.
- **ON-SCREEN TEXT:** — (the board is out of frame top)
- **DIALOGUE:**
  - NEON `[excited]` "We did it!"
  - FABLE `[happy]` "Still burning!"
  - ASTRA: "Delivered."
- **SFX:** Belt clunk-stop, ceramic settle, canopy pop.
- **MUSIC:** `[Premature Triumph]` from 2:18.0.

**S39 · 02:21.5–02:26.0 · 4.5 s · f3397–3504 · CELEBRATION → SHADOW**
- **VISUAL:**
  - 50 mm three-shot; they hop in a circle.
  - **At 2:25.2 (f3486)** a crowned-head shadow (`GOBO_Child`) slides in from the right and tints them lavender, staying at or above 12% luma. They freeze and look up.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON (2:21.6–2:23.0): "Told you. Easy."
  - ASTRA (2:23.2–2:25.0) `[sighs]` "Fine. It was dancing."
- **SFX:** Paper hops. The boardwalk bed dips at 2:25.2.
- **MUSIC:** Rising, then a **hard cut**: last music frame f3504.

**S40 · 02:26.0–02:28.0 · 2.0 s · f3505–3552 · INHALE: CLOSE RANKS**
- **VISUAL:**
  - `CAM_FANPOV` low behind the coupe, with the crown big and soft at top-right.
  - **Inhale at 2:26.0 (f3505):** `wind` 0.4, az **+90**. The wrapper lifts toward the crown.
  - Exempt from the wind-order rule: no whistle.
  - On instinct they snap their **overlap wall onto the crown side** (2:26.4–2:26.8). The lesson, misapplied.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA (2:26.2–2:26.7): "Incoming!"
  - NEON (2:26.8–2:27.7): "Close up!"
  - FABLE (2:27.8–2:28.1): "Brace!"
- **SFX:** The child's huge **intake of breath**, 2:26.0–2:27.4.
- **MUSIC:** **Silence.** Cue B is over.

**S41 · 02:28.0–02:31.0 · 3.0 s · f3553–3624 · THE BLOCKED BLOW**
- **VISUAL:**
  - 50 mm side three-shot.
  - **Blow at 2:28.2 (f3558):** `wind` 1.0, az **−90**. A napkin tumbles away and sprinkles roll.
  - The wall bows but holds. The flame leans 10° and **stays lit**.
  - Proud braced hold.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON (2:29.4–2:30.3) `[proud]` `[whispers]` "Still burning."
- **SFX:** Blow (2:28.2–2:29.2), napkin flap, sprinkles. **The child's tiny "…oh?" at 2:30.5 (f3613)** (SFX).
- **MUSIC:** None.

**S42 · 02:31.0–02:36.0 · 5.0 s · f3625–3744 · JEREMY REFRAMES**
- **VISUAL:** 50 mm, slightly higher. The cuff enters soft top-left, and a big gentle hand shadow settles over them, warm. They turn to it. Fable's pleats begin to droop as he listens.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY (2:31.2–2:35.8) `[chuckles]` "Oh, you three. You got it here. That part's hers."
- **SFX:** Cuff rustle, flame hiss, far gulls.
- **MUSIC:** None.

### Beat 10: Letting go (2:36–2:49)

**S43 · 02:36.0–02:39.0 · 3.0 s · f3745–3816 · FABLE UNDERSTANDS**
- **VISUAL:** 85 mm CU. He looks from the crown to the flame, then **folds gently flat** (0.8 → 0, 2:36.6–2:37.8), a slow fold that is the opposite of the flinch. He steps off the wall, clearing the line from crown to flame.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** FABLE (2:36.4–2:38.8) `[whispers]` "…Oh. We're in the way."
- **SFX:** Soft pleat fold.
- **MUSIC:** Cue C `[Letting Go]` at 2:36.0: solo felt piano, rubato.

**S44 · 02:39.0–02:41.5 · 2.5 s · f3817–3876 · ASTRA STEPS ASIDE**
- **VISUAL:** 85 mm CU. Her sail lowers 1 → 0 over 1.0 s and her flap folds in. She slides 4 cm aside, stops exactly on her mark, and looks at Neon.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** ASTRA (2:39.2–2:41.4) `[thoughtful]` "Then our part's done, Neon."
- **SFX:** Crease click, hull slide.
- **MUSIC:** `[Letting Go]`.

**S45 · 02:41.5–02:45.0 · 3.5 s · f3877–3960 · NEON ALONE**
- **VISUAL:** 85 mm over the flame: the flame sharp and low in frame, below her eye line; Neon mid-ground, still shielding alone at 80°; the crown soft behind. She tilts her head down to the flame.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** NEON (2:41.7–2:44.8) `[sad]` "But I just got good at this."
- **SFX:** Flame hiss, faint canopy creak.
- **MUSIC:** `[Letting Go]`.

**S46 · 02:45.0–02:49.0 · 4.0 s · f3961–4056 · THE CANOPY CLOSES**
- **VISUAL:**
  - 85 mm CU, locked. Astra (soft L) and Fable (soft R) come into the frame edges.
  - Starting on "always", her canopy **closes 80° → 0° from 2:46.8 to 2:48.9 (f4004–4055)**, ease-in-out. Her eyes close, then open.
  - She steps 3 cm aside. Full sun on the vermilion.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - ASTRA (2:45.1–2:45.8) `[sympathetic]` "You did."
  - FABLE (2:46.0–2:48.7) `[reassuring]` "Neon. It was always for her."
- **SFX:** Slow canopy rustle, stem creak.
- **MUSIC:** `[Letting Go]` hands over at 2:47.0 to `[Held Breath]`, a single decaying piano note.

### Beat 11: The wish and coda (2:49–3:00)

**S47 · 02:49.0–02:53.0 · 4.0 s · f4057–4152 · THE WISH**
- **VISUAL:**
  - 50 mm side shot, locked. The coupe is centred and the three stand aside on the near rim. The flame is alone; the crown is soft top-right.
  - Inhale 2:50.9–2:51.4 (f4103), az +90: the flame leans toward the crown.
  - **Blow at 2:51.4 (f4115)**, az −90.
  - **Flame out:** `flame` keyed 1.0 at f4115 (leaning), reaching **0.0 at f4124 (2:51.8)** with constant interpolation after. Light to 0 W at f4124.
  - A thin **smoke ribbon** rises: a curve mesh with noise and an animated bevel, not a volume. The sun stays full.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:** JEREMY `[whispers]`
  - (2:49.0–2:49.6, to the three) "Thank you."
  - `[short pause]`
  - (2:50.0–2:51.3, to her, with the inhale under "wish") "Make a wish."
- **SFX:** Inhale, blow-out *fff* at 2:51.4, smoke wisp. **One delighted, irregular child's laugh at 2:52.3 (f4136)**, then 4 small claps 2:52.6–2:53.4.
- **MUSIC:** `[Held Breath]` decays to silence by 2:52.0. **`[Coda]`** enters at 2:52.3 with the laugh: celesta and soft strings.

**S48 · 02:53.0–02:58.0 · 5.0 s · f4153–4272 · CODA: DROWSING**
- **VISUAL:**
  - 50 mm three-shot, warm and bright. They lean on each other on the rim as the smoke drifts between them and catches the sun.
  - Neon's closed canopy droops onto Astra's lowered sail; Fable's pleats sag.
  - Lids 0 → 0.7, fully closed by 2:57.0.
  - **At 2:57.0 (f4249) the camera starts tilting up along the smoke.** There is no cut into S49; the boundary is a timing marker.
- **ON-SCREEN TEXT:** —
- **DIALOGUE:**
  - NEON (2:53.3–2:55.6) `[sleepy]` "What did she wish for?"
  - ASTRA (2:55.9–2:57.2) `[sleepy]` "Not our part."
- **SFX:** Tail of the laugh, waves, one distant gull.
- **MUSIC:** `[Coda]`.

**S49 · 02:58.0–03:00.0 · 2.0 s · f4273–4320 · FINAL IMAGE**
- **VISUAL:**
  - The tilt continues (pitch +35° total, ease-out) and **settles on `PR_Board` at 2:58.2 (f4278)**.
  - Hold in bright sun with the bunting fluttering and the smoke wisp crossing the bottom of frame.
  - **Frame 4320 is the last picture.** The file ends at 180.000 s, with no fade.
- **ON-SCREEN TEXT:** `TX_Board_B`, "THE SUNDAE BAR / …and make a wish." Readable for 1.8 s, inside safe margins.
- **DIALOGUE:** —
- **SFX:** Waves, bunting.
- **MUSIC:** `[Coda]` plays the motif G–C–E–D, then **resolves to C for the first time at 2:59.0 (f4297)** and rings to the end.

---

## Sync points for `timings.json`

Instant event frame = `round(s×24)+1`. Ranges are inclusive. Dialogue word times are snapped from the eleven_v3 timestamps.

| Event | Time | Frame |
|---|---|---:|
| Match strike | 0:12.0 | 289 |
| Wick catches, motif #1 | 0:13.5 | 325 |
| Neon pops | 0:15.2 | 366 |
| Belt starts | 0:28.0 | 673 |
| Lesson 1: wrapper → whistle → gust | 0:50.3 → 0:50.7 → 0:51.1 | 1208 → 1218 → 1227 |
| Bassoon / moustache | 0:54.0 | 1297 |
| Fable flinch | 1:12.6 | 1743 |
| Puff reaches wick | 1:13.1 | 1755 |
| Blue bead; first silent frame | 1:15.0 | 1801 |
| Fable unfolds | 1:32.2 | 2214 |
| Whistle → piano G | 1:33.6 → 1:33.9 | 2247 → 2255 |
| Gust on "blows" | 1:39.0 | 2377 |
| Flame regrows | 1:47.5–1:49.5 | 2581–2629 |
| Crossing k2: rotation start → edge set | 1:54.3 → 1:55.1 | 2744 → 2763 |
| Crossing k3: start → set | 1:56.4 → 1:57.2 | 2794 → 2814 |
| Unbroken take | 2:03.0–2:18.0 | 2953–3312 |
| Tray passes FAN_3 | 2:08.25 | 3079 |
| Belt stops | 2:18.0 | 3313 |
| Child shadow | 2:25.2 | 3486 |
| Inhale; first silent frame | 2:26.0 | 3505 |
| Blocked blow | 2:28.2 | 3558 |
| Child "…oh?" | 2:30.5 | 3613 |
| Canopy closes | 2:46.8–2:48.9 | 4004–4055 |
| "Thank you" | 2:49.0 | 4057 |
| "Make a wish" | 2:50.0 | 4081 |
| Inhale / blow | 2:50.9 / 2:51.4 | 4103 / 4115 |
| **Flame out** | 2:51.8 | **4124** |
| **Laugh, `[Coda]`** | 2:52.3 | **4136** |
| Tilt starts / board settled | 2:57.0 / 2:58.2 | 4249 / 4278 |
| Resolving C | 2:59.0 | 4297 |
| Last picture frame; cut at 180.000 s | 2:59.958 | 4320 |

The intermediate crossing cycles k4–k12 follow the cycle table in the build reference, with the same formula.

## Running threads (every line pays off)

| Thread | Lines and shots |
|---|---|
| **Easy** | "Easy!" (S11) → "Define easy." (S12) → "Watch and learn." / "Watching." (S14) → "See? Easy—" (S15) → "Told you. Easy." (S39) |
| **Still burning** (the literal spec) | Jeremy, "Still burning." (S11) → Fable, "Still burning!" (S38) → Neon's proud "Still burning." against the child's "…oh?" (S41) |
| **Fans** | "Those are fans." / "So are you!" / "…Not that kind." (S12–S13). Fable is a fan too, and his gift is the whistle. |
| **The whistle** | Planted and cut off (S15) → ignored (S20) → silenced by the flinch (S24–S27) → discovered (S29) → called (S34–S35) → wordless trust (S36–S37) |
| **Edges and blame** | "One each" (S13) → "Fan two is mine" (S18) → "That's my edge!" / "It's everyone's edge!" (S21–S22) → "Fable—!" (S25) → "It's us." (S27) → "I'm the edge." / "Overlap me." (S30–S31) |
| **Dancing** | "We're dancing!" / "We are overlapping." / "…It's both." (S36) → "Fine. It was dancing." (S39) |
| **Whose part** | "Delivered." (S38) → "That part's hers." (S42) → "We're in the way." (S43) → "Then our part's done, Neon." (S44) → "Not our part." (S48) |
| **Bookend** | They wake on the match (S03–S07) and drowse in its smoke (S48). The board goes from "walk into a bar…" to "…and make a wish." |

## Word count and timing table

J = Jeremy, N = Neon, F = Fable, A = Astra. Performance tags and the child's SFX are not counted.

| Shot | Start | End | Dur (s) | Words | J | N | F | A | w/s |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| S01 | 00:00.0 | 00:05.0 | 5.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S02 | 00:05.0 | 00:10.0 | 5.0 | 7 | 7 | 0 | 0 | 0 | 1.40 |
| S03 | 00:10.0 | 00:12.5 | 2.5 | 3 | 3 | 0 | 0 | 0 | 1.20 |
| S04 | 00:12.5 | 00:15.0 | 2.5 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S05 | 00:15.0 | 00:17.5 | 2.5 | 4 | 0 | 4 | 0 | 0 | 1.60 |
| S06 | 00:17.5 | 00:20.0 | 2.5 | 2 | 0 | 0 | 2 | 0 | 0.80 |
| S07 | 00:20.0 | 00:23.5 | 3.5 | 6 | 0 | 0 | 0 | 6 | 1.71 |
| S08 | 00:23.5 | 00:26.0 | 2.5 | 4 | 4 | 0 | 0 | 0 | 1.60 |
| S09 | 00:26.0 | 00:30.0 | 4.0 | 8 | 5 | 0 | 3 | 0 | 2.00 |
| S10 | 00:30.0 | 00:34.5 | 4.5 | 9 | 9 | 0 | 0 | 0 | 2.00 |
| S11 | 00:34.5 | 00:38.0 | 3.5 | 7 | 6 | 1 | 0 | 0 | 2.00 |
| S12 | 00:38.0 | 00:42.0 | 4.0 | 8 | 0 | 3 | 3 | 2 | 2.00 |
| S13 | 00:42.0 | 00:46.0 | 4.0 | 7 | 0 | 0 | 3 | 4 | 1.75 |
| S14 | 00:46.0 | 00:49.0 | 3.0 | 5 | 0 | 4 | 0 | 1 | 1.67 |
| S15 | 00:49.0 | 00:51.5 | 2.5 | 3 | 0 | 2 | 1 | 0 | 1.20 |
| S16 | 00:51.5 | 00:53.5 | 2.0 | 4 | 0 | 4 | 0 | 0 | 2.00 |
| S17 | 00:53.5 | 00:58.0 | 4.5 | 7 | 0 | 5 | 0 | 2 | 1.56 |
| S18 | 00:58.0 | 01:01.0 | 3.0 | 6 | 0 | 0 | 0 | 6 | 2.00 |
| S19 | 01:01.0 | 01:03.0 | 2.0 | 4 | 0 | 4 | 0 | 0 | 2.00 |
| S20 | 01:03.0 | 01:05.0 | 2.0 | 3 | 0 | 0 | 3 | 0 | 1.50 |
| S21 | 01:05.0 | 01:07.0 | 2.0 | 3 | 0 | 0 | 0 | 3 | 1.50 |
| S22 | 01:07.0 | 01:09.0 | 2.0 | 3 | 0 | 3 | 0 | 0 | 1.50 |
| S23 | 01:09.0 | 01:11.0 | 2.0 | 3 | 0 | 1 | 1 | 1 | 1.50 |
| S24 | 01:11.0 | 01:13.0 | 2.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S25 | 01:13.0 | 01:15.0 | 2.0 | 2 | 0 | 1 | 0 | 1 | 1.00 |
| S26 | 01:15.0 | 01:19.0 | 4.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S27 | 01:19.0 | 01:32.0 | 13.0 | 20 | 0 | 8 | 4 | 8 | 1.54 |
| S28 | 01:32.0 | 01:35.0 | 3.0 | 3 | 0 | 3 | 0 | 0 | 1.00 |
| S29 | 01:35.0 | 01:39.5 | 4.5 | 9 | 0 | 0 | 9 | 0 | 2.00 |
| S30 | 01:39.5 | 01:43.0 | 3.5 | 6 | 0 | 0 | 0 | 6 | 1.71 |
| S31 | 01:43.0 | 01:47.0 | 4.0 | 8 | 0 | 2 | 0 | 6 | 2.00 |
| S32 | 01:47.0 | 01:50.0 | 3.0 | 6 | 0 | 4 | 0 | 2 | 2.00 |
| S33 | 01:50.0 | 01:54.0 | 4.0 | 8 | 0 | 0 | 4 | 4 | 2.00 |
| S34 | 01:54.0 | 01:56.0 | 2.0 | 4 | 0 | 2 | 1 | 1 | 2.00 |
| S35 | 01:56.0 | 01:58.5 | 2.5 | 4 | 0 | 2 | 1 | 1 | 1.60 |
| S36 | 01:58.5 | 02:03.0 | 4.5 | 7 | 0 | 2 | 2 | 3 | 1.56 |
| S37 | 02:03.0 | 02:18.0 | 15.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| S38 | 02:18.0 | 02:21.5 | 3.5 | 6 | 0 | 3 | 2 | 1 | 1.71 |
| S39 | 02:21.5 | 02:26.0 | 4.5 | 7 | 0 | 3 | 0 | 4 | 1.56 |
| S40 | 02:26.0 | 02:28.0 | 2.0 | 4 | 0 | 2 | 1 | 1 | 2.00 |
| S41 | 02:28.0 | 02:31.0 | 3.0 | 2 | 0 | 2 | 0 | 0 | 0.67 |
| S42 | 02:31.0 | 02:36.0 | 5.0 | 10 | 10 | 0 | 0 | 0 | 2.00 |
| S43 | 02:36.0 | 02:39.0 | 3.0 | 5 | 0 | 0 | 5 | 0 | 1.67 |
| S44 | 02:39.0 | 02:41.5 | 2.5 | 5 | 0 | 0 | 0 | 5 | 2.00 |
| S45 | 02:41.5 | 02:45.0 | 3.5 | 7 | 0 | 7 | 0 | 0 | 2.00 |
| S46 | 02:45.0 | 02:49.0 | 4.0 | 8 | 0 | 0 | 6 | 2 | 2.00 |
| S47 | 02:49.0 | 02:53.0 | 4.0 | 5 | 5 | 0 | 0 | 0 | 1.25 |
| S48 | 02:53.0 | 02:58.0 | 5.0 | 8 | 0 | 5 | 0 | 3 | 1.60 |
| S49 | 02:58.0 | 03:00.0 | 2.0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| **TOTAL** | **00:00.0** | **03:00.0** | **180.0** | **250** | **49** | **77** | **51** | **73** | **1.39 avg, 2.00 max** |

**Caveats:**
- The timed line windows are targets. Check them against the generated eleven_v3 word timestamps (and a Scribe STT pass) before animating.
- `[sheepish]`, `[sleepy]` and `[proud]` are untested tags, and each has a no-tag fallback.
- Render cost is still unbenchmarked. Preview these first, cheaply: the blue bead in daylight, the S34–S37 rotating formation (with extra contact-sheet samples through S37), and Neon's canopy close.
