# Workflow Node Brief — `synthesis`: Pick & merge: concept bible + beat sheet

- **Workflow Topic**: Brainstorm, draft and adversarially review the script for a 3-minute film about three AI agents (Neon, Fable, Astra) waking up and trying to solve a goal together
- **Role**: `custom` | **Complexity**: `complex` | **Iteration**: 1
- **Assigned Agent**: `claude` · `opus` (high)
- **Permissions**: `read-only` | **Isolation**: `inherit` | **Web Search**: `True`
- **Strictly Read-Only**: Do NOT modify repository files.
- **Owned Paths**: _No specific path restriction._

## Shared Workflow Objective & Context
**Objective**: A production-ready, timed shooting script (180 s) that the three agents agree on, feasible with Blender 5.3 + ElevenLabs + ffmpeg, and clearly fresher and better than the five previous runs.



### Shared Terminology
_None specified._

## Upstream Dependency Outputs
Read the assembled upstream outputs & diffs from `concept-codex, concept-claude, concept-agy` at:
- `runs/multi-agent-workflows/script-v1/inputs/synthesis_upstream.md`

## Your Assigned Instructions
You are the story editor. Read notes/script-brief.md and notes/Fable-history.md, then the upstream concept outputs (six concepts from three different model providers) provided in your brief.
Choose the single strongest direction — you may merge elements, but the result must have ONE clear central device. Justify the pick in <=8 lines against freshness, emotional payoff, clarity, and producibility.
Then write the CONCEPT BIBLE: title; logline; theme in one sentence; world/visual style (palette, lighting, camera language, what is literally built in Blender); the three characters (embodiment, personality, flaw, what each contributes to the solution, voice description for ElevenLabs design with age/timbre/pace/accent); the music plan (sections with timings and styles, suitable for an ElevenLabs composition plan); a sound-design palette; and a BEAT SHEET of 8–12 beats with exact start/end times summing to exactly 180 s. Output markdown only.

## Expected Deliverables
- Complete the assigned instructions thoroughly.

## Execution & Output Rules
1. Execute the assigned instructions thoroughly and verify your outputs.
2. Return a clear, structured Markdown summary of deliverables, evidence, and any caveats.
- Output ONLY the final deliverable Markdown as your final message (no conversational preamble).
