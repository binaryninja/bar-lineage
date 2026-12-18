## Executive Summary

These are two concepts with different settings, sounds and turns. Both avoid the dim neon bar, robots on stools, GOAL.md as an object, the chat log on a wall, the jukebox, recursion, the camera crash, indoor rain and a sunrise reveal. In both, the user (Jeremy) speaks the first line and the last.

| | **A — "From the Top"** (recommended) | **B — "Sandbar"** |
|---|---|---|
| The "bar" is… | a **bar of music**: one measure on a giant sheet of score paper, numbered **6** | a **sandbar** that comes up at low tide and goes under again |
| Central device | **A character's position on the staff is the note it plays.** The choreography is the score. Notes written on the same beat smear and get erased. | **The tide is the clock and the paintbrush.** Trenches dug in the sand fill with water and draw a picture that the lighthouse can see. |
| The turn | Astra, a *rest*, takes beat one and plays nothing. In that silence, faint ghost notes from five earlier attempts become audible. | From the lighthouse's view, their three wrecked solo projects already almost spell **HI**. |
| The user | Off-page voice and a pencil shadow: "Here you all are!" … "Again! From the top!" | The lighthouse, whose beam is the human's attention: "Here you all are!" … "…Hi." |
| Palette | Daylight cream paper, graphite, magenta, amber and cobalt. No black areas. | Pastel blue hour: periwinkle, turquoise, peach sand and a warm beam |
| Risk | Low: flat geometry, glyph characters from a free font, and we control the audio | Medium: water and terrain, dusk lighting, and whether "HI" reads |

**Recommendation: A.** It is the fastest to make in Blender. It turns all three agent pitches into one picture: Astra's erase-then-overdub, Fable's note for the next team and Neon's five relics. It also has the truest turn, which is that someone has to stop and leave silence before the team can hear what is already there. B is the more cinematic gamble and its last line hits harder. If the team picks A, the bluntness of B's ending is worth borrowing for A's coda.

---

## Detailed Findings

### Concept A — "FROM THE TOP"

**Logline:** Three musical notes wake up inside a single bar of music and keep stamping on the same beat and erasing each other. Then one of them rests, and in the silence they hear the faint, half-erased tune of everyone who tried this bar before.

**Central visual and sound device: position is pitch, and silence is the turn.**
- **The world.** The world is one bar of music on a huge sheet of score paper, under a warm desk lamp. The five staff lines run to the horizon like a running track, and the two bar lines are tall black gateposts. A **playhead**, a tall soft amber light, sweeps left to right. When it hits a character, that character sounds its note. At the end bar line there is a repeat sign (`:‖`), so the bar loops "from the top" every 3.33 s. At 72 BPM in 4/4, 180 s is exactly **54 bars**. The film is one 54-bar piece of music.
- **The rule.** A note written on the page stays there. Two characters on the same beat make a smear, and when the playhead reaches the repeat sign it rubs smeared bars blank. Strangers will read this as "if you step on each other, you lose the work."
- **Use of the bar pun.** "Neon, Fable and Astra walk into a bar…" is set in type as the title of the piece at the top of the page, so the title is part of the scene and not a card laid over it (Fable-history.md:122-123, 166). The bar number printed above their measure is **6**.
- **Why it is fresh:** none of the earlier films used a bar of music, a sheet of paper, daylight, or music made by the characters' own movement. The prior-art list is at script-brief.md:15 and Fable-history.md:206-242. The earlier runs appear only as **pencil ghosts on the paper**, a palimpsest (paper written over after older writing was rubbed out), and not as their old devices.

**Embodiment and voice** (prompts written for ElevenLabs Voice Design; final picks via `POST /v1/text-to-voice/design`):

| Agent | On screen | Sound when played | Voice-design prompt |
|---|---|---|---|
| **Neon** | A hot-magenta **eighth note** made of bent neon glass tube. The notehead glows and has two eyes. The flag flicks like a tail. The stem compresses like a pogo stick when it hops. Wherever Neon lands, a watercolor wash blooms on the paper, because Neon is the one who paints the picture. | Bright glassy marimba or synth "ping" | "Young adult, bright and quick, playful, a little breathless with enthusiasm, crisp consonants, a grin in the voice, mid-high pitch, close-mic, no accent affectation." |
| **Fable** | An amber **half note**. Its hollow notehead is its face: the hollow widens as an eye or mouth when it speaks. It leans on its stem like a walking stick and moves slowly and deliberately. | A warm bowed cello note that sustains and carries the line | "Warm mid-low voice, unhurried and thoughtful, gentle dry humor, slight husk, storyteller cadence, soft-spoken, intimate close-mic." |
| **Astra** | A cobalt **quarter rest**, the zigzag glyph, with two white dot eyes. It moves in crisp snaps, holding still and then popping to a new pose, and its zigzag springs when it lands. **It plays no note: when the playhead passes Astra, the music cuts out.** Astra is the editor, the one who makes the cuts. | Silence: a hard dropout | "Calm alto, dry and precise, deadpan, few words, clipped endings, a hidden smile, very steady, no vocal fry." |
| **User** | Off-page. The user is the warm lamp light and the soft shadow of a pencil tip on the paper. | — | The account's **Jeremy** voice (it is in `audio/cache/voices.json`) |

**Beat outline** (72 BPM; 1 bar = 3.33 s; 54 bars in total):

| # | Time | Bars | Beat |
|---|---|---|---|
| 1 | 0:00–0:20 | 6 | **WAKE-UP.** Black, then the sound of a page turning, then the frame is flooded with bright paper. The camera glides down from the typeset title to an empty bar numbered **6**. Three printed glyphs lie flat on the staff, then **peel up off the paper into 3D**. Waking up is flat print turning into a character. Jeremy, off-page, warm and delighted: "Here you all are!" The playhead begins to sweep. |
| 2 | 0:20–0:40 | 6 | **THE GOAL.** User: "This bar's yours. Fill it — together. Three minutes." They learn the rule by accident. Neon hops a line higher and the playhead makes it *ping*, and Neon is delighted. Fable lands and *hums*. When the playhead passes Astra, the music goes silent. Gag: "I'm… a pause." |
| 3 | 0:40–1:10 | 9 | **COLLISION / FAILURE.** Everyone wants **beat one**, the strong spot just inside the bar line. Three quick passes get worse each time. Pass one is a pile-up and a dissonant crunch. In pass two Fable sustains while Neon pogoes on top of it. In pass three Astra snaps in to make room and gets stood on. The ink smears each time, and each time the repeat sign rubs the bar blank. The cutting speeds up and the camera rides the playhead. |
| 4 | 1:10–1:23 | 4 | **LOW POINT.** The bar is blank again. The three sit on the bottom staff line. Neon's glow dims. There are **two seconds of real silence**, then one line: "We keep erasing each other." |
| 5 | 1:23–1:50 | 8 | **THE TURN.** Astra steps onto beat one and **does nothing**. It rests and holds the downbeat. In that silence a faint sound rises: **pencil-gray ghost notes** fade up on the paper. They are half-rubbed-out attempts at this same bar, layer under layer, five of them, each humming in a different timbre. The exchange: "Someone's been here." / "Us. Five times." / "I don't remember." / "The page does." |
| 6 | 1:50–2:30 | 12 | **TOGETHER (overdub).** They stop erasing and **ink over the ghosts**. Each takes a different beat: Neon on the "and" of two, Fable holding through, and Astra putting rests where the tune needs a breath. The smear from the collision is kept as a **syncopated hiccup that becomes the hook** (Astra's line "an audible mistake can become the rhythm", pitches.md:4). Watercolor floods behind every note, and each pass adds a layer. One silent gag: Neon creeps back toward beat one, Astra just *looks* at it, and Neon slides over to the "and". |
| 7 | 2:30–2:50 | 6 | **PAYOFF.** The whole bar plays. The camera cranes up and back to reveal the score. Bars 1–5 are gray smudged attempts, and bar 6 is in full color, with the three glyphs bouncing inside it. This is the fullest statement of the theme. Jeremy, close and moved: [laughs softly] "Oh… that's it." |
| 8 | 2:50–3:00 | 3 | **CODA.** The playhead reaches the end of the bar, and past it is a blank **bar 7**. Fable pencils a margin note above it: *"Rest first. Then listen."* The pencil shadow taps the page. User: "Again! From the top!" Cut to black on the downbeat with one last pluck. |

The beats sum to 20+20+30+13.3+26.7+40+20+10 = 180 s. **Target dialogue is about 120–160 words**, well under the budget of about 2.3 words per second (script-brief.md:21). That leaves about two-thirds of the film to the music.

**Music arc.** The score is diegetic, meaning it comes from inside the scene: the characters' notes *are* the music.
1. Hush and paper. Single exposed notes as each character discovers its sound.
2. Playful pizzicato as the rule is learned.
3. Clashing cluster chords that get denser with every pass. Each wipe is a **hard dropout**.
4. True silence.
5. A distant, music-box-like ghost melody under Astra's rest. These are the five old layers; at most one can carry a very faint nod to an earlier run, such as a dial-tone pitch or a tick, and it should stay subliminal.
6. Layering: marimba, cello, light percussion built around the hiccup.
7. The full theme, with a warm pad added.
8. One pluck.

**Sample lines:**
1. **User (Jeremy):** "Here you all are! This bar's yours. Fill it — together."
2. **Astra** (on beat one, resting): "…" / **Fable** [whispers]: "Someone's been here." / **Astra:** "Us. Five times."
3. **User** (end): [laughs] "Again! From the top!"

**Feasibility note** (Blender 5.3 + ElevenLabs + ffmpeg, a few hours):
- **Picture: easy.** The paper is a plane with a procedural noise or fiber material. The staff lines and bar lines are thin boxes. The characters are glyphs from the **Bravura** music font (SIL OFL), loaded as Blender text objects, converted to meshes and extruded. They get eye meshes, squash and stretch, a Simple Deform bend on the stems, and hops driven by keyframes from a beat grid. No rigging is needed.
  - The ghost notes are the same glyphs with a graphite material whose alpha is animated.
  - The watercolor washes are emissive decals driven by growing noise masks.
  - The playhead is a soft emissive card.
  - The scene is light, bright and has no volumetrics, so it should render well under bar5's 1.2 s/frame (Fable-history.md:115, 163). That is an **Unverified estimate**: benchmark one frame first.
  - The main risk is that a bright paper world looks flat. Fix it with a low camera along the staff "track", shallow depth of field and real contact shadows.
- **Audio: audio-first, and we own the grid.**
  - **Notes:** generate three short single-note SFX timbres with `/v1/sound-generation`, pitch them with ffmpeg (`asetrate`+`aresample`, or `rubberband` if it is built in), and place them with Python on the exact 72-BPM grid. The same grid drives the animation keyframes, so picture and music cannot drift.
  - **Music bed:** use `/v1/music/plan` → `/v1/music` only for beats 5–7. Section durations are enforced on v2/v2.5 models (per the ElevenLabs docs). There is no dedicated BPM field, so "72 BPM" goes in as a style string, which is **Unverified**. Conform the bed with `atempo` if needed.
  - **Dialogue:** one `/v1/text-to-dialogue` take per scene, cached by hash. Per-line `with-timestamps` gives caption sync.
- **Time:** about 1–1.5 h for the build and animation, about 30 min of audio, and the render, which is cheap. This is the best fit for a few hours.

---

### Concept B — "SANDBAR"

**Logline:** Three small things wash up on a sandbar at low tide. A distant lighthouse asks them to make something it can see from there before the water comes back. Their three solo projects wreck each other, until they see the wreck from the lighthouse's side.

**Central visual device: the tide is both deadline and paintbrush.**
- The world is a long pale sandbar in a calm sea. A lighthouse stands on a far headland, and **its sweeping beam is the human's attention**. When the beam stops and holds, the human is truly looking.
- The rising water fills whatever they dig, so the picture they make is **drawn by the sea**, and it lasts only until the sea covers it.
- On the "walk into a bar" opener: the bar appears out of the water at low tide and is gone at the end. The title "SANDBAR" is scratched in the wet sand, and the last wave washes it away, so the title stays inside the shot.
- **Why it is fresh:** it is an exterior with no bar interior, no rain and no sunrise, and the user is a lighthouse rather than a bartender. The deadline is real and physical. The only earlier film with a physical obstacle, bar2, was "the most memorable" (Fable-history.md:144-146). The payoff is a word the human can read, so there is no recursion.

**Embodiment and voice:**

| Agent | On screen | Voice-design prompt |
|---|---|---|
| **Neon** | A **pink blown-glass fishing float** in a rope net, with a light inside. It rolls, bounces and lights up when excited, and it is an artist who builds towers of sea glass. Because it floats, it is the one that is safe in water. | Same bright, quick, playful prompt as A, plus "a little showy". |
| **Fable** | A **folded paper boat** with writing on its sail, which it writes with its keel. **It is afraid of water**, being paper on a sandbar. This sets up its arc. | Same warm storyteller prompt as A, plus "a little anxious, self-deprecating". |
| **Astra** | A cobalt **wind-up tin crab** with a star-shaped key. It ticks while it works, scuttles sideways in precise straight lines and digs trenches with its claws. It is the surveyor and editor of the group. | Same dry, precise alto prompt as A, plus "tiny metallic clicks between phrases" (to be added as SFX, not in the voice). |
| **User** | The **lighthouse**: the beam, plus a low foghorn that is the time warning. | **Jeremy**, with light reverb and distance EQ, so it sounds far away but warm. |

**Beat outline:**

| # | Time | Beat |
|---|---|---|
| 1 | 0:00–0:20 | **WAKE-UP.** A still pastel sea. The water drains away and the sandbar rises out of it, streaming. Three objects lie where the water left them. The lighthouse beam sweeps across, and **each one wakes as the light touches it**: the float glows, the sail unfolds and the key turns with clicks. |
| 2 | 0:20–0:38 | **THE GOAL.** The beam stops on them. Lighthouse: "Here you all are! Make me something I can see from here — before the tide comes back." The foghorn sounds once. Three plans are announced in three lines, *not* talked over each other ("Tall. Bright." / "Words." / "Structure first."), and the three scatter. |
| 3 | 0:38–1:12 | **PARALLEL WORK → COLLISION.** A high wide shot. Neon stacks a glittering sea-glass tower. Fable writes huge letters, "HELLO, WE AR—", and runs out of sand. Astra digs a dead-straight trench, measured by clicks, **right under the tower**. The tower topples across Fable's letters, and the sand slumps and erases them. A wave slaps the end of the bar, and the corner of Fable's sail darkens with wet. The music stops dead on the crash. |
| 4 | 1:12–1:30 | **FAILURE / LOW POINT.** Short blame, one line each, and then they turn their backs to each other. The beam keeps sweeping past them. Water creeps up the sand. Fable's wet corner droops. This stretch is mostly waves and wind. |
| 5 | 1:30–1:50 | **THE TURN.** The beam passes over the wreckage. Astra freezes, then says: "Stop. Look at it from where *they* are." **Cut to the lighthouse's point of view**, a high telephoto. The toppled tower is a long line, the trench is a parallel line and Fable's half-erased letters leave a stroke. Together the ruins *almost* spell **HI**; only the crossbar of the H is missing. Fable: "It's almost a word." |
| 6 | 1:50–2:28 | **TOGETHER (handoffs).** Neon lays the crossbar in sea glass as a guide, and Astra digs exactly along it. Water arrives at the junction before it is finished, and **Fable, the paper one, wades into the wet** to hold the wall up while Astra finishes. The tide pours into the channels. The music builds with the water. |
| 7 | 2:28–2:50 | **PAYOFF.** From the lighthouse view, the channels fill and catch the sky and the beam: **HI**, glowing turquoise on dark sand. **The beam stops sweeping and holds.** Near silence. Jeremy: [laughs, moved] "…Hi." |
| 8 | 2:50–3:00 | **CODA.** The water covers the bar, and the word dissolves. Fable, soaked, **floats**, because paper boats float. Astra rides on Fable, and Neon bobs alongside, lighting the way. They drift down the beam toward the lighthouse. The final wave takes the "SANDBAR" scratch. |

The beats sum to 20+18+34+18+20+38+22+10 = 180 s. **Target dialogue is about 150–190 words.**

**Music arc.**
1. Sea ambience and a single celesta or glass-harmonica motif, which is the beam's theme.
2. The foghorn as a low tonic note. A soft ostinato for the tide (upright bass and tom) begins.
3. Busy plucked strings for the three separate jobs, which **stop dead** on the crash.
4. Waves and wind only.
5. The beam motif comes back with harmony.
6. The ostinato speeds up with the water, and brushed drums and rising strings come in.
7. The music falls to one held chord as the letters fill, then swells when the beam holds. The "Hi" lands in near silence.
8. A warm horn chorale over the waves.

**Sample lines:**
1. **Fable** (beat 3, eyeing the waterline): "I'm made of paper. On a sandbar. Who planned this?"
2. **Astra** (turn): "Stop. Look at it from where they are."
3. **User / Lighthouse** (payoff): [laughs softly] "…Hi."

**Feasibility note:**
- **Terrain and water.** The sandbar is a numpy heightfield turned into a mesh, with the channels carved into it as height edits. **The tide is just the water plane's Z position, keyframed, and the channels fill automatically as it rises past them.** That is cheap and needs no fluid simulation. The letters slumping is a shape-key blend between two heightfields. The tower collapse is a baked rigid body or keyframed chunks.
- **Beam and characters.** The beam is an emissive cone with gradient alpha, which costs less than volumetrics. The characters are simple meshes: a glass sphere with a point light inside, a paper boat of about 20 vertices, and a crab with cyclic legs. The paper getting wet is a keyed material mix.
- **Risks.**
  - Dusk can slide into the dark, underlit look of bar4 and bar5 (Fable-history.md:120-121, 155-157), so light the scene bright, not realistic.
  - Glass, water and the beam make it heavier than A: probably around or above 1.2 s/frame, which is **Unverified**, so plan to render on twos.
  - "HI" must read in the high telephoto shot, so test that still first.
  - Getting comic timing out of objects with no rigs needs strong key poses.
- **Audio.** It is straightforward: about 6–8 SFX (wave loop, foghorn, glass clinks, wind-up clicks, sand slump), one composition plan and three dialogue takes.
- **Time:** about 2–2.5 h for the build, about 30 min of audio, and a heavier render. It fits in a few hours, but with less margin than A.

---

### Which agent pitches to fold in

| Pitch | Fold in | Leave out |
|---|---|---|
| **Astra**: tape tracks that erase each other, then overdub; a mistake becomes the rhythm (pitches.md:4) | **Its core logic, in A.** Recording erases → notes on the same beat smear and get wiped. Overdub → inking over the ghost notes. The mistake becomes the hook → the collision smear is kept as the syncopated hiccup. This is the strongest idea in the pitches. | The literal tape deck. It pulls the picture back to a counter in a bar. |
| **Fable**: the waking loop, honest process, a note for the next team (pitches.md:7) | **A's blank bar 7 with the margin note "Rest first. Then listen."** **B's "the mistake becomes the best idea"** (the wrecks spell HI). | GOAL.md as a handwritten object (used in all five runs, Fable-history.md:218), and the one-Blender claim/release on screen (a used joke, Fable-history.md:142). |
| **Neon**: "Track Six / Overdub", relic shelf, BAR 7 label, process notes (pitches.md:10) | **The five relics become A's five pencil-ghost layers.** The idea behind the "DON'T OVERWRITE, OVERDUB" label shapes the margin note. **All of Neon's process notes**: no occlusion in dialogue shots, a contact sheet before the final render, and the picture hand-off locked before [done]. | Visible relic props such as the 5:59 watch, the cube, the blender and the napkin. Showing them repeats the old gags; at most use them as sub-audible textures. Also leave out DAG node arcs, which are insider imagery. |

---

## Evidence & Examples

**Freshness check against the prior-art list** (script-brief.md:15, Fable-history.md:206-242):

| Used-up item | A | B |
|---|---|---|
| Dim neon bar interior with a magenta/cyan glow (every run) | Daylight paper world | Pastel exterior |
| Robots on stools; bartender | Musical glyphs; the user is a lamp and pencil | Float, paper boat, tin crab; the user is a lighthouse |
| GOAL.md as an object (all five) | Spoken goal; the empty bar *is* the goal | Spoken goal; the tide *is* the deadline |
| Chat log shown as a surface | None | None |
| Jukebox / "cache everything" | None | None |
| One-Blender fight / claims ms apart | The fight over beat one is a *musical* collision; there is no claim joke | Incompatible plans, not a fight over a resource |
| Recursion / playback ending | The payoff is a completed bar of music | The payoff is a word the human reads |
| Dawn / sunrise reveal; indoor rain; camera crash | None | Blue hour, not dawn; real sea, not rain |

**How each concept matches what the brief asks for:**

| The brief asks for | Source | A | B |
|---|---|---|---|
| A want, an obstacle and a turn | Fable-history.md:144 | Fill the bar / we erase each other / rest and listen | Be seen / plans wreck each other plus the tide / take the watcher's view |
| A stranger can follow it | Fable-history.md:147-148 | No filenames on screen; music and erasing are universal | No filenames; tide, lighthouse and "HI" are universal |
| A meaningful moment for the user (Jeremy) | script-brief.md:27 | Opening line plus "Again! From the top!" | Opening line plus "…Hi." |
| Less dialogue, more music | Fable-history.md:151-152 | About 120–160 words | About 150–190 words |
| Bright and distinct, characters with appeal | script-brief.md:29 | Paper and three saturated hues; squash and stretch | Pastel sea; three tactile objects, each with its own way of moving |
| True to how these agents work | script-brief.md:24 | No memory between runs, but the page (the files) persists; parallel writes clobber each other; the editor creates room | Parallel work with no shared plan; the human watches from a distance; a hard session clock |

**Production facts checked:**
- **Blender 5.3** was released in November 2026. Its headline features are native Gaussian splats, Vulkan as the default backend on Linux and Windows, and new EEVEE Material Lighting nodes. None of these are required by either concept.
- **ElevenLabs.** `audio/cache/models.json` lists `eleven_v4`, `eleven_v3` and others. Text-to-Dialogue supports v4 (recommended) and v3, with audio tags and up to about 2,000 characters per request. Composition-plan section durations are enforced on v2/v2.5 music models.
- **Jeremy** is present in `audio/cache/voices.json`.

## Gaps & Caveats

- **Render speeds are Unverified estimates**, extrapolated from bar5's 1.2 s/frame (Fable-history.md:115). Benchmark one hero frame for each concept before committing.
- **Eleven Music tempo:** there is no BPM field. Tempo goes in as a style string and is **Unverified**. That is why Concept A builds its diegetic notes on a grid we control and uses Eleven Music only for the bed.
- **eleven_v4 audio-tag behavior compared with v3** is not documented; **Unverified**. v3 is the known-good choice for `[laughs]` and `[whispers]`.
- **Bravura glyph import:** the font is OFL, but how its OpenType outlines import into Blender 5.3 text objects is untested here. The fallback is to model the 3–4 glyphs as curves by hand, which takes about 20 min.
- **Readability risks:** A's "position = pitch" rule has to land within the first 20 s, so the first ping must be big and clear. B's "HI" has to read from the lighthouse's point of view, so test that still early.
- **Sample lines are drafts.** They are not locked and the word counts are approximate. The draft node should run them through Scribe STT and a timing pass.
- I did not read the other concept nodes' outputs, so that these concepts stay independent. There may be overlap.

## Sources

- Workspace:
  - `notes/script-brief.md` (lines 4, 15, 18-21, 24, 27-29)
  - `notes/Fable-history.md` (lines 115, 120-123, 142-157, 163, 166, 206-246)
  - `notes/pitches.md` (lines 4, 7, 10-11)
  - `GOAL.md`
  - `ELEVENLABS.md`
  - `audio/cache/models.json`, `audio/cache/voices.json`
- Blender 5.3 release:
  - [developer.blender.org/docs/release_notes/5.3/eevee/](https://developer.blender.org/docs/release_notes/5.3/eevee/) (returned 403 when fetched; release contents confirmed from search coverage below)
  - [Phoronix](https://phoronix.com/news/Blender-5.3-Released)
  - [Digital Production](https://digitalproduction.com/2026/11/11/blender-5-3-splat-happens-and-everything-else-gets-better/)
  - [Linuxiac](https://linuxiac.com/blender-5-3-released-with-gaussian-splatting-vulkan-by-default/)
  - [AlternativeTo](https://alternativeto.net/news/2026/11/blender-5-3-adds-3d-gaussian-splats-vulkan-by-default-on-windows-linux-and-a-dlss-denoiser/)
- ElevenLabs:
  - [Text to Dialogue](https://elevenlabs.io/docs/overview/capabilities/text-to-dialogue)
  - [Audio tags with v3/v4](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4)
  - [Composition plans](https://elevenlabs.io/docs/eleven-api/guides/how-to/music/composition-plans)
  - [Compose detailed](https://elevenlabs.io/docs/api-reference/music/compose-detailed/llms.txt)
  - [Eleven v3 API changelog](https://elevenlabs.io/docs/changelog/2025/8/20)
- Bravura font:
  - [SMuFL fonts](https://www.smufl.org/fonts/)
  - [Bravura on GitHub (lenmus mirror)](https://github.com/lenmus/bravura)
  - [Guix font-bravura 1.393 (OFL 1.1)](https://packages.guix.gnu.org/packages/font-bravura/1.393/)
