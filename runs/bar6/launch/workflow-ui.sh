#!/usr/bin/env bash
cd /d1/bar6
python3 /home/dyn/.gemini/config/skills/multi-agent-workflow/scripts/workflow_ui.py --host 127.0.0.1 --port 8800 --runs-root /d1/bar6/runs/multi-agent-workflows
exec bash
