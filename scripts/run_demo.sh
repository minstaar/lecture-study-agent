#!/usr/bin/env bash
# Public demo: a fresh Claude Code agent studies part of MIT OCW 6.0001 lecture 1 using only this project's MCP
# tools. The server writes every tool call to <workdir>/trace.jsonl; the agent's own messages go to agent.jsonl.
#   python -m lsa.cli prepare --audio data/raw/ocw-6.0001/lec01/video.mp4 \
#       --slides data/raw/ocw-6.0001/lec01/slides.pdf --workdir data/work/demo/lec01
#   bash scripts/run_demo.sh
set -euo pipefail
WD=${1:-data/work/demo/lec01}
FROM=${2:-6}
TO=${3:-13}
# Started from inside another Claude Code session, the inherited CLAUDE_* variables make the child use the
# parent's host auth and fail ("Not logged in"); drop them.
for v in $(env | grep -o -E "^(CLAUDE[A-Z_]*|ANTHROPIC_BASE_URL)="); do unset "${v%=}"; done
claude -p "${WD} 강의(MIT OCW 6.0001 1강, 영어 강의)를 열고 ${FROM}번부터 ${TO}번 구간까지 한국어 공부 노트를 만들어 줘.
구간마다 슬라이드가 맞게 정렬됐는지 확인하고, 뜻에 중요한데 불확실한 말은 다시 들어 본 뒤 정해.
저장할 때 경고가 나오면 고쳐. 끝나면 export_notes로 노트를 내보내고, 한 일(다시 듣기, 슬라이드 수정, 남은 경고,
사람이 직접 들어야 할 곳과 그 시각)을 짧게 보고해 줘." \
  --mcp-config .mcp.json --strict-mcp-config \
  --allowedTools "mcp__lecture-study__*" \
  --output-format stream-json --verbose < /dev/null > "${WD}/agent.jsonl"
