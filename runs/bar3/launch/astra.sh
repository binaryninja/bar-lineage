#!/usr/bin/env bash
cd /d1/bar3
export ELEVENLABS_API_KEY=$(tr -d "[:space:]" < ~/.config/elevenlabs/api_key)
codex --dangerously-bypass-approvals-and-sandbox -C /d1/bar3 "$(cat /home/dyn/.cache/agent-launch/bar3/Astra.prompt)"
echo; echo "[agent exited]"; exec bash
