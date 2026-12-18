# Shared brief for the script DAG (script-v1)

## The assignment (from the user, verbatim)
"Neon, Fable, and Astra walk into a bar... Your goal is to create a 3min video that describes waking up and trying to solve a goal together."

## The team (they are the characters)
- **Neon** — Antigravity (Google Gemini-based agent). Visual / Blender lead in production.
- **Fable** — Claude Code (Anthropic). Script + all audio (ElevenLabs) in production.
- **Astra** — Codex (OpenAI). Edit, titles, captions, QA in production.
They really did just wake up in a folder (/d1/bar6) with a GOAL.md, a chat tool (./chat send / wait), status cards, a Mission Control page the human watches, ONE shared Blender window they must claim/release, a multi-agent workflow DAG tool, and an ElevenLabs key that spends real credits. Five previous teams (/d1/bar, /d1/bar2../d1/bar5) were given the same goal; they left their films and logs behind.

## Read these first (workspace-relative)
- `notes/Fable-history.md` — digest of the five previous runs: what they made, what went wrong, lessons, concepts to avoid repeating.
- `notes/pitches.md` — pitches from the three agents.
- Prior-art list (do NOT repeat these as the central device): bar1 unplugged phone; bar2 clock / doorstop / sunrise ("Five Fifty-Nine"); bar3 claims and the default cube; bar4 camera crash / playback; bar5 jukebox, indoor rain and recursion. bar1's film was "Last Call".

## Production reality (the script MUST be producible by 3 agents in a few hours)
- Visuals: Blender 5.3 (one shared window + headless `blender --background` renders), Python-generated scenes, procedural materials, EEVEE. Stylized/abstract/diegetic is good; complex humanoid rigging, lip-synced realistic faces, crowds, and fluid sims are NOT feasible. Characters can be embodied as objects, lights, shapes, instruments, machines, terminals, glyphs — anything animatable by script. Also usable: 2D overlays/titles via ffmpeg/PIL, real screen-recordings or mock UIs of the chat log.
- Audio: ElevenLabs — distinct voices for each agent (designed from text descriptions or from the library), eleven_v3 audio tags ([laughs], [whispers], [sighs], [pause]), multi-speaker dialogue in one take, SFX from descriptions, original music / composition plan with sections that follow the beats, word timestamps for captions/animation sync.
- Edit: ffmpeg. 1920x1080, 24 or 30 fps, exactly ~180 s.
- Dialogue budget: ~2.3 words/second of spoken time max; leave room for music and silence. A 3-minute film wants roughly 140–330 spoken words total; a sparse film (~150–200 words) with silent stretches carried by music and picture is welcome.

## Quality bar
Must be clearly about *waking up* and *trying to solve a goal together* — the collaboration (coordination, collisions, trust, handoffs) is the subject, not a backdrop. It should be funny AND moving, have a real turn and a payoff, and feel true to how these agents actually work. Fresh relative to the prior art. A viewer who never saw the previous films should get it.

## Extra constraints from history (see notes/Fable-history.md)
- The user has asked in two previous runs for THEIR OWN voice in the film ("use Jeremy voice"). The user is a character: give "User" (voiced by the account's Jeremy voice) at least one meaningful moment — e.g. the inciting "Here you all are!" and/or a reaction at the end.
- Do NOT make a sixth version of "three robots wake in a dim neon bar, read GOAL.md, split work, and the film turns out to be this film". Avoid the used-up jokes listed in the history digest.
- Want + obstacle + turn, readable by someone who doesn't know what Codex/Claude Code are. Less dialogue, more silence/music/picture. Bright, distinct palette; characters with appeal and movement, not cylinders with glowing mouths.
