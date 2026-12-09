# 시험용 샘플: MIT OCW 6.0001 1강 2분

설치가 됐는지 바로 확인할 수 있는 짧은 입력입니다.

| 파일 | 내용 |
| --- | --- |
| `lecture_19m52s-22m10s.wav` | 1강 19:52–22:10 음성 (16 kHz 모노, 2분 18초) |
| `slides_15-17.pdf` | 같은 구간의 슬라이드 15–17쪽 (STORED PROGRAM COMPUTER, BASIC PRIMITIVES, CREATING RECIPES) |

```powershell
.\.venv\Scripts\python.exe -m lsa.cli prepare --audio samples/ocw-6.0001-lec01/lecture_19m52s-22m10s.wav --slides samples/ocw-6.0001-lec01/slides_15-17.pdf --workdir data/work/sample --language en
```

준비가 끝나면 저장소 폴더에서 Claude Code나 Codex를 열고 다음처럼 요청합니다.

> lecture-study 도구로 `data/work/sample` 강의를 열고, 모든 구간의 한국어 노트를 만들어 내보내 줘.

공개 데모([docs/demo/ocw-6.0001-lec01](../../docs/demo/ocw-6.0001-lec01/README.md))의 노트에 같은 구간이 있어 결과를 비교할 수 있습니다.

## 출처와 라이선스

Ana Bell, Eric Grimson, John Guttag. *6.0001 Introduction to Computer Science and Programming in Python*, Fall 2016.
MIT OpenCourseWare, https://ocw.mit.edu. [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
원본 강의 영상의 음성 일부와 강의자료 PDF의 세 쪽을 잘라 냈고, 같은 라이선스로 배포합니다.
