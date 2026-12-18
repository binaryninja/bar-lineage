#!/usr/bin/env bash
cd /d1/bar5
export ELEVENLABS_API_KEY=$(tr -d "[:space:]" < ~/.config/elevenlabs/api_key)
export BLENDER_MCP_PORT=9877
codex -c mcp_servers.blender.env.BLENDER_MCP_PORT=\"9877\" --dangerously-bypass-approvals-and-sandbox -C /d1/bar5 "$(cat /home/dyn/.cache/agent-launch/bar5/Astra.prompt)"
echo; echo "[agent exited]"; exec bash
