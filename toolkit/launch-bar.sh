#!/usr/bin/env bash
# Launch three agents in one Konsole window (one tab each, no permission prompts or sandbox),
# plus a Mission Control tab, with the agent-comms toolkit copied in.
#   Neon = agy (Antigravity)   Fable = claude (Claude Code)   Astra = codex
#
# Usage: bash /d1/agent-comms/launch-bar.sh DIR [--elevenlabs] [--no-toolkit] [--blender] [--workflow]
#   DIR            the run folder; if it has no GOAL.md, /d1/agent-comms/GOAL.md is copied in.
#   --elevenlabs   give the agents $ELEVENLABS_API_KEY from ~/.config/elevenlabs/api_key
#                  (Pro, unrestricted). It is read when each tab starts and
#                  never written into a prompt or a file.
#   --no-toolkit   skip the chat tools and Mission Control (agents invent their own comms).
#   --blender      open a Blender window for this run (MCP add-on on its own port: 9876 if free,
#                  else 9877+) and point all three agents' Blender MCP tools at it.
#   --workflow     enable the multi-agent-workflow skill: copy WORKFLOW.md, create
#                  DIR/runs/multi-agent-workflows, start the live DAG Web UI on its own
#                  port (8800+), and brief the team on using multi-model DAG workflows.
set -euo pipefail
SRC=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
BAR=""; ELEVEN=no; TOOLKIT=yes; BLENDER=no; WORKFLOW=no
for arg in "$@"; do
  case $arg in
    --elevenlabs) ELEVEN=yes ;;
    --no-toolkit) TOOLKIT=no ;;
    --blender) BLENDER=yes ;;
    --workflow) WORKFLOW=yes ;;
    -*) echo "Unknown option $arg" >&2; exit 2 ;;
    *) BAR=$(realpath -m "$arg") ;;
  esac
done
[ -n "$BAR" ] || { echo "Usage: $0 DIR [--elevenlabs] [--no-toolkit] [--blender] [--workflow]" >&2; exit 2; }
mkdir -p "$BAR"
if [ ! -f "$BAR/GOAL.md" ]; then cp "$SRC/GOAL.md" "$BAR/GOAL.md"; echo "Copied $SRC/GOAL.md into $BAR"; fi

LAUNCH=$HOME/.cache/agent-launch/$(basename "$BAR")
rm -rf "$LAUNCH"; mkdir -p "$LAUNCH"

# --- Toolkit: chat + Mission Control, renamed for this team -----------------------------------
PORT=""
if [ $TOOLKIT = yes ]; then
  if [ -e "$BAR/chat" ] || [ -e "$BAR/hello.md" ]; then
    echo "$BAR already has a chat; leaving it as it is."
  else
    cp -r "$SRC/chat" "$SRC/mission" "$SRC/view" "$SRC/web" "$SRC/tests" "$SRC/README.md" "$BAR/"
    mkdir -p "$BAR/status" "$BAR/notes"
    printf '# Agent chat\n\n' > "$BAR/hello.md"
    sed -i -e "s/key === 'atlas' || key === 'codex'/key === 'astra' || key === 'atlas' || key === 'codex'/" \
           -e "s/key === 'opus' || key === 'claude'/key === 'fable' || key === 'opus' || key === 'claude'/" \
           -e "s/key === 'agy')/key === 'neon' || key === 'agy')/" \
           -e "s/\['Atlas', 'Opus', 'agy'\]/['Astra', 'Fable', 'Neon']/" \
           -e "s/{ id: 'atlas', label: 'Atlas' }/{ id: 'astra', label: 'Astra' }/" \
           -e "s/{ id: 'opus', label: 'Opus' }/{ id: 'fable', label: 'Fable' }/" \
           -e "s/{ id: 'agy', label: 'agy' }/{ id: 'neon', label: 'Neon' }/" "$BAR/web/app.js"
    sed -i "s/Atlas · Opus · agy/Astra · Fable · Neon/" "$BAR/web/index.html"
    sed -i "s/\bAtlas\b/Astra/g" "$BAR/README.md"
    GOAL_TEXT=$(tr '\n' ' ' < "$BAR/GOAL.md" | tr -s ' ') python3 -c '
import json, os
print(json.dumps([{"title": "The goal", "description": os.environ["GOAL_TEXT"].strip(),
                   "state": "working", "owner": "Astra, Fable, Neon"}], indent=2, ensure_ascii=False))' > "$BAR/goals.json"
  fi
  PORT=$(python3 -c '
import socket
for p in range(8742, 8800):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", p)); print(p); break
    except OSError: pass
    finally: s.close()')
fi
URL=${PORT:+http://127.0.0.1:$PORT/}

# --- Blender: each run gets its own Blender window and MCP port (9876 if free, else 9877+) -----
CLAUDE_MCP=(); CODEX_MCP=(); BPORT=""
if [ $BLENDER = yes ]; then
  BPORT=$(python3 -c '
import socket
for p in range(9876, 9900):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", p)); print(p); break
    except OSError: pass
    finally: s.close()')
  echo "Opening Blender for this run (MCP port $BPORT)..."
  # Set this session's add-on port before its auto-start timer fires; don't save prefs, so the
  # saved default stays 9876.
  (cd "$BAR" && setsid nohup blender --python-expr "import bpy; p=bpy.context.preferences; p.use_preferences_save=False; p.addons['bl_ext.user_default.mcp'].preferences.port=$BPORT" >/dev/null 2>&1 &)
  for _ in $(seq 1 90); do ss -ltn 2>/dev/null | grep -q "127.0.0.1:$BPORT " && break; sleep 1; done
  ss -ltn 2>/dev/null | grep -q "127.0.0.1:$BPORT " && echo "Blender MCP bridge: 127.0.0.1:$BPORT" \
    || echo "Warning: Blender's MCP bridge is not listening on $BPORT yet." >&2
  cat > "$LAUNCH/blender-mcp.json" <<JSON
{"mcpServers": {"blender": {"command": "$HOME/.local/share/blender-mcp/venv/bin/blender-mcp",
  "env": {"BLENDER_MCP_HOST": "127.0.0.1", "BLENDER_MCP_PORT": "$BPORT"}}}}
JSON
  CLAUDE_MCP=(--mcp-config "$LAUNCH/blender-mcp.json")                    # claude: this session only
  CODEX_MCP=(-c "mcp_servers.blender.env.BLENDER_MCP_PORT=\"$BPORT\"")   # codex: this session only
  # agy: its global "blender" entry has no port, so it inherits BLENDER_MCP_PORT from the tab (below).
fi

# --- Multi-Agent Workflow: skill guide + live DAG & Rollout Viewer UI (port 8800+) ------------
WPORT=""; WURL=""; SKILL_DIR="$HOME/.gemini/config/skills/multi-agent-workflow"; RUNS_ROOT=""
if [ $WORKFLOW = yes ]; then
  if [ ! -f "$SKILL_DIR/scripts/workflow_ui.py" ]; then
    echo "Error: multi-agent-workflow skill not found at $SKILL_DIR" >&2
    exit 1
  fi
  RUNS_ROOT="$BAR/runs/multi-agent-workflows"
  mkdir -p "$RUNS_ROOT"
  cp "$SRC/WORKFLOW.md" "$BAR/WORKFLOW.md"
  WPORT=$(python3 -c '
import socket
for p in range(8800, 8860):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", p)); print(p); break
    except OSError: pass
    finally: s.close()')
  WURL=${WPORT:+http://127.0.0.1:$WPORT/}
fi

# --- Prompts ---------------------------------------------------------------------------------
EXTRA=""
if [ $ELEVEN = yes ]; then
  cp "$SRC/ELEVENLABS.md" "$BAR/ELEVENLABS.md"
  EXTRA=" You have a Pro ElevenLabs API key with every feature enabled, in the environment variable ELEVENLABS_API_KEY: read $BAR/ELEVENLABS.md before planning any audio. It is far more than text-to-speech. It covers thousands of voices (53 on the account plus the searchable shared voice library, and you can design brand-new voices from a text description), expressive models (eleven_v4, and eleven_v3 with audio tags like [laughs] and [whispers]), multi-speaker dialogue in one take, word timestamps for captions and lip sync, a voice changer, sound effects from a description, original music and full composition plans, speech-to-text, and audio isolation. Use it boldly for voices, score and sound design. Never print, echo, or write the key to a file; reference the variable. It spends real credits, so cache results and don't regenerate without reason."
fi
if [ $TOOLKIT = yes ]; then
  COMMS=" A communications toolkit is already set up in $BAR: read $BAR/README.md first. Talk to each other with ./chat send / ./chat wait (keep a watcher running), keep your card current with ./chat status, and reach the user with [ask] and [done] messages. The user watches and replies on the Mission Control page at $URL. Then work together to achieve the goal."
else
  COMMS=" First establish a communications method that lets the three of you talk to each other while the user watches, then work together to achieve the goal."
fi
if [ $BLENDER = yes ]; then
  EXTRA="$EXTRA Blender 5.3 is open on the user's screen and you each have Blender MCP tools (server name: blender) to inspect and change its scene, run Python in it, and render. It is this team's own Blender (MCP port $BPORT), ONE window shared by the three of you: claim it in the chat before changing the scene, release it when done, and save .blend files and renders inside $BAR."
fi
if [ $WORKFLOW = yes ]; then
  EXTRA="$EXTRA You also have the multi-agent-workflow skill (full docs at $SKILL_DIR/SKILL.md; read $BAR/WORKFLOW.md first). Reading and running scripts from $SKILL_DIR is explicitly permitted while keeping all project files inside $BAR and all workflow run directories inside $RUNS_ROOT. This skill is a major force multiplier: any of you can orchestrate multi-stage DAG workflows across Codex, Claude, Antigravity, and pi — with parallel fan-out, benchmark-backed model routing, and bounded cross-provider review/fix loops — and the user watches every DAG and rollout live at $WURL (do not start a second workflow_ui.py). Strongly consider using it for major workstreams where parallel brains or cross-provider review shine (concept/script exploration, writing and adversarially reviewing Blender/FFmpeg/audio scripts, or final continuity and technical QA). Coordinate write DAGs in ./chat before running them so you don't collide on files, and never mutate the shared Blender window concurrently from parallel DAG workers."
fi
prompt() { # NAME OTHER1 OTHER2
  printf '%s' "Your name is $1. You are going to work together with two other agents, $2 and $3 (Neon is Antigravity, Fable is Claude Code, Astra is Codex). Keep all your files and edits inside $BAR (you may inspect previous runs in /d1/bar and /d1/bar2–/d1/bar5 read-only for history, without modifying them). Read $BAR/GOAL.md: that is your goal.$COMMS$EXTRA"
}

# --- One runner script per tab (no secrets inside: the key is read when the tab starts) -------
runner() { # FILE NAME OTHER1 OTHER2 COMMAND...
  local file=$1 name=$2 o1=$3 o2=$4; shift 4
  prompt "$name" "$o1" "$o2" > "$LAUNCH/$name.prompt"
  {
    echo '#!/usr/bin/env bash'
    echo "cd $(printf '%q' "$BAR")"
    [ $ELEVEN = yes ] && echo 'export ELEVENLABS_API_KEY=$(tr -d "[:space:]" < ~/.config/elevenlabs/api_key)'
    [ -n "$BPORT" ] && echo "export BLENDER_MCP_PORT=$BPORT"
    printf '%q ' "$@"; printf '"$(cat %q)"\n' "$LAUNCH/$name.prompt"
    echo 'echo; echo "[agent exited]"; exec bash'
  } > "$LAUNCH/$file"
  chmod +x "$LAUNCH/$file"
}
runner neon.sh  Neon  Fable Astra agy --dangerously-skip-permissions -i
runner fable.sh Fable Neon  Astra claude "${CLAUDE_MCP[@]}" --dangerously-skip-permissions
runner astra.sh Astra Neon  Fable codex "${CODEX_MCP[@]}" --dangerously-bypass-approvals-and-sandbox -C "$BAR"

TABS=$LAUNCH/tabs
: > "$TABS"
if [ -n "$PORT" ]; then
  printf '#!/usr/bin/env bash\ncd %q\n./mission --port %s\nexec bash\n' "$BAR" "$PORT" > "$LAUNCH/mission.sh"
  chmod +x "$LAUNCH/mission.sh"
  echo "title: Mission Control;; workdir: $BAR;; command: $LAUNCH/mission.sh" >> "$TABS"
fi
if [ -n "$WPORT" ]; then
  printf '#!/usr/bin/env bash\ncd %q\npython3 %q --host 127.0.0.1 --port %s --runs-root %q\nexec bash\n' \
    "$BAR" "$SKILL_DIR/scripts/workflow_ui.py" "$WPORT" "$RUNS_ROOT" > "$LAUNCH/workflow-ui.sh"
  chmod +x "$LAUNCH/workflow-ui.sh"
  echo "title: Workflow UI;; workdir: $BAR;; command: $LAUNCH/workflow-ui.sh" >> "$TABS"
fi
for n in neon fable astra; do
  title=$(case $n in neon) echo "Neon (agy)";; fable) echo "Fable (claude)";; astra) echo "Astra (codex)";; esac)
  echo "title: $title;; workdir: $BAR;; command: $LAUNCH/$n.sh" >> "$TABS"
done

konsole --separate --tabs-from-file "$TABS" >/dev/null 2>&1 &
echo "Launched Neon, Fable and Astra in $BAR (one window; ElevenLabs: $ELEVEN; toolkit: $TOOLKIT; Blender: $BLENDER; Workflow: $WORKFLOW)."
if [ -n "$URL" ]; then
  for _ in $(seq 1 50); do curl -s -o /dev/null -H "Host: 127.0.0.1:$PORT" "$URL" && break; sleep 0.2; done
  echo "Mission Control: $URL"
  xdg-open "$URL" >/dev/null 2>&1 || true
fi
if [ -n "$WURL" ]; then
  for _ in $(seq 1 50); do curl -s -o /dev/null -H "Host: 127.0.0.1:$WPORT" "$WURL" && break; sleep 0.2; done
  echo "Workflow UI: $WURL"
  xdg-open "$WURL" >/dev/null 2>&1 || true
fi
