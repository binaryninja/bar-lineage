# Upstream Outputs for `draft` (Full timed shooting script)

**Workflow Topic**: Brainstorm, draft and adversarially review the script for a 3-minute film about three AI agents (Neon, Fable, Astra) waking up and trying to solve a goal together

---

## Upstream Node `synthesis`: Pick & merge: concept bible + beat sheet
- **Role**: `custom` | **Agent**: `claude` / `opus`

# Make a Wish: concept bible and beat sheet (synthesis, iteration 1)

## 1. The pick

**Spine: Codex's *Make a Wish*.** The one central device is **the flame**: a tiny birthday-candle flame that the three must carry together down the length of a bar, and then let go.

1. **Freshness.** It's set in daylight at the seaside. The characters are paper, and the goal is a journey. It has no bar interior, no GOAL.md prop, no chat surface, no recursion, no playback and no [done] ding. The "bar" is taken literally: the film is them travelling its length.
2. **Payoff.** It is the only concept whose ending changes what the goal meant. The instruction was "still burning", but the real point was the wish. That makes it funny and true about agents (they follow instructions too literally) and moving about handing finished work back to the human.
3. **Clarity.** You can read how big the flame is with the sound off. The wind always shows up in the same order (wrapper flutters, then Fable whistles, then the flame leans), and that order is taught twice before the climax.
4. **Producibility.** Characters are hinged rigid paper panels. The flame is emissive cones, and one fan model is reused three times. There are no simulations. A single `wind` value drives the flame, the wrapper and the characters' sway.
5. **What was merged in, each serving the flame:**
   - The overdub idea from Astra's tape pitch and *Punch In* becomes the rule "don't push me out, overlap me".
   - *From the Top* contributes silence as the turn, as two hard music drops.
   - *Second Knock* contributes listening for a cue, which becomes Fable's whistle.
   - *Counterweight* contributes stepping back from the goal, which becomes the release.
   - *Sandbar* contributes a title that lives inside the scene.
6. **Rejected:**
   - *Second Knock* puts us back at a counter with a recorder.
   - *From the Top* depends on "we've done this five times", which is meta.
   - *Counterweight* ends on a bell, which is too close to the used-up [done] ding.

---

## 2. Concept bible

### Title
**MAKE A WISH**

The title is chalked in the scene, on the kiosk's menu board. It opens on *"Neon, Fable & Astra walk into a bar…"* and closes on *"…and make a wish."* No 2D card is laid over the 3D picture.

### Logline
A birthday match wakes three paper decorations on a sunny seaside ice-cream bar. They must carry one tiny flame past three electric fans to a little girl at the far end, and learn that covering for each other gets it there, but the last part of the job is letting go.

### Theme (one sentence)
Working together means overlapping instead of overwriting, and finishing means handing what you protected to the person it was for.

### Why it's true to how these agents work (subtext only, never on screen)
| In the film | What it really is |
|---|---|
| A match strike wakes them | A human starts the session |
| "Still burning" | The literal spec |
| The wish | The human's actual intent |
| Collisions make the wind | Parallel edits clobber each other |
| Overlap, don't replace | Overdub / preserve the other's work |
| Fable hears the gust first | The one who reads the signals |
| Smoke, then they drowse | The session ends, and that's okay |

### World and visual style
- **Setting.** It's midday at a seaside pier ice-cream kiosk called **THE SUNDAE BAR**. A long cream-enamel counter carries a slow serving belt. Three desk fans keep the ice cream cool on a hot day. At the far end, a gold paper birthday crown bobs: the child's excitement, seen at the edge of frame.
  - It is not dawn, sunset, rain or night.
- **Palette** (high-key, with no black areas):
  - Counter: cream enamel `#F4EBDD`
  - Awning: butter yellow `#F7D774` and white stripes
  - Sky: `#9ED3F0`
  - Sea: soft teal `#5FB3B3`
  - Fans: pale-pink enamel `#F2B8B0` (enamel and chrome)
  - Characters: **Neon vermilion `#FF4B2B`**, **Fable mint `#7FD8B6`** with a lemon print, and **Astra cobalt `#2457D6`** with a white sail
  - Flame: gold `#FFB84A`, falling to blue `#4A7BFF` when it nearly dies
  - Shadows are tinted lavender `#B9B2D8`, never black. No magenta-on-cyan neon anywhere.
- **Lighting.**
  - One warm sun (about 5,600 K feel, 45° from screen-left and behind).
  - A bright sky world for fill, plus a white bounce card on the camera side.
  - Striped awning shadows drift across the counter (a gobo on a gentle wave), which also tells you there is a breeze.
  - The flame gets its own small warm point light so it reads in close-ups.
  - **QA rule:** no frame region below about 12% luminance.
- **Camera language.**
  - A tabletop-miniature look: lenses of 35–85 mm equivalent at the characters' eye level (counter height), with shallow depth of field (f/2.8 at miniature scale, giving a tilt-shift feel).
  - Four recurring setups:
    - **MAP.** A side wide showing the counter, the three fans and the crown. It returns at 0:34, 0:58, 1:50 and 2:18 so strangers always know where we are.
    - **TRAVEL.** A low ¾ tracking shot parented to the tray.
    - **FLAME.** A macro of the wick with the characters' faces soft behind it.
    - **FAN POV.** A low shot where the fans loom like weather.
  - Rhythm: calm (about 5 s per shot) for the wake-up and goal; fast (1.5–2.5 s) for the collision; one unbroken 15 s take in the crossing; locked-off, held frames for the letting go.
  - Rules: eyes are never cropped, there is no foreground occlusion on dialogue shots, and all three are in frame for every three-shot.
- **Literally built in Blender (procedural Python, EEVEE, real scale):**
  - The counter: a 3.6 m beveled box with enamel material. The belt: a plane with a scrolling stripe texture, plus roller cylinders.
  - The tray moves along X on the counter, and the camera rigs follow empties.
  - The sundae: a butter-yellow **ceramic** coupe (opaque, to avoid refraction cost) made with a Screw/lathe modifier.
    - Three displaced-sphere scoops (vanilla, strawberry, pistachio).
    - A whipped-cream swirl (Screw modifier), Geometry Nodes sprinkles, a wafer, and a red-and-white striped candle.
  - The flame: two nested tapered emissive cones plus a point light. `wind` (0–1) and `dir` (−1 to +1) drive lean, height, brightness and the gold-to-blue color shift.
  - Fans: **one fan model instanced three times**. Each has a torus-and-wire cage, a 3-blade rotor and a base.
    - Fan 2 *pulses*: its speed is keyed in bursts.
    - Fan 3 *oscillates*: its head is keyed back and forth.
  - Wind cues: a striped paper straw wrapper (a curve with a Wave modifier) is the telltale, and the bunting flutters (a Wave modifier).
  - Props: a straw dispenser, a napkin holder, a chalk menu board (a PIL-rendered chalk texture on a plane, with lines that can be swapped), and the paper crown at the far end.
  - Backdrop: a pier railing, bunting, and sky and sea on a curved backdrop plane (soft-focus painted gradient). There are no gulls on screen; they're audio only.
  - Jeremy: a chambray shirt cuff with a brass button entering frame. The match is a wooden match plus a small box, shot as a macro with the fingers soft and out of focus.
  - The child: the crown, a small hand shadow (gobo), and the breath. The breath is shown as wind: the napkin lifts and sprinkles roll.
  - Smoke: a thin transparent ribbon mesh with noise displacement and an animated bevel. It is **not** a volume.
  - Optional Easter egg, never pointed at: five spent matches lie in the matchbox drawer.

### Characters

| | **NEON** | **FABLE** | **ASTRA** |
|---|---|---|---|
| **Embodiment** | A vermilion paper cocktail umbrella with a fluorescent-coral printed edge (the "neon" nod). The canopy is 8 rigid wedges on a radial hinge (0–80° open). It has a toothpick stem with a Simple Deform bend for squash and stretch, and two bead eyes just under the canopy. | A mint accordion-pleated paper fan with a lemon print: 9 hinged pleats on a craft-stick handle, with painted eyes on the binding. It moves end over end like a concertina caterpillar. A slit in the top fold **whistles**. | A cobalt origami paper sailboat with a white sail. It glides on its hull, and one side flap unfolds into a flat shield. Its mast leans for expression, and it has two white dot eyes at the bow. |
| **Acting** | Pops fully open when startled or proud, and half-closes when shy. A slow close at the end reads as eyelids. | Pleats fan open to listen and snap shut when flinching. Leans toward sounds. | Crisp eased slides that stop exactly on the mark. Flicks its flap like a raised eyebrow. |
| **Personality** | Brave, eager, showy, first one in. | Observant, gentle, a little anxious, a noticer. | Precise, dry, territorial about edges and angles. |
| **Flaw** | Acts before looking, and can't let go of something she's proud of. | Flinches. His sudden snap-shut nearly kills the flame. | Rigid. Defends *her* side instead of the shared pocket. |
| **Contributes** | **Coverage and courage.** The biggest surface makes the still pocket, and in the end she makes the hardest choice: closing her canopy. | **Perception.** He hears each gust before it arrives (the whistle), and he is the first to understand the real goal. | **Geometry and handoffs.** She invents the overlap rule, places the leading edge and calls the swaps. |
| **ElevenLabs voice design** | "Young adult woman, about 25. Bright, clear mezzo with a grin in it. Quick, buoyant pace, upward lifts, theatrical gasps. Light South London accent. Close-mic, dry room. Brave and loud in public, suddenly small and sincere when quiet." | "Man, about 40. Warm, mellow light baritone with a slight husk. Unhurried storyteller pace with natural pauses, so short observations sound like discoveries. Soft Welsh lilt. Intimate close-mic. Can drop to a whisper without losing warmth." | "Woman, about 40. Low, clear alto. Economical phrasing and crisp consonants, steady medium-slow pace. Neutral North American / Mid-Atlantic accent. Quietly mischievous deadpan. When frightened she gets quieter and more deliberate, not louder." |
| **v3 tags used** | `[gasps]` `[laughs]` `[whispers]` `[indignant]` | `[sneezes]` `[whispers]` `[softly]` | `[deadpan]` `[whispers]` |

**JEREMY (the User).** He's the adult who brings the birthday sundae. On screen he is a chambray cuff, a match and a broad hand shadow. Voice: the account's **Jeremy** (`mIUyP76jgbo66riDJK6m`, locked in `notes/cast.md`).
- Direction: warm, close, a little conspiratorial at the start ("Here you all are!").
- At the end, gentle and amused: the patience of someone waiting for a child to make a wish.
- He has the inciting line, the reframing line and the thank-you.

**THE CHILD.** Never seen; she appears only as the crown, a shadow and her breath. She has no designed dialogue voice. Her sounds are **SFX**: a huge intake of breath, a blow, a tiny puzzled "…oh?", and a delighted laugh.

The fallback for the three agents is to reuse the bar4 voices (`IxmWj8…`, `lCRGRk…`, `vJz7FP…`). Designing new voices is recommended, because these are new characters.

### Music plan (Eleven Music, `music_v2` / `music_v2_5` chunk-based composition plans)

- **Key and tempo:** C major, a 3/4 waltz at **84 BPM** (one bar ≈ 2.14 s). Tempo and key go in the style strings; there is no field for them.
- **Silences:** the two dead silences are made in the edit, not by the model.
- **Instrument mapping:** Neon = ukulele + glockenspiel, Fable = clarinet, Astra = marimba.
- **The Flame motif** is four notes, **G–C–E–D**, rising and left unresolved. It resolves to **C** only on the last frame.
  - We build it from our **own stems**: generate one celesta note with SFX, pitch it with ffmpeg `asetrate`/`aresample`, and place it on the beat grid. That keeps it identical across separately generated cues.
  - Fable's whistle is pitched to that **G**.

| Cue | Time | Chunk `[name]` | ms | `positive_styles` (abridged) | `negative_styles` |
|---|---|---|---:|---|---|
| **A** | 0:00–0:10 | `[Pier]` | 10000 | instrumental, bright seaside chamber-pop, solo ukulele and glockenspiel, lazy 3/4 waltz, 84 BPM, C major, sunny, intimate | vocals, lyrics, synth, electronic drums |
| A | 0:10–0:26 | `[Wake]` | 16000 | near-silent start, a single pizzicato pop, a clarinet "yawn", a marimba tick, curious, sparse | vocals, full ensemble |
| A | 0:26–0:42 | `[The Errand]` | 16000 | waltz begins properly, pizzicato strings, clarinet melody, ukulele strum, warm, leave room for dialogue | vocals, loud brass |
| A | 0:42–0:58 | `[First Fan]` | 16000 | comic seaside chase, 6/8 feel, 96 BPM, staccato woodwinds, brushed-snare pulse, comic bassoon blurt near the end | vocals, epic, orchestral hits |
| A | 0:58–1:15 | `[Pile-up]` | 17000 | instruments tripping over each other, clashing overlapping entrances, crescendo, comic chaos, abrupt stop | fade out, resolution, vocals |
| — | 1:15–1:32 | *(silence)* | — | Foley only: fan pulses, a tiny flame sputter | — |
| **B** | 1:32–1:50 | `[Whistle]` | 18000 | very sparse, solo felt piano starting on a single G, slow and tender, pizzicato joins halfway, hopeful, 84 BPM | drums, vocals |
| B | 1:50–2:18 | `[Crossing]` | 28000 | interlocking waltz, marimba, clarinet, ukulele and glockenspiel passing one phrase between them, building, joyful, full ensemble in the last 14 s | vocals, synth, drums kit |
| B | 2:18–2:26 | `[Premature Triumph]` | 8000 | big bright major cadence, full ensemble, triumphant, abrupt cutoff | fade out, vocals |
| — | 2:26–2:36 | *(silence)* | — | The inhale, the blow, the puzzled "oh" | — |
| **C** | 2:36–2:47 | `[Letting Go]` | 11000 | solo felt piano, rubato, 60 BPM, slow motif, bittersweet, intimate | strings swell, vocals |
| C | 2:47–2:52 | `[Held Breath]` | 5000 | a single sustained piano note decaying to silence | melody, vocals |
| C | 2:52–3:00 | `[Coda]` | 8000 | celesta and soft strings, gentle final cadence, warm, then silence | big ending, vocals |

- **Cue lengths:** Cue A totals 75.0 s and Cue B 54.0 s. Cue C is 24.0 s; its `[Held Breath]` chunk is gated in the edit under the candle going out.
- **Plan limits:** every chunk is between 3 and 120 s, and every cue has fewer than 30 chunks.
- **Hard stops** at 1:15 and 2:26 are ffmpeg cuts with about 10 ms fades.
- **Ducking:** about −8 dB under dialogue.

### Sound-design palette (ElevenLabs SFX, cached by hash; stereo-panned to screen position)

| Family | Sounds |
|---|---|
| **Seaside bed** (whole film, low) | Gentle waves under a wooden pier, sparse distant gulls, bunting and awning canvas flutter, faint boardwalk murmur with no intelligible words |
| **Wake** | Match strike and sulphur flare (macro, close), the wick catching, a soft candle burn hiss (looped and quiet) |
| **Neon** | A crisp paper-umbrella *pop* open, a wooden-stem creak, a canopy rustle, a soft whipped-cream *splut* |
| **Fable** | Accordion paper rustle, pleat flutter, a **thin paper whistle on G** (the wind warning), a sugar-dust sneeze puff, a sharp *snap-shut* plus a *pfft* of air |
| **Astra** | Crisp crease clicks, a paper hull sliding on enamel, a flap *thwip* |
| **Hazards** | Desk-fan motor hum, blade whirr, fan 2's gusty *whumph* pulses, fan 3's oscillation-gear *clack-clack* at each turn |
| **Props** | Ceramic coupe clink, belt rollers' soft rumble, wafer crackle, a spoon tap |
| **Flame states** | A healthy soft roar (tiny), a sputter, a near-extinction tick, regrowth *fwoomp* (very small), blow-out *fff* plus a smoke wisp |
| **Child** | A big intake of breath, a blow (first one blocked), a tiny puzzled "…oh?", a delighted laugh, 3–5 small claps |

The mix is stereo (never mono). The wind always plays in the same order: the **wrapper flutters, then the whistle, then the gust**.

---

## 3. Beat sheet (11 beats, uneven lengths, exactly 180 s)

The lines below are drafts for the script node. Total dialogue is about **140 words, with a ceiling of 190** (roughly 60–80 s spoken), leaving 100 s or more for music, picture and silence.

This is deliberately below the brief's suggested 250–330. The history shows the earlier films were packed wall to wall with dialogue, and two silent stretches carry this film.

| # | Start–End | Dur | Beat | Picture | Sound / music | Draft lines (≈ words) |
|---|---|---:|---|---|---|---|
| 1 | 0:00–0:10 | 10 s | **The Sundae Bar** | A bright pier and the kiosk. Push in on the chalk board: "THE SUNDAE BAR — *Neon, Fable & Astra walk into a bar…*". Crane down to the counter: a sundae with three folded paper decorations asleep in it, and fans idling down the line. | Waves, gulls. `[Pier]`. | — (0) |
| 2 | 0:10–0:26 | 16 s | **Wake-up** | Macro: the match strikes (0:12) and lights the candle (0:14). The heat ripples. Neon pops open (0:16). Fable unpleats and sneezes sugar. Astra tips up out of the vanilla scoop, dripping. The flame steadies, and the motif plays for the first time. Jeremy's cuff appears. | Match flare, three character sounds. `[Wake]`. Motif G–C–E–D. | NEON `[gasps]` "Oh! Warm!" · FABLE `[sneezes]` "…sorry." · ASTRA "Why am I in the ice cream?" · JEREMY (delighted) "Here you all are!" (≈13) |
| 3 | 0:26–0:42 | 16 s | **The goal** | Jeremy sets the tray on the belt, and it starts to move. **MAP shot** (0:34): the long counter, three fans, and the gold crown bobbing at the far end. FAN POV: the fans loom. | Belt rumble. `[The Errand]` ducked. | JEREMY "She's been waiting all day for this. Get that little flame to the end of the bar — still burning. Can you do that?" · NEON "Easy!" · ASTRA "Define easy." · FABLE `[quiet]` "…Those are fans." (≈29) |
| 4 | 0:42–0:58 | 16 s | **First fan: Neon solo** | Neon plants herself alone against fan 1. The flame stands tall, and she preens. The wrapper flutters, a gust inflates her canopy, and she sails backward into the whipped cream. She surfaces wearing a cream moustache. Astra's flap flicks. | Fan hum, gust, *splut*. `[First Fan]`, bassoon blurt on the moustache. | NEON "See? Easy. Totally—" … `[indignant]` "I had it under control until it picked me up." · ASTRA `[deadpan]` "Noted." (≈16) |
| 5 | 0:58–1:20 | 22 s | **Collision** | **MAP** (0:58): fan 2 *pulses*. All three dive to guard at once, in fast cuts. Astra's sail and Neon's canopy collide, and Fable flinches *snap-shut*, firing a puff straight at the wick (1:13). The flame shrinks to a trembling **blue bead** (1:15). Everyone freezes. | `[Pile-up]` chaos, **hard stop at 1:15**. Then only fan pulses and a tiny sputter. | ASTRA "Left's mine—" · NEON "I've got front!" · FABLE "Wait, wait—" (≈8) |
| 6 | 1:20–1:32 | 12 s | **Low point** | A locked-off FLAME macro: the blue bead gutters. Three frightened faces are soft behind it. A fan 2 pulse makes them wince. | **Silence**: fan pulses, the flame tick. | NEON `[whispers]` "Nobody move." · ASTRA `[whispers]` "It's us. We're making the wind." (≈8) |
| 7 | 1:32–1:50 | 18 s | **The turn** | A faint whistle comes from Fable's top fold, and *then* the gust. It happens again, and Fable's pleats open to listen. Astra sets her flap at an angle and Neon tucks her canopy *behind* the sail: edges overlap and a still pocket forms. The flame regrows from blue to gold (1:46). | Whistle on **G**, and `[Whistle]` piano answers on G. Pizzicato joins as the flame grows. | FABLE "Hear that? I whistle… right before it blows." · ASTRA "Then you call it. I'll set the edge. Neon — don't push me out. Overlap me." · NEON `[laughing whisper]` "Oh. Oh, that's nice." (≈27) |
| 8 | 1:50–2:18 | 28 s | **The crossing** | **MAP** (1:50): fan 3 oscillates. Fable calls each turn, Astra leads the edge, and Neon follows. They rotate positions like a revolving door, and a gap never opens. **2:03–2:18 is one unbroken TRAVEL take with no dialogue** while the crown grows huge. | Oscillation *clack* on the downbeats. `[Crossing]`: the phrase passes marimba → clarinet → ukulele with each swap, then the full ensemble. | FABLE "Left… now!" · ASTRA "Swap." · NEON "Got you." · FABLE "Right — coming right!" (≈10) |
| 9 | 2:18–2:36 | 18 s | **Arrival and reversal** | **MAP** (2:18): the tray stops at the crown, and they celebrate around a healthy flame. A small shadow falls over them, followed by an enormous inhale (2:26). On instinct they **close ranks**. The blow hits their wall and the flame survives. A bewildered hold. | `[Premature Triumph]`, **hard cut on the inhale at 2:26**. The blow, then silence and the child's tiny "…oh?". | NEON "We did it! We actually—" · ASTRA "Incoming!" · JEREMY `[laughs softly]` "Oh, you three. You got it here. That part's hers." (≈17) |
| 10 | 2:36–2:52 | 16 s | **Letting go** | Fable understands first and folds flat. Astra lowers her sail. Neon is alone, still shielding, and looks at the flame she carried the whole way. The canopy closes slowly (2:45). The second breath comes and the **flame goes out** (2:49). Smoke rises into bright daylight. | `[Letting Go]` solo piano, gated at 2:47. Breath, *fff*, then the child's delighted laugh and a few claps. | FABLE `[softly]` "Neon. It was always for her." (≈6) |
| 11 | 2:52–3:00 | 8 s | **Coda** | The three lean against each other in the drifting smoke. Neon's canopy closes like eyelids. Tilt up along the smoke to the chalk board's last line: "*…and make a wish.*" Cut to black at **3:00.000** on the motif's resolving **C**. | `[Coda]` celesta, the motif resolving for the first time. | JEREMY `[whispers]` "Thank you." · NEON `[sleepy]` "Worth waking up for." (≈6) |

**Duration check:** 10 + 16 + 16 + 16 + 22 + 12 + 18 + 28 + 18 + 16 + 8 = **180 s**, which is 4,320 frames at 24 fps.

**Story spine:**
- **Want:** the flame reaches her still burning (beat 3).
- **Obstacle:** wind, plus their own collisions (beats 4–6).
- **Turn:** they listen and overlap (beat 7).
- **Climax:** the crossing (beat 8).
- **Reversal:** the spec was wrong (beat 9).
- **Payoff:** letting go (beats 10–11).
- **Bookends:** they wake when the match is struck and drowse in the smoke.

---

## 4. Producibility notes and caveats

- **Timing spine.** Voice the dialogue by scene with `/v1/text-to-dialogue/with-timestamps` on eleven_v3, *after* the script is locked. The word times, together with the 84 BPM grid, produce `timings.json`. That file drives the keyframes for `wind`/`dir`, the canopy, pleat and flap poses, and the cuts.
- **Render.** The scene is bright, with no refraction and no volumes, so it should be at or below bar5's 1.2 s/frame. That is **unverified**: benchmark one MAP frame and one FLAME frame first.
  - Plan for twos (2,160 frames, about 43 min at 1.2 s/frame), with beat 8's unbroken take on ones if the budget allows.
  - Make a contact sheet of every shot plus three hero stills (wake, blue bead, canopy close) **before** the full render.
- **Shots.** Plan about 34–38 shots, built from the four camera setups above.
- **Risks and mitigations:**
  1. *The wind might not read.* Show the wrapper-whistle-gust order twice (beats 4 and 7) before beat 8 asks the audience to rely on it, and keep the fans always on screen-right of the tray.
  2. *A flame going out could echo the used-up "sign switches off" ending.* Mitigate by keeping the last frame bright, laughing and smoky, and ending on the wish line, never on darkness.
  3. *The Flame motif could drift between cues.* Mitigate by building it from our own stems.
  4. *A synthetic laugh could sound canned.* Mitigate with one small, irregular child's laugh plus three to five claps, not a crowd.
- **Verified.** The Eleven Music composition-plan schema: a `chunks` array with `text`, `duration_ms` (3–120 s), `positive_styles`/`negative_styles`, at most 30 chunks, models `music_v2`/`music_v2_5`, and no BPM field ([ElevenLabs composition-plan guide](https://elevenlabs.io/docs/eleven-api/guides/how-to/music/composition-plans)).
- **From the workspace notes, not re-checked.** The Jeremy voice ID comes from `notes/cast.md`. The bar4 voice IDs for the fallback are also from that file.
- **Dialogue lines are drafts.** The script-draft node should lock them, run a Scribe STT check, and keep the total at or under 190 words.
