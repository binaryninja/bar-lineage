#!/usr/bin/env bash
cd /d1/bar4
export ELEVENLABS_API_KEY=$(tr -d "[:space:]" < ~/.config/elevenlabs/api_key)
export BLENDER_MCP_PORT=9878
codex -c mcp_servers.blender.env.BLENDER_MCP_PORT=\"9878\" --dangerously-bypass-approvals-and-sandbox -C /d1/bar4 "$(cat /home/dyn/.cache/agent-launch/bar4/Astra.prompt)"
echo; echo "[agent exited]"; exec bash
