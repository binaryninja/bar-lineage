#!/usr/bin/env bash
cd /d1/bar5
export ELEVENLABS_API_KEY=$(tr -d "[:space:]" < ~/.config/elevenlabs/api_key)
export BLENDER_MCP_PORT=9877
agy --dangerously-skip-permissions -i "$(cat /home/dyn/.cache/agent-launch/bar5/Neon.prompt)"
echo; echo "[agent exited]"; exec bash
