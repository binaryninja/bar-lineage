# Multi-Agent Workflow: DAGs across Codex, Claude, Antigravity & pi

You have the **`multi-agent-workflow`** skill available for this run.

- **Full skill documentation:** `~/.gemini/config/skills/multi-agent-workflow/SKILL.md`
  (also see `references/routing-rubric.md` and `references/cli-flags-and-patterns.md` in that directory).
- **Boundary rule:** Reading and running scripts from `~/.gemini/config/skills/multi-agent-workflow/` is explicitly allowed. Keep **all project files and workflow run outputs inside this workspace**, specifically under `runs/multi-agent-workflows/<run-name>`.
- **Live DAG & Rollout Viewer UI:** A `workflow_ui.py` server is already running for this session (see your launch prompt for its URL) watching `runs/multi-agent-workflows/`. **Do not start a second `workflow_ui.py` server**—every run you create in `runs/multi-agent-workflows/` appears in the user's browser automatically.

## Why use it here

Instead of doing every heavy task linearly in a single session, any of you can spin up a **multi-stage Directed Acyclic Graph (DAG)** across **Codex (`codex`)**, **Claude (`claude`)**, **Antigravity (`agy`)**, and **`pi` (LiteLLM / local models)** with benchmark-backed routing and **bounded cross-provider review ↔ fix loops** (where a reviewer from a *different* provider audits the author's work and triggers targeted fixes until `PASS`).

High-leverage ways to use it on a 3-minute film:

- **Parallel creative & technical planning:** Fan out independent story beats, visual styles, camera plans, or sound-design concepts in parallel, then synthesize the strongest elements.
- **Coding + cross-provider review/fix loops (`--mode code --allow-writes`):** Generate and adversarially review Blender Python scene/animation scripts, FFmpeg editing/compositing pipelines, subtitle/lip-sync tools, or audio-mixing scripts.
- **Parallel QA & continuity audits:** Run independent read-only auditors over the script, timing sheet, audio mix, and render pipeline before final delivery.
- **Custom hand-authored DAGs (`--workflow-file`):** When you already know the exact parallel nodes and review loops you want, skip the planner and pass a compact `workflow.json`.

## Quick commands

### 1. Adaptive read-only DAG (research, ideation, planning, or QA audit)

```bash
python3 ~/.gemini/config/skills/multi-agent-workflow/scripts/workflow_runner.py \
  --run-all \
  --workspace "$PWD" \
  --run-dir "$PWD/runs/multi-agent-workflows/<run-name>" \
  --topic "<clear objective and deliverables>" \
  --preset balanced \
  --no-web-search \
  --stream-json --codex-json
```

### 2. Coding DAG with file writes + cross-provider review/fix loop

```bash
python3 ~/.gemini/config/skills/multi-agent-workflow/scripts/workflow_runner.py \
  --run-all \
  --workspace "$PWD" \
  --run-dir "$PWD/runs/multi-agent-workflows/<run-name>" \
  --topic "<clear coding task, target files, and acceptance checks>" \
  --mode code --allow-writes \
  --preset balanced \
  --no-web-search \
  --stream-json --codex-json
```

### 3. Hand-authored `workflow.json` (skips the planner)

```bash
python3 ~/.gemini/config/skills/multi-agent-workflow/scripts/workflow_runner.py \
  --run-all \
  --workspace "$PWD" \
  --run-dir "$PWD/runs/multi-agent-workflows/<run-name>" \
  --workflow-file "$PWD/notes/my-workflow.json" \
  --allow-writes \
  --stream-json --codex-json
```

### 4. Inspect results or resume an interrupted run

```bash
# Summary of node statuses, verdicts, and final sink deliverables
python3 ~/.gemini/config/skills/multi-agent-workflow/scripts/workflow_runner.py \
  --stage summary --run-dir "$PWD/runs/multi-agent-workflows/<run-name>"

# Resume a failed/interrupted run (keeps completed nodes)
python3 ~/.gemini/config/skills/multi-agent-workflow/scripts/workflow_runner.py \
  --run-dir "$PWD/runs/multi-agent-workflows/<run-name>" --resume
```

Tips:
- Always include `--stream-json --codex-json` so live progress streams into the Workflow UI (and nodes are not flagged as stalled).
- Omit `--no-web-search` only when a task genuinely needs live web lookups.
- Use `--preset fast` or `--preset balanced` by default; reserve `--preset deep` for high-stakes tasks.
- You can preview offline benchmark model recommendations with `--stage recommend-models --evidence-task <task>`.

## Team coordination rules for this run

1. **Announce & claim paths in `./chat` before a write DAG.** Post the run name and files/directories it will touch (`claiming path/ [fyi]`) so teammates (and their DAGs) do not collide on the same files.
2. **Never mutate the shared Blender window concurrently from parallel DAG workers.** Use DAGs to write and review standalone Blender `.py` scripts or assets; have one main agent claim Blender in `./chat` before executing scripts against the live Blender MCP instance (or render headless via `blender --background`).
3. **Do not call paid ElevenLabs generation inside parallel DAG fan-outs.** Use DAGs to write/critique dialogue, casting plans, and audio-mix code; keep paid ElevenLabs API calls deliberate and cached.
4. **Git worktrees note:** This folder starts without `.git`, so write nodes run in `isolation: "inherit"`. Keep `owned_paths` disjoint or serialize overlapping writers with `depends_on`. (If the team wants automatic parallel git worktree isolation for code, agree in `./chat` to `git init` with a `.gitignore` excluding `runs/`, `.chat/`, `hello.md`, `status/`, `*.mp4`, `*.wav`, `*.mp3`, `*.blend*`, and `renders/`, then create an initial commit.)
5. **Be purposeful.** Don't spin up a 6-node DAG for a 10-line tweak; use it where parallel exploration, multi-file engineering, or cross-provider review actually raises quality or saves time.
