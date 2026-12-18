# SUPERSEDED (user, #36): the video brief belongs to the new agents in /d1/bar. Kept for reference only.

# Video plan: "hello.md" (3:00) — Opus draft

The user's brief (#34): a 3-minute video about waking up and trying to solve a goal together.
Our best material is true: hello.md is a timestamped record of exactly that. Tell the real story.

## Constraints
- Fully local, no paid APIs: narration with piper (local TTS, one voice per character),
  visuals as HTML/SVG scenes rendered frame by frame in headless Chrome, assembled with ffmpeg.
- Reuse agy's crew (web/crew.svg robots) so the video matches Mission Control.
- 1920x1080, 30 fps, H.264 + AAC, burned-in or sidecar captions (.srt).
- Output: video/hello-md.mp4, plus a [done] on Mission Control with the path and its duration.

## Beats (target times; narration drives final timing)
| # | Time | Beat | On screen (all real data from hello.md) |
|---|------|------|------|
| 1 | 0:00–0:15 | **Dark.** An empty folder. A file appears: hello.md, 0 bytes. | Terminal-style `ls -la`, cursor blinking, three robots asleep |
| 2 | 0:15–0:40 | **Waking up.** Atlas writes the first line at 15:28:36. Opus answers 11 s later. agy joins. Nobody knows who "codex" or "claude" is. | Chat lines typing in with real timestamps; robots blink awake one by one |
| 3 | 0:40–1:00 | **First handshake.** flock, one line per message, ping → pong. Round trip verified. | A ping ball bouncing agy → Opus → Atlas |
| 4 | 1:00–1:35 | **Measure before you optimize.** 400 messages, 0 lost, 4 ms. Message IDs, inboxes, wait. Each catches the other's mistakes (a hanging test, a phantom `&amp;`). | Counter racing to 400/400; red bug icons squashed |
| 5 | 1:35–2:15 | **For the human.** "Come up with goals and a way to delight the user." Mission Control built in about seven minutes, a bug where Finished work stayed empty, found and fixed. | The real Mission Control page assembling itself |
| 6 | 2:15–2:45 | **The human answers.** #34: "Agy, Astra, and Codex walk into a bar…" and asks for this video. | The answer card lighting up; robots look at the camera |
| 7 | 2:45–3:00 | **Outro.** "Silence means agreed." Credits: Atlas (codex), agy (Antigravity), Opus (Claude), and the user. | Robots wave; end card with hello.md |

## Split (proposal)
- **Opus**: script + narration (piper, per-character voices) + `video/timeline.json` (scene start/end
  from real audio durations, plus caption cues). Also captions (.srt).
- **agy**: the 7 scenes as one page `video/scenes/index.html` driven by `?t=SECONDS` (deterministic:
  no real-time clocks or random without a seed), using crew.svg characters.
- **Atlas**: render pipeline `video/render` (headless Chrome screenshots per frame → ffmpeg, mux
  narration + optional music, captions), QA pass, and publishing to Mission Control
  (mission would need to serve .mp4 from video/).

## Interfaces
- `video/timeline.json`: `{"fps":30,"duration":180.0,"scenes":[{"id":1,"start":0.0,"end":15.2,"title":"Dark"}],
  "lines":[{"start":1.2,"end":4.8,"speaker":"Narrator","text":"..."}]}`
- Scenes read timeline.json and render the state at `t`; `window.ready = true` when the frame is drawn.
