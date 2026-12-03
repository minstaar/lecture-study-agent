# 공개 데모: 에이전트가 MCP 도구만으로 강의 노트를 만든다

강의는 MIT OCW 6.0001 1강 "What is Computation?"(영어, 43분)입니다. 그중 6–13번 구간(05:18–21:47)을 다뤘습니다.

새로 띄운 Claude Code 에이전트가 이 프로젝트의 MCP 도구(`lecture-study`)만 써서 한국어 공부 노트를 만들었습니다.
- 에이전트가 받은 것은 짧은 요청 하나와 서버의 도구 설명뿐입니다. 저장소 파일을 읽거나 고칠 권한은 없었습니다.
- 사람은 중간에 개입하지 않았습니다.

| 파일 | 내용 |
|---|---|
| [study_notes.md](study_notes.md) | 에이전트가 쓴 노트 |
| [trace.jsonl](trace.jsonl) | 서버가 기록한 도구 호출 44번. 인자, 받은 경고, 결과 요약이 들어 있습니다 |
| [agent_messages.md](agent_messages.md) | 에이전트가 호출 사이에 쓴 말과 마지막 보고 |

노트의 표시는 서버의 검사기가 붙인 것입니다.
- 문장마다 `근거`(인용한 원문)가 붙습니다.
- `{결정|원문: 들린 말}`은 문맥으로 정한 말입니다.
- `[보충: …]`은 강의자가 하지 않은 설명입니다.
- 각 구간 아래에 원문 층(고치지 않은 Whisper 전사)이 접혀 있습니다.

## 결과

**슬라이드 정렬 (사람이 검증한 정답과 비교)**

정답은 `data/gold/` 라벨입니다. 사람 자막으로 만들고 영상 프레임과 대조해 검증했습니다. 에이전트는 이 정답을 보지 못했습니다.

| 20초 조각 45개 | 맞음 |
|---|---|
| 자동 정렬 | 32 (71.1%) |
| 에이전트가 고친 뒤 | **43 (95.6%)** |

- 에이전트는 11조각을 고쳤고, 맞던 조각을 틀리게 만든 경우는 없었습니다(McNemar 정확 검정 p < 0.001).
- 고친 방식은 모두 "슬라이드 경계가 구간 중간에 있다"였습니다. 구간 4개를 말이 바뀌는 지점에서 나눴습니다. 예를 들어 "what does a computer do?"는 06:53부터입니다.
- 채점: `python scripts/score_demo_alignment.py`

**에이전트의 행동** (`trace.jsonl`)
- 도구 호출 44번: 구간 읽기 8, 다시 듣기 7, 슬라이드 수정 8, 저장 15, 문장 고치기 3.
- 처음 저장에서 경고 7건을 받아 모두 고쳤습니다. 내용은 원문에 없는 숫자 표기, 끊긴 문장을 끝맺은 것, 결정 표기가 문장과 다른 것이었습니다. 마지막 경고는 0건입니다.
- 사람이 직접 들어야 할 곳을 시각과 함께 5곳 넘겼습니다(`agent_messages.md` 끝).
  - 예: 튜링의 기본 연산은 다시 들어도 "read right"로 들렸습니다. 에이전트는 "read, write"로 정하고, 그것이 결정이라고 표시했습니다.
- 4.5분, 46턴, API 요금 환산 2.77달러.

## 확인하지 않은 것
- **노트 문장이 강의자의 말과 맞는지는 사람이 판정하지 않았습니다.** 문장마다 근거 인용과 원문 층이 있어 읽는 사람이 바로 대조할 수 있습니다.
  같은 도구로 만든 한국어 강의 노트는 사람 판정에서 31문장 중 30개가 맞았습니다([D7](../../decisions.md)).
- **실행은 한 번입니다.** 같은 요청이라도 에이전트가 다르게 할 수 있습니다.
- **이 영어 강의는 소리가 깨끗하고 슬라이드와 말의 언어가 같습니다.**
  - 휴대폰으로 녹음한 한국어 강의(슬라이드는 영어)에서는 같은 일이 훨씬 어려웠습니다.
  - 그 강의를 사람이 판정한 표본에서는 에이전트가 고친 뒤가 약 70%였고, 불일치 구간에서 에이전트가 맞은 적이 없었습니다([align_cross](../../results/align_cross.md)).

## 이 데모로 찾아 고친 것
**나눈 구간의 제목 표시**: 구간을 나눈 뒤 슬라이드가 그대로인 쪽에도 "슬라이드 정렬 수정" 표시가 붙고, 다른 쪽의 이유가 적혀 있었습니다.
이제 자동 정렬과 슬라이드가 다를 때만 붙입니다. 나눈 기록은 모두 노트 끝 표에 남습니다.

## 다시 돌리기
```bash
python scripts/fetch_ocw.py --lectures 1
python -m lsa.cli prepare --audio data/raw/ocw-6.0001/lec01/video.mp4 \
    --slides data/raw/ocw-6.0001/lec01/slides.pdf --workdir data/work/demo/lec01
bash scripts/run_demo.sh                      # Claude Code CLI 로그인 필요
python scripts/score_demo_alignment.py
python scripts/publish_demo.py                # 로컬 경로와 수강생 이름을 지우고 여기로 복사
```

## 출처와 라이선스
- 강의, 슬라이드, 자막: Ana Bell, Eric Grimson, John Guttag. *6.0001 Introduction to Computer Science and Programming in Python*, Fall 2016.
  MIT OpenCourseWare, https://ocw.mit.edu, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- 이 폴더의 노트와 기록은 그 강의에서 나온 2차 저작물이라 같은 CC BY-NC-SA 4.0으로 공개합니다.
- 강의 중 이름이 불린 수강생은 `[수강생 이름]`으로 바꿨습니다.
