# Lecture Study Agent

**강의 녹음과 슬라이드를 연결해 원문 인용과 시간 표시가 있는 학습 노트를 만듭니다.** Claude Code나 Codex는 이 프로젝트의 로컬 MCP 서버에 연결해 강의 구간을 읽고 노트를 작성합니다.

영어로 진행되는 전공 수업을 한 학기 동안 음성 기록 앱의 전사본으로 복습했습니다. 전사본에는 *convolution*이 ‘칸볼루션’으로 적히기도 했고, 설명이 어느 슬라이드에 나오는지 찾으려다 녹음을 다시 돌려 듣곤 했습니다. 전사와 슬라이드를 시간순으로 묶고, 노트에서 원래 발언으로 바로 돌아갈 수 있게 만들었습니다. [프로젝트를 시작한 이유](docs/motivation.md)

```text
20:40  기본 연산에는 왼쪽·오른쪽으로 이동하기, {읽기·쓰기|원문: read right} 등이 있다.
근거   “And the six primitives are move left, move right, read right, scan, and do nothing.”
```

MIT 공개 강의 노트의 한 문장을 줄인 예시입니다. 다시 들어도 `read right`로 들리는 곳은 문맥상 `read, write`로 해석하고, 원문을 함께 남겼습니다.

[**완성 노트 보기**](docs/demo/ocw-6.0001-lec01/study_notes.md) · [공개 데모](docs/demo/ocw-6.0001-lec01/README.md) · [빠른 시작](#빠른-시작)

## 빠른 시작

먼저 PC에서 녹음을 전사하고 PDF와 연결합니다. 그다음 Claude Code나 Codex에서 준비된 강의를 열어 공부합니다.

Git과 Python, 로그인한 Claude Code 또는 Codex CLI가 필요합니다. Windows 11과 Python 3.13에서 설치를 확인했습니다.

### 1. 설치

PowerShell에서 실행합니다.

```powershell
git clone --branch v0.1.0 https://github.com/minstaar/lecture-study-agent.git
cd lecture-study-agent
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock -e .
```

`requirements.lock`에는 v0.1.0을 확인한 정확한 버전이 들어 있습니다. 최신 코드를 받으려면 `--branch v0.1.0`을 빼고, 범위로 적은 `requirements.txt`로 설치하세요. 설치가 됐는지는 [2분 샘플](samples/ocw-6.0001-lec01/README.md)로 바로 확인할 수 있습니다.

### 2. 녹음과 PDF 준비하기

파일 탐색기에서 [`scripts/prepare-lecture.cmd`](scripts/prepare-lecture.cmd)를 두 번 클릭하고 녹음 파일 하나와 PDF를 고르세요. **강의 언어는 녹음에서 들리는 언어**입니다. 강의가 한국어이고 PDF가 영어라면 `ko`를 입력합니다. PDF가 여러 개라면 파일명 순으로 읽습니다. `01_강의.pdf`, `02_강의.pdf`처럼 번호를 붙이면 순서를 정할 수 있습니다.

이 단계에서는 녹음을 텍스트로 바꾸고, 각 구간을 해당 슬라이드에 연결합니다. 준비가 끝나면 작업 폴더에 전사(`transcript.json`)와 슬라이드 정보(`lecture.json`)가 저장됩니다. 실행 창에 표시된 작업 폴더를 다음 단계에서 사용합니다.

Whisper는 NVIDIA GPU를 쓸 수 있으면 `large-v3`를, CPU에서는 `large-v3-turbo`를 사용합니다. 실행 창에서 선택된 장치와 작업 폴더를 확인할 수 있습니다. 처음 쓰는 모델은 실행 중에 내려받습니다.

<details>
<summary>경로와 모델을 직접 지정하려면</summary>

```powershell
.\.venv\Scripts\python.exe -m lsa.cli prepare --audio "강의.m4a" --slides "01.pdf" "02.pdf" --workdir data/private/my_lecture --language ko --model large-v3
```

</details>

### 3. Claude Code나 Codex에서 노트 만들기

저장소 폴더에서 `claude` 또는 `codex`를 실행하세요. 프로젝트 설정 승인이 필요하면 [Claude Code 설정](.mcp.json) 또는 [Codex 설정](.codex/config.toml)을 확인한 뒤 허용하세요. 실행 창에서 안내한 작업 폴더를 넣어 다음처럼 요청할 수 있습니다.

> lecture-study 도구로 `data/private/lecture-…` 강의를 열어 줘. 5번 구간의 슬라이드가 맞는지 확인하고, 원문과 시간이 붙은 한국어 노트를 만들어 줘.

노트를 내보내 달라고 하면 작업 폴더에 `study_notes.md`가 저장됩니다. 녹음 전사와 슬라이드 정렬은 PC에서 처리합니다. 에이전트가 읽는 전사와 슬라이드 텍스트는 연결된 모델로 전달됩니다.

## 실험 결과

공개 강의의 슬라이드 정답은 영상 프레임과 대조해 직접 검증했습니다. 실제 수업은 후보의 출처를 가리고 녹음과 슬라이드를 대조했습니다. 실제 수업 녹음은 수업에서 허용된 범위에서 개인 학습용으로 했습니다. 녹음, 전사본, 강의자료는 공개하지 않고, 어느 수업인지 알 수 있는 정보도 가렸습니다.

| 확인한 항목 | 결과 |
| --- | --- |
| 공개 강의의 슬라이드 정렬 | MIT OCW 강의 16분을 나눈 45개 조각에서 **32/45(71.1%) → 43/45(95.6%)**. 11개를 바로잡았고 잘못 바꾼 조각은 0개였습니다. [데모와 실행 기록](docs/demo/ocw-6.0001-lec01/README.md) |
| 실제 수업에서 만든 노트 | 한국어 수업 노트 **31문장 중 30문장**이 강의자의 말과 맞았습니다. 틀린 문장 한 곳에는 문맥으로 해석했다는 표시가 있었습니다. [검수 기록](docs/decisions.md#실제-수업-검수) |
| 실제 수업의 슬라이드 정렬 | 한국어 녹음과 영어 슬라이드를 연결했습니다. 사람이 판정한 13개 구간을 바탕으로 강의 전체의 정확도를 자동 정렬 약 48%, 에이전트 수정 후 약 70%로 추정했습니다. [검수표](docs/results/align_cross.md#사람-검수-블라인드) |
| 실제 수업의 용어 전사 | 휴대폰 녹음 12.9분에서 직접 받아 적은 용어 139개를 기준으로, 용어 재현율이 기존에 쓰던 앱의 전사 33.8%에서 Whisper 84.2%로 올랐습니다. 한국어용 앱으로 영어 수업을 받아 적은 조건입니다. [평가 결과](docs/results/real_lecture.md) |

실제 수업에서는 모델이 만든 기준 답안과 에이전트가 고른 슬라이드가 다른 구간도 따로 검수했습니다. 사람이 판정할 수 있었던 다섯 구간 모두에서 에이전트가 고른 슬라이드는 맞지 않았습니다. 이 검수는 수업 한 편의 작은 표본입니다.

슬라이드에서 용어를 찾아 전사본을 고치는 방법도 시험했습니다. 전사에서 누락된 말을 되살리는 데는 한계가 있었고, 용어 재현율은 Whisper로 전사 모델을 바꿨을 때 가장 크게 올랐습니다. [설계를 바꾼 기록](docs/decisions.md)

마지막으로 같은 공개 강의를 Claude Code와 Codex에서 각각 한 번씩, 같은 전사와 자동 정렬에서 시작해 실행했습니다. 둘 다 **43/45**를 맞혔습니다. 두 실행 모두 네 곳에서 구간을 나눴고, 그중 한 경계는 11초 차이가 났습니다. [두 실행 비교](docs/demo/ocw-6.0001-lec01/README.md#claude-code와-codex-비교)

## 작동 방식

Claude Code나 Codex는 이 저장소의 설정을 읽어 로컬 MCP 서버(`python -m lsa.mcp_server`)를 실행합니다. 앱은 서버에 요청을 보내고, 서버가 돌려준 결과를 표준 입력·출력(`stdio`)으로 받습니다.

예를 들어 에이전트가 `get_section`으로 5번 구간을 요청하면 서버는 작업 폴더에서 그 구간의 전사와 슬라이드 텍스트를 읽어 돌려줍니다. 에이전트가 설명을 작성해 `save_explanation`으로 보내면 서버가 인용이 원문에 있는지 검사하고 경고를 돌려줍니다. 노트 내보내기를 요청하면 `study_notes.md`에 저장합니다. 도구 호출과 슬라이드 수정 이유는 `trace.jsonl`에 남습니다. [서버 코드](lsa/mcp_server.py)

[문서 모아보기](docs/README.md) · [설치와 재현](docs/results/reproduce.md) · [공개 데모 실행법](docs/demo/ocw-6.0001-lec01/README.md#다시-실행하기)

코드와 프로젝트 문서는 [MIT 라이선스](LICENSE)입니다. MIT OpenCourseWare 6.0001에서 가져온 [샘플](samples/ocw-6.0001-lec01/README.md)과 [공개 데모](docs/demo/ocw-6.0001-lec01/README.md) 자료는 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)을 따릅니다.
