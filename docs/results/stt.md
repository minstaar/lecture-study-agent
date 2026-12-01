# STT 기준선: 슬라이드 용어 힌트의 효과

정답: MIT OCW 사람 자막 (3개 강의, 142분). 지표는 `lsa/metrics.py`, 용어 집합은 `lsa/terms.py`.

- **WER**: 전체 단어 오류율
- **TER (Term Error Rate)**: 슬라이드에 나오는 전문용어(일상 영어에서 드문 단어)만 따로 본 오류율
- **비용어 WER**: 용어를 뺀 나머지 단어의 오류율. 힌트가 다른 단어를 망치지 않는지 확인용

## 전체 (3개 강의 합산)

| 모델 | 힌트 | WER | TER | 비용어 WER | 대체/삭제/삽입 | 처리 시간 |
|---|---|---|---|---|---|---|
| large-v3 | none | 4.7% | 2.1% (13/626) | 2.2% | 361/172/618 | 680s |
| large-v3 | slides | 6.3% | 2.7% (17/626) | 3.9% | 388/562/600 | 588s |
| small | none | 5.5% | 3.8% (24/626) | 3.0% | 539/209/603 | 264s |
| small | slides | 10.6% | 7.7% (48/626) | 7.2% | 817/959/850 | 211s |

## 강의별

| 강의 | 모델 | 힌트 | WER | TER | 비용어 WER |
|---|---|---|---|---|---|
| lec01 | large-v3 | none | 7.5% | 2.4% (5/211) | 1.5% |
| lec01 | large-v3 | slides | 9.6% | 0.9% (2/211) | 1.8% |
| lec01 | small | none | 11.1% | 5.7% (12/211) | 2.9% |
| lec01 | small | slides | 14.8% | 6.2% (13/211) | 3.8% |
| lec06 | large-v3 | none | 4.3% | 2.7% (7/264) | 2.5% |
| lec06 | large-v3 | slides | 7.4% | 4.9% (13/264) | 6.8% |
| lec06 | small | none | 4.3% | 4.2% (11/264) | 3.7% |
| lec06 | small | slides | 11.7% | 10.6% (28/264) | 11.0% |
| lec10 | large-v3 | none | 3.0% | 0.7% (1/151) | 2.3% |
| lec10 | large-v3 | slides | 3.0% | 1.3% (2/151) | 2.5% |
| lec10 | small | none | 2.8% | 0.7% (1/151) | 2.4% |
| lec10 | small | slides | 6.8% | 4.6% (7/151) | 5.8% |

## 자주 틀린 용어: large-v3, 힌트 none

| 정답 | STT 결과 | 횟수 |
|---|---|---|
| ana | anna | 9 |
| psets | so | 1 |
| calculations | and | 1 |
| wookie | so | 1 |
| nested | tested | 1 |

## 자주 틀린 용어: large-v3, 힌트 slides

| 정답 | STT 결과 | 횟수 |
|---|---|---|
| ana | anna | 4 |
| ere | (빠짐) | 2 |
| elba | (빠짐) | 2 |
| mutability | (빠짐) | 1 |
| factorial | (빠짐) | 1 |
| hanoi | its a size problem ok | 1 |
| recursive | (빠짐) | 1 |
| palindrome | (빠짐) | 1 |
| iterable | (빠짐) | 1 |
| solving | (빠짐) | 1 |
| compute | (빠짐) | 1 |
| execute | (빠짐) | 1 |

## 자주 틀린 용어: small, 힌트 none

| 정답 | STT 결과 | 횟수 |
|---|---|---|
| ana | anna | 9 |
| psets | sets | 1 |
| pset | set | 1 |
| psets | so | 1 |
| ide | id | 1 |
| declarative | so i wanna find | 1 |
| chewbacca | chubaca | 1 |
| python | pythons | 1 |
| ints | instant floats so | 1 |
| floats | instant floats so | 1 |
| approx | okay | 1 |
| mult | multiter it | 1 |
| iter | multiter it | 1 |
| ans | ants | 1 |
| indexed | index | 1 |

## 자주 틀린 용어: small, 힌트 slides

| 정답 | STT 결과 | 횟수 |
|---|---|---|
| ana | anna | 4 |
| ide | id | 3 |
| integers | (빠짐) | 2 |
| rabbits | (빠짐) | 2 |
| ere | (빠짐) | 2 |
| elba | (빠짐) | 2 |
| tuple | (빠짐) | 2 |
| quadratic | (빠짐) | 2 |
| psets | sets | 1 |
| pset | set | 1 |
| psets | so | 1 |
| ide | so | 1 |
| python | pythons | 1 |
| programmer | (빠짐) | 1 |
| ints | instant floats so | 1 |
