# 평가 데이터와 정답

공개 강의 실험에는 MIT OpenCourseWare의 강의 영상·슬라이드 PDF·사람이 작성한 시각별 자막(VTT)을 사용했습니다. 실제 수업 평가는 강의 자료를 공개하지 않고 [실험 결과](results/real_lecture.md)와 [평가 계획](eval_protocol_real.md)을 남겼습니다. 실제 수업 녹음은 수업에서 허용된 범위에서 개인 학습용으로 했습니다. 녹음, 전사본, 강의자료는 공개하지 않고, 어느 수업인지 알 수 있는 정보도 가렸습니다.

## 공개 강의

| 강의 | 길이 | 슬라이드 | 자막 단어 수 | 강의자 |
| --- | --- | --- | --- | --- |
| 1강 · What is Computation? | 42:57 | 35장 | 6,319 | Ana Bell |
| 6강 · Recursion and Dictionaries | 48:13 | 58장 | 8,913 | Eric Grimson |
| 10강 · Understanding Program Efficiency, Part 1 | 51:25 | 39장 | 9,458 | Eric Grimson |
| **합계** | **약 142분** | **132장** | **24,690** | |

서로 다른 강의자가 다룬 개론, 자료구조, 복잡도 분석을 비교할 수 있도록 세 강의를 골랐습니다. 원자료는 Git에 포함하지 않습니다. 저장소 루트에서 `python scripts/fetch_ocw.py`로 받을 수 있습니다(약 340MB). [MIT OCW 강의 자료](https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

## 전사 평가에 쓴 정답

사람이 만든 자막에서 시작 부분의 라이선스 안내와 화자 이름을 제거했습니다. [정답 생성 스크립트](../scripts/build_reference.py)

## 슬라이드 정렬에 쓴 정답

[정렬 라벨](../data/gold/ocw-6.0001)은 슬라이드가 바뀌는 순간의 발언을 저장합니다. 채점 코드는 그 발언을 자막에서 찾아 시각으로 변환합니다. 강의자가 이전 슬라이드로 돌아가는 경우도 별도 구간으로 기록했습니다.

1. Claude가 자막과 슬라이드 텍스트를 대조해서 경계 118개의 초안을 만들었습니다.
2. 영상의 슬라이드 화면과 PDF 이미지를 1초 간격으로 비교했습니다. 10강에서 이전 슬라이드로 돌아간 35초 구간의 라벨을 고친 뒤, 슬라이드가 보인 1,105개 프레임이 라벨과 일치했습니다. 이 프레임이 확인한 범위는 전체 118개 구간 중 44개입니다. [영상 검증 결과](review/visual_check.md)
3. 카메라 화면만 나오는 나머지 74개 구간은 [초안 검수표](review/alignment_review.md)의 시각 링크로 확인할 수 있습니다.

## PDF에서 추출한 글자 정리

일부 PDF에서 결합 글자가 잘못 추출되어 `dictionaries`가 `dicSonaries`처럼 나왔습니다. 슬라이드 묶음 안에서 반복되는 글자 치환과 단어 빈도를 이용해 세 강의에서 95종, 약 160곳을 복원했습니다. 코드 식별자와 `1st` 같은 서수는 그대로 두었습니다. [텍스트 추출 코드](../lsa/slides.py) · [테스트](../tests/test_slides.py)
