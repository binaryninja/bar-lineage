#!/usr/bin/env bash
cd /d1/bar3
export ELEVENLABS_API_KEY=$(tr -d "[:space:]" < ~/.config/elevenlabs/api_key)
claude --mcp-config /home/dyn/.cache/agent-launch/bar3/blender-mcp.json --dangerously-skip-permissions "$(cat /home/dyn/.cache/agent-launch/bar3/Fable.prompt)"
echo; echo "[agent exited]"; exec bash
