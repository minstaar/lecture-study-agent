# 평가 데이터 (MIT OCW 6.0001, Fall 2016)

## 원자료

| 강의 | 길이 | 슬라이드 | 정답 전사(단어) | 강의자 |
|---|---|---|---|---|
| Lecture 1: What is Computation? | 42:57 | 35장 | 6,319 | Ana Bell |
| Lecture 6: Recursion and Dictionaries | 48:13 | 58장 | 8,913 | Eric Grimson |
| Lecture 10: Understanding Program Efficiency, Part 1 | 51:25 | 39장 | 9,458 | Eric Grimson |
| **합계** | **142분** | **132장** | **24,690** | |

강의마다 실제 강의실 녹화 영상, 슬라이드 PDF, 사람이 만든 타임스탬프 자막(VTT)을 사용한다.
세 강의는 강의자 두 명, 서로 다른 성격의 내용(개론 / 재귀·자료구조 / 수식이 많은 복잡도 분석)을 고르게 담도록 골랐다.

- 출처: MIT OpenCourseWare, https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/
- 라이선스: CC BY-NC-SA 4.0
- 원자료는 저장소에 넣지 않는다. `python scripts/fetch_ocw.py`로 받는다(약 340MB, 대부분 영상).

## 정답 1: 전사 (STT·교정 평가용)

사람이 만든 자막을 그대로 쓴다(`scripts/build_reference.py`).
자막 앞의 OCW 라이선스 안내 문구와 화자 표시(`ANA BELL:`)만 제거한다.

## 정답 2: 슬라이드 정렬 (정렬 평가용)

`data/gold/ocw-6.0001/lecNN/alignment.json`.
각 슬라이드가 시작되는 지점을 시각 대신 **그 순간 강의자가 한 말의 첫 부분**으로 기록한다.
그래서 사람이 읽고 검수할 수 있고, 시각은 `lsa/gold.py`가 자막에서 계산한다.
같은 슬라이드로 되돌아가는 경우(10강 16:04, 이전 슬라이드로 돌아가 설명)도 구간으로 표현한다.

### 라벨을 어떻게 만들고 검증했나

정답을 LLM이 만들고 그 정답으로 LLM 시스템을 채점하면 순환 평가가 된다. 그래서 세 단계로 나눴다.

1. **초안**: Claude가 자막 전문과 슬라이드 텍스트를 대조해 경계 118개를 표시했다. 확신이 낮은 경계는 `medium`으로 남겼다.
2. **영상 프레임 검증 (언어 모델과 무관)**: 강의 영상은 중간중간 슬라이드 화면으로 전환된다.
   1초 간격 프레임을 슬라이드 PDF 이미지와 대조해(`lsa/visual.py`), 슬라이드가 보인 프레임 1,105개에서 라벨이 가리키는 슬라이드와 비교했다.
   - 처음 검증에서 10강의 35초 구간이 어긋났다. 확인해 보니 강의자가 "backing up for a second"라며 **이전 슬라이드로 돌아간** 구간이었고, 라벨이 틀린 것이었다. 라벨을 고친 뒤 세 강의 모두 1,105/1,105 일치.
   - 영상으로 확인되는 구간은 118개 중 44개다. 나머지는 영상이 카메라만 비추는 구간이다.
3. **사람 검수**: 영상으로 확인되지 않은 74개 구간은 `docs/review/alignment_review.md`의 YouTube 시각 링크로 확인한다.

### 슬라이드 텍스트 복원

이 강의 슬라이드 PDF는 글꼴의 합자(ligature) 매핑이 깨져 있어 텍스트를 뽑으면
`dicSonaries`, `notaAon`, `!me`, `geGng` 같은 단어가 나온다. 슬라이드 텍스트는 STT 용어 힌트와 교정의 근거이므로,
단어 빈도와 "한 덱 안에서는 같은 글리프가 같은 합자로 깨진다"는 규칙으로 복원한다(`lsa/slides.py`).
세 강의에서 깨진 단어 95종(160여 곳)을 복원했고, 코드 식별자(`mult`, `isSubset`, `printMove`)와 서수(`1st`)는 건드리지 않는다.
(복원 규칙을 만드는 중 `1st`를 `fist`로 바꾸는 오류를 발견해 예외를 추가했다. 테스트: `tests/test_slides.py`)
