# Lecture Study Agent

영어로 진행되는 전공 수업을 녹음해 공부할 때, **전사본의 전문용어 오류를 강의자료로 바로잡을 수 있는가**를
실제 수업 녹음으로 측정한 프로젝트. 슬라이드 정렬, 로컬 LLM 교정, 근거를 더 찾는 에이전트를 만들고,
결과를 보기 전에 평가 계획을 등록한 뒤 사람이 직접 들은 정답으로 채점했다.

- 왜 만들었나: [docs/motivation.md](docs/motivation.md) — 한 학기 동안 클로바노트 전사본으로 공부하며 겪은 문제("칸볼루션" 같은 음차, 진도 오판, 그럴듯한 오류)
- 설계를 바꾼 지점과 근거: [docs/decisions.md](docs/decisions.md)

## 결과 요약

**실제 수업 휴대폰 녹음** (72분 중 무작위 6개 클립 12.9분, 사람이 듣고 만든 정답 용어 139개, [계획](docs/eval_protocol_real.md) · [결과](docs/results/real_lecture.md))

| 조건 | 용어 재현율 | 문장 전체 WER |
|---|---|---|
| 클로바노트 (원래 쓰던 방식) | 33.8% | 50.2% |
| + 로컬 LLM 교정, 슬라이드 없음 | 39.6% | 48.4% |
| + 로컬 LLM 교정, 정렬된 슬라이드 | 40.3% | 48.5% |
| + 에이전트 (슬라이드 재검색) | 38.1% | 49.4% |
| **Whisper large-v3 (로컬)** | **84.2%** | **16.3%** |
| Whisper large-v3 + 슬라이드 용어 힌트 | 81.3% | 28.0% |

1. **주 가설(교정할 때 슬라이드를 주면 용어 오류가 더 줄어든다)은 확인되지 않았다.** McNemar p = 1.0 (결과가 갈린 용어 6 대 7). 과잉 교정만 9 → 6으로 줄었다.
2. **교정의 천장이 낮은 이유**: 클로바노트 용어 오류의 57%가 아예 빠진 말이라 텍스트 교정으로는 되살릴 수 없다.
3. **가장 큰 개선은 STT 선택이었다.** 같은 녹음을 로컬 Whisper로 받아 적으면 용어 재현율이 34% → 84%.
4. **슬라이드 용어 힌트는 두 환경 모두에서 해로웠다.** 깨끗한 OCW 음성에서는 문장이 빠지고(D1), 휴대폰 녹음에서는 없는 문장을 지어냈다(삽입 61 → 150).
5. **에이전트는 1회 교정보다 낫지 않아 기본 경로에서 뺐다.** [실행 기록 예시](docs/results/agent_trace_example.md)
6. **사람도 소리만으로는 정할 수 없는 구간이 있었다.** 정답 작성자가 수식 기호(θ, φ)를 강의 문맥으로만 판단할 수 있었고, 그 자리는 어떤 조건도 맞히지 못했다.
   그래서 다음 에이전트의 역할은 몰래 고치기가 아니라 **애매한 구간을 표시하고 근거와 함께 사람에게 넘기는 검수 보조**로 정했다 ([D3](docs/decisions.md)).
7. 수정 하나하나의 정밀도는 88~100%였고, 코드 안전장치는 막은 21건 중 10건이 맞는 교정이어서 이번 표본에서는 너무 엄격했다 ([판정](docs/results/edit_judgment.md)).

**공개 강의 MIT OCW 6.0001** (재현 가능한 벤치마크, 3개 강의 142분)
- 슬라이드 정렬: 단조 경로(DP)로 76.5%, 앞뒤 1장 허용 97.5% ([결과](docs/results/align.md)). 정답 라벨은 영상 프레임 1,105개와 대조해 검증 ([데이터](docs/data.md))
- STT 기준선과 힌트 실험: [결과](docs/results/stt.md)

## AI를 어디에 넣었고, 어떻게 통제했나

| 단계 | 결정 | 근거 |
|---|---|---|
| STT | 로컬 Whisper large-v3, 힌트 없음 | D1, D3: 힌트는 두 환경 모두에서 해로움. 녹음이 PC 밖으로 나가지 않음 |
| 슬라이드 정렬 | TF-IDF 검색 + 단조 경로 DP (LLM 아님) | 결정적이고 측정 가능. 교차검증으로 튜닝해도 기본값보다 낫지 않음 |
| 용어 교정 | 로컬 LLM(qwen3:8b)이 **수정 목록**만 내고, **코드로 된 안전장치**가 거른다 | 개발 회차에서 LLM이 군말 삭제, 원문에 없는 수정, 엉뚱한 단어 교체를 함 → 원문에 있는가, 단어를 지우기만 하는가, 소리가 비슷한가, 슬라이드에 근거가 있는가를 코드로 검사 |
| 에이전트 | 행동을 "슬라이드 재검색 / `[불확실]` 보류" 두 가지로 제한, 모든 판단을 기록 | 효과가 없어서(D3) 기본 경로에서 제외 |
| 데이터 | 실제 수업 녹음·전사본·강의자료는 저장소에 올리지 않고 로컬에서만 처리 | `.gitignore`, 공개는 집계 수치와 용어 단위 예시만 |

## 평가를 믿을 수 있게 한 장치

- **사전 등록**: 질문, 조건, 표본 추출(시드 고정), 지표, 통계 검정을 결과를 보기 전에 커밋했다. 이후 바꾼 것은 모두 [변경 기록](docs/eval_protocol_real.md#변경-기록)에 남겼다.
- **개발과 평가 분리**: 교정 프롬프트와 안전장치는 다른 회차(11/3) 전사본으로만 다듬고, 코드를 커밋해 고정한 뒤 평가 클립에 한 번 돌렸다.
- **정답이 슬라이드 쪽으로 기울지 않게**: 정답 작성 시 슬라이드를 보고 안 들린 말을 채우지 않았고, 용어 정답은 슬라이드를 보지 않는 규칙으로 뽑았다.
- **알려진 편향을 숨기지 않음**: clip2~6 정답은 Whisper 초안을 사람이 다시 들으며 고친 것(단어 14% 수정)이라 Whisper 수치가 유리할 수 있다.
  정답 작성자가 문맥으로 정한 자리는 주 결과에서 빼고 [민감도 분석](docs/results/real_lecture.context.md)으로 따로 계산했다(결론 동일).

## 개발 방식: Claude Code와의 역할 분담

이 저장소의 코드와 실험 실행은 Claude Code와 함께 했다. 커밋에 `Co-Authored-By: Claude`가 붙어 있다.
- **사람이 한 일**: 문제 정의(한 학기 실사용 경험), "깨끗한 OCW 결과가 실제 휴대폰 녹음에도 맞는가"라는 문제 제기, 통계 검정으로 가자는 결정,
  외부 LLM 대신 로컬 LLM을 쓰는 결정(수업 자료를 밖으로 보내지 않기 위해), 에이전트 행동 범위 결정, **정답 작성(녹음을 직접 듣고 받아 적기)과 검수**.
- **Claude Code가 한 일**: 구현, 실험 실행, 결과 정리, 평가 설계 초안.
- 검증은 사람이 만든 정답과 사전 등록한 통계 검정으로 했다. AI가 낸 수치를 그대로 쓰지 않았다.

## 실행

```bash
python -m venv --system-site-packages .venv   # GPU용 PyTorch를 이미 설치한 경우
.venv/Scripts/python -m pip install -r requirements.txt -e .
python -m pytest

# 공개 벤치마크 (MIT OCW 6.0001)
python scripts/fetch_ocw.py --lectures 1 6 10      # 원자료 내려받기 (약 340MB)
python scripts/build_reference.py                  # 정답 전사와 슬라이드 텍스트
python scripts/visual_check.py                     # 영상 프레임으로 정렬 라벨 검증
python scripts/run_stt.py && python scripts/eval_stt.py
python scripts/eval_align.py

# 실제 수업 녹음 (자료는 각자 준비, 로컬 Ollama + qwen3:8b 필요)
python scripts/make_real_worksheet.py --audio REC.m4a --clova CLOVA.txt --slides A.pdf B.pdf --out data/private/x
python scripts/run_real_corrections.py --dir data/private/x --clova CLOVA.txt --slides A.pdf B.pdf
python scripts/build_term_gold.py --dir data/private/x
python scripts/eval_real.py --dir data/private/x --slides A.pdf B.pdf
```
