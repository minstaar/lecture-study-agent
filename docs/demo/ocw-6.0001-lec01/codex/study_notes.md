# 학습 노트

MIT OCW 6.0001 1강 *What is Computation?*의 05:18–21:47 구간입니다.

[**강의 영상 · 05:18부터**](https://www.youtube.com/watch?v=nykOeWgQcHM&t=318s) · [**강의 슬라이드 PDF · 8쪽부터**](https://ocw.mit.edu/courses/6-0001-introduction-to-computer-science-and-programming-in-python-fall-2016/e921a690079369751bcce3e34da6c6ee_MIT6_0001F16_Lec1.pdf#page=8)

- 표기: `{결정|원문: 들린 말}` 문맥으로 정한 말 · `⟪…⟫` 원문·다시 듣기에 없는 말 · `[보충: …]` 강의자가 하지 않은 설명

## [05:18–06:53] 슬라이드 8: TOPICS (슬라이드 정렬 수정: 자동 정렬은 9, 이유: 05:18부터 읽기 쉽고 모듈화된 코드와 알고리즘 효율 비교 등 앞 슬라이드의 강의 주제 소개를 이어 간다.)

- `05:18` 강의의 두 번째 큰 주제는 좋은 스타일로 읽기 쉬운 코드를 작성하는 방법이다.
  - 근거: “The second big part of this course is a little bit more abstract. And it deals with how do you write good code, good style, code that's readable.”
- `05:28` 회사에서 {다른 사람|원문: other}이 코드를 읽고 사용할 수 있으므로, 구조를 잘 잡고 모듈로 나누어 이해하기 쉽게 작성해야 한다.
  - 근거: “So when you write code, you want to write it such that you're in a big company, other people will read it, ⟨other⟩ people will use it. So it has to be readable and understandable by others. So to that end, you need to write code that's well -organized, modular, easy to understand.”
- `05:48` 다음 해에 다른 수업을 들으며 이 수업의 과제 코드를 다시 볼 수도 있으므로, 그때 자신이 무엇을 했는지 파악할 수 있게 코드를 읽기 쉽게 정리하는 것이 중요하다.
  - 근거: “And not only that, not only will your code be read by other people, but next year maybe you'll take another course and you'll want to look back at some of the problem sets you wrote in this class. You kind of want to be able to reread your code, right? If it's a big mess, you might not be able to understand or re -understand what you, ⟨right?⟩ ⟨What⟩ you were doing. So writing readable code and organizing code is also a big part.”
- `06:04` 앞의 두 주제는 과목의 프로그래밍 부분에 해당하고, 마지막 주제는 주로 컴퓨터 과학에 해당한다.
  - 근거: “so the first two are actually part of the programming in Introduction to Programming and Computer Science in Python. And the last one deals mostly with the computer science part in Introduction to Programming and Computer Science in Python.”
- `06:25` 파이썬으로 프로그램을 작성하는 법을 배운 다음에는 서로 다른 프로그램을 비교하고, 어느 프로그램이 더 효율적인지와 어느 알고리즘이 더 나은지를 판단하는 법을 배운다.
  - 근거: “So we're going to talk about once you've learned how to write programs in Python, how do you compare programs in Python? How do you know that one program is better than the other, right? How do you know that one program is more efficient than the other? How do you know that one algorithm is better than the other? So that's what we're going to talk about in the last part of the course.”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[05:18|318.1s] The second big part of this course is a little bit more abstract. And it deals with how do you write good code, good style, [05:28|328.5s] code that's readable. So when you write code, you want to write it such that you're in a big company, other people will read it, ⟨other⟩ people will use it. [05:37|337.3s] So it has to be readable and understandable by others. So to that end, you need to write code that's well -organized, modular, easy to understand. [05:48|348.2s] And not only that, not only will your code be read by other people, but next year maybe you'll take another course and you'll want to look back at some of the problem sets you [05:56|356.8s] wrote in this class. You kind of want to be able to reread your code, right? If it's a big mess, you might not be able to understand or re -understand what you, [06:04|364.9s] ⟨right?⟩ ⟨What⟩ you were doing. So writing readable code and organizing code is also a big part. And the last section is going to deal with, so the first two [06:15|375.5s] are actually part of the programming in Introduction to Programming and Computer Science in Python. And the last one deals mostly with the computer science [06:25|385.4s] part in Introduction to Programming and Computer Science in Python. So we're going to talk about once you've learned how to write programs in Python, how do you compare programs in Python? [06:35|395.3s] How do you know that one program is better than the other, right? How do you know that one program is more efficient than the other? How do you know that one algorithm is better than the other? [06:45|405.2s] So that's what we're going to talk about in the last part of the course. OK. So that's all for the sort of administrative part of the course.

</details>

## [06:53–08:33] 슬라이드 9: WHAT DOES A COMPUTER DO

- `06:53` 컴퓨터의 두 가지 기본 기능 중 첫째는 계산을 수행하는 것으로, 강의에서는 초당 십억 번 정도를 속도의 예로 든다.
  - 근거: “So let's start by talking at a high level, what does a computer do? So fundamentally, it does two things. One, performs calculation. ⟨And⟩ it performs a lot of calculations, right? Computers these days are really, really fast. A billion calculations per second is probably not far off.”
- `07:14` 둘째는 결과를 기억하는 것으로, 계산한 내용을 메모리에 저장하며 강의에서는 수백 기가바이트 규모의 저장 공간을 예로 든다.
  - 근거: “It performs these calculations, and it has to store them somewhere, right? Stores them in computer memory. So a computer also has to remember results. And these days, it's not uncommon to find computers with hundreds of gigabytes of storage.”
- `07:23` 컴퓨터가 수행하는 두 부류의 계산 중 하나는 덧셈, 뺄셈, 곱셈처럼 언어에 내장된 기본 연산이다.
  - 근거: “So the kinds of calculations that computers do, there are two. ⟨There⟩ are two kinds. So one are calculations that are built into the language. So these are the very low level types of calculations, things like addition, subtraction, multiplication, and so on.”
- `07:43` 다른 하나는 프로그래머가 이런 기본 연산을 조합해 새로 정의한 계산으로, 컴퓨터는 이 계산도 수행할 수 있다.
  - 근거: “And once you have a language that has these sort of primitive calculation types, you as a programmer can put these types together and then define your own calculations. And then you create new types of calculations. And the computer will be able to perform those as well.”
- `08:09` 컴퓨터는 계산을 아주 빠르게 실행할 수 있지만, 어떤 계산을 할지는 사람이 지정해야 한다.
  - 근거: “during this entire lecture, actually, is computers only know what you tell them. Computers only do what you tell them to do. They're not magical. They don't have a mind. They just know how to perform calculations really, really quickly. But you have to tell them what calculations to do. ⟨OK.⟩ Computers don't know anything.”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[06:53|413.4s] So let's start by talking at a high level, what does a computer do? So fundamentally, it does two things. [07:03|423.4s] One, performs calculation. ⟨And⟩ it performs a lot of calculations, right? Computers these days are really, really fast. A billion calculations per second is probably not far off. [07:14|434.7s] It performs these calculations, and it has to store them somewhere, right? Stores them in computer memory. So a computer also has to remember results. [07:23|443.7s] And these days, it's not uncommon to find computers with hundreds of gigabytes of storage. So the kinds of calculations that computers do, there are two. [07:34|454.7s] ⟨There⟩ are two kinds. So one are calculations that are built into the language. So these are the very low level types of calculations, things like addition, subtraction, multiplication, [07:42|463.0s] and so on. And once you have a language that has these sort of primitive calculation types, [07:52|472.0s] you as a programmer can put these types together and then define your own calculations. And then you create new types of calculations. [08:00|480.0s] And the computer will be able to perform those as well. OK. ⟨And⟩ I think one thing I want to stress, and we're going to come back to this again [08:09|489.9s] during this entire lecture, actually, is computers only know what you tell them. Computers only do what you tell them to do. They're not magical. [08:19|499.5s] They don't have a mind. They just know how to perform calculations really, really quickly. But you have to tell them what calculations to do. [08:30|511.0s] ⟨OK.⟩ Computers don't know anything.

</details>

## [08:34–11:47] 슬라이드 10: TYPES OF KNOWLEDGE

- `08:43` 선언적 지식은 사실을 진술하는 것으로, 강의에서는 이메일을 끝까지 읽어 추첨에 응모한 학생 중 누군가가 수업이 끝나기 전에 상품을 받는다는 말을 예로 든다.
  - 근거: “The first type of knowledge is declarative knowledge. And those are things like statements of fact. And this is where my email came into play. If you read it all the way to the bottom, you would have entered a raffle. OK. So statement of fact for today's lecture is someone will win a prize before class ends.”
- `09:03` 상품으로 준비한 것은 가상 현실 안경인 구글 카드보드다.
  - 근거: “And the prize was a Google Cardboard, right? Google state ⟨of⟩ the art virtual reality glasses. And I have them right here.”
- `09:13` 교수가 기계라고 가정하면, 전달받은 사실은 알아도 누군가가 어떤 절차로 구글 카드보드를 받게 되는지는 알 수 없다.
  - 근거: “⟨So⟩ pretend I'm a machine. ⟨OK.⟩ I don't know anything except what you tell me. So I don't know. I know that you tell me this statement. I'm like, OK. But how is something? ⟨How⟩ is someone going to win a Google Cardboard before class ends, right?”
- `09:30` 명령적 지식은 일을 어떻게 하는지 알려 주는 순서 있는 단계들이며, 기계는 주어진 단계를 따라 결과에 도달할 수 있다.
  - 근거: “That's where imperative knowledge comes in. So imperative knowledge is the recipe, or the how -to, or the sequence of steps, OK? Sorry. That's just my funny for that one. So the sequence of steps is imperative knowledge. So if I'm a machine, you need to tell me how someone will win a Google Cardboard before class, right? So if I follow these steps, then technically I should. ⟨OK.⟩ I should reach a conclusion.”
- `10:03` 첫 단계인 학생들의 추첨 신청은 끝났으므로, 교수는 {0번 과제|원문: problem set 0}에서 설치했을 것으로 기대하는 개발 환경인 아나콘다를 연다.
  - 근거: “So step one, I think we've already done that. Whoever wanted to sign up has signed up. So now I'm going to open my IDE. So I'm just basically being a machine and following the steps that you've told me. So the IDE that we're using in this class is called Anaconda. Let me just scroll down to the bottom. OK. Hopefully you've installed it in problem set ⟨0.⟩ So I've opened my IDE.”
- `10:30` 다음으로 첫 응답자와 마지막 응답자 사이에서 무작위로 번호 하나를 고르며, 교수는 이 간단한 일에 파이썬을 사용하는 모습을 보여 준다.
  - 근거: “I'm going to follow the next set of instructions. ⟨OK.⟩ I'm going to choose a random number between the first and the nth responder. ⟨OK.⟩ Now I'm going to actually use Python to do this. And this is also an example of how just like a really simple task in your life, you can use computers or programming to do that.”
- `10:48` 사람이 번호를 직접 고르면 교수 자신이 좋아하는 8에 끌리는 것처럼 개인의 선호가 반영될 수 있다.
  - 근거: “Because if I chose a random number, I might be biased. Because for example, I might like the number 8.”
- `10:57` 교수는 응답자 목록에서 자신의 행인 15번을 빼고 16번부터 시작하며, 처음에는 끝 번호를 266으로 봤다가 새 응답이 들어오자 271에서 마감하겠다고 말한다.
  - 근거: “where's the list of responders? It starts at 15. Actually, it starts at 16, because that's me. OK. So we're going to choose a random number. ⟨So⟩ I'm going to choose a random number ⟨between⟩ 16 and the end person, 266. Oh, we just got, oh, ⟨OK.⟩ ⟨Two,⟩ OK, I'm going to cut it off right here, 271. OK, 16 and 271.”
- `11:15` 이 방법은 수업 끝까지 배우게 된다고 안내한 뒤, 교수는 파이썬의 난수 패키지를 불러와 `{random.randint|원문: random .randint}`로 16에서 272 사이의 난수를 고르겠다고 말한다.
  - 근거: “And you don't need to know how to do this yet. But by the end of this class, you will. So I'm just going to use Python. I'm just going to get the random number package. That's going to get me a random number. ⟨So⟩ I'm going to say random .randint. And I'm going to choose a random number between 16 and 272.”
- `11:40` 무작위로 나온 번호는 75이며, 교수는 응답자 명단에서 그 번호를 찾겠다고 한다.
  - 근거: “OK, 75. ⟨OK,⟩ great. So I chose a random number. And I'm going to find the number in the responders sheet.”
- [보충: 10:56~11:40 재전사에서도 처음에 정한 상한은 271, 함수 설명 중 말한 상한은 272로 나온다. 실제 호출 인자가 필요하면 11:32~11:40의 시연 화면을 확인한다. `random.randint(a, b)`는 양 끝값을 포함한다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[08:34|514.1s] All right. We've come to that. So let's go into the types of knowledge. [08:43|523.6s] The first type of knowledge is declarative knowledge. And those are things like statements of fact. And this is where my email came into play. [08:52|533.0s] If you read it all the way to the bottom, you would have entered a raffle. OK. So statement of fact for today's lecture is someone will win a prize before class ends. [09:03|543.2s] And the prize was a Google Cardboard, right? Google state ⟨of⟩ the art virtual reality glasses. And I have them right here. [09:13|553.8s] ⟨Yay.⟩ ⟨OK.⟩ I delivered on my promise. OK. So that's a statement of fact. ⟨So⟩ pretend I'm a machine. [09:22|562.1s] ⟨OK.⟩ I don't know anything except what you tell me. So I don't know. I know that you tell me this statement. [09:30|570.2s] I'm like, OK. But how is something? ⟨How⟩ is someone going to win a Google Cardboard before class ends, right? That's where imperative knowledge comes in. So imperative knowledge is the recipe, or the how -to, [09:39|579.4s] or the sequence of steps, OK? Sorry. That's just my funny for that one. So the sequence of steps is imperative knowledge. [09:53|593.0s] So if I'm a machine, you need to tell me how someone will win a Google Cardboard before class, right? So if I follow these steps, then technically I should. [10:03|603.7s] ⟨OK.⟩ I should reach a conclusion. ⟨OK.⟩ So step one, I think we've already done that. Whoever wanted to sign up has signed up. So now I'm going to open my IDE. [10:12|612.8s] So I'm just basically being a machine and following the steps that you've told me. So the IDE that we're using in this class is called Anaconda. [10:21|621.5s] Let me just scroll down to the bottom. OK. Hopefully you've installed it in problem set ⟨0.⟩ So I've opened my IDE. [10:30|630.2s] I'm going to follow the next set of instructions. ⟨OK.⟩ I'm going to choose a random number between the first and the nth responder. ⟨OK.⟩ [10:39|639.0s] Now I'm going to actually use Python to do this. And this is also an example of how just like a really simple task in your life, you can use computers or programming to do that. [10:48|648.5s] Because if I chose a random number, I might be biased. Because for example, I might like the number 8. So to choose a random number, I'm going to go and say, OK, [10:56|657.0s] where's the list of responders? It starts at 15. Actually, it starts at 16, because that's me. OK. So we're going to choose a random number. ⟨So⟩ I'm going to choose a random number ⟨between⟩ 16 [11:05|665.3s] and the end person, 266. Oh, we just got, oh, ⟨OK.⟩ ⟨Two,⟩ OK, I'm going to cut it off right here, 271. [11:15|675.7s] OK, 16 and 271. Perfect. OK. So I'm going to choose a random number. So I'm going to go to my ⟨IDE.⟩ And you don't need to know how to do this yet. [11:24|684.3s] But by the end of this class, you will. So I'm just going to use Python. I'm just going to get the random number package. That's going to get me a random number. [11:32|692.7s] ⟨So⟩ I'm going to say random .randint. And I'm going to choose a random number between 16 and 272. [11:40|700.9s] OK, 75. ⟨OK,⟩ great. So I chose a random number. And I'm going to find the number in the responders sheet.

</details>

## [11:48–12:41] 슬라이드 10: TYPES OF KNOWLEDGE (슬라이드 정렬 수정: 자동 정렬은 11, 이유: 11:48부터 당첨 번호 75의 응답자를 찾고 추첨 예를 마무리하므로 슬라이드 10의 마지막 단계다.)

- `11:48` 교수는 응답자 명단에서 75번을 찾아 당첨자를 부르고, 그 학생이 강의실에 있는 것을 확인한다.
  - 근거: “What was the number again? Sorry. 75, OK. Up we go. There we go. [수강생 이름] ⟨Yes.⟩ Yeah, nice. You're here.”
- `12:13` 교수는 이 시연에서 기계처럼 정해진 절차를 따라 했듯이, 일상에서 난수 뽑기 같은 작은 일에 파이썬을 써 보면 연습이 된다고 말한다.
  - 근거: “So that's an example of me being a machine. And also, at the same time, using Python in just my everyday life, just lecturing ⟨just⟩ to find a random number. So just try to use Python wherever you can. And that just gives you practice.”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[11:48|708.5s] What was the number again? Sorry. 75, OK. Up we go. There we go. [11:58|718.8s] [수강생 이름] ⟨Yes.⟩ Yeah, nice. You're here. [12:13|733.8s] Awesome. So that's an example of me being a machine. And also, at the same time, using Python [12:22|742.2s] in just my everyday life, just lecturing ⟨just⟩ to find a random number. So just try to use Python wherever you can. [12:30|750.3s] And that just gives you practice. OK, so that was fun. But we're MIT students. And we love numbers here at MIT.

</details>

## [12:41–14:28] 슬라이드 11: A NUMERICAL EXAMPLE

- `12:41` 제곱근을 예로 들어 선언적 지식과 명령적 지식의 차이를 살펴본다.
  - 근거: “So here's a numerical example for, ⟨that⟩ shows the difference between declarative and imperative knowledge.”
- `12:49` 수 `x`의 제곱근은 `y × y = x`를 만족하는 `y`라는 것이 선언적 지식의 예다.
  - 근거: “so an example of declarative knowledge is the square root of a number x is y such that y times y is equal to x. ⟨OK,⟩ that's just a statement of fact.”
- `12:58` 제곱근의 정의만 주어지면 컴퓨터는 무엇을 해야 할지 모르지만, 계산 절차를 주면 따라 할 수 있다.
  - 근거: “It's true. Imperative, so computers don't know what to do with that. Right, they don't know what to do with that statement. But computers do know how to follow a recipe. So here's a well -known algorithm to find the square root of a number.”
- `13:15` `{x = 16|원문: Let's say x is originally 16}`의 제곱근을 찾기 위해 첫 추정값 `g`를 3으로 잡고, `g × g`를 계산해 9를 얻는다.
  - 근거: “⟨X.⟩ Let's say ⟨x⟩ is originally 16. So if a computer follows this algorithm, it's going to start with a guess g, let's say 3. We're trying to find the square root of 16. We're going to calculate g times g is 9.”
- `13:33` `g × g`가 `x`에 충분히 가까우면 `g`를 답으로 내고 멈춘다.
  - 근거: “And we're going to ask, if g times g is close enough to x, then stop and say g is the answer.”
- `13:33` 이 예에서는 9가 16에 충분히 가깝지 않다고 판단해 계산을 계속한다.
  - 근거: “I'm not really happy with 9 being really close to 16. So I'm going to say, I'm not stopping here. I'm going to keep going.”
- `13:42` 충분히 가깝지 않으면 `g`와 `x/g`의 평균인 `{(g + x/g)/2|원문: averaging g and x over g}`를 새로운 추정값으로 삼는다.
  - 근거: “So if it's not close enough, then I'm going to make a new guess by averaging g and x over g. So that's x over g here, and that's the average over there. And the new average is going to be my new guess.”
- `14:03` 새 추정값으로 처음부터 같은 절차를 반복하고, 제곱한 값이 목표에 충분히 가까워지면 멈춘다.
  - 근거: “And that's what it says. And then the last step is using the new guess, repeat the process. So then we go back to the beginning and repeat the whole process over and over again. And that's what the rest of the rows does. And you keep doing this until you decide that you're close enough.”
- `14:13` 제곱근을 어떻게 구하는지 알려 주는 이 절차가 명령적 지식의 예다.
  - 근거: “So then ⟨what⟩ we saw for the imperative knowledge in the previous numerical example was the recipe for how to find the square root of x.”
- [보충: 슬라이드의 표에서는 추정값이 `3 → 약 4.17 → 약 4.0035 → 약 4.000002`로 갱신된다. 표의 값은 반올림한 근삿값이다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[12:41|761.2s] So here's a numerical example for, ⟨that⟩ shows the difference between declarative and imperative knowledge. So I want to find the square root of, [12:49|769.2s] so an example of declarative knowledge is the square root of a number x is y such that y times y is equal to x. ⟨OK,⟩ that's just a statement of fact. [12:58|778.1s] It's true. Imperative, so computers don't know what to do with that. Right, they don't know what to do with that statement. [13:07|787.5s] But computers do know how to follow a recipe. So here's a well -known algorithm to find the square root of a number. ⟨OK.⟩ [13:15|795.8s] ⟨X.⟩ Let's say ⟨x⟩ is originally 16. So if a computer follows this algorithm, [13:24|804.6s] it's going to start with a guess g, let's say 3. We're trying to find the square root of 16. We're going to calculate g times g is 9. [13:33|813.5s] And we're going to ask, if g times g is close enough to x, then stop and say g is the answer. I'm not really happy with 9 being really close to 16. [13:42|822.2s] So I'm going to say, I'm not stopping here. I'm going to keep going. ⟨OK.⟩ So if it's not close enough, then I'm going to make a new guess by averaging g and x over g. [13:52|832.4s] So that's x over g here, and that's the average over there. And the new average is going to be my new guess. [14:03|843.9s] And that's what it says. And then the last step is using the new guess, repeat the process. So then we go back to the beginning and repeat the whole process over and over again. [14:12|853.0s] And that's what the rest of the rows does. And you keep doing this until you decide that you're close enough. ⟨OK.⟩ So then ⟨what⟩ we saw for the imperative knowledge [14:24|864.9s] in the previous numerical example was the recipe for how to find the square root of x.

</details>

## [14:30–15:32] 슬라이드 12: WHAT IS A RECIPE

- `14:30` 절차의 첫 번째 요소는 간단한 단계들의 순서이며, 제곱근 예에서는 네 단계였다.
  - 근거: “One was a simple sequence of steps. There were four steps, pretty much.”
- `14:30` 두 번째 요소인 제어 흐름은 제곱한 값이 충분히 가까운지 판단하고 필요하면 1~3단계를 반복하는 방식으로 나타난다.
  - 근거: “The other was a flow of control. So there were parts where we made decisions. Are we close enough? There were parts where we repeated some steps. So at the end, we ⟨repeated⟩ ⟨some⟩ steps. ⟨At⟩ the end, we said repeat steps one, two, three. So that's the flow of control.”
- `14:49` 세 번째 요소는 종료 조건으로, 빵을 계속 굽다가 {열 개를|원문: 10 breads} 채우면 멈추듯 프로그램에도 멈출 기준이 있어야 한다.
  - 근거: “And the last part of the recipe was a way to stop. You don't want a program that keeps going and going. Or for a recipe, you don't want to keep baking bread forever. You want to stop at some point. ⟨10⟩ breads is enough.”
- `15:07` 제곱근 예에서는 목표에 충분히 가까울 때 종료하며, 얼마나 가까워야 하는지는 가령 {0.01이나 0.0001|원문: 0 .01, 0 .0001}처럼 정할 수 있다.
  - 근거: “So you have to have a way of stopping. In the previous example, the way of stopping was that we decided we were close enough. Close enough was maybe being within ⟨0⟩ .01, 0 .0001, whatever you pick.”
- `15:20` 컴퓨터 과학에서는 이처럼 단계, 제어 흐름, 종료 조건으로 구성된 절차를 알고리즘이라고 부른다.
  - 근거: “So this recipe is, therefore, an algorithm ⟨in⟩ computer science speak. It's going to be an algorithm. And that's what we're going to learn about in this class. ⟨OK.⟩”
- [보충: 앞의 제곱근 예에서 비교하는 두 값은 `g × g`와 목표값 `x`다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[14:30|870.8s] So what were the three parts to the recipe? One was a simple sequence of steps. There were four steps, pretty much. The other was a flow of control. [14:41|881.5s] So there were parts where we made decisions. Are we close enough? There were parts where we repeated some steps. So at the end, we ⟨repeated⟩ ⟨some⟩ steps. [14:49|889.5s] ⟨At⟩ the end, we said repeat steps one, two, three. So that's the flow of control. And the last part of the recipe was a way to stop. [14:57|897.9s] You don't want a program that keeps going and going. Or for a recipe, you don't want to keep baking bread forever. You want to stop at some point. ⟨10⟩ breads is enough. [15:07|907.1s] So you have to have a way of stopping. In the previous example, the way of stopping was that we decided we were close enough. Close enough was maybe being within ⟨0⟩ .01, 0 .0001, whatever [15:20|920.4s] you pick. So this recipe is, therefore, an algorithm ⟨in⟩ computer science speak. It's going to be an algorithm. [15:28|928.5s] And that's what we're going to learn about in this class. ⟨OK.⟩

</details>

## [15:33–17:02] 슬라이드 13: COMPUTERS ARE MACHINES

- `15:33` 컴퓨터라는 기계에 절차를 담아 실행하는 방법을 설명하기 위해, 역사적으로 두 종류의 컴퓨터를 살펴본다.
  - 근거: “So we're dealing with computers, and we actually want to capture a recipe inside a computer, a computer being a mechanical process. And historically, there were two ways of, there were two ⟨ways.⟩ ⟨Two⟩ ways of, sorry. Historically, there were two different types of computers.”
- `15:54` 고정 프로그램 컴퓨터의 예는 숫자와 사칙연산, 등호 버튼이 달린 옛 계산기다.
  - 근거: “So originally, there were these things called fixed program computers. And I'm old enough to have used something like this, where there's just numbers and plus, minus, multiplication, divide, and equal. But calculators these days are a lot more complicated. But way back then, an example of a fixed program computer is this calculator.”
- `16:16` 이 계산기는 사칙연산만 하도록 만들어져 있어 그래프를 그리거나 인터넷을 이용하거나 {이메일을 보낼|원문: send email} 수 없다.
  - 근거: “It only knows ⟨how⟩ to ⟨calculate.⟩ ⟨It⟩ ⟨only⟩ knows how to do addition, multiplication, subtraction, division. If you want to plot something, you can't. If you want to go on the internet, ⟨send⟩ email with it, you can't. It can only do this one thing.”
- `16:25` 별개의 작업을 하려면 그 작업 전용의 고정 프로그램 컴퓨터를 새로 만들어야 했다.
  - 근거: “And if you wanted to create a machine that did another thing, then you'd have to create another fixed program computer that did a completely separate task.”
- `16:37` 저장 프로그램 컴퓨터는 일련의 명령어를 저장하고 실행할 수 있어서, 명령어를 바꿔 실행하면 같은 기계로 여러 작업을 할 수 있다.
  - 근거: “So that's when stored program computers came into play. And these were machines that could store a sequence of instructions. And these machines could execute the sequence of instructions. And you could change the sequence of instructions and execute this different sequence of instructions. So you could do different tasks in the same machine.”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[15:33|933.7s] So we're dealing with computers, and we actually want to capture a recipe inside a computer, a computer being a mechanical process. And historically, there were two ways of, there were two ⟨ways.⟩ [15:46|946.7s] ⟨Two⟩ ways of, sorry. Historically, there were two different types of computers. [15:54|954.9s] So originally, there were these things called fixed program computers. And I'm old enough to have used something like this, where there's just numbers and plus, minus, multiplication, divide, [16:07|967.5s] and equal. But calculators these days are a lot more complicated. But way back then, an example of a fixed program computer is this calculator. [16:16|976.1s] It only knows ⟨how⟩ to ⟨calculate.⟩ ⟨It⟩ ⟨only⟩ knows how to do addition, multiplication, subtraction, division. If you want to plot something, you can't. If you want to go on the internet, [16:25|985.5s] ⟨send⟩ email with it, you can't. It can only do this one thing. And if you wanted to create a machine that did another thing, then you'd have to create another fixed program computer [16:37|997.1s] that did a completely separate task. So that's not very great. So that's when stored program computers came into play. And these were machines that could [16:47|1007.1s] store a sequence of instructions. And these machines could execute the sequence of instructions. And you could change the sequence of instructions [16:56|1016.4s] and execute this different sequence of instructions. So you could do different tasks in the same machine.

</details>

## [17:04–18:08] 슬라이드 14: BASIC MACHINE ARCHITECTURE MEMORY

- `17:04` 중앙 처리 장치가 여러 판단을 맡고, 설명에서는 주변 장치도 함께 가리킨다.
  - 근거: “And that's the computer as we know it these days. So the central processing unit is where all of these decisions get made. And these are all the peripherals.”
- `17:16` 컴퓨터의 기본 구조는 네 부분으로 설명하며, 그중 두 부분은 메모리와 입출력이다.
  - 근거: “So the basic machine architecture, so at the heart of every computer, there's just this basic architecture. And it contains, I guess, four main parts. So the first is the memory. Input and output is the other one.”
- `17:34` 산술 논리 장치는 뺄셈 같은 기본 연산을 수행한다.
  - 근거: “The ALU is where all of the operations are done. And the operations that the ALU can do are these really primitive operations, ⟨addition,⟩ subtraction, and so on.”
- `17:43` {메모리에는|원문: The memory contains} 데이터와 일련의 명령어가 들어 있다.
  - 근거: “So what the memory contains. ⟨The⟩ ⟨memory⟩ ⟨contains⟩ is a bunch of data and your sequence of instructions.”
- `17:52` 제어 장치는 산술 논리 장치와 상호작용하며 프로그램 카운터를 하나 갖고 있다.
  - 근거: “⟨So⟩ interacting with the arithmetic logic unit is the control unit. And the control unit contains one program counter.”
- `18:02` 일련의 명령어를 불러오면…
  - 근거: “So when you load a sequence of instructions,”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[17:04|1024.4s] And that's the computer as we know it these days. So the central processing unit is where all of these decisions get made. And these are all the peripherals. [17:16|1036.1s] So the basic machine architecture, so at the heart of every computer, there's just this basic architecture. [17:25|1045.2s] And it contains, I guess, four main parts. So the first is the memory. Input and output is the other one. [17:34|1054.2s] The ALU is where all of the operations are done. And the operations that the ALU can do are these really primitive operations, ⟨addition,⟩ [17:43|1063.9s] subtraction, and so on. So what the memory contains. ⟨The⟩ ⟨memory⟩ ⟨contains⟩ is a bunch of data [17:52|1072.1s] and your sequence of instructions. ⟨So⟩ interacting with the arithmetic logic unit [18:02|1082.7s] is the control unit. And the control unit contains one program counter. So when you load a sequence of instructions,

</details>

## [18:09–19:52] 슬라이드 14: BASIC MACHINE ARCHITECTURE MEMORY (슬라이드 정렬 수정: 자동 정렬은 15, 이유: 18:09부터는 앞 구간에서 소개한 프로그램 카운터, 메모리, 산술 논리 장치와 출력이 어떻게 맞물리는지 기본 구조 그림에 따라 설명한다.)

- `18:09` 프로그램 카운터는 명령어 목록의 첫 번째 명령어에서 시작한다.
  - 근거: “the program counter starts at the first sequence. It starts at the sequence, at the first instruction.”
- `18:18` 현재 명령어를 읽어 산술 논리 장치에 보내면, 이 장치는 무엇을 대상으로 연산할지 확인한다.
  - 근거: “It gets what the instruction is, and it sends it to the ALU. The ALU asks, what are we doing operations on here? What's happening?”
- `18:26` 두 수를 더하는 경우에는 메모리에서 두 수를 가져와 연산하고, 결과를 다시 메모리에 저장할 수 있다.
  - 근거: “So it might get some data. If you're adding two numbers, it might get two numbers from memory. It might do some operations, and it might store data back into memory.”
- `18:35` 연산이 끝나면 프로그램 카운터를 1 증가시켜 다음 명령어로 넘어가고, 이 방식으로 명령어를 하나씩 {순서대로|원문: linearly} 실행한다.
  - 근거: “And after it's done, the ALU is going to go back, and the program counter is going to increase by one, which means that we're going to go to the next sequence in the instruction set. ⟨OK?⟩ And it just goes ⟨linearly.⟩ ⟨It⟩ ⟨goes⟩ ⟨linearly⟩ instruction by instruction.”
- `18:53` 어떤 명령어는 두 값이 같은지 또는 한 값이 다른 값 이상인지 검사하며, 검사 결과는 참이나 거짓이다.
  - 근거: “There might be one particular instruction that does some sort of test. It's going to say, is this particular value greater or equal to or the same as this other particular value? So that's a test, an example of a test. And the test is going to either return true or false.”
- `19:17` 검사 결과에 따라 다음 명령어로 진행하거나 프로그램 카운터를 맨 처음으로 되돌릴 수 있다.
  - 근거: “And depending on the result of that test, you might either go to the next instruction, or you might set the program counter to go all the way back to the beginning, and so on.”
- `19:25` 이처럼 제어 흐름에 따라 명령어를 건너뛰거나 처음부터 다시 시작할 수 있다.
  - 근거: “So you're not just sort of linearly stepping through all the instructions. There might be some control flow involved, where you might skip an instruction, or start from the beginning, or so on.”
- `19:35` 마지막 명령어까지 실행한 뒤에는 결과를 출력할 수 있다.
  - 근거: “And after you're done, when you've finished executing the last instruction, then you might output something.”
- `19:43` 컴퓨터는 기본적으로 이런 방식으로 작동하고…
  - 근거: “So that's really the basic way. ⟨That⟩ a computer works. So”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[18:09|1089.4s] the program counter starts at the first sequence. It starts at the sequence, at the first instruction. [18:18|1098.2s] It gets what the instruction is, and it sends it to the ALU. The ALU asks, what are we doing operations on here? What's happening? [18:26|1106.8s] So it might get some data. If you're adding two numbers, it might get two numbers from memory. It might do some operations, and it might store data back [18:35|1115.7s] into memory. And after it's done, the ALU is going to go back, and the program counter is going to increase by one, which [18:44|1124.4s] means that we're going to go to the next sequence in the instruction set. ⟨OK?⟩ And it just goes ⟨linearly.⟩ ⟨It⟩ ⟨goes⟩ ⟨linearly⟩ instruction by instruction. [18:53|1133.3s] There might be one particular instruction that does some sort of test. It's going to say, is this particular value [19:06|1146.7s] greater or equal to or the same as this other particular value? So that's a test, an example of a test. And the test is going to either return true or false. [19:17|1157.5s] And depending on the result of that test, you might either go to the next instruction, or you might set the program counter [19:25|1165.9s] to go all the way back to the beginning, and so on. So you're not just sort of linearly stepping through all the instructions. There might be some control flow involved, [19:35|1175.2s] where you might skip an instruction, or start from the beginning, or so on. And after you're done, when you've finished executing the last instruction, [19:43|1183.8s] then you might output something. So that's really the basic way. ⟨That⟩ a computer works. [19:52|1192.5s] So

</details>

## [19:52–20:18] 슬라이드 15: STORED PROGRAM COMPUTER

- `19:53` 저장 프로그램 컴퓨터는 실행할 명령어의 순서를 내부에 저장한다.
  - 근거: “just to recap, you have the stored program computer that contains these sequences of instructions.”
- `19:53` 기본 명령에는 덧셈과 뺄셈, 논리 연산, 두 값이 같은지 또는 한 값이 더 작은지 비교하는 검사, 데이터 저장과 이동이 포함된다.
  - 근거: “The primitive operations that it can do are addition, subtraction, logic operations, tests, which are something equal to something else, something less than, and so on, and moving data. So storing data, moving data around, and things like that.”
- `20:13` 인터프리터는 각 명령어를 하나씩 처리하고…
  - 근거: “And the interpreter goes through every instruction”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[19:52|1193.0s] just to recap, you have the stored program computer that contains these sequences of instructions. The primitive operations that it can do are addition, subtraction, logic operations, tests, [20:05|1205.8s] which are something equal to something else, something less than, and so on, and moving data. So storing data, moving data around, and things like that. [20:13|1213.9s] And the interpreter goes through every instruction

</details>

## [20:18–20:28] 슬라이드 15: STORED PROGRAM COMPUTER (슬라이드 정렬 수정: 자동 정렬은 16, 이유: 20:18부터는 직전 발화에 이어 인터프리터가 다음 명령으로 진행하거나 명령을 건너뛰고 반복하는 제어 흐름을 설명한다.)

- `20:18` 이어서 다음 명령어로 갈지, 명령어를 건너뛸지, 또는 반복할지 결정한다.
  - 근거: “⟨and⟩ decides whether you're going to go to the next instruction, skip instructions, or repeat instructions, and so on.”

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[20:18|1218.2s] ⟨and⟩ decides whether you're going to go to the next instruction, skip instructions, or repeat instructions, and so on.

</details>

## [20:28–21:47] 슬라이드 16: BASIC PRIMITIVES

- `20:28` 앨런 튜링은 여섯 개의 기본 명령으로 계산할 수 있는 것은 무엇이든 계산할 수 있음을 보였다.
  - 근거: “And in fact, Alan Turing was a really great computer scientist. He showed that you can compute anything using the six primitives.”
- `20:37` 여섯 명령은 왼쪽으로 이동하기, 오른쪽으로 이동하기, {읽기, 쓰기|원문: read right}, 훑기, 아무것도 하지 않기다.
  - 근거: “And the six primitives ⟨are⟩ move left, move right, read right, scan, and do nothing.”
- `20:46` 이 여섯 명령과 테이프 하나로 계산 가능한 것을 계산할 수 있다는 설명이다.
  - 근거: “⟨So⟩ using those six primitives, ⟨you⟩ ⟨have⟩ those six instructions and a piece of tape. He showed that you can compute anything.”
- `20:57` 프로그래밍 언어는 더 편리한 기본 연산을 제공하므로, 프로그래머가 이 여섯 명령만으로 코드를 작성할 필요는 없다.
  - 근거: “And using those six instructions, programming languages came about that created a more convenient set of primitives. So you don't have to program in only these six commands.”
- `21:12` 예를 들어 파이썬에서 계산할 수 있는 것은 이론적으로 다른 프로그래밍 언어로도 같은 계산을 하는 프로그램을 만들 수 있다.
  - 근거: “And one interesting thing, or one really important thing that came about from these six primitives, is that, ⟨if⟩ you can compute something in Python, let's say, if you write a program that computes something in Python, then in theory, you can write a program that computes the exact same thing in any other language.”
- `21:39` 기본 연산의 집합이 있으면…
  - 근거: “So once you have your set of primitives,”
- [보충: 20:37~20:47의 명령 나열에서 ‘읽기, 쓰기’는 문맥에 따른 해석이다. 해당 부분은 원음에서 직접 확인할 수 있도록 시각을 남겼다.]

<details><summary>원문 층 (Whisper, 수정 없음)</summary>

[20:28|1228.2s] ⟨OK.⟩ So we've talked about primitives. And in fact, Alan Turing was a really great computer scientist. He showed that you can compute anything [20:37|1237.0s] using the six primitives. And the six primitives ⟨are⟩ move left, move right, read right, [20:46|1246.1s] scan, and do nothing. ⟨So⟩ using those six primitives, ⟨you⟩ ⟨have⟩ those six instructions and a piece of tape. He showed that you can compute anything. [20:57|1257.6s] And using those six instructions, programming languages came about that created a more convenient set of primitives. So you don't have to program in only these six commands. [21:11|1272.0s] And one interesting thing, or one really important thing that came about from these six primitives, is that, ⟨if⟩ you can compute something in Python, [21:22|1282.1s] let's say, if you write a program that computes something in Python, then in theory, you can write a program that computes the exact same thing [21:31|1291.0s] in any other language. And that's a really powerful statement. Think about that today when you review your slides. [21:39|1299.1s] Think about that again, and that's really powerful. So once you have your set of primitives,

</details>

## 슬라이드 정렬 수정 기록

| 구간 | 자동 정렬 | 바뀜 | 이유 |
|---|---|---|---|
| 20:28–21:47 | 16 | 16 → 16 | 20:28부터 기본 연산과 앨런 튜링을 설명하므로 여기서 슬라이드 16이 시작된다. |
| 20:18–20:28 | 16 | 16 → 15 | 20:18부터는 직전 발화에 이어 인터프리터가 다음 명령으로 진행하거나 명령을 건너뛰고 반복하는 제어 흐름을 설명한다. |
| 19:52–20:18 | 15 | 15 → 15 | 19:52의 요약부터 저장 프로그램 컴퓨터의 원시 명령과 인터프리터를 정리하는 슬라이드 15에 해당한다. |
| 18:09–19:52 | 15 | 15 → 14 | 18:09부터는 앞 구간에서 소개한 프로그램 카운터, 메모리, 산술 논리 장치와 출력이 어떻게 맞물리는지 기본 구조 그림에 따라 설명한다. |
| 12:41–14:28 | 11 | 11 → 11 | 12:41에 선언적 지식과 절차적 지식의 차이를 수치 예로 소개하며 제곱근 설명을 시작한다. |
| 11:48–12:41 | 11 | 11 → 10 | 11:48부터 당첨 번호 75의 응답자를 찾고 추첨 예를 마무리하므로 슬라이드 10의 마지막 단계다. |
| 06:53–08:33 | 9 | 9 → 9 | 06:53에 강의 운영 소개를 마치고 컴퓨터의 두 가지 기본 기능을 질문하며 슬라이드 9의 주제를 시작한다. |
| 05:18–06:53 | 9 | 9 → 8 | 05:18부터 읽기 쉽고 모듈화된 코드와 알고리즘 효율 비교 등 앞 슬라이드의 강의 주제 소개를 이어 간다. |
