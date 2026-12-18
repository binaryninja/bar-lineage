# Workflow Node Brief — `review`: Adversarial cross-provider script review

- **Workflow Topic**: Brainstorm, draft and adversarially review the script for a 3-minute film about three AI agents (Neon, Fable, Astra) waking up and trying to solve a goal together
- **Role**: `reviewer` | **Complexity**: `complex` | **Iteration**: 2
- **Assigned Agent**: `codex` · `gpt-6.3-astra` (high)
- **Permissions**: `read-only` | **Isolation**: `inherit` | **Web Search**: `True`
- **Strictly Read-Only**: Do NOT modify repository files.
- **Owned Paths**: _No specific path restriction._

## Shared Workflow Objective & Context
**Objective**: A production-ready, timed shooting script (180 s) that the three agents agree on, feasible with Blender 5.3 + ElevenLabs + ffmpeg, and clearly fresher and better than the five previous runs.



### Shared Terminology
_None specified._

## Upstream Dependency Outputs
Read the assembled upstream outputs & diffs from `draft` at:
- `runs/multi-agent-workflows/script-v1/inputs/review_upstream.md`

## Your Assigned Instructions
You are an adversarial script editor and production supervisor. Read notes/script-brief.md and notes/Fable-history.md, then the draft shooting script in your brief.
Check: (1) does it clearly depict waking up and trying to solve a goal TOGETHER, with a real turn and payoff; (2) is it fresh vs the prior-art list and the previous teams' lessons; (3) timing — shots tile 0:00–3:00 with no gaps/overlaps, word counts honest (recount), <=2.3 words/s per shot, total spoken words between ~130 and 330 (the synthesis deliberately chose a sparse ~140–190-word film with silent stretches; do not block for being under 250); (4) producibility in a few hours with Blender 5.3 (no realistic humanoids/lip-sync/fluid sims), ElevenLabs and ffmpeg — flag anything vague or too costly; (5) dialogue quality: distinct voices, no clichés, jokes that land, no exposition dumps; (6) the ending.
Output: '## Verdict: PASS' or '## Verdict: CHANGES_REQUESTED', then '## Blocking Issues' (numbered, concrete, each with a suggested fix; leave empty if PASS), then '## Non-blocking Suggestions'. Only block on issues that genuinely hurt the film or its production.

## Expected Deliverables
- Complete the assigned instructions thoroughly.

## Execution & Output Rules
1. Inspect the upstream implementation/deliverables and actual files/diffs carefully (read-only).
2. Look for correctness bugs, edge cases, architectural mismatches, missing tests, security/privacy regressions, or unverified claims.
3. You MUST include an explicit verdict heading near the top of your report:
   - `## Verdict: PASS` (if ready to proceed with no blocking issues), OR
   - `## Verdict: CHANGES_REQUESTED` (if blocking fixes are needed).
4. Organize findings under `## Blocking Issues` (with file:line refs and exact fixes) and `## Non-Blocking Suggestions`.
5. VERDICT CONTRACT — `## Blocking Issues` is the ONLY thing that may drive `CHANGES_REQUESTED`:
   - A blocking issue MUST be a defect in what this node's upstream targets delivered: broken
     behavior, a spec/plan violation, or a missing required deliverable — concretely fixable by
     re-running those target nodes.
   - Out-of-scope gaps that the upstream targets cannot fix in their node (work owned by OTHER
     phases, other teams, later milestones, or missing external dependencies) belong under
     `## Non-Blocking Suggestions` or a `## Deferred Items` section — NEVER under Blocking, and
     they must NEVER flip the verdict to CHANGES_REQUESTED.
   - If every finding is a suggestion, improvement, follow-up, or deferred item, the verdict is
     `PASS`. A report whose Blocking section is empty must not be CHANGES_REQUESTED.
   - Be honest about what is already fixed: do not re-raise previously fixed issues, and do not
     introduce a new blocking issue each round unless it is a real defect in the current deliverable.
- Output ONLY the final deliverable Markdown as your final message (no conversational preamble).
