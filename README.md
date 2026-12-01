# Lecture Study Agent

강의 녹음과 슬라이드 PDF를 넣으면, **교수님 말씀을 슬라이드별 원문으로 복원**하고
그 위에서 슬라이드 순서대로 공부할 수 있게 해 주는 에이전트.

요약하지 않는다. 전사 오류만 고치고, 복원할 수 없는 곳은 `[불확실]`로 남기며,
교수님 말씀과 AI 보충 설명을 섞지 않는다.

- 왜 만들었고 무엇이 다른가: [docs/motivation.md](docs/motivation.md)
- 평가 데이터 (MIT OCW 6.0001): [docs/data.md](docs/data.md)

> 진행 중인 프로젝트입니다. 파이프라인과 평가 결과는 구현되는 대로 이 문서에 추가합니다.

## 파이프라인 (계획)

```
녹음 ─▶ ① STT (슬라이드 용어 힌트) ─▶ ② 슬라이드 정렬 ─▶ ③ 슬라이드별 교정 ─▶ ④ 검증 ─▶ 교정본
슬라이드 PDF ─┘                                      ▲            │
                                   에이전트: 재전사 / 슬라이드 이미지 확인 ◀┘
교정본 + 슬라이드 ─▶ ⑤ 학습 모드 (슬라이드별 설명 · [보충] 분리 · 퀴즈 · 진도 저장)
```

## 진행 상황

- [x] 평가 데이터: MIT OCW 6.0001 강의 3개(142분, 단어 24,690개)의 사람 자막을 정답 전사로 정리
- [x] 슬라이드 텍스트 추출과 깨진 합자 복원 (95종)
- [x] 슬라이드 정렬 정답 라벨 118구간. 영상 프레임 1,105개와 대조해 100% 일치 확인, 사람 검수 대기
- [x] ① STT 기준선: 12개 조건 측정. **OCW 강의 3개(깨끗한 강의실 마이크 음성)에서 강의 전체 용어 60개를 Whisper 힌트로 줬을 때** WER이 4.7% → 6.3%로 나빠짐 ([설계 결정 D1](docs/decisions.md)). 실제 휴대폰 녹음에서는 아직 확인 전
- [ ] 실제 수업 휴대폰 녹음(비공개, 로컬에서만 처리) 평가: STT 힌트 유무, 슬라이드 기반 교정 유무를 따로 비교
- [ ] ② 정렬, ③ 교정, ④ 검증, 에이전트 루프, ⑤ 학습 모드
- [ ] 평가 결과

설계를 바꾼 지점과 그 근거가 된 실험은 [docs/decisions.md](docs/decisions.md)에 기록한다.

## 실행

```bash
python -m venv --system-site-packages .venv   # GPU용 PyTorch를 이미 설치한 경우
.venv/Scripts/python -m pip install -r requirements.txt -e .
python scripts/fetch_ocw.py --lectures 1 6 10      # 원자료 내려받기 (약 340MB)
python scripts/build_reference.py                  # 정답 전사와 슬라이드 텍스트
python scripts/visual_check.py                     # 영상 프레임으로 정렬 라벨 검증
python scripts/make_review_sheet.py                # 사람 검수표
python scripts/run_stt.py                          # STT 12개 조건 (GPU, 약 30분)
python scripts/eval_stt.py                         # STT 평가 -> docs/results/stt.md
python -m pytest
```
