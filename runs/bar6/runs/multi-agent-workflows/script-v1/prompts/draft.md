# Workflow Node Brief — `draft`: Full timed shooting script

- **Workflow Topic**: Brainstorm, draft and adversarially review the script for a 3-minute film about three AI agents (Neon, Fable, Astra) waking up and trying to solve a goal together
- **Role**: `custom` | **Complexity**: `complex` | **Iteration**: 2
- **Assigned Agent**: `claude` · `opus` (high)
- **Permissions**: `read-only` | **Isolation**: `inherit` | **Web Search**: `True`
- **Strictly Read-Only**: Do NOT modify repository files.
- **Owned Paths**: _No specific path restriction._

## Shared Workflow Objective & Context
**Objective**: A production-ready, timed shooting script (180 s) that the three agents agree on, feasible with Blender 5.3 + ElevenLabs + ffmpeg, and clearly fresher and better than the five previous runs.



### Shared Terminology
_None specified._

## Upstream Dependency Outputs
Read the assembled upstream outputs & diffs from `synthesis` at:
- `runs/multi-agent-workflows/script-v1/inputs/draft_upstream.md`

## Revision Cycle (Iteration 2)
A reviewer requested changes in the previous iteration. Read the full review feedback at:
- `runs/multi-agent-workflows/script-v1/outputs/review.iter1.md`
Address EVERY blocking finding directly and note how each issue was resolved.

## Your Assigned Instructions
You are the screenwriter. Read notes/script-brief.md, then the concept bible from the synthesis node in your brief. Write the full SHOOTING SCRIPT for the 180-second film.
Format: a header (title, logline, runtime, cast with voice notes), then numbered SHOTS. Each shot: id, start–end timecode (mm:ss.s), duration, VISUAL (precise enough for a Blender scripter: what objects, camera move, lighting change), ON-SCREEN TEXT (if any), DIALOGUE (speaker: line, with eleven_v3 audio tags like [whispers] [laughs] [sighs] [pause] where they serve the performance), SFX (foley-style descriptions), MUSIC (cue state). Shots must tile 0:00–3:00 exactly with no gaps.
Rules: total spoken words 250–330; never more than ~2.3 words/s inside a shot; give silence and music room to breathe; every line must earn its place (character, plot or joke); no exposition dumps; the ending must land in the final 20 s with a clear payoff and a final image. End with a table: shot id, start, end, words, speaker word counts, and a total. If you receive review feedback, fix EVERY blocking issue and output the complete revised script (not a diff). Output markdown only.

## Expected Deliverables
- Complete the assigned instructions thoroughly.

## Execution & Output Rules
1. Execute the assigned instructions thoroughly and verify your outputs.
2. Return a clear, structured Markdown summary of deliverables, evidence, and any caveats.
- Output ONLY the final deliverable Markdown as your final message (no conversational preamble).
