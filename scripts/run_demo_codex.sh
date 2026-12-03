#!/usr/bin/env bash
# The same demo request as scripts/run_demo.sh, run by OpenAI Codex (GPT) instead of Claude Code, on a fresh copy
# of the workspace (same transcript, same automatic alignment). Only the lecture-study MCP server is configured,
# its tools are approved in advance (as --allowedTools does for Claude), web search and the built-in apps are off
# (the first run, with only web_search disabled, still searched the web through the built-in `codex_apps` server
# and read MIT's official transcript, the source of the gold captions), and the sandbox is
# read-only with no approvals, so shell commands are refused and files change only through the MCP tools.
#   mkdir -p data/work/demo/lec01_codex && cp data/work/demo/lec01/transcript.json data/work/demo/lec01_codex/
#   python -m lsa.cli prepare --audio ... --slides ... --workdir data/work/demo/lec01_codex   (reuses the transcript)
#   CODEX=path/to/codex bash scripts/run_demo_codex.sh
set -euo pipefail
WD=${1:-data/work/demo/lec01_codex}
FROM=${2:-6}
TO=${3:-13}
CODEX=${CODEX:-codex}
MODEL=${MODEL:-gpt-6.2-sol}
S=mcp_servers.lecture_study
"$CODEX" exec --ignore-user-config --skip-git-repo-check -m "$MODEL" -c model_reasoning_effort='"high"' \
  -s read-only -c approval_policy='"never"' -c web_search='"disabled"'   --disable apps --disable plugins --disable remote_plugin --disable browser_use --disable browser_use_external   --disable in_app_browser --disable computer_use --disable image_generation \
  -c "$S.command=\".venv/Scripts/python.exe\"" \
  -c "$S.args=[\"-m\",\"lsa.mcp_server\"]" \
  -c "$S.startup_timeout_sec=60" \
  -c "$S.tool_timeout_sec=300" \
  -c "$S.default_tools_approval_mode=\"approve\"" \
  --json -o "${WD}/agent_last_message.md" \
  "${WD} 강의(MIT OCW 6.0001 1강, 영어 강의)를 열고 ${FROM}번부터 ${TO}번 구간까지 한국어 공부 노트를 만들어 줘.
구간마다 슬라이드가 맞게 정렬됐는지 확인하고, 뜻에 중요한데 불확실한 말은 다시 들어 본 뒤 정해.
저장할 때 경고가 나오면 고쳐. 끝나면 export_notes로 노트를 내보내고, 한 일(다시 듣기, 슬라이드 수정, 남은 경고,
사람이 직접 들어야 할 곳과 그 시각)을 짧게 보고해 줘." < /dev/null > "${WD}/agent.jsonl"
