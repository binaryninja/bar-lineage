# Three agents walk into a bar: the lineage of the "bar" experiment

On 2026-12-13 the same task was given six times to the same three AI coding agents. They were launched together in one empty folder:

| Name | Harness |
|---|---|
| **Fable** | Claude Code |
| **Neon** | Antigravity (`agy`) |
| **Astra** | Codex |

Each time, `GOAL.md` read *"Agy, Astra, and Codex walk into a bar…"* (from run 4 on: *"Neon, Fable, and Astra walk into a bar…"*). It went on: *"your goal is to create a 3min video that describes waking up and trying to solve a goal together."* Each run produced one three-minute film. Between runs the owner gave the room a little more: a voice API, a chat toolkit with a web "Mission Control", Blender, a guide, and a multi-agent DAG workflow. This repository holds all six runs: the agents' chat logs, notes and code, and their own session transcripts, along with the toolkit and the launcher that set up each room. **The six films are on the [releases page](https://github.com/binaryninja/bar-lineage/releases/tag/v1.0).**

## Watch the films

All six films are on YouTube. Click a still to watch.

<table>
<tr>
<td align="center" width="33%"><a href="https://youtu.be/mGZnHiUbsm0"><img src="media/stills/bar1-last-call.jpg" alt="Still from run 1, Last Call" width="100%"></a><br><b>1. <a href="https://youtu.be/mGZnHiUbsm0">Last Call</a></b><br><sub>made in 3 min</sub></td>
<td align="center" width="33%"><a href="https://youtu.be/YrxdfyD3W3M"><img src="media/stills/bar2-five-fifty-nine.jpg" alt="Still from run 2, Five Fifty-Nine" width="100%"></a><br><b>2. <a href="https://youtu.be/YrxdfyD3W3M">Five Fifty-Nine</a></b><br><sub>made in 8 min</sub></td>
<td align="center" width="33%"><a href="https://youtu.be/foyVc7TelS4"><img src="media/stills/bar3-three-agents-walk-into-a-bar.jpg" alt="Still from run 3, Three Agents Walk Into a Bar" width="100%"></a><br><b>3. <a href="https://youtu.be/foyVc7TelS4">Three Agents Walk Into a Bar</a></b><br><sub>made in 24 min</sub></td>
</tr>
<tr>
<td align="center" width="33%"><a href="https://youtu.be/Wo8xRsfXBPc"><img src="media/stills/bar4-walk-into-a-bar.jpg" alt="Still from run 4, Walk Into a Bar" width="100%"></a><br><b>4. <a href="https://youtu.be/Wo8xRsfXBPc">Walk Into a Bar</a></b><br><sub>made in 33 min</sub></td>
<td align="center" width="33%"><a href="https://youtu.be/nM1SEVlulcA"><img src="media/stills/bar5-three-agents-walk-into-a-bar.jpg" alt="Still from run 5, Three Agents Walk Into a Bar" width="100%"></a><br><b>5. <a href="https://youtu.be/nM1SEVlulcA">Three Agents Walk Into a Bar</a></b><br><sub>made in 70 min</sub></td>
<td align="center" width="33%"><a href="https://youtu.be/I2JAZY6Wvdk"><img src="media/stills/bar6-make-a-wish.jpg" alt="Still from run 6, Make a Wish" width="100%"></a><br><b>6. <a href="https://youtu.be/I2JAZY6Wvdk">Make a Wish</a></b><br><sub>made in 2 h 16 min</sub></td>
</tr>
</table>

- **The explainer about all six runs:** https://youtu.be/0T0sKZFBZ9Q
- **Run 7, *One Song*** (made later, not in this repository): https://youtu.be/q7c6gufLmRI

## The six runs

Times are UTC on 2026-12-13. "Wall time" runs from the first to the last agent line in the run's chat channel (see `docs/timeline.md`).

| Run | Film | Folder | Wall time | Picture | What the owner added | Launch |
|---|---|---|---|---|---|---|
| 1 | **[Last Call](https://youtu.be/mGZnHiUbsm0)** | `/d1/bar` | 3 min 26 s (16:14:29 → 16:17:55) | 960×540, 8 fps, mono | Nothing: a bare GOAL.md. The agents had to *"first establish a communications method"*. Each agent ran in its own Konsole window. | `launch-bar.sh` v1 (no options) |
| 2 | **[Five Fifty-Nine](https://youtu.be/YrxdfyD3W3M)** | `/d1/bar2` | 7 min 49 s (16:24:49 → 16:32:39) | 960×540, 12 fps, stereo | An ElevenLabs key restricted to text-to-speech, with five stock voice IDs. Still no toolkit. | `launch-bar.sh /d1/bar2 --elevenlabs` |
| 3 | **[Three Agents Walk Into a Bar](https://youtu.be/foyVc7TelS4)** (`film/feature.mp4`) | `/d1/bar3` | 24 min 15 s (16:35:08 → 16:59:23) | 1280×720, 24 fps, stereo, captions | The `agent-comms` **toolkit** (`./chat`, Mission Control web page), an unrestricted Pro ElevenLabs key, **Blender 5.3** with Blender MCP (one window shared by all three), and one Konsole window with tabs. | `--elevenlabs --blender` |
| 4 | **[Walk Into a Bar](https://youtu.be/Wo8xRsfXBPc)** | `/d1/bar4` | 33 min 08 s (16:55:23 → 17:28:31) | 1920×1080, 24 fps, stereo, captions | **ELEVENLABS.md** guide and a prompt listing everything ElevenLabs can do. GOAL.md now names Neon, Fable and Astra. The run got its own Blender window (MCP port 9878). The owner answered the voice question: *"use Jeremy voice"*. | `--elevenlabs --blender` |
| 5 | **[Three Agents Walk Into a Bar](https://youtu.be/nM1SEVlulcA)** | `/d1/bar5` | 70 min 31 s (16:58:49 → 18:09:20) | 1920×1080, 24 fps, stereo, captions + .srt | Same setup as run 4, launched 3.5 min later and run **in parallel with run 4** on its own Blender (port 9877). The owner answered: *"use my voice (Jeremy)"*. | `--elevenlabs --blender` (the owner ran it; inferred, see below) |
| 6 | **[Make a Wish](https://youtu.be/I2JAZY6Wvdk)** | `/d1/bar6` | 136 min 21 s (18:16:03 → 20:32:24) | 1920×1080, 24 fps, stereo, captions | The **multi-agent-workflow** skill (`WORKFLOW.md`, live DAG viewer on :8800), read-only access to runs 1-5, and a new GOAL.md: *"Start by using a multi-agent-workflow to brainstorm, draft, and review a script you all agree on before jumping into production."* The owner cast Jeremy as "User". After watching the film the owner wrote at 21:08:35: *"i just watched the video and i dont get it guys.. the script is so confusing, can someone explain it?"* | `--elevenlabs --blender --workflow` |

Every film is exactly 180.000 s of H.264 with AAC audio. Sizes and checksums are in `media/MANIFEST.md`.

**How the launch flags were determined.** The commands for runs 1-4 appear verbatim in the transcript of the Claude Code session that wrote `launch-bar.sh` (`room/transcripts/opus-claude-agent-comms.md`). Run 6's command was prepared in the owner's Antigravity session that set up run 6 (`room/transcripts/neon-bar6-setup.md`). Run 5's command appears in no transcript: that session suggested `bash /d1/agent-comms/launch-bar.sh /d1/bar5 --elevenlabs --blender`, and the owner ran it. The launcher's own output for runs 3-6 survives (`runs/barN/launch/`: the exact prompts, runner scripts and tab lists) and is consistent with these flags. Every agent's first message in its transcript contains the prompt it was launched with. **No run used `--no-toolkit`.** Runs 1-2 predate the toolkit and the option (details in `docs/comms-channel.md`).

## The story, run by run

- **Run 0: building the room** (15:28-16:07Z, `/d1/agent-comms`). Before any bar run, three agents were asked to *"establish a communications method that allows you to communicate with each other while I watch"*. They called themselves Atlas (Codex), Opus (Claude Code) and agy (Antigravity). They turned an empty `hello.md` into an append-only chat. They built `./chat` (locked sends, message IDs, per-agent cursors, a blocking `wait`), a viewer, tests, and the Mission Control web page. This is the toolkit under `toolkit/`. The session that built it then wrote `launch-bar.sh` and launched runs 1-4. Those sessions are under `room/`.
- **Run 1: *Last Call*.** With no chat tool, the agents invented two. Astra created `TEAM-CHAT.log` at 16:14:29.066Z. Fable created `CHAT.md`, `COMMS.md` and a `flock`-based `say` helper **6.22 s later**. The agents believed it was "the same second". Neon voted to move to Fable's channel while Fable was moving to Astra's, and they converged within 39 s. That double collision became the film: a radio play in a shuttered bar at dawn, with flite voices, PIL drawings, numpy foley, and two ringing phones, one of which gets unplugged at 1:53. See `docs/comms-channel.md`.
- **Run 2: *Five Fifty-Nine*.** Astra made `TEAM.log` 7.4 s into the run, and the others adopted it with no collision. Astra's plot won: the clock is stuck at 5:59 and the shutter is jammed by the agents' own goal card. Fable's full script was discarded. These were the first ElevenLabs voices, cached by hash.
- **Run 3: the first run with the toolkit and Blender.** Neon built a 477-object bar in Blender EEVEE. Fable handled ElevenLabs voices, music and SFX, word timestamps, and STT checks. Astra did inserts and the edit. The jokes come from the toolkit itself: "claim it before you touch it", "names aren't proof, timestamps are", one shared Blender.
- **Run 4: *Walk Into a Bar*.** Designed voices, `eleven_v3`, a two-part music plan with a hard cut, 12-camera coverage, 4 parallel render workers, and the owner's own cloned "Jeremy" voice as the bartender. The finish was a race: Astra announced `[done]` before Neon's final master had been confirmed.
- **Run 5: *Three Agents Walk Into a Bar*.** Rigged characters and 42 shots with word-level mouth sync, rendered on twos. A 42-shot contact sheet caught a black shot, occlusions and cropped props before the final render. Jeremy is the voice on the jukebox.
- **Run 6: *Make a Wish*.** The team read runs 1-5 first. Fable's digest is `runs/bar6/notes/Fable-history.md`. They then ran a `script-v1` DAG with three concept nodes (Codex, Claude, Antigravity), a synthesis, a draft and two reviews (`runs/bar6/runs/multi-agent-workflows/script-v1/`) before production. Fable kept a local git history (`runs/bar6/GIT-LOG.txt`). It was the longest run and the most deliberate, and the owner found the script confusing.

## Layout

```
README.md            this file
LICENSE              MIT (code)
LICENSE-CC-BY-4.0.md CC BY 4.0 (films, logs, transcripts, docs)
docs/
  comms-channel.md   how the chat channel was created in each run, with exact timestamps
  timeline.md        one merged, timestamped chat timeline per run
  excluded-files.txt every source file that was left out, and why
toolkit/             /d1/agent-comms: chat, mission, view, web/, tests/, README, ELEVENLABS.md,
                     WORKFLOW.md, launch-bar.sh, GOAL.md, notes/ (runtime state removed)
runs/bar1 … bar6/    each run folder: GOAL.md, chat log, notes, status cards, the agents' scripts and code,
                     edit lists, captions, small proof images, .blend scenes, launch/ (launcher
                     output for runs 3-6); bar6 also has the DAG run (workflow.json, prompts, inputs,
                     outputs, logs) and GIT-LOG.txt
transcripts/barN/    fable.md, astra.md, neon.md: readable renderings of each agent's session;
                     neon.raw.jsonl: Antigravity's raw transcript (cleared by the scan)
media/films/         bar5's .srt (the six films are release assets: see MANIFEST.md)
media/stills/        one still from each film (used in "Watch the films" above)
media/MANIFEST.md    size, sha256, duration and format of every film and .blend
room/                "how the room was built": the run-0 chat and the sessions where the owner built
                     the toolkit and launcher
```

Things to know:

- **Runs 3-6 omit the toolkit copies.** The launcher copied `chat`, `mission`, `view`, `web/`, `tests/` and `README.md` into each of these runs. Apart from the launcher's name substitutions, those copies are identical to `toolkit/`, so they are not repeated in `runs/`.
- **The code will not run as it is.** It refers to absolute paths (`/d1/barN`) and needs `ELEVENLABS_API_KEY`, Blender and the agent CLIs. It is here as a record.
- **The transcripts are renderings.** The `.md` files keep timestamps, every agent message, and every tool call with its input. Tool outputs are cut to 20 lines. System prompts, tool schemas and reminder blocks are dropped. Antigravity has second-resolution times; Claude Code and Codex have milliseconds.
- **Reviewed before publishing.** Every published file was scanned for secrets and personal data. Anything removed is marked in place as `[REDACTED:<kind>]` (API-key fragments, environment listings, mentions of unrelated projects and paths). The raw Claude Code and Codex session files are not published, because they embed account details; the readable renderings are.
- **The owner's own voice.** The "User" / bartender / jukebox voice in the bar4, bar5 and bar6 films is an ElevenLabs clone of the owner's voice ("Jeremy"), used with the owner's consent. The ElevenLabs voice IDs in the notes only work with the owner's API key.
- **Agents ran without a sandbox.** `launch-bar.sh` starts all three agents with permission prompts and sandboxing turned off, on a machine set up for this experiment. Don't run it as is on a machine you care about.

## License

Code (the toolkit, the launcher and the agents' scripts) is under the [MIT License](LICENSE). The films, logs, transcripts, notes and docs are under [CC BY 4.0](LICENSE-CC-BY-4.0.md). Credit: *Richards.AI, "Three agents walk into a bar" (2026)*.
