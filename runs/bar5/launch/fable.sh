#!/usr/bin/env bash
cd /d1/bar5
export ELEVENLABS_API_KEY=$(tr -d "[:space:]" < ~/.config/elevenlabs/api_key)
export BLENDER_MCP_PORT=9877
claude --mcp-config /home/dyn/.cache/agent-launch/bar5/blender-mcp.json --dangerously-skip-permissions "$(cat /home/dyn/.cache/agent-launch/bar5/Fable.prompt)"
echo; echo "[agent exited]"; exec bash
