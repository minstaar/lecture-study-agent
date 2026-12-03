# 학습 노트

MIT OCW 6.0001 1강 *What is Computation?*의 05:18–21:47 구간입니다.

[**강의 영상 · 05:18부터**](https://www.youtube.com/watch?v=nykOeWgQcHM&t=318s) · [**강의 슬라이드 PDF · 8쪽부터**](https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/e921a690079369751bcce3e34da6c6ee_MIT6_0001F16_Lec1.pdf#page=8)

- 표기: `{결정|원문: 들린 말}` 문맥으로 정한 말 · `⟪…⟫` 원문·다시 듣기에 없는 말 · `[보충: …]` 강의자가 하지 않은 설명

## [05:18–06:53] 슬라이드 8: TOPICS (슬라이드 정렬 수정: 자동 정렬은 9, 이유: 05:18–06:53은 과목의 세 주제 중 둘째(읽기 좋은 코드)와 셋째(프로그램·알고리즘 비교)를 설명하므로 TOPICS(슬라이드 8)에 해당한다. "what does a computer do?"는 06:53에야 시작한다.)

- `05:18` 이 과목의 두 번째 큰 부분은 조금 더 추상적인데, 좋은 코드, 좋은 스타일의 코드, 읽기 쉬운 코드를 어떻게 쓰는가를 다룬다.
  - 근거: “The second big part of this course is a little bit more abstract. And it deals with how do you write good code, good style, code that's readable.”
- `05:30` 큰 회사에 있으면 다른 사람들이 내 코드를 읽고 사용하므로, 코드는 다른 사람이 읽고 이해할 수 있어야 한다.
  - 근거: “you're in a big company, other people will read it, other people will use it. So it has to be readable and understandable by others.”
- `05:40` 그러려면 잘 정리되어 있고, 모듈화되어 있고, 이해하기 쉬운 코드를 써야 한다.
  - 근거: “you need to write code that's well -organized, modular, easy to understand.”
- `05:48` 남만 읽는 것이 아니라, 내년에 다른 과목을 들으면서 이 수업에서 쓴 과제(problem set)를 다시 들여다보고 싶어질 수도 있다.
  - 근거: “not only will your code be read by other people, but next year maybe you'll take another course and you'll want to look back at some of the problem sets you wrote in this class.”
- `05:58` 자기 코드를 다시 읽을 수 있어야 하는데, 코드가 엉망이면 자신이 무엇을 하고 있었는지 이해하지 못할 수 있다.
  - 근거: “You kind of want to be able to reread your code, right? If it's a big mess, you might not be able to understand or re -understand what you,”
- `06:07` 그래서 읽기 쉬운 코드를 쓰고 코드를 정리하는 것도 이 과목의 큰 부분이다.
  - 근거: “So writing readable code and organizing code is also a big part.”
- `06:11` 앞의 두 부분은 과목 이름 'Introduction to Programming and Computer Science in Python' 가운데 프로그래밍에 해당하고, 마지막 부분은 주로 컴퓨터 과학에 해당한다.
  - 근거: “so the first two are actually part of the programming in Introduction to Programming and Computer Science in Python. And the last one deals mostly with the computer science part”
- `06:30` 마지막 부분에서는 Python으로 프로그램을 쓸 줄 알게 된 뒤에 프로그램들을 어떻게 비교하는지를 다룬다.
  - 근거: “once you've learned how to write programs in Python, how do you compare programs in Python?”
- `06:35` 어떤 프로그램이 다른 프로그램보다 낫다는 것, 더 효율적이라는 것, 어떤 알고리즘이 다른 알고리즘보다 낫다는 것을 어떻게 아는가 하는 문제다.
  - 근거: “How do you know that one program is better than the other, right? How do you know that one program is more efficient than the other? How do you know that one algorithm is better than the other?”
- `06:45` 이것으로 과목의 행정적인 안내는 끝난다.
  - 근거: “So that's all for the sort of administrative part of the course.”
- [보충: 이 구간은 자동 정렬에서 슬라이드 9로 잡혔지만 내용은 TOPICS(슬라이드 8)이다. 슬라이드 8의 항목 가운데 'organize and modularize systems'가 둘째 부분(읽기 좋은 코드), 'complexity of algorithms'가 셋째 부분(프로그램 비교)에 대응한다.]
- [보충: 첫째 부분의 설명은 앞 구간(5번)에 있다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[05:18|318.1s] The second big part of this course is a little bit more abstract. And it deals with how do you write good code, good style, [05:28|328.5s] code that's readable. So when you write code, you want to write it such that you're in a big company, other people will read it, ⟨other⟩ people will use it. [05:37|337.3s] So it has to be readable and understandable by others. So to that end, you need to write code that's well -organized, modular, easy to understand. [05:48|348.2s] And not only that, not only will your code be read by other people, but next year maybe you'll take another course and you'll want to look back at some of the problem sets you [05:56|356.8s] wrote in this class. You kind of want to be able to reread your code, right? If it's a big mess, you might not be able to understand or re -understand what you, [06:04|364.9s] ⟨right?⟩ ⟨What⟩ you were doing. So writing readable code and organizing code is also a big part. And the last section is going to deal with, so the first two [06:15|375.5s] are actually part of the programming in Introduction to Programming and Computer Science in Python. And the last one deals mostly with the computer science [06:25|385.4s] part in Introduction to Programming and Computer Science in Python. So we're going to talk about once you've learned how to write programs in Python, how do you compare programs in Python? [06:35|395.3s] How do you know that one program is better than the other, right? How do you know that one program is more efficient than the other? How do you know that one algorithm is better than the other? [06:45|405.2s] So that's what we're going to talk about in the last part of the course. OK. So that's all for the sort of administrative part of the course.

</details>

## [06:53–08:33] 슬라이드 9: WHAT DOES A COMPUTER DO

- `06:53` 이제 높은 수준에서, 컴퓨터가 무엇을 하는지부터 이야기한다.
  - 근거: “So let's start by talking at a high level, what does a computer do?”
- `07:00` 컴퓨터는 근본적으로 두 가지 일을 한다.
  - 근거: “So fundamentally, it does two things.”
- `07:03` 첫째, 계산을 수행한다. 그것도 아주 많이 수행하는데, 요즘 컴퓨터는 정말 빨라서 초당 십억 번의 계산이라고 해도 크게 틀리지 않다.
  - 근거: “One, performs calculation. And it performs a lot of calculations, right? Computers these days are really, really fast. A billion calculations per second is probably not far off.”
- `07:14` 둘째, 계산한 것을 어딘가에 저장해야 하므로 컴퓨터 메모리에 저장한다. 즉 컴퓨터는 결과를 기억해야 한다.
  - 근거: “It performs these calculations, and it has to store them somewhere, right? Stores them in computer memory. So a computer also has to remember results.”
- `07:23` 요즘은 수백 기가바이트의 저장 공간을 가진 컴퓨터도 드물지 않다.
  - 근거: “And these days, it's not uncommon to find computers with hundreds of gigabytes of storage.”
- `07:30` 컴퓨터가 하는 계산에는 두 종류가 있다.
  - 근거: “So the kinds of calculations that computers do, there are two.”
- `07:36` 하나는 언어에 내장된 계산으로, 덧셈, 뺄셈, 곱셈 같은 아주 낮은 수준의 계산이다.
  - 근거: “So one are calculations that are built into the language. So these are the very low level types of calculations, things like addition, subtraction, multiplication, and so on.”
- `07:45` 다른 하나는 프로그래머가 정의하는 계산이다. 이런 기본(primitive) 계산을 가진 언어가 있으면, 프로그래머가 그것들을 조합해 자기만의 계산을 정의할 수 있다.
  - 근거: “And once you have a language that has these sort of primitive calculation types, you as a programmer can put these types together and then define your own calculations.”
- `07:58` 그렇게 새로운 종류의 계산을 만들면 컴퓨터는 그것도 수행할 수 있다.
  - 근거: “And then you create new types of calculations. And the computer will be able to perform those as well.”
- `08:04` 강조하고 싶은 것, 그리고 이번 강의 내내 다시 돌아올 것은 컴퓨터는 우리가 알려 준 것만 안다는 점이다.
  - 근거: “I think one thing I want to stress, and we're going to come back to this again during this entire lecture, actually, is computers only know what you tell them.”
- `08:14` 컴퓨터는 하라고 시킨 것만 한다. 마법 같은 것이 아니고, 마음(지능)이 있는 것도 아니다.
  - 근거: “Computers only do what you tell them to do. They're not magical. They don't have a mind.”
- `08:20` 컴퓨터는 계산을 아주 빨리 수행할 줄만 알 뿐이고, 어떤 계산을 할지는 우리가 알려 줘야 한다. 컴퓨터는 아무것도 모른다.
  - 근거: “They just know how to perform calculations really, really quickly. But you have to tell them what calculations to do. OK. Computers don't know anything.”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[06:53|413.4s] So let's start by talking at a high level, what does a computer do? So fundamentally, it does two things. [07:03|423.4s] One, performs calculation. ⟨And⟩ it performs a lot of calculations, right? Computers these days are really, really fast. A billion calculations per second is probably not far off. [07:14|434.7s] It performs these calculations, and it has to store them somewhere, right? Stores them in computer memory. So a computer also has to remember results. [07:23|443.7s] And these days, it's not uncommon to find computers with hundreds of gigabytes of storage. So the kinds of calculations that computers do, there are two. [07:34|454.7s] ⟨There⟩ are two kinds. So one are calculations that are built into the language. So these are the very low level types of calculations, things like addition, subtraction, multiplication, [07:42|463.0s] and so on. And once you have a language that has these sort of primitive calculation types, [07:52|472.0s] you as a programmer can put these types together and then define your own calculations. And then you create new types of calculations. [08:00|480.0s] And the computer will be able to perform those as well. OK. ⟨And⟩ I think one thing I want to stress, and we're going to come back to this again [08:09|489.9s] during this entire lecture, actually, is computers only know what you tell them. Computers only do what you tell them to do. They're not magical. [08:19|499.5s] They don't have a mind. They just know how to perform calculations really, really quickly. But you have to tell them what calculations to do. [08:30|511.0s] ⟨OK.⟩ Computers don't know anything.

</details>

## [08:34–11:47] 슬라이드 10: TYPES OF KNOWLEDGE

- `08:34` 이제 지식의 종류로 넘어간다.
  - 근거: “So let's go into the types of knowledge.”
- `08:43` 첫 번째 종류는 선언적 지식(declarative knowledge)으로, 사실을 진술한 것이다.
  - 근거: “The first type of knowledge is declarative knowledge. And those are things like statements of fact.”
- `08:50` 여기서 강의자가 보낸 이메일이 등장한다. 이메일을 맨 끝까지 읽은 사람은 추첨에 응모했을 것이다.
  - 근거: “And this is where my email came into play. If you read it all the way to the bottom, you would have entered a raffle.”
- `08:57` 오늘 강의의 사실 진술은 '수업이 끝나기 전에 누군가 상품을 받는다'이다.
  - 근거: “So statement of fact for today's lecture is someone will win a prize before class ends.”
- `09:03` 상품은 Google Cardboard, 즉 Google의 가상현실 안경이고, 강의자가 실제로 가져왔다.
  - 근거: “And the prize was a Google Cardboard, right? Google state of the art virtual reality glasses. And I have them right here.”
- `09:16` 이것이 사실 진술이다. 이제 강의자가 기계라고 가정하면, 기계는 알려 준 것 말고는 아무것도 모른다.
  - 근거: “So that's a statement of fact. So pretend I'm a machine. OK. I don't know anything except what you tell me.”
- `09:26` 이 진술을 들어도 기계는 '그런데 누군가 수업이 끝나기 전에 Google Cardboard를 어떻게 받게 되는가'를 알 수 없다.
  - 근거: “How is someone going to win a Google Cardboard before class ends, right?”
- `09:35` 여기서 명령적 지식(imperative knowledge)이 등장한다. 명령적 지식은 레시피, 방법(how-to), 곧 단계들의 순서이다.
  - 근거: “That's where imperative knowledge comes in. So imperative knowledge is the recipe, or the how -to, or the sequence of steps, OK?”
- `09:53` 강의자가 기계라면, 누군가가 어떻게 Google Cardboard를 받게 되는지를 알려 줘야 하고, 그 단계들을 따라가면 결론에 도달하게 된다.
  - 근거: “So if I'm a machine, you need to tell me how someone will win a Google Cardboard before class, right? So if I follow these steps, then technically I should. OK. I should reach a conclusion.”
- `10:06` 1단계는 이미 끝났다. 응모하고 싶은 사람은 응모를 마쳤다.
  - 근거: “So step one, I think we've already done that. Whoever wanted to sign up has signed up.”
- `10:10` 다음으로 IDE를 연다. 강의자는 기계처럼 알려 준 단계를 그대로 따를 뿐이다.
  - 근거: “So now I'm going to open my IDE. So I'm just basically being a machine and following the steps that you've told me.”
- `10:16` 이 수업에서 쓰는 IDE는 Anaconda이고, 과제 0(problem set 0)에서 설치했을 것이다.
  - 근거: “So the IDE that we're using in this class is called Anaconda. Let me just scroll down to the bottom. OK. Hopefully you've installed it in problem set 0.”
- `10:28` 다음 지시는 첫 번째 응답자와 n번째 응답자 사이에서 무작위 수를 고르는 것이다.
  - 근거: “I'm going to choose a random number between the first and the nth responder.”
- `10:39` 이것을 Python으로 한다. 일상의 아주 단순한 일에도 컴퓨터나 프로그래밍을 쓸 수 있다는 예이기도 하다.
  - 근거: “Now I'm going to actually use Python to do this. And this is also an example of how just like a really simple task in your life, you can use computers or programming to do that.”
- `10:48` 사람이 직접 무작위 수를 고르면 편향될 수 있기 때문이다. 예를 들어 숫자 8을 좋아할 수도 있다.
  - 근거: “Because if I chose a random number, I might be biased. Because for example, I might like the number 8.”
- `10:55` 응답자 목록은 15에서 시작하지만 그것은 강의자 본인이므로 실제로는 16에서 시작한다.
  - 근거: “where's the list of responders? It starts at 15. Actually, it starts at 16, because that's me.”
- `11:02` 마지막 사람은 266이었는데 응답이 더 들어와서 271에서 끊기로 하고, 16과 271 사이에서 고르기로 한다.
  - 근거: “and the end person, 266. Oh, we just got, oh, OK. Two, OK, I'm going to cut it off right here, 271. OK, 16 and 271.”
- `11:18` IDE로 가서 한다. 어떻게 하는지는 아직 몰라도 되지만 이 수업이 끝날 때쯤에는 알게 된다.
  - 근거: “So I'm going to go to my IDE. And you don't need to know how to do this yet. But by the end of this class, you will.”
- `11:26` Python에서 무작위 수를 주는 random 패키지를 가져온다.
  - 근거: “So I'm just going to use Python. I'm just going to get the random number package. That's going to get me a random number.”
- `11:32` random.randint를 써서 16과 272 사이의 무작위 수를 고른다.
  - 근거: “So I'm going to say random .randint. And I'm going to choose a random number between 16 and 272.”
- `11:40` 결과는 75이다. 무작위 수를 골랐으니 이제 응답자 시트에서 그 번호를 찾는다.
  - 근거: “OK, 75. OK, great. So I chose a random number. And I'm going to find the number in the responders sheet.”
- [보충: 슬라이드의 네 단계: 1) 학생들이 추첨에 응모한다 2) Ana가 IDE를 연다 3) Ana가 첫 번째와 n번째 응답자 사이에서 무작위 수를 고른다 4) Ana가 응답자 시트에서 그 번호를 찾는다(당첨자).]
- [보충: 범위의 끝을 말로는 271에서 끊는다고 했는데 randint를 부를 때는 272라고 말한다. 다시 들어도(10:55–12:02) 271, 272로 각각 들리며, 강의자가 말한 그대로 적었다. 화면에 실제로 입력한 값은 녹음만으로는 알 수 없다.]
- [보충: 09:39–09:53에 강의자가 'Sorry. That's just my funny for that one.'이라고 하는 짧은 농담이 있다(다시 들어도 같은 말). 무엇을 가리키는지는 녹음만으로 알 수 없어 설명에 넣지 않았다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[08:34|514.1s] All right. We've come to that. So let's go into the types of knowledge. [08:43|523.6s] The first type of knowledge is declarative knowledge. And those are things like statements of fact. And this is where my email came into play. [08:52|533.0s] If you read it all the way to the bottom, you would have entered a raffle. OK. So statement of fact for today's lecture is someone will win a prize before class ends. [09:03|543.2s] And the prize was a Google Cardboard, right? Google state ⟨of⟩ the art virtual reality glasses. And I have them right here. [09:13|553.8s] ⟨Yay.⟩ ⟨OK.⟩ I delivered on my promise. OK. So that's a statement of fact. ⟨So⟩ pretend I'm a machine. [09:22|562.1s] ⟨OK.⟩ I don't know anything except what you tell me. So I don't know. I know that you tell me this statement. [09:30|570.2s] I'm like, OK. But how is something? ⟨How⟩ is someone going to win a Google Cardboard before class ends, right? That's where imperative knowledge comes in. So imperative knowledge is the recipe, or the how -to, [09:39|579.4s] or the sequence of steps, OK? Sorry. That's just my funny for that one. So the sequence of steps is imperative knowledge. [09:53|593.0s] So if I'm a machine, you need to tell me how someone will win a Google Cardboard before class, right? So if I follow these steps, then technically I should. [10:03|603.7s] ⟨OK.⟩ I should reach a conclusion. ⟨OK.⟩ So step one, I think we've already done that. Whoever wanted to sign up has signed up. So now I'm going to open my IDE. [10:12|612.8s] So I'm just basically being a machine and following the steps that you've told me. So the IDE that we're using in this class is called Anaconda. [10:21|621.5s] Let me just scroll down to the bottom. OK. Hopefully you've installed it in problem set ⟨0.⟩ So I've opened my IDE. [10:30|630.2s] I'm going to follow the next set of instructions. ⟨OK.⟩ I'm going to choose a random number between the first and the nth responder. ⟨OK.⟩ [10:39|639.0s] Now I'm going to actually use Python to do this. And this is also an example of how just like a really simple task in your life, you can use computers or programming to do that. [10:48|648.5s] Because if I chose a random number, I might be biased. Because for example, I might like the number 8. So to choose a random number, I'm going to go and say, OK, [10:56|657.0s] where's the list of responders? It starts at 15. Actually, it starts at 16, because that's me. OK. So we're going to choose a random number. ⟨So⟩ I'm going to choose a random number ⟨between⟩ 16 [11:05|665.3s] and the end person, 266. Oh, we just got, oh, ⟨OK.⟩ ⟨Two,⟩ OK, I'm going to cut it off right here, 271. [11:15|675.7s] OK, 16 and 271. Perfect. OK. So I'm going to choose a random number. So I'm going to go to my ⟨IDE.⟩ And you don't need to know how to do this yet. [11:24|684.3s] But by the end of this class, you will. So I'm just going to use Python. I'm just going to get the random number package. That's going to get me a random number. [11:32|692.7s] ⟨So⟩ I'm going to say random .randint. And I'm going to choose a random number between 16 and 272. [11:40|700.9s] OK, 75. ⟨OK,⟩ great. So I chose a random number. And I'm going to find the number in the responders sheet.

</details>

## [11:48–12:30] 슬라이드 10: TYPES OF KNOWLEDGE (슬라이드 정렬 수정: 자동 정렬은 11, 이유: 11:48–12:30은 추첨 번호로 당첨자를 찾는 부분으로 TYPES OF KNOWLEDGE(슬라이드 10)의 4단계("finds the number in the responders sheet. Winner!")에 해당한다.)

- `11:48` 강의자가 번호를 다시 확인한다. 75번이다.
  - 근거: “What was the number again? Sorry. 75, OK.”
- `11:54` 응답자 시트에서 위로 올라가 그 번호의 당첨자를 찾고, 그 학생이 교실에 와 있음을 확인한다.
  - 근거: “Up we go. There we go. [수강생 이름] Yes. Yeah, nice. You're here.”
- `12:13` 이것이 강의자가 기계 역할을 한 예이다.
  - 근거: “So that's an example of me being a machine.”
- `12:18` 동시에, 강의를 하다가 무작위 수 하나를 찾는 일 같은 일상에서 Python을 쓴 예이기도 하다.
  - 근거: “And also, at the same time, using Python in just my everyday life, just lecturing just to find a random number.”
- `12:26` 그러니 할 수 있는 곳 어디서나 Python을 써 보라고 한다.
  - 근거: “So just try to use Python wherever you can.”
- `12:30` 그리고…
  - 근거: “wherever you can. And”
- [보충: 이 구간은 자동 정렬에서 슬라이드 11로 잡혔지만 추첨의 마지막 단계(슬라이드 10의 4단계)이다.]
- [보충: 당첨자 이름은 처음 인식에서 '[수강생 이름]', 다시 들었을 때 '[수강생 이름], [수강생 이름]'로 나왔고 성은 확실하지 않다(11:58 부근). 이름은 설명에 넣지 않았다.]
- [보충: 마지막 '그리고…'는 구간을 나눈 자리에서 끊긴 말로, 다음 구간 첫 문장('that just gives you practice')으로 이어진다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[11:48|708.5s] What was the number again? Sorry. 75, OK. Up we go. There we go. [11:58|718.8s] [수강생 이름] ⟨Yes.⟩ Yeah, nice. You're here. [12:13|733.8s] Awesome. So that's an example of me being a machine. And also, at the same time, using Python [12:22|742.2s] in just my everyday life, just lecturing ⟨just⟩ to find a random number. So just try to use Python wherever you can. [12:30|750.3s] And

</details>

## [12:30–14:28] 슬라이드 11: A NUMERICAL EXAMPLE

- `12:30` 그렇게 쓰는 것이 연습이 된다.
  - 근거: “that just gives you practice.”
- `12:33` MIT 학생들은 숫자를 좋아하니, 선언적 지식과 명령적 지식의 차이를 보여 주는 수치 예제를 든다.
  - 근거: “But we're MIT students. And we love numbers here at MIT. So here's a numerical example for, that shows the difference between declarative and imperative knowledge.”
- `12:47` 선언적 지식의 예: 수 x의 제곱근은 y 곱하기 y가 x와 같게 되는 y이다. 이것은 사실 진술일 뿐이고, 참이다.
  - 근거: “so an example of declarative knowledge is the square root of a number x is y such that y times y is equal to x. OK, that's just a statement of fact. It's true.”
- `13:00` 컴퓨터는 그 진술을 가지고 무엇을 해야 할지 모른다.
  - 근거: “so computers don't know what to do with that. Right, they don't know what to do with that statement.”
- `13:07` 하지만 컴퓨터는 레시피를 따를 줄은 안다. 그래서 수의 제곱근을 구하는 잘 알려진 알고리즘을 본다.
  - 근거: “But computers do know how to follow a recipe. So here's a well -known algorithm to find the square root of a number.”
- `13:15` x가 처음에 16이라고 하자.
  - 근거: “Let's say x is originally 16.”
- `13:20` 컴퓨터가 이 알고리즘을 따르면 추측값 g에서 시작한다. g를 3이라 하자. 16의 제곱근을 구하려는 것이다.
  - 근거: “So if a computer follows this algorithm, it's going to start with a guess g, let's say 3. We're trying to find the square root of 16.”
- `13:30` g 곱하기 g를 계산하면 9이다.
  - 근거: “We're going to calculate g times g is 9.”
- `13:33` 그리고 묻는다: g 곱하기 g가 x에 충분히 가까우면 멈추고 g가 답이라고 한다.
  - 근거: “And we're going to ask, if g times g is close enough to x, then stop and say g is the answer.”
- `13:39` 9가 16에 아주 가깝다고 보기는 어려우므로 여기서 멈추지 않고 계속한다.
  - 근거: “I'm not really happy with 9 being really close to 16. So I'm going to say, I'm not stopping here. I'm going to keep going.”
- `13:46` 충분히 가깝지 않으면 g와 x 나누기 g를 평균해서 새 추측값을 만든다.
  - 근거: “So if it's not close enough, then I'm going to make a new guess by averaging g and x over g.”
- `13:52` 표에서 한 칸이 x 나누기 g이고 그 옆 칸이 평균이며, 이 평균이 새 추측값이 된다.
  - 근거: “So that's x over g here, and that's the average over there. And the new average is going to be my new guess.”
- `14:03` 마지막 단계는 새 추측값으로 과정을 반복하는 것이다. 처음으로 돌아가 전체 과정을 계속 되풀이한다.
  - 근거: “And then the last step is using the new guess, repeat the process. So then we go back to the beginning and repeat the whole process over and over again.”
- `14:13` 표의 나머지 행들이 그 반복이고, 충분히 가깝다고 판단할 때까지 계속한다.
  - 근거: “And that's what the rest of the rows does. And you keep doing this until you decide that you're close enough.”
- `14:20` 이 수치 예제에서 명령적 지식에 해당한 것은 x의 제곱근을 구하는 레시피였다.
  - 근거: “we saw for the imperative knowledge in the previous numerical example was the recipe for how to find the square root of x.”
- [보충: 슬라이드의 표(x = 16): g = 3 → g*g = 9, x/g = 16/3, 평균 4.17 / g = 4.17 → g*g = 17.36, x/g = 3.837, 평균 4.0035 / g = 4.0035 → g*g = 16.0277, x/g = 3.997, 평균 4.000002. 추측값이 4에 빠르게 가까워진다. 강의자는 첫 행만 말로 설명했다.]
- [보충: 마지막 문장은 다음 슬라이드(WHAT IS A RECIPE)로 넘어가며 앞 예제를 되짚는 말이다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[12:30|750.4s] that just gives you practice. OK, so that was fun. But we're MIT students. And we love numbers here at MIT. [12:41|761.2s] So here's a numerical example for, ⟨that⟩ shows the difference between declarative and imperative knowledge. So I want to find the square root of, [12:49|769.2s] so an example of declarative knowledge is the square root of a number x is y such that y times y is equal to x. ⟨OK,⟩ that's just a statement of fact. [12:58|778.1s] It's true. Imperative, so computers don't know what to do with that. Right, they don't know what to do with that statement. [13:07|787.5s] But computers do know how to follow a recipe. So here's a well -known algorithm to find the square root of a number. ⟨OK.⟩ [13:15|795.8s] ⟨X.⟩ Let's say ⟨x⟩ is originally 16. So if a computer follows this algorithm, [13:24|804.6s] it's going to start with a guess g, let's say 3. We're trying to find the square root of 16. We're going to calculate g times g is 9. [13:33|813.5s] And we're going to ask, if g times g is close enough to x, then stop and say g is the answer. I'm not really happy with 9 being really close to 16. [13:42|822.2s] So I'm going to say, I'm not stopping here. I'm going to keep going. ⟨OK.⟩ So if it's not close enough, then I'm going to make a new guess by averaging g and x over g. [13:52|832.4s] So that's x over g here, and that's the average over there. And the new average is going to be my new guess. [14:03|843.9s] And that's what it says. And then the last step is using the new guess, repeat the process. So then we go back to the beginning and repeat the whole process over and over again. [14:12|853.0s] And that's what the rest of the rows does. And you keep doing this until you decide that you're close enough. ⟨OK.⟩ So then ⟨what⟩ we saw for the imperative knowledge [14:24|864.9s] in the previous numerical example was the recipe for how to find the square root of x.

</details>

## [14:30–15:32] 슬라이드 12: WHAT IS A RECIPE

- `14:30` 그 레시피에는 세 부분이 있었다.
  - 근거: “So what were the three parts to the recipe?”
- `14:34` 첫째는 단순한 단계들의 순서이다. 단계가 네 개쯤 있었다.
  - 근거: “One was a simple sequence of steps. There were four steps, pretty much.”
- `14:39` 둘째는 제어 흐름(flow of control)이다. '충분히 가까운가?' 하고 결정을 내리는 부분이 있었고, 몇 단계를 반복하는 부분이 있었다.
  - 근거: “The other was a flow of control. So there were parts where we made decisions. Are we close enough? There were parts where we repeated some steps.”
- `14:48` 끝에서 1, 2, 3단계를 반복하라고 했는데, 그것이 제어 흐름이다.
  - 근거: “the end, we said repeat steps one, two, three. So that's the flow of control.”
- `14:54` 셋째는 멈추는 방법이다.
  - 근거: “And the last part of the recipe was a way to stop.”
- `14:57` 끝없이 계속 도는 프로그램은 원하지 않는다. 요리 레시피로 치면 빵을 영원히 굽고 싶지는 않고, 어느 시점에는 멈춰야 한다. 빵 10개면 충분하다.
  - 근거: “You don't want a program that keeps going and going. Or for a recipe, you don't want to keep baking bread forever. You want to stop at some point. 10 breads is enough.”
- `15:07` 그래서 멈추는 방법이 있어야 한다. 앞 예제에서 멈추는 방법은 충분히 가까워졌다고 판단하는 것이었다.
  - 근거: “So you have to have a way of stopping. In the previous example, the way of stopping was that we decided we were close enough.”
- `15:14` '충분히 가깝다'는 0.01 이내든 0.0001 이내든 자기가 정하는 기준이다.
  - 근거: “Close enough was maybe being within 0 .01, 0 .0001, whatever you pick.”
- `15:21` 따라서 이 레시피는 컴퓨터 과학의 말로 알고리즘이고, 이 수업에서 배우게 될 것이 바로 그것이다.
  - 근거: “So this recipe is, therefore, an algorithm in computer science speak. It's going to be an algorithm. And that's what we're going to learn about in this class.”
- [보충: 슬라이드의 정리: 1) 단순한 단계들의 순서 2) 각 단계가 언제 실행되는지 정하는 제어 흐름 3) 언제 멈출지 결정하는 수단. 1+2+3 = 알고리즘.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[14:30|870.8s] So what were the three parts to the recipe? One was a simple sequence of steps. There were four steps, pretty much. The other was a flow of control. [14:41|881.5s] So there were parts where we made decisions. Are we close enough? There were parts where we repeated some steps. So at the end, we ⟨repeated⟩ ⟨some⟩ steps. [14:49|889.5s] ⟨At⟩ the end, we said repeat steps one, two, three. So that's the flow of control. And the last part of the recipe was a way to stop. [14:57|897.9s] You don't want a program that keeps going and going. Or for a recipe, you don't want to keep baking bread forever. You want to stop at some point. ⟨10⟩ breads is enough. [15:07|907.1s] So you have to have a way of stopping. In the previous example, the way of stopping was that we decided we were close enough. Close enough was maybe being within ⟨0⟩ .01, 0 .0001, whatever [15:20|920.4s] you pick. So this recipe is, therefore, an algorithm ⟨in⟩ computer science speak. It's going to be an algorithm. [15:28|928.5s] And that's what we're going to learn about in this class. ⟨OK.⟩

</details>

## [15:33–17:02] 슬라이드 13: COMPUTERS ARE MACHINES

- `15:33` 우리는 컴퓨터를 다루고 있고, 레시피를 컴퓨터라는 기계적 과정 안에 담고 싶다.
  - 근거: “So we're dealing with computers, and we actually want to capture a recipe inside a computer, a computer being a mechanical process.”
- `15:43` 역사적으로 컴퓨터에는 두 가지 종류가 있었다.
  - 근거: “Historically, there were two different types of computers.”
- `15:54` 처음에는 고정 프로그램 컴퓨터(fixed program computer)라는 것이 있었다.
  - 근거: “So originally, there were these things called fixed program computers.”
- `16:00` 강의자는 숫자와 더하기, 빼기, 곱하기, 나누기, 등호만 있는 그런 것을 써 본 세대라고 한다.
  - 근거: “And I'm old enough to have used something like this, where there's just numbers and plus, minus, multiplication, divide, and equal.”
- `16:09` 요즘 계산기는 훨씬 복잡하지만, 예전의 이런 계산기가 고정 프로그램 컴퓨터의 예이다.
  - 근거: “But calculators these days are a lot more complicated. But way back then, an example of a fixed program computer is this calculator.”
- `16:16` 이 계산기는 덧셈, 곱셈, 뺄셈, 나눗셈만 할 줄 안다.
  - 근거: “knows how to do addition, multiplication, subtraction, division.”
- `16:21` 그래프를 그리려 해도 안 되고, 인터넷에 접속하거나 이메일을 보내려 해도 안 된다. 이 한 가지 일만 할 수 있다.
  - 근거: “If you want to plot something, you can't. If you want to go on the internet, send email with it, you can't. It can only do this one thing.”
- `16:30` 다른 일을 하는 기계를 원하면 완전히 별개의 일을 하는 고정 프로그램 컴퓨터를 또 하나 만들어야 했다. 그다지 좋은 방식이 아니다.
  - 근거: “And if you wanted to create a machine that did another thing, then you'd have to create another fixed program computer that did a completely separate task. So that's not very great.”
- `16:41` 그래서 저장 프로그램 컴퓨터(stored program computer)가 등장했다. 명령들의 순서를 저장할 수 있는 기계이다.
  - 근거: “So that's when stored program computers came into play. And these were machines that could store a sequence of instructions.”
- `16:50` 이 기계는 저장된 명령들의 순서를 실행할 수 있다.
  - 근거: “And these machines could execute the sequence of instructions.”
- `16:54` 명령들의 순서를 바꾸면 그 바뀐 순서를 실행할 수 있으므로, 같은 기계로 서로 다른 일을 할 수 있다.
  - 근거: “And you could change the sequence of instructions and execute this different sequence of instructions. So you could do different tasks in the same machine.”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[15:33|933.7s] So we're dealing with computers, and we actually want to capture a recipe inside a computer, a computer being a mechanical process. And historically, there were two ways of, there were two ⟨ways.⟩ [15:46|946.7s] ⟨Two⟩ ways of, sorry. Historically, there were two different types of computers. [15:54|954.9s] So originally, there were these things called fixed program computers. And I'm old enough to have used something like this, where there's just numbers and plus, minus, multiplication, divide, [16:07|967.5s] and equal. But calculators these days are a lot more complicated. But way back then, an example of a fixed program computer is this calculator. [16:16|976.1s] It only knows ⟨how⟩ to ⟨calculate.⟩ ⟨It⟩ ⟨only⟩ knows how to do addition, multiplication, subtraction, division. If you want to plot something, you can't. If you want to go on the internet, [16:25|985.5s] ⟨send⟩ email with it, you can't. It can only do this one thing. And if you wanted to create a machine that did another thing, then you'd have to create another fixed program computer [16:37|997.1s] that did a completely separate task. So that's not very great. So that's when stored program computers came into play. And these were machines that could [16:47|1007.1s] store a sequence of instructions. And these machines could execute the sequence of instructions. And you could change the sequence of instructions [16:56|1016.4s] and execute this different sequence of instructions. So you could do different tasks in the same machine.

</details>

## [17:04–18:08] 슬라이드 14: BASIC MACHINE ARCHITECTURE MEMORY

- `17:04` 그것이 오늘날 우리가 아는 컴퓨터이다.
  - 근거: “And that's the computer as we know it these days.”
- `17:08` 중앙 처리 장치(central processing unit)가 이런 모든 결정이 내려지는 곳이고, 나머지는 모두 주변 장치이다.
  - 근거: “So the central processing unit is where all of these decisions get made. And these are all the peripherals.”
- `17:16` 모든 컴퓨터의 중심에는 이 기본 구조(basic machine architecture)가 있다.
  - 근거: “So the basic machine architecture, so at the heart of every computer, there's just this basic architecture.”
- `17:25` 여기에는 네 개의 주요 부분이 있다. 첫째는 메모리이고, 입력과 출력이 또 하나이다.
  - 근거: “And it contains, I guess, four main parts. So the first is the memory. Input and output is the other one.”
- `17:34` ALU는 모든 연산이 이루어지는 곳이고, ALU가 할 수 있는 연산은 덧셈, 뺄셈 같은 아주 기본적인(primitive) 연산이다.
  - 근거: “The ALU is where all of the operations are done. And the operations that the ALU can do are these really primitive operations, addition, subtraction, and so on.”
- `17:46` 메모리에는 여러 데이터와 명령들의 순서가 들어 있다.
  - 근거: “is a bunch of data and your sequence of instructions.”
- `17:56` 산술 논리 장치(arithmetic logic unit)와 상호작용하는 것이 제어 장치(control unit)이고, 제어 장치에는 프로그램 카운터가 하나 있다.
  - 근거: “interacting with the arithmetic logic unit is the control unit. And the control unit contains one program counter.”
- `18:06` 명령들의 순서를 올리면(load)…
  - 근거: “So when you load a sequence of instructions,”
- [보충: ALU는 슬라이드의 ARITHMETIC LOGIC UNIT(산술 논리 장치)의 약자이다.]
- [보충: 첫 두 문장은 앞 슬라이드(COMPUTERS ARE MACHINES)에서 이 슬라이드로 넘어가는 부분이다. 'these are all the peripherals'가 화면의 무엇을 가리키는지는 녹음만으로 알 수 없다.]
- [보충: 마지막 문장은 다음 구간(12번)에서 이어진다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[17:04|1024.4s] And that's the computer as we know it these days. So the central processing unit is where all of these decisions get made. And these are all the peripherals. [17:16|1036.1s] So the basic machine architecture, so at the heart of every computer, there's just this basic architecture. [17:25|1045.2s] And it contains, I guess, four main parts. So the first is the memory. Input and output is the other one. [17:34|1054.2s] The ALU is where all of the operations are done. And the operations that the ALU can do are these really primitive operations, ⟨addition,⟩ [17:43|1063.9s] subtraction, and so on. So what the memory contains. ⟨The⟩ ⟨memory⟩ ⟨contains⟩ is a bunch of data [17:52|1072.1s] and your sequence of instructions. ⟨So⟩ interacting with the arithmetic logic unit [18:02|1082.7s] is the control unit. And the control unit contains one program counter. So when you load a sequence of instructions,

</details>

## [18:09–19:52] 슬라이드 14: BASIC MACHINE ARCHITECTURE MEMORY (슬라이드 정렬 수정: 자동 정렬은 15, 이유: 18:09–19:52는 프로그램 카운터가 명령을 하나씩 가져와 ALU로 보내고 메모리에서 데이터를 읽고 쓰는 과정으로, BASIC MACHINE ARCHITECTURE(슬라이드 14) 그림의 설명이다.)

- `18:09` …프로그램 카운터는 첫 번째 명령에서 시작한다.
  - 근거: “the program counter starts at the first sequence. It starts at the sequence, at the first instruction.”
- `18:18` 그 명령이 무엇인지 가져와서 ALU로 보낸다.
  - 근거: “It gets what the instruction is, and it sends it to the ALU.”
- `18:22` ALU는 무엇에 대해 연산하는지를 묻고, 데이터를 가져올 수 있다. 두 수를 더하는 것이라면 메모리에서 두 수를 가져온다.
  - 근거: “The ALU asks, what are we doing operations on here? What's happening? So it might get some data. If you're adding two numbers, it might get two numbers from memory.”
- `18:32` 연산을 하고, 데이터를 다시 메모리에 저장할 수도 있다.
  - 근거: “It might do some operations, and it might store data back into memory.”
- `18:37` 그것이 끝나면 ALU가 돌아가고 프로그램 카운터가 1 증가한다. 즉 {다음 명령|원문: the next sequence in the instruction set}으로 넘어간다.
  - 근거: “And after it's done, the ALU is going to go back, and the program counter is going to increase by one, which means that we're going to go to the next sequence in the instruction set.”
- `18:49` 이렇게 명령을 하나씩 차례로(선형으로) 진행한다.
  - 근거: “And it just goes linearly. It goes linearly instruction by instruction.”
- `18:53` 어떤 명령은 일종의 검사(test)를 할 수도 있다. 이 값이 저 값보다 크거나 같은가, 또는 같은가를 묻는 것이 검사의 예이다.
  - 근거: “There might be one particular instruction that does some sort of test. It's going to say, is this particular value greater or equal to or the same as this other particular value? So that's a test, an example of a test.”
- `19:12` 검사는 참 또는 거짓을 돌려준다.
  - 근거: “And the test is going to either return true or false.”
- `19:17` 그 결과에 따라 다음 명령으로 가거나, 프로그램 카운터를 맨 처음으로 되돌리도록 설정하거나 할 수 있다.
  - 근거: “And depending on the result of that test, you might either go to the next instruction, or you might set the program counter to go all the way back to the beginning, and so on.”
- `19:28` 따라서 모든 명령을 선형으로만 따라가는 것이 아니다. 명령을 건너뛰거나 처음부터 다시 시작하는 제어 흐름이 있을 수 있다.
  - 근거: “So you're not just sort of linearly stepping through all the instructions. There might be some control flow involved, where you might skip an instruction, or start from the beginning, or so on.”
- `19:39` 마지막 명령까지 실행을 마치면 무언가를 출력할 수 있다.
  - 근거: “And after you're done, when you've finished executing the last instruction, then you might output something.”
- `19:46` 이것이 컴퓨터가 동작하는 기본 방식이다.
  - 근거: “So that's really the basic way. That a computer works.”
- `19:52` 그래서…
  - 근거: “a computer works. So”
- [보충: 이 구간은 자동 정렬에서 슬라이드 15로 잡혔지만 슬라이드 14 그림(메모리, 제어 장치의 프로그램 카운터, ALU, 입출력)을 따라가며 설명하는 부분이다.]
- [보충: 첫 문장은 앞 구간(11번)의 'So when you load a sequence of instructions,'에서 이어진다.]
- [보충: 마지막 '그래서…'는 구간을 나눈 자리에서 끊긴 말로, 다음 구간 첫 문장('just to recap')으로 이어진다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[18:09|1089.4s] the program counter starts at the first sequence. It starts at the sequence, at the first instruction. [18:18|1098.2s] It gets what the instruction is, and it sends it to the ALU. The ALU asks, what are we doing operations on here? What's happening? [18:26|1106.8s] So it might get some data. If you're adding two numbers, it might get two numbers from memory. It might do some operations, and it might store data back [18:35|1115.7s] into memory. And after it's done, the ALU is going to go back, and the program counter is going to increase by one, which [18:44|1124.4s] means that we're going to go to the next sequence in the instruction set. ⟨OK?⟩ And it just goes ⟨linearly.⟩ ⟨It⟩ ⟨goes⟩ ⟨linearly⟩ instruction by instruction. [18:53|1133.3s] There might be one particular instruction that does some sort of test. It's going to say, is this particular value [19:06|1146.7s] greater or equal to or the same as this other particular value? So that's a test, an example of a test. And the test is going to either return true or false. [19:17|1157.5s] And depending on the result of that test, you might either go to the next instruction, or you might set the program counter [19:25|1165.9s] to go all the way back to the beginning, and so on. So you're not just sort of linearly stepping through all the instructions. There might be some control flow involved, [19:35|1175.2s] where you might skip an instruction, or start from the beginning, or so on. And after you're done, when you've finished executing the last instruction, [19:43|1183.8s] then you might output something. So that's really the basic way. ⟨That⟩ a computer works. [19:52|1192.5s] So

</details>

## [19:52–20:18] 슬라이드 15: STORED PROGRAM COMPUTER

- `19:53` 정리하면, 저장 프로그램 컴퓨터는 명령들의 순서를 담고 있다.
  - 근거: “just to recap, you have the stored program computer that contains these sequences of instructions.”
- `19:59` 이 컴퓨터가 할 수 있는 기본 연산은 덧셈, 뺄셈, 논리 연산, 그리고 무엇이 다른 것과 같은가, 작은가 등을 묻는 검사, 그리고 데이터 이동이다.
  - 근거: “The primitive operations that it can do are addition, subtraction, logic operations, tests, which are something equal to something else, something less than, and so on, and moving data.”
- `20:10` 데이터 이동은 데이터를 저장하고 옮기는 것 등을 말한다.
  - 근거: “So storing data, moving data around, and things like that.”
- `20:13` 그리고 인터프리터가 모든 명령을 하나씩 거쳐 가며…
  - 근거: “And the interpreter goes through every instruction”
- [보충: 슬라이드의 기본 명령 세 가지: 1) 산술과 논리 2) 단순한 검사 3) 데이터 이동.]
- [보충: 마지막 문장은 다음 구간(13번)에서 이어진다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[19:52|1193.0s] just to recap, you have the stored program computer that contains these sequences of instructions. The primitive operations that it can do are addition, subtraction, logic operations, tests, [20:05|1205.8s] which are something equal to something else, something less than, and so on, and moving data. So storing data, moving data around, and things like that. [20:13|1213.9s] And the interpreter goes through every instruction

</details>

## [20:18–20:28] 슬라이드 15: STORED PROGRAM COMPUTER (슬라이드 정렬 수정: 자동 정렬은 16, 이유: 20:18–20:28은 앞 구간 끝 "And the interpreter goes through every instruction"에서 이어지는 문장으로 STORED PROGRAM COMPUTER(슬라이드 15)의 인터프리터 설명이다.)

- `20:18` …다음 명령으로 갈지, 명령을 건너뛸지, 명령을 반복할지 등을 결정한다.
  - 근거: “decides whether you're going to go to the next instruction, skip instructions, or repeat instructions, and so on.”
- [보충: 이 문장의 주어는 앞 구간 끝의 인터프리터('And the interpreter goes through every instruction')이다. 자동 정렬에서는 슬라이드 16으로 잡혔지만 슬라이드 15의 'special program (interpreter) executes each instruction in order / use tests to change flow of control'에 해당한다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[20:18|1218.2s] ⟨and⟩ decides whether you're going to go to the next instruction, skip instructions, or repeat instructions, and so on.

</details>

## [20:28–21:47] 슬라이드 16: BASIC PRIMITIVES

- `20:28` 지금까지 기본 연산(primitives)에 대해 이야기했다.
  - 근거: “So we've talked about primitives.”
- `20:31` 뛰어난 컴퓨터 과학자였던 Alan Turing은 여섯 개의 기본 연산만으로 무엇이든 계산할 수 있음을 보였다.
  - 근거: “And in fact, Alan Turing was a really great computer scientist. He showed that you can compute anything using the six primitives.”
- `20:40` 여섯 개의 기본 연산은 왼쪽으로 이동, 오른쪽으로 이동, {읽기, 쓰기|원문: read right}, 스캔, 아무것도 하지 않기이다.
  - 근거: “And the six primitives are move left, move right, read right, scan, and do nothing.”
- `20:49` 그는 이 여섯 개의 명령과 테이프 하나만 있으면 무엇이든 계산할 수 있음을 보였다.
  - 근거: “those six instructions and a piece of tape. He showed that you can compute anything.”
- `20:57` 이 여섯 명령을 바탕으로, 더 편리한 기본 연산 집합을 만든 프로그래밍 언어들이 나왔다. 그래서 이 여섯 개의 명령만으로 프로그래밍할 필요가 없다.
  - 근거: “And using those six instructions, programming languages came about that created a more convenient set of primitives. So you don't have to program in only these six commands.”
- `21:12` 이 여섯 기본 연산에서 나온 정말 중요한 사실이 하나 있다. 예컨대 Python으로 무언가를 계산하는 프로그램을 쓸 수 있다면, 이론상 다른 어떤 언어로도 정확히 같은 것을 계산하는 프로그램을 쓸 수 있다.
  - 근거: “one really important thing that came about from these six primitives, is that, if you can compute something in Python, let's say, if you write a program that computes something in Python, then in theory, you can write a program that computes the exact same thing in any other language.”
- `21:33` 이것은 아주 강력한 진술이니, 오늘 슬라이드를 복습할 때 다시 생각해 보라고 한다.
  - 근거: “And that's a really powerful statement. Think about that today when you review your slides. Think about that again, and that's really powerful.”
- `21:43` 기본 연산 집합이 일단 있으면…
  - 근거: “So once you have your set of primitives,”
- [보충: 슬라이드에는 'Turing showed that you can compute anything using 6 primitives'라고만 있고 여섯 개의 목록은 없다.]
- [보충: 마지막 문장은 다음 슬라이드(CREATING RECIPES, 14번 구간)로 이어지며 여기서 끊긴다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[20:28|1228.2s] ⟨OK.⟩ So we've talked about primitives. And in fact, Alan Turing was a really great computer scientist. He showed that you can compute anything [20:37|1237.0s] using the six primitives. And the six primitives ⟨are⟩ move left, move right, read right, [20:46|1246.1s] scan, and do nothing. ⟨So⟩ using those six primitives, ⟨you⟩ ⟨have⟩ those six instructions and a piece of tape. He showed that you can compute anything. [20:57|1257.6s] And using those six instructions, programming languages came about that created a more convenient set of primitives. So you don't have to program in only these six commands. [21:11|1272.0s] And one interesting thing, or one really important thing that came about from these six primitives, is that, ⟨if⟩ you can compute something in Python, [21:22|1282.1s] let's say, if you write a program that computes something in Python, then in theory, you can write a program that computes the exact same thing [21:31|1291.0s] in any other language. And that's a really powerful statement. Think about that today when you review your slides. [21:39|1299.1s] Think about that again, and that's really powerful. So once you have your set of primitives,

</details>

## 슬라이드 정렬 수정 기록

| 구간 | 자동 정렬 | 바뀜 | 이유 |
|---|---|---|---|
| 06:53–08:33 | 9 | 9 → 9 | 05:18–06:53은 과목의 주제(좋은 코드 작성, 프로그램 비교)를 설명하는 TOPICS(슬라이드 8) 내용이고, 06:53 "what does a computer do?"부터가 슬라이드 9이다. |
| 05:18–06:53 | 9 | 9 → 8 | 05:18–06:53은 과목의 세 주제 중 둘째(읽기 좋은 코드)와 셋째(프로그램·알고리즘 비교)를 설명하므로 TOPICS(슬라이드 8)에 해당한다. "what does a computer do?"는 06:53에야 시작한다. |
| 12:30–14:28 | 11 | 11 → 11 | 11:48–12:30은 추첨 당첨자를 찾고 마무리하는 부분으로 TYPES OF KNOWLEDGE(슬라이드 10)의 4단계에 해당한다. 수치 예제(슬라이드 11)는 12:30 이후 "here's a numerical example"부터 시작한다. |
| 19:52–20:18 | 15 | 15 → 15 | 18:09–19:52는 프로그램 카운터, ALU, 메모리가 명령을 실행하는 과정으로 BASIC MACHINE ARCHITECTURE(슬라이드 14)의 설명이다. STORED PROGRAM COMPUTER(슬라이드 15)는 19:52 "So just to recap"부터 시작한다. |
| 20:28–21:47 | 16 | 16 → 16 | 20:18–20:28은 앞 구간에서 이어지는 인터프리터 설명의 끝부분으로 STORED PROGRAM COMPUTER(슬라이드 15)에 해당한다. BASIC PRIMITIVES(슬라이드 16)는 20:28 "So we've talked about primitives"부터 시작한다. |
| 11:48–12:30 | 11 | 11 → 10 | 11:48–12:30은 추첨 번호로 당첨자를 찾는 부분으로 TYPES OF KNOWLEDGE(슬라이드 10)의 4단계("finds the number in the responders sheet. Winner!")에 해당한다. |
| 18:09–19:52 | 15 | 15 → 14 | 18:09–19:52는 프로그램 카운터가 명령을 하나씩 가져와 ALU로 보내고 메모리에서 데이터를 읽고 쓰는 과정으로, BASIC MACHINE ARCHITECTURE(슬라이드 14) 그림의 설명이다. |
| 20:18–20:28 | 16 | 16 → 15 | 20:18–20:28은 앞 구간 끝 "And the interpreter goes through every instruction"에서 이어지는 문장으로 STORED PROGRAM COMPUTER(슬라이드 15)의 인터프리터 설명이다. |
