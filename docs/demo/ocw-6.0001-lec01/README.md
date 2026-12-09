# 공개 데모 · MIT 강의로 만든 한국어 노트

MIT OCW 6.0001의 영어 강의 *What is Computation?* 중 05:18–21:47을 대상으로, Claude Code와 Codex에서 각각 한국어 노트를 만들었습니다. 두 실행은 같은 전사와 자동 정렬에서 시작했습니다.

[**강의 영상 · 05:18부터**](https://www.youtube.com/watch?v=nykOeWgQcHM&t=318s) · [**강의 슬라이드 PDF · 8쪽부터**](https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/e921a690079369751bcce3e34da6c6ee_MIT6_0001F16_Lec1.pdf#page=8)

| | 완성 노트 | 서버의 도구 호출 기록 | 에이전트 메시지 |
| --- | --- | --- | --- |
| Claude Code | [노트](study_notes.md) | [44회](trace.jsonl) | [메시지](agent_messages.md) |
| Codex | [노트](codex/study_notes.md) | [76회](codex/trace.jsonl) | [메시지](codex/agent_messages.md) |

노트의 `근거`에는 전사에서 가져온 인용문이 들어갑니다. `{결정|원문: 들린 말}`은 문맥으로 해석한 부분, `[보충: …]`은 에이전트가 덧붙인 설명입니다. 각 구간 아래에서 원래 Whisper 전사도 펼쳐 볼 수 있습니다.

## 슬라이드 정렬 결과

약 20초씩 나눈 45개 조각의 슬라이드 번호를 [기준 라벨](../../data.md#슬라이드-정렬에-쓴-정답)과 비교했습니다. 기준 라벨은 Claude가 자막과 슬라이드를 대조해 만든 초안을 영상 프레임과 대조해 확인한 것입니다. 화면에 슬라이드가 보인 15개 조각은 영상으로 확인됐고, 카메라만 비친 30개 조각은 초안 라벨 그대로입니다. 두 에이전트는 평가용 라벨을 받지 않았습니다.

| | 올바른 슬라이드에 연결된 조각 (45개) | 그중 영상으로 확인한 조각 (15개) |
| --- | --- | --- |
| 자동 정렬 | 32/45 (71.1%) | 6/15 |
| Claude Code 수정 후 | **43/45 (95.6%)** | **14/15** |
| Codex 수정 후 | **43/45 (95.6%)** | **14/15** |

두 실행 모두 11개 조각의 정렬을 바로잡았고(그중 8개는 영상으로 확인한 조각), 맞던 조각을 틀리게 바꾸지 않았습니다(McNemar 정확 검정, p < 0.001). 예를 들어 06:53부터 교수님이 컴퓨터가 하는 일을 설명하기 시작하는 지점에서 구간을 나눴습니다.

<a id="같은-요청을-gptcodex로-모델-비교"></a>

## Claude Code와 Codex 비교

Claude Code는 `claude-fable-5-2`, Codex는 `gpt-6.2-sol`(reasoning high)을 사용했습니다. 강의 한 편에서 각 모델을 한 번씩 실행한 결과입니다.

| 항목 | Claude Code | Codex |
| --- | --- | --- |
| 구간을 나눈 시각 | 06:53, 12:30, 19:52, 20:28 | 06:53, 12:41, 19:52, 20:28 |
| 다시 듣기 | 7회 | 15회 |
| 문장 수 / 평균 길이 | 118개 / 48자 | 66개 / 53자 |
| 원문이 근거로 인용된 비율 | 91% | 94% |
| 문맥 판단 / 보충 설명 | 2개 / 22개 | 12개 / 4개 |
| 구간별 첫 저장 → 마지막 저장 경고 합계 | 6 → 0 | 8 → 0 |
| 첫 MCP 호출부터 마지막 호출까지 | 4.2분 | 5.5분 |

슬라이드 정렬 점수는 같았고, 나눈 시각은 한 곳에서 11초 차이가 났습니다. Codex는 더 많이 다시 들었고 문맥으로 판단한 말도 더 많이 표시했습니다. Claude Code는 문장을 더 잘게 나누고 보충 설명을 더 자주 달았습니다. Claude Code는 사람이 직접 들어야 할 시각도 5곳 남겼습니다.

<details>
<summary>실행 조건과 로그</summary>

- 처음 Codex를 실행했을 때 내장 앱 검색을 통해 MIT의 공식 전사를 읽었습니다. 그 전사는 정답에 사용한 자막과 같은 자료여서 해당 실행은 제외했습니다. 내장 앱·브라우저·플러그인을 끈 뒤 실행한 결과가 위 표입니다.
- 비교에 포함한 기록에서 Claude Code는 도구 설명을 불러오는 호출 1회를 사용했습니다. 자료 검색과 노트 작성에는 두 실행 모두 `lecture-study` 도구를 썼습니다. [비교 스크립트](../../../scripts/compare_demo_runs.py)는 외부 도구 호출 횟수를 실행별로 표시합니다.
- Claude Code의 전체 실행 기록에는 46턴, 4.5분, API 요금 환산 2.77달러로 남았습니다. 표의 시간은 서버의 첫 호출과 마지막 호출 사이만 집계했습니다.
- 이 데모의 채점 대상은 슬라이드 정렬입니다. 노트 문장의 정확도는 별도로 판정하지 않았습니다. 원문 인용 비율은 어느 정도의 원문이 인용에 포함됐는지 보여 줍니다. [한국어 실제 수업의 사람 검수](../../decisions.md#실제-수업-검수)는 별도 실험입니다.

</details>

<a id="다시-돌리기"></a>

## 다시 실행하기

[설치](../../../README.md#1-설치)를 마친 뒤 저장소 루트의 Windows Git Bash에서 실행합니다. 두 CLI에 로그인되어 있어야 합니다. 실행마다 새 작업 폴더를 만들고 두 에이전트에 같은 전사를 사용합니다.

```bash
source .venv/Scripts/activate
python scripts/fetch_ocw.py --lectures 1

mkdir -p data/work/demo
run_dir=$(mktemp -d data/work/demo/run-XXXXXX)
claude_dir="$run_dir/claude"
codex_dir="$run_dir/codex"
lecture=data/raw/ocw-6.0001/lec01

python -m lsa.cli prepare --audio "$lecture/video.mp4" --slides "$lecture/slides.pdf" \
  --workdir "$claude_dir" --language en --model large-v3
mkdir -p "$codex_dir"
cp "$claude_dir/transcript.json" "$codex_dir/transcript.json"
python -m lsa.cli prepare --audio "$lecture/video.mp4" --slides "$lecture/slides.pdf" \
  --workdir "$codex_dir" --language en --model large-v3

bash scripts/run_demo.sh "$claude_dir"
bash scripts/run_demo_codex.sh "$codex_dir"
python scripts/compare_demo_runs.py "Claude=$claude_dir" "Codex=$codex_dir"
```

각 실행 폴더의 `study_notes.md`와 `trace.jsonl`에서 결과를 확인할 수 있습니다.

## 출처와 라이선스

Ana Bell, Eric Grimson, John Guttag의 [6.0001 Introduction to Computer Science and Programming in Python, Fall 2016](https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/) 강의 자료를 사용했습니다. 이 폴더의 노트와 공개 기록에는 강의 자료와 같은 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)을 적용했습니다. 강의 중 불린 수강생 이름은 `[수강생 이름]`으로 표시했습니다.
