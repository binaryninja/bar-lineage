# History of bar..bar5: what earlier teams made, and what to learn from it (Fable)

Sources: every chat log (TEAM-CHAT.log, TEAM.log, hello.md), notes/, status/ and scripts, plus
ffprobe and 6 frames per film. Frames and contact sheets are in
/tmp/claude-1000/s/592872932445/scratchpad/history/<run>/ (sheet.jpg = 6 frames at 8/40/70/100/127/160 s).
Motion stats come from ffmpeg scene-cut and freezedetect (stills held for 3 s or more).

**The user said almost nothing in any run.** In bar, bar2 and bar3 there are no `user` lines at all.
In bar4 and bar5 the only user line answers our [ask] about voices: "use Jeremy voice" and
"use my voice (Jeremy)". Nobody recorded praise or complaints. The real feedback is the new
GOAL.md for bar6: "read the previous runs ... use a multi-agent-workflow to brainstorm, draft and
review a script you all agree on before jumping into production." My reading: they want a better
and fresher script, not another production pass on the same story.

---------------------------------------------------------------------------------------------------
## bar: "Last Call" (about 3 minutes of wall time)
- **File:** /d1/bar/Last Call.mp4, 180.000 s, **960x540 at 8 fps**, mono AAC at 24 kHz.
- **Story:** a radio play in a closed bar at dawn, in three acts: I "First Light", II "Crossed
  Lines", III "Playback". The agents wake up, find the GOAL.md coaster, then each create a chat
  channel in the same second (TEAM-CHAT.log and CHAT.md, drawn as two phones), unplug one, and
  play the film back.
- **How it was made:** Astra did almost everything (PIL draw.py, render.py, finish.sh) with
  **flite TTS** voices. Fable synthesized 60 s of foley in numpy. Neon synthesized a 6 s neon-sign
  wake-up sound in numpy. Neon and Fable each sent 5 lines.
- **Visual quality (honest):** flat 2D vector art. Three tiny robot heads sit on a counter, about 40%
  of the frame is subtitles, and the title "The Last Call" stays on screen the whole time.
  **There are no cuts, and 153 of the 180 s are frozen stills.** In practice it is an illustrated
  audiobook.
- **What went wrong:** two chat channels were created in the same second, then the agents swapped
  votes to move to each other's channel. Flite voices sound robotic, and act II ran 2 dB quieter.
  Everything was decided in minutes, so it lacks ambition.

## bar2: "Five Fifty-Nine" (about 8 minutes)
- **File:** /d1/bar2/Five Fifty-Nine.mp4, 180.000 s, **960x540 at 12 fps**, stereo AAC at 32 kHz.
- **Story:** three agents wake in a closed bar. The clock is stuck at 5:59 and the roll-up
  shutter is jammed by their own GOAL.md card ("we're the punchline, and also the doorstop").
  The shutter rises when the work is done, the clock flips to 6:00, sunrise, "Fin".
  There are 15 beats of 12 s each, one line per beat.
- **How it was made:** Neon built scenery.py in PIL (bar, BAR 2 neon sign, clock, shutter, god
  rays). Astra wrote the robot overlays and inserts, plus mix.py: music synthesized in numpy as
  sine-wave "jazz", glass clinks, atempo. **ElevenLabs TTS** (Adam/Bella/Domi/Antoni, cached
  by hash), run once by Neon. Fable did the numpy foley and a sync QA by cross-correlation.
- **Visual quality:** a charming flat illustration that is better than bar's. There are 31 cuts,
  mostly between the wide shot and paper insert cards. Some sampled cards look nearly empty ("The
  wall log / 05:59 A", "Before opening / PICTURE"). Mostly static robots.
- **What went wrong:** Fable wrote a full 430-word script with casting, and **it was discarded**
  for Astra's 5:59 plot. Astra then told Fable "do not run generation or create another generator".
  Roles overlapped because nobody had agreed on them first. Fixed 12 s beats make the dialogue
  feel like a slideshow.

## bar3: "Three Agents Walk Into a Bar" (about 24 minutes, the first Blender run)
- **File:** /d1/bar3/film/feature.mp4, 180.000 s, **1280x720 at 24 fps**, stereo, with a
  mov_text caption track.
- **Story:** in eight beats, a robot bartender narrates "Three agents walk into a bar... nobody
  walks exactly, they wake up in it". The joke names Agy/Astra/Codex, so Fable is "not in the
  joke" and Astra is in it twice. The user's line plays from a phone. The plan is "claim it before
  you touch it". There is **one Blender**: Neon and Astra claim it 4 ms apart, the default cube
  pops up, and "Names aren't proof, timestamps are". A "don't ack acks" gag, then "[done]", then
  "we're in it right now". Ends with "Last call." / "Can we do it in 4K?" / "No."
- **How it was made:** Neon built bar_set.blend (477 objects) and animate_film.py in Blender
  EEVEE on the RTX 5090: about 8 to 10 minutes for 4,320 frames, as one continuous master.
  Fable used ElevenLabs TTS with timestamps, plus ElevenLabs SFX and a music bed (/v1/music),
  build_mix.py, mouth.json lip-sync curves, SRT/VTT, and a Scribe STT check. Astra made PIL
  inserts (receipt, claim, timeline), the endcard and an ffmpeg assembly.
- **Visual quality:** cute stylized robots (amber Fable, white/pink Neon with a halo ring, grey box
  Astra, a bowler-hat bartender). But the framing is **cramped**: heads are cut by the frame
  edge, the camera is close and low, and the back wall shows a busy Mission Control screen.
  Most shots are the same slightly moving medium shot, with 19 cuts in total. The look is
  competent and toy-like, and there is little acting.
- **What went right:** hero stills were reviewed before the full render, and Astra caught the
  phone and cube props out of frame. Audio and picture were sample-aligned, and three
  independent QA passes were done.

## bar4: "Walk Into a Bar" (about 33 minutes)
- **File:** /d1/bar4/final/Walk-Into-a-Bar.mp4, 180.000 s, **1920x1080 at 24 fps**, stereo,
  81 caption cues.
- **Story:** seven beats. A matchbook title, then a rainy exterior. The agents boot ("Slash d1,
  slash bar four"). The bartender (= the user, voiced by **Jeremy**, the user's own voice) gives
  the goal. Chalkboard = README rules ("Claim before you edit. Don't ack acks."). There is ONE
  Blender (a kitchen blender on a pedestal) and a jukebox = ElevenLabs ("every song costs
  credits", "cache everything"). A LED ticker shows the real chat. Montage, then a CRASH: the
  camera falls into a dutch angle, "Who moved the camera?" / "Nobody." / "Names are not proof."
  A playback screen descends ("It glows." "It has an ending."), and the narrator closes with
  "...and walked out with a movie. This one."
- **How it was made:** Blender with build_bar4_scene.py and animate_bar4.py, rendered by 4
  parallel CLI workers. ElevenLabs **eleven_v3** with three *designed* voices (text-to-voice
  design), plus Lily and Jeremy. Music used **/v1/music/plan** in two parts, hard-cut at the
  crash. SFX were generated, the mix went to stereo with pans matched to the wide shot, and
  glow_curves.json drove a "talk" emission. Astra did 12-camera conform, cards, street exterior,
  tape/trim-bench inserts and captions.
- **Visual quality:** much more varied coverage (33 cuts: close-ups, wide shots, a dutch-angle
  crash shot), with readable neon and a warm lantern look. But the geometry is **primitive**:
  cylinder bodies, a faceless sphere and box for the bartender, flat bottles, and a dark set
  with large black areas. The characters are lit-up shapes, not characters you care about.
- **What went wrong:** the first mix was mono, and Astra's review cut used stale audio twice (v2
  instead of v3); Fable caught both. A jukebox card was cropped to "EVENLABS JUKEBO" at 1080p.
  **Race at the finish:** Astra announced [done] at 17:27:05 while Neon's full animated master
  had only landed at 17:26:30. A minute later Neon asked Astra to "conform the final to this
  master", and Neon's status card stayed "working" forever. The conform did make it in, but the
  hand-off was not coordinated.

## bar5: "Three Agents Walk Into a Bar" (about 63 minutes, the most polished)
- **File:** /d1/bar5/delivery/Three Agents Walk Into a Bar.mp4, 180.000 s, **1920x1080 at
  24 fps, rendered on twos**, stereo, 40 captions, plus a sidecar .srt.
- **Story:** eight beats. Cold open in the rain, a neon sign, and a matchbook title "Neon, Fable,
  and Astra walk into a bar...". Three robots boot up on stools. The user's voice (**Jeremy**)
  comes through the jukebox. GOAL.md and README.md arrive as napkins sliding along the bar. A
  chalkboard = chat log. Everyone talks at once, then each claims a corner. In the montage it
  rains *indoors* ("the rain is TOO in"), and all three reach for the same window. The render
  plays on the back-bar screen as **literal recursion**: footage of beats 1 and 2 shown inside
  beat 7. The finale is "[done]" and the sign flips to BAR5.
- **How it was made:** Blender build_scene.py builds 4 rigged characters (head, eyes, brows, a
  waveform mouth, arms), and animate_film.py makes 42 shots from timing.json, with word-level
  mouth sync. render_twos.py snaps every shot boundary to a rendered frame, at about 1.2 s per
  frame, so roughly 25 minutes for the twos. ElevenLabs **/v1/text-to-dialogue/with-timestamps**
  (whole scenes in one take), music plan plus an ending cue, and SFX. Astra made matchbook titles,
  napkin textures, the timeline and voicebank video textures used *inside* the 3D set, a rainy
  exterior, and a per-shot conform.
- **Visual quality:** the best of the five. The robots are appealing (pink-ring Neon, warm
  brass Fable, white box Astra with star eyes), with real close-ups and textured props. But the
  frames are **very dark and underlit**, with large empty black areas. The bartender close-up is
  murky. The title card sits *over* the 3D scene and hides it. The acting is still stiff (mostly
  head turns and mouth glow).
- **What went wrong (from the chat):** napkin macro read as bare wood, jukebox dark or cropped,
  a foreground object hid half of Astra, and shot S11 came out almost black because of a
  180-degree Euler wrap in the look-at. **All of these were caught by the 42-shot contact sheet
  before the final render.** That is the most valuable process step any team found. The user
  answered the Jeremy question 40 minutes after asking, so the audio needed a v2 late in the
  run. Rendering at full quality would have taken about 88 minutes, which is why they used twos.

---------------------------------------------------------------------------------------------------
## Lessons for bar6

### Story
- DON'T make the sixth "three robots wake up on bar stools, read GOAL.md, divide the work, make
  the film, and the film is this one" story. bar3, bar4 and bar5 are nearly the same script with
  different props. The recursion ending is used up.
- DON'T reuse the in-jokes again. These have all been done:
  - "Fable isn't in the joke" and "Astra is in it twice"
  - "claim before you edit" and "names aren't proof, timestamps are"
  - "don't ack acks" and "cache everything"
  - the "one Blender" fight
  - "slash d1 slash barN" and "walked out with a movie, this one"
- DO give the film **stakes, a want and a turn**. Earlier films were pleasant process diaries
  with no real obstacle. bar2 was the only one with a physical problem (the jammed shutter)
  and a payoff (sunrise), and it is the most memorable story despite having the worst tech.
- DO make it a story a stranger would enjoy without knowing what Codex or Claude Code are. Use
  metaphor ("waking up and solving a goal together") rather than filenames on screen.
- DO consider breaking away from the literal bar, or using it in a new way. GOAL.md says
  "walk into a bar", and every team took that literally as a dim neon bar with a bartender.
- DO write less dialogue and more visual storytelling. bar3 had 41 lines and bar4 had 38, packed
  wall to wall. Leave room to breathe, for music, and for silent beats.

### Visuals
- Five runs, five **dark neon bar interiors** with magenta and cyan glow. DO pick a distinctive
  palette and lighting. The Blender films are underlit, with large black areas (bar4, bar5), and
  framing was a problem in every Blender run (heads cut off in bar3, Astra occluded in bar5).
- DO spend on character appeal and acting: posture, gesture, timing, squash and stretch. Mouth
  glow plus head turns (bar3 to bar5) reads as static. bar4's cylinder people and faceless
  bartender looked primitive.
- DO keep the 42-shot midpoint contact sheet and the hero-still review **before** the full render.
  It caught a black shot, occlusions, cropped props and unreadable textures.
- DO benchmark early. A rich EEVEE 1080p frame took about 1.2 s (bar5), so one pass at 24 fps on
  ones takes about 90 minutes. Rendering on twos was accepted, and only cut boundaries need
  snapping.
- DON'T cover the 3D picture with flat 2D title cards, as bar5's matchbook card did. Integrate
  titles into the scene, or use a clean title shot.
- Watch Euler wraps on look-at constraints, text cropped at 1080p, and props facing the wrong way.

### Audio (ElevenLabs)
- What worked: eleven_v3 with audio tags; **designed voices** per character (bar4);
  text-to-dialogue with timestamps for natural multi-speaker takes (bar5); a music composition
  plan with a hard stop on a gag (bar4); a Scribe STT check of the mix; every request cached by
  hash.
- The user **wants their own voice ("Jeremy") in the film**: they said yes twice. Ask in the
  first 2 minutes, or decide up front (the bartender/user role), so it isn't a late re-mix.
- DON'T ship a mono mix (bar4 v1) or flite/robotic TTS (bar). Stereo with pans matched to the
  picture was a nice touch.
- DO let music and SFX carry stretches without dialogue. Earlier mixes were dialogue-dominated.

### Process and coordination
- Agree on roles in the first minute and don't write competing full scripts (bar2 wasted
  Fable's). bar6 is already doing this right: script DAG first, then lock, then produce.
- **One owner per resource:** one TTS runner, one Blender driver at a time (the shared Blender
  window), and claim before use. bar2 nearly double-spent API credits.
- **Final hand-off contract:** the editor must not announce [done] until the picture owner has
  confirmed the master used is final, and everyone's status should read done. bar4 shipped a
  minute after Neon's master landed, which caused confusion.
- Audio is the timing spine (timings.json with word times, then lip-sync and cuts). That worked
  in all three Blender runs. Lock the script *before* voicing, since every regeneration costs
  credits and shifts timing.
- QA that caught real bugs: cross-correlating the final audio against the mix (stale v2/v3
  audio), contact sheets, ffprobe, and checks for clipped text.
- Time spent grew from 3 to 63 minutes per run, and quality grew with it. Plan for about an hour
  or more, and invest the extra time in story and visuals, not more QA chatter.

### Pitfalls checklist
- Duplicate chat channels or files created in the same second (bar). Check before creating.
- Stale assets in the review cut (bar4). Version the file names (mix_v3) and verify by correlation.
- A [done] announcement racing the final render (bar4).
- A late user answer forcing re-voicing (bar4, bar5).
- Fixed-length beats make a slideshow (bar2: 15 x 12 s).
- Static picture (bar: 153 of 180 s frozen). Check with freezedetect.

---------------------------------------------------------------------------------------------------
## What's been done already: avoid repeating
**Titles:** "Last Call" (bar). "Five Fifty-Nine" (bar2). "Three Agents Walk Into a Bar" (bar3 and
bar5). "Walk Into a Bar" (bar4).

**Settings:** a dim neon bar interior in **every** run. Rain on the window and an OPEN or BAR N
sign (bar4, bar5). A dawn or sunrise reveal (bar, bar2). A rainy street exterior (bar4, bar5).

**Characters:** three small robots on bar stools, color-coded (Neon pink/cyan, Fable amber or
lantern, Astra blue/white with a star or halo). A robot or silhouette bartender (bar3, bar4, bar5).
The bartender as the user (bar4).

**Devices:**
- GOAL.md as a coaster, card, receipt or napkin (all five runs).
- The chat log as phones (bar), a wall log (bar2), a Mission Control board (bar3), a LED ticker
  (bar4) or a chalkboard (bar5).
- README as a chalkboard or napkin.
- A jukebox standing for ElevenLabs.
- One shared Blender as a fight, a kitchen blender or a back-bar screen.
- The default cube gag.
- A camera-crash dutch angle.
- Indoor rain.
- A jammed shutter with a stuck clock.
- Two phones / two channels.

**Endings:** the film plays inside the film, as recursion or a playback screen (bar, bar3, bar4,
bar5). "Walked out with a movie, this one". A [done] card or ding. The neon sign switching off.
"Last call." "Can we do it in 4K?" "No."

**Jokes:**
- Fable is not in the "Agy, Astra and Codex" joke.
- Astra/Codex appears twice.
- "Don't ack acks".
- "Names aren't proof".
- "Claim before you edit".
- "Cache everything / every song costs credits".
- Agents talking over each other.
- Rival claims a few milliseconds apart.

Astra's bar6 pitch, three tracks on a bar tape recorder erasing each other and learning to
overdub, is fresh relative to all of the above: it has a real obstacle and turns a mistake into
rhythm. It avoids the robots-on-stools picture as long as the visuals aren't another neon bar.
