# 슬라이드 정렬 라벨 검수표

Claude가 자막과 슬라이드 텍스트를 대조해 만든 **초안**입니다. 평가의 정답으로 쓰기 전에 사람이 확인해야 합니다.

검수 방법: 시각 링크를 누르면 YouTube 영상이 그 슬라이드가 시작되는 순간부터 재생됩니다.
슬라이드 PDF의 해당 페이지와 비교해서, 경계가 맞으면 그대로 두고 틀리면 `판정` 칸에 맞는 슬라이드나 시각을 적어 주세요.
`medium` 표시는 제가 확신이 낮은 경계라 먼저 보시면 됩니다.
`영상 확인 ✓`는 영상이 슬라이드 화면으로 전환된 프레임에서 그 슬라이드가 실제로 보인 구간입니다(`docs/review/visual_check.md`).
슬라이드 내용은 확인됐으니, 이 구간은 시작 시각만 보면 됩니다. 표는 확인이 필요한 구간부터 나열했습니다.

## MIT 6.0001 Fall 2016, Lecture 1: What is Computation?

- 슬라이드 PDF: `data/raw/ocw-6.0001/lec01/slides.pdf`
- 강의에서 다루지 않은 슬라이드(초안): [3, 4, 5, 35]
- 구간 31개 중 영상 프레임으로 확인된 구간 18개, 사람 확인이 필요한 구간 13개

| 영상 확인 | 확신 | 슬라이드 | 시작 | 이 시점에 하는 말 | 판정 |
|---|---|---|---|---|---|
|  | medium | p6 FAST PACED COURSE | [02:09](https://www.youtube.com/watch?v=nykOeWgQcHM&t=127s) | It's true. This is a really fast-paced course | |
|  | medium | p13 COMPUTERS ARE MACHINES | [15:34](https://www.youtube.com/watch?v=nykOeWgQcHM&t=932s) | We're dealing with computers. | |
|  | high | p1 WELCOME! | [00:29](https://www.youtube.com/watch?v=nykOeWgQcHM&t=27s) | All right. Let's begin. | |
|  | high | p9 WHAT DOES A COMPUTER DO | [06:54](https://www.youtube.com/watch?v=nykOeWgQcHM&t=412s) | Let's start by talking at a high level what does a computer do. | |
|  | high | p10 TYPES OF KNOWLEDGE | [08:40](https://www.youtube.com/watch?v=nykOeWgQcHM&t=518s) | Let's go into the types of knowledge. | |
|  | high | p11 A NUMERICAL EXAMPLE | [12:41](https://www.youtube.com/watch?v=nykOeWgQcHM&t=759s) | Here's a numerical example that shows | |
|  | high | p12 WHAT IS A RECIPE | [14:23](https://www.youtube.com/watch?v=nykOeWgQcHM&t=861s) | What we saw for the imperative knowledge in the previous numerical example | |
|  | high | p18 ASPECTS OF LANGUAGES | [22:08](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1326s) | Let's do a little bit of a parallel with English | |
|  | high | p21 ASPECTS OF LANGUAGES | [24:36](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1474s) | Once you have created these expressions that | |
|  | high | p24 OBJECTS | [29:15](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1753s) | Now we're going to start talking about Python. | |
|  | high | p25 SCALAR OBJECTS | [30:58](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1856s) | Here's the list of all of the scalar objects in Python. | |
|  | high | p26 TYPE CONVERSIONS (CAST) | [31:52](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1910s) | If you happen to want to convert between two different types | |
|  | high | p30 SIMPLE OPERATIONS | [35:41](https://www.youtube.com/watch?v=nykOeWgQcHM&t=2139s) | These operations have the typical precedence | |
| ✓ | medium | p14 BASIC MACHINE ARCHITECTURE MEMORY | [17:16](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1034s) | The basic machine architecture | |
| ✓ | medium | p19 ASPECTS OF LANGUAGES | [22:49](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1367s) | In English, we can say something like | |
| ✓ | high | p2 TODAY | [01:17](https://www.youtube.com/watch?v=nykOeWgQcHM&t=75s) | Today we're going to go over some basic administrivia | |
| ✓ | high | p7 PRACTICE PROBLEM | [03:41](https://www.youtube.com/watch?v=nykOeWgQcHM&t=219s) | So this is pretty much a roadmap | |
| ✓ | high | p8 TOPICS | [04:35](https://www.youtube.com/watch?v=nykOeWgQcHM&t=273s) | So what are the things we're going to learn in this class? | |
| ✓ | high | p15 STORED PROGRAM COMPUTER | [19:53](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1191s) | Just to recap, you have the stored program computer | |
| ✓ | high | p16 BASIC PRIMITIVES | [20:28](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1226s) | So we've talked about primitives. And in fact, Alan Turing | |
| ✓ | high | p17 CREATING RECIPES | [21:45](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1303s) | Once you have your set of primitives for a particular language | |
| ✓ | high | p20 ASPECTS OF LANGUAGES | [23:28](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1406s) | So once you've created these phrases, or these expressions | |
| ✓ | high | p22 WHERE THINGS GO WRONG | [26:03](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1561s) | That's where things can go wrong. | |
| ✓ | high | p23 PYTHON PROGRAMS | [28:12](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1690s) | So then Python programs are going to be sequences | |
| ✓ | high | p27 PRINTING TO CONSOLE | [32:45](https://www.youtube.com/watch?v=nykOeWgQcHM&t=1963s) | One of the most important things that you can do | |
| ✓ | high | p28 EXPRESSIONS | [34:09](https://www.youtube.com/watch?v=nykOeWgQcHM&t=2047s) | We talked a little bit about objects. | |
| ✓ | high | p29 OPERATORS ON ints and floats | [34:30](https://www.youtube.com/watch?v=nykOeWgQcHM&t=2068s) | And these are some operators you can do on ints and floats. | |
| ✓ | high | p31 BINDING VARIABLES AND VALUES | [36:03](https://www.youtube.com/watch?v=nykOeWgQcHM&t=2161s) | So we have ways of creating expressions. | |
| ✓ | high | p32 ABSTRACTING EXPRESSIONS | [37:44](https://www.youtube.com/watch?v=nykOeWgQcHM&t=2262s) | So why do we want to give names to expressions? | |
| ✓ | high | p33 PROGRAMMING vs MATH | [38:45](https://www.youtube.com/watch?v=nykOeWgQcHM&t=2323s) | I do want to make a note about programming versus math. | |
| ✓ | high | p34 CHANGING BINDINGS | [39:53](https://www.youtube.com/watch?v=nykOeWgQcHM&t=2391s) | Once we've created expressions, and we have these assignments | |

## MIT 6.0001 Fall 2016, Lecture 6: Recursion and Dictionaries

- 슬라이드 PDF: `data/raw/ocw-6.0001/lec06/slides.pdf`
- 강의에서 다루지 않은 슬라이드(초안): [2, 58]
- 구간 47개 중 영상 프레임으로 확인된 구간 16개, 사람 확인이 필요한 구간 31개

| 영상 확인 | 확신 | 슬라이드 | 시작 | 이 시점에 하는 말 | 판정 |
|---|---|---|---|---|---|
|  | medium | p5 RECURSION | [02:08](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=126s) | But I want to start with recursion. | |
|  | medium | p15 MATHEMATICAL INDUCTION | [17:10](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1028s) | Let's look at mathematical induction | |
|  | medium | p19 TOWERS OF HANOI | [22:10](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1328s) | Could you write code for this? | |
|  | medium | p20 def printMove(fr, to): | [23:11](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1389s) | and there's the code. Dead trivial | |
|  | medium | p22–31 Demo courtesy of Prof. Denny Freeman and | [25:30](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1528s) | The idea is, I start off with two immature rabbits | |
|  | medium | p33 FIBONACCI | [27:19](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1637s) | So now I need two base cases | |
|  | medium | p44 A PYTHON DICTIONARY | [36:02](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2160s) | So let me show you some examples. First of all, to create a dictionary | |
|  | medium | p55 INEFFICIENT FIBONACCI | [46:25](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2783s) | It's actually incredibly inefficient | |
|  | medium | p57 EFFICIENCY GAINS | [47:17](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2835s) | Different way of thinking about it, and the reason this is really nice | |
|  | high | p1 RECURSION, DICTIONARIES | [00:31](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=29s) | Ladies and gentlemen, I'd like to get started. | |
|  | high | p4 TODAY | [01:42](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=100s) | Today we're going to take a different direction | |
|  | high | p9 a*b = a + a + a + a + ... + a | [07:43](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=461s) | Now, let's think about this a different way. | |
|  | high | p10 FACTORIAL | [09:24](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=562s) | OK, let's look at another example. Classic problem in recursion | |
|  | high | p14 INDUCTIVE REASONING | [15:54](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=952s) | Right, one more example, how do we really know our recursive code works? | |
|  | high | p16 EXAMPLE OF INDUCTION | [17:58](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1076s) | but let me show you a simple example of this, one that you may have seen | |
|  | high | p17 RELEVANCE TO CODE? | [19:27](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1165s) | What does it have to do with programming? | |
|  | high | p18 TOWERS OF HANOI | [20:12](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1210s) | OK, you may be wondering what I'm doing with these wonderful high tech toys | |
|  | high | p32 FIBONACCI | [26:11](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1569s) | Well here's another way of thinking about it, after the first month | |
|  | high | p34 FIBONACCI | [27:30](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1648s) | there's a nice little piece of code | |
|  | high | p35 RECURSION ON NON- NUMERICS | [29:13](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1751s) | Let's go on and look at one more example of doing recursion | |
|  | high | p38 def isPalindrome(s): | [31:14](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1872s) | How would I write it? | |
|  | high | p39 DIVIDE AND CONQUER | [32:48](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1966s) | Notice again, what I'm doing here. I'm doing divide-and-conquer. | |
|  | high | p40 DICTIONARIES | [33:28](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2006s) | OK, let's switch gears | |
|  | high | p42 HOW TO UPDATE/RETRIEVE STUDENT INFO | [34:37](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2075s) | Getting a grade out takes a little bit of work | |
|  | high | p43 A BETTER AND CLEANER WAY A DICTIONARY | [35:27](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2125s) | It would be nice if I had a better way to do it | |
|  | high | p47 DICTIONARY OPERATIONS | [38:18](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2296s) | Let me show you a couple of other things about dictionaries. | |
|  | high | p48 DICTIONARY KEYS and VALUES | [39:11](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2349s) | Here are the key things to keep in mind about dictionaries. | |
|  | high | p50 EXAMPLE: 3 FUNCTIONS TO ANALYZE SONG LYR | [40:47](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2445s) | OK, I want to do two last things | |
|  | high | p53 LEVERAGING DICTIONARY PROPERTIES | [45:10](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2708s) | The last thing I want to do then is say, I want to see how often the words appear. | |
|  | high | p54 FIBONACCI RECURSIVE CODE | [46:19](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2777s) | Very last one, there's Fibonacci | |
|  | high | p56 FIBONACCI WITH A DICTIONARY | [46:51](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2809s) | I can improve it by using a dictionary | |
| ✓ | medium | p36 SOLVING RECURSIVELY? | [30:01](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1799s) | Again, I want to think about it recursively, so here's what I'm going to do. | |
| ✓ | medium | p37 EXAMPLE | [30:56](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1854s) | OK? So it says to check is this | |
| ✓ | medium | p41 HOW TO STORE STUDENT INFO | [33:48](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2026s) | So one of the ways I could do it | |
| ✓ | high | p3 LAST TIME | [00:53](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=51s) | OK last time Ana introduced | |
| ✓ | high | p6 WHAT IS RECURSION? | [03:46](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=224s) | So let's look at it more seriously. What is recursion? | |
| ✓ | high | p7 ITERATIVE ALGORITHMS SO FAR | [05:25](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=323s) | OK, let's look at an example, and to set the stage | |
| ✓ | high | p8 MULTIPLICATION ITERATIVE SOLUTION | [05:50](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=348s) | I know it's trivial, but bear with me. | |
| ✓ | high | p11 RECURSIVE FUNCTION | [10:27](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=625s) | So let's look at it. There is my definition for fact | |
| ✓ | high | p12 SOME OBSERVATIONS | [13:42](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=820s) | A couple of observations, notice how each recursive call | |
| ✓ | high | p13 ITERATION vs.  RECURSION | [14:35](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=873s) | But let me first show you side by side the two different versions of factorial. | |
| ✓ | high | p21 RECURSION WITH MULTIPLE BASE CASES | [24:37](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=1475s) | Let me show you one other example of recursion that runs a little bit differently. | |
| ✓ | high | p45 'Ana' | [36:52](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2210s) | So once we've got them indexing now is similar to a list | |
| ✓ | high | p46 DICTIONARY OPERATIONS | [37:19](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2237s) | Other things we can do with dictionaries, we can add entries | |
| ✓ | high | p49 list | [40:23](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2421s) | So if I compare these two | |
| ✓ | high | p51 CREATING A DICTIONARY | [41:49](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2507s) | So let's write the code to do that. | |
| ✓ | high | p52 USING THE DICTIONARY | [44:09](https://www.youtube.com/watch?v=WPSeyjX1-4s&t=2647s) | So here's the next thing I want to do, how do I | |

## MIT 6.0001 Fall 2016, Lecture 10: Understanding Program Efficiency, Part 1

- 슬라이드 PDF: `data/raw/ocw-6.0001/lec10/slides.pdf`
- 강의에서 다루지 않은 슬라이드(초안): [39]
- 구간 40개 중 영상 프레임으로 확인된 구간 10개, 사람 확인이 필요한 구간 30개

| 영상 확인 | 확신 | 슬라이드 | 시작 | 이 시점에 하는 말 | 판정 |
|---|---|---|---|---|---|
|  | medium | p2 Today | [01:49](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=107s) | Today and Monday, we're going to take a little bit of a different look | |
|  | medium | p3 WANT TO UNDERSTAND EFFICIENCY OF PROGRAM | [04:09](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=247s) | Before we do though, let's maybe ask the obvious question | |
|  | medium | p9 COUNTING OPERATIONS IS BETTER, BUT STILL | [16:40](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=998s) | As the government says | |
|  | medium | p24 COMPLEXITY CLASSES ORDERED LOW TO HIGH | [37:03](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2221s) | Just to remind you why these orders of growth matter | |
|  | medium | p26 LINEAR COMPLEXITY | [38:54](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2332s) | So now what we want to do, both for the rest of today | |
|  | medium | p34 QUADRATIC COMPLEXITY | [47:44](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2862s) | Order of growth. Outer loop | |
|  | medium | p36 QUADRATIC COMPLEXITY | [49:45](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2983s) | What I want it to see is what's the order of growth. | |
|  | medium | p37 O() FOR NESTED LOOPS | [50:56](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=3054s) | So what you see in general | |
|  | high | p1 UNDERSTANDING PROGRAM | [00:24](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=22s) | OK, folks. Welcome back. | |
|  | high | p4 WANT TO UNDERSTAND EFFICIENCY OF PROGRAM | [08:08](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=486s) | What are the challenges in doing that | |
|  | high | p7 TIMING PROGRAMS IS INCONSISTENT | [11:08](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=666s) | Here's the problem with that. | |
|  | high | p9 COUNTING OPERATIONS IS BETTER, BUT STILL | [15:43](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=941s) | So if I was counting operations, what could I say about it? | |
|  | high | p10 STILL NEED A BETTER WAY | [18:22](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1100s) | So what can we say here? Timing and counting | |
|  | high | p11 STILL NEED A BETTER WAY | [18:58](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1136s) | So here's what we're going to do. We're going to introduce orders of growth. | |
|  | high | p12 NEED TO CHOOSE WHICH INPUT TO USE TO EVA | [19:50](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1188s) | So to do that, we've got to do a couple of things. | |
|  | high | p13 DIFFERENT INPUTS CHANGE HOW THE PROGRAM  | [21:06](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1264s) | But in some cases, the amount of time the code takes is going to depend on the input. | |
|  | high | p14 BEST, AVERAGE, WORST CASES | [23:11](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1389s) | So to say it in a little bit different way, let's go back to my example. | |
|  | high | p15 ORDERS OF GROWTH | [24:26](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1464s) | And we're about ready to start talking about orders of growth | |
|  | high | p16 MEASURING ORDER OF GROWTH: BIG OH NOTATI | [26:09](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1567s) | So here's the notation we're going to use. It's called Big O notation. | |
|  | high | p18 WHAT DOES O(N) MEASURE? | [29:48](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1786s) | So what does o of n measure? | |
|  | high | p20 TYPES OF ORDERS OF GROWTH | [32:36](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1954s) | And to see it visually, here are the differences | |
|  | high | p21 ANALYZING PROGRAMS AND THEIR COMPLEXITY | [33:22](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2000s) | So here's how we're going to reason about it. | |
|  | high | p22 ANALYZING PROGRAMS AND THEIR COMPLEXITY | [34:50](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2088s) | Second one I'm going to use is called the law of multiplication. | |
|  | high | p27 LINEAR SEARCH ON UNSORTED LIST | [39:33](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2371s) | Here's another version of searching. | |
|  | high | p28 CONSTANT TIME LIST ACCESS | [41:46](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2504s) | If you think about it, I cheated. | |
|  | high | p29 LINEAR SEARCH ON SORTED LIST | [43:53](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2631s) | Now, suppose I tell you that the list is sorted. | |
|  | high | p31 LINEAR COMPLEXITY | [45:52](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2750s) | We already looked at fact iter. | |
|  | high | p32 NESTED LOOPS | [46:17](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2775s) | Standard loops, typically linear. | |
|  | high | p35 QUADRATIC COMPLEXITY | [49:05](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2943s) | We could similarly do intersection. | |
|  | high | p38 THIS TIME AND NEXT TIME | [51:06](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=3064s) | And so what we've done then is we've started to build up examples. | |
| ✓ | high | p5 HOW TO EVALUATE EFFICIENCY OF PROGRAMS | [09:08](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=546s) | So here are three ways I might do it. | |
| ✓ | high | p6 TIMING A PROGRAM | [10:21](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=619s) | But let's look at those. Timing. | |
| ✓ | high | p8 COUNTING OPE | [12:34](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=752s) | Got rid of the first one. Let's abstract that. | |
| ✓ | high | p8 COUNTING OPE | [16:02](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=960s) | Let me show you what I mean by that by backing up for a second. | |
| ✓ | high | p17 EXACT STEPS vs O() | [26:47](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1605s) | Let's see how we go from counting operations to getting to orders of growth. | |
| ✓ | high | p19 SIMPLIFICATION EXAMPLES | [30:11](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=1809s) | So here are some examples. | |
| ✓ | high | p23 COMPLEXITY CLASSES | [36:29](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2187s) | So what you're going to see is there's a set of complexity classes. | |
| ✓ | high | p25 COMPLEXITY GROWTH CLASS | [37:11](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2229s) | Here is the difference between constant log, linear | |
| ✓ | high | p30 LINEAR COMPLEXITY | [45:08](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2706s) | So lurching through a list | |
| ✓ | high | p33 QUADRATIC COMPLEXITY | [46:32](https://www.youtube.com/watch?v=o9nW0uBqvEo&t=2790s) | Suppose I gave you two lists composed of integers | |
