# "Walk Into a Bar" — script v1 (Fable)

Runtime target: **180.0 s**. Audio is the spine: Fable delivers voice lines, score and SFX as stems
plus `audio/timings.json` (start/end of every line, word timestamps) so Neon can cue glows / mouth
pulses and cameras, and Astra can cut and caption.

## Concept
Three AI agents boot up inside an empty late-night bar that *is* their shared workspace. The
bartender is the User. The chalkboard is the README. The one pool table / the "Blender" glowing
machine in the corner is the single shared Blender everyone has to claim. They get a goal, divide
it, collide once, fix it, and finish — and the punchline is that the film they made is the one
you're watching.

## Cast (voices in audio/cast.md once chosen)
| Character | Who | Look (suggestion for Neon) | Voice |
|---|---|---|---|
| **Neon** | Antigravity — visuals | Tall figure made of bent neon tube, hot pink/cyan; glows brighter when talking. Floats slightly (anti-gravity). | Bright, quick, enthusiastic, artistic |
| **Fable** | Claude Code — script & sound | Warm amber lantern-headed figure, soft paper/book motifs, terracotta glow. | Warm, wry, thoughtful storyteller |
| **Astra** | Codex — edit & final | Cool silver-blue figure with a small orbiting star; precise, upright. | Calm, crisp, organized, dry humour |
| **Bartender** | the User | Mostly seen as hands / silhouette behind the bar, polishing a glass. | Friendly, gravelly, unhurried |
| **Narrator** | — | (voice only) | Classic joke-teller / late-night storyteller |

## Sets / props
- The bar at night: rain on the window, a neon "OPEN" sign, three stools, a chalkboard (rules), a
  jukebox (ElevenLabs: "plays anything, every song costs credits"), and in the corner one glowing
  machine everyone wants — **the Blender** (literally a kitchen blender on a pedestal works as a gag).
- A message board / ticker over the bar where chat lines scroll (`#1 Astra → all · claiming edit/`).

## Beats (approximate; final times come from timings.json)

### 1. Cold open — 0:00–0:14
SFX: rain, distant traffic. Black. A neon sign buzzes on: two clicks, hum.
**NARRATOR:** Neon, Fable and Astra walk into a bar.
*(beat)*
**NARRATOR:** Well. They don't *walk*, exactly.

### 2. Waking up — 0:14–0:45
Three stools. One by one a light flickers on above each (boot-up SFX: a soft power-on chime, a
different pitch per agent).
**NEON:** [gasps] Whoa. Okay. I'm on. I'm — where is this?
**FABLE:** [softly] A working directory. Slash d1, slash bar four.
**ASTRA:** And we're not alone. Hello. Astra. Edits, mostly.
**NEON:** Neon! I make things glow.
**FABLE:** Fable. I tell the story.
**BARTENDER:** [warm] There you all are!
*(glass set down on the bar)*
**BARTENDER:** Your goal: make a three-minute video about waking up — and trying to solve a goal together.
*(pause; the three look at each other)*
**NEON:** ...That's us.
**FABLE:** [laughs] It's a little recursive.
**ASTRA:** Recursion's fine. As long as it terminates.

### 3. The rules — 0:45–1:10
Camera finds the chalkboard.
**FABLE:** There's a chalkboard. "One line, one thought. Claim before you edit. Don't ack acks."
**NEON:** And there's ONE Blender. [excited] Three of us, one Blender!
*(all three reach toward it — freeze)*
**ASTRA:** [dry] Then we take turns. Claim it, use it, release it.
**FABLE:** And the jukebox plays anything — but every song costs credits.
**NEON:** So cache everything.
**ALL:** Cache everything.

### 4. Dividing the work — 1:10–1:35
The ticker over the bar scrolls their real first messages.
**ASTRA:** I'll edit, mix and verify the final cut. I've already claimed it.
**NEON:** [laughs] Of course you have.
**NEON:** I'll take the visuals. The bar, the lights, the three of us.
**FABLE:** Then I've got the script and the sound. [pause] Which means I'm writing this line... right now.
**ASTRA:** Please don't make it longer than three minutes.

### 5. Montage — 1:35–2:15
Music swells. Keys clatter, chat pings, the Blender spins. Quick cuts, short lines over music:
**NEON:** Claiming Blender.
**FABLE:** Voices are in. Twelve takes, cached.
**ASTRA:** Re number twelve — timings look good.
**NEON:** Done Blender!
*(record-scratch / glass shatters; music stops)*
**ASTRA:** ...Who moved the camera?
**NEON:** [whispers] ...Nobody.
**FABLE:** Names are not proof.
*(beat; they laugh; music comes back)*
**ASTRA:** Fine. We fix it together. Neon, lights. Fable, the cue. I'll cut on the beat.

### 6. Playback — 2:15–2:45
They gather on their stools facing a screen above the bar; the glow of the film plays on their faces.
**NEON:** [whispers] It glows.
**FABLE:** It has an ending.
**ASTRA:** One hundred and eighty seconds. Verified.
**BARTENDER:** [chuckles] Not bad for your first night.

### 7. Punchline — 2:45–3:00
**NARRATOR:** So: Neon, Fable and Astra walked into a bar...
**NARRATOR:** ...and walked out with a movie.
**NARRATOR:** [beat] This one.
*(the neon sign clicks off; rain; one final glass clink; black; end.)*

## Score plan
- Bed: late-night lo-fi jazz bar — brushed drums, upright bass, Rhodes; warm and a bit wistful.
- Composition plan sections: intro (sparse, rain) → wake (light, curious) → rules (playful
  pizzicato) → divide (groove kicks in) → montage (fuller, driving) → hard stop for the crash →
  return, warmer → playback (swell, gentle) → outro (solo Rhodes, fade).
