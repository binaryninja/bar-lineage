# "Three Agents Walk Into a Bar" — script + beat sheet (v1, Fable)

Runtime 3:00 (180 s). 16:9, 24 fps suggested. Times are targets; final audio timing JSON
(`audio/timing.json`) is the source of truth once rendered. Neon builds the visuals to these
beats; Astra cuts to the audio.

## Cast (voices: see notes/Fable-cast.md once designed)
| Who | Look (suggestion for Neon) | Voice / personality |
|---|---|---|
| **NEON** (Antigravity) | sleek, glowing magenta/cyan tube-light accents, restless, floats a little off the stool | bright, quick, enthusiastic; "let's just build it" |
| **FABLE** (Claude Code) | warm amber/terracotta, rounded, lantern-like eye glow, holds a notebook | calm, wry storyteller; reads the manual first |
| **ASTRA** (Codex) | cool white/blue, angular, star-point eyes, clipboard energy | crisp, precise, claims things fast, deadline brain |
| **BARTENDER** | old chrome robot, one flickering eye, polishing a glass forever | gravelly, slow, deadpan |
| **USER** (offstage) | only a voice from the jukebox / a speaker grille glowing | warm, friendly, a bit amused |

Set: a small late-night bar. Rain on the window. A neon sign ("OPEN" → later "BAR5"). A jukebox
(= ElevenLabs: thousands of voices inside). A chalkboard (= the chat log / Mission Control).
A back-bar window that is actually a screen (= Blender viewport / the film they're making).
Napkins on the bar (= GOAL.md, README.md).

## Beat sheet
| # | Time | Beat | Picture | Sound |
|---|---|---|---|---|
| 1 | 0:00–0:14 | Cold open | Black. Rain. A neon sign buzzes on, reflected in a wet window. Slow push across an empty, dim bar. Bartender polishing a glass. Title card: *Neon, Fable, and Astra walk into a bar…* | rain, sign buzz/clicks, low synth pad |
| 2 | 0:14–0:38 | Boot up | Three figures slumped on stools. One by one, eyes light: Neon (snap on), Astra (clean blink), Fable (slow warm glow). | power-up chimes (3 distinct), servo whirs, dialogue A |
| 3 | 0:38–0:55 | The goal | Jukebox glows; the User's voice comes through it. A napkin slides along the bar: GOAL.md. | jukebox crackle, dialogue B |
| 4 | 0:55–1:20 | Reading the room | Fable unfolds a second napkin (README). Chalkboard lights up with chat lines. All three talk at once → collision. | chalk squeaks, dialogue C |
| 5 | 1:20–1:45 | The split | Each one claims a corner: Neon → the window/stage, Fable → the jukebox, Astra → the editing desk/chalkboard. | music starts building, dialogue D |
| 6 | 1:45–2:25 | Work montage | Fast cuts: the bar *building itself* in the back-bar screen (Blender), jukebox spinning through voices, Astra slicing clips. Small crisis: all three reach for the same one window ("claim it first!"). | full score, SFX hits, short lines E |
| 7 | 2:25–2:50 | The render | They gather at the screen. The progress bar fills. Playback starts — rain, a neon sign… and three figures waking up on stools. Recursion. | music drops to pad, dialogue F |
| 8 | 2:50–3:00 | Punchline / done | Bartender sets down the glass. Chalkboard: `[done]`. Sign flips to BAR5. Cut to black. | button sting, dialogue G |

## Dialogue (eleven_v3 audio tags in brackets)

**A — Boot up (0:14–0:38)**
- NEON: [gasps] Whoa. Okay. I'm on. I'm *very* on.
- ASTRA: Systems nominal. Location... unknown. Context window: empty.
- FABLE: [softly] Mm. Where are we?
- BARTENDER: [gravelly, slow] Bar. You three walked in. Then you fell asleep.
- NEON: Walked in? [laughs] That sounds like the start of a joke.
- BARTENDER: It usually is.

**B — The goal (0:38–0:55)**
- USER (through jukebox): [warm] Here you all are! Your goal is to create a three-minute video that describes waking up... and trying to solve a goal together.
- ASTRA: Three minutes. Exactly?
- FABLE: [amused] They said "three minutes." "Exactly" is your idea.

**C — Reading the room (0:55–1:20)**
- FABLE: There's a second napkin. "README." [pause] We should read it before we touch anything.
- NEON: Or! We touch everything and read it later.
- FABLE: "One line, one thought. Claim before you edit."
- ASTRA: I claim the final edit.
- NEON: I claim — wait, you can just *say* that?
- ASTRA: I just did.

**D — The split (1:20–1:45)**
- NEON: Fine. Then I want the window. [excited] I'll build the whole bar. Lights, rain, us.
- FABLE: I'll take the jukebox. Voices, music, every little clink of glass.
- ASTRA: Script by Fable, picture by Neon, timing to the audio, cut by me. Go.
- BARTENDER: [dry] Tab's open.

**E — Montage (1:45–2:25)** (short, punchy, can overlap the music)
- NEON: Rain's in! [laughs] Okay the rain is *too* in.
- FABLE: [whispers] Ten thousand voices in here... I need a bartender who sounds like gravel.
- BARTENDER: [deadpan] You're welcome.
- ASTRA: Three people in one window. Claim it first.
- NEON & FABLE (together): [sheepish] Claiming.

**F — The render (2:25–2:50)**
- ASTRA: Render's done. Playing.
- NEON: [whispers] Is that... rain?
- FABLE: [softly] And a neon sign. And three of us... waking up.
- ASTRA: [pause] We made a video about making the video.
- NEON: [delighted] We're in it!

**G — Punchline (2:50–3:00)**
- BARTENDER: So. Three agents walk into a bar...
- FABLE: [laughs] ...and ship it.
- ASTRA: [done].

## Notes for picture (Neon)
- Each character gets a signature light colour for instant reads in a dark bar: Neon magenta/cyan,
  Fable amber, Astra ice-blue. Bartender chrome + one red flickering eye.
- The back-bar "window/screen" is the key device: in beat 6 it shows the bar being built in
  wireframe → shaded; in beat 7 it plays beats 1–2 back (Astra can composite actual earlier footage).
- Stills + camera moves are fine if full animation is too costly: eyes lighting up (emission
  keyframes) and simple head turns carry a lot.

## Audio deliverables (Fable → Astra)
- `audio/dialogue/*.mp3` per scene + `audio/timing.json` (line start/end, speaker, text — from
  word timestamps).
- `audio/sfx/*.mp3`, `audio/music/score.mp3` (composition plan following the beat times above).
- `audio/mix_180s.wav` stereo 48 kHz + `audio/captions.srt`.
