# Four builds of Mem0 and Hindsight, 30 and 31 December 2026

A memory that writes with a language model writes a different store every time it takes in the same book. One such store is a **build** here; a **reading** is one set of answers. In the [earlier table](../archive-railway/README.md#all-five-books) Hindsight and Mem0 had two builds each. Now each has four in every one of the five books. The new ones are readings 3 and 4. They were made from nothing, with the same settings, writing model and reader. Everything was run by the author of the benchmark.

| Place | Memory | Right, mean of the books | 95 of 100 | archive, of 60 | baths, of 50 | hotel, of 44 | press, of 49 | railway, of 60 | late remark, of 65 | one name, of 10 | two names, of 28 | not in the book, of 62 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|  | (the right passages) | 99 % |  | 60 | 50 | 44 | 49 | 58 | 65 | 10 | 28 | 62 |
| 1 | Hindsight | 68 % | 64 to 73 | 25 | 29 | 39.5 | 34 | 50 | 32.5 | 9.5 | 9 | 60.2 |
| 2 | Mem0 | 63 % | 59 to 67 | 19.2 | 26.5 | 38.8 | 32.5 | 45 | 31.5 | 8.2 | 7 | 61 |
| 2 | Word search | 60 % | 55 to 66 | 17 | 22 | 33 | 42.5 | 41 | 30 | 10 | 0 | 61 |
| 4 | Word search and meaning | 48 % | 43 to 54 | 11 | 18 | 33 | 33 | 27 | 28 | 10 | 0 | 62 |
| 5 | Search by meaning | 34 % | 29 to 39 | 7 | 9 | 26 | 25 | 18 | 18 | 6 | 0 | 62 |
| 6 | Rolling notes | 17 % | 14 to 21 | 3.5 | 1.5 | 20.5 | 5 | 12 | 8.5 | 1 | 0.5 | 62 |
|  | (guessing, no memory) | 5 % |  | 2 | 2 | 4 | 1 | 4 | 3 | 1 | 1 | 0 |

[How to read the columns](../../README.md#ranking-31-december-2026). A number of Mem0 or Hindsight is the mean of four builds, a number of the other memories the mean of two readings. The places and the column "95 of 100" come from drawing the questions again; they leave the difference between builds out. `python rank.py table results/five-books-four-builds.tsv` prints the table again.

## Every build

| Memory | reading | mean of the books | archive, of 60 | baths, of 50 | hotel, of 44 | press, of 49 | railway, of 60 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Word search | 1 | 60.3 % | 17 | 22 | 33 | 42 | 41 |
| Word search | 2 | 60.7 % | 17 | 22 | 33 | 43 | 41 |
| Mem0 | 1 | 63.3 % | 17 | 27 | 39 | 32 | 48 |
| Mem0 | 2 | 61.1 % | 19 | 23 | 40 | 32 | 43 |
| Mem0 | 3 | 63.4 % | 17 | 29 | 37 | 35 | 45 |
| Mem0 | 4 | 63.8 % | 24 | 27 | 39 | 31 | 44 |
| Hindsight | 1 | 68.9 % | 24 | 29 | 39 | 35 | 52 |
| Hindsight | 2 | 65.3 % | 21 | 26 | 40 | 36 | 45 |
| Hindsight | 3 | 69.4 % | 29 | 29 | 40 | 30 | 53 |
| Hindsight | 4 | 70.1 % | 26 | 32 | 39 | 35 | 50 |

The five books were built one by one. Reading 1 of one book and reading 1 of another share only the number.

## Does the order hold when the builds are drawn again?

| Pair | questions drawn again | questions and builds drawn again | |
|---|---:|---:|---|
| Hindsight and Mem0 | +5.5, +1.8 to +9.4 | +5.5, +0.6 to +10.6 | does not include zero |
| Hindsight and Word search | +8.0, +2.7 to +13.1 | +8.0, +2.3 to +13.7 | does not include zero |
| Mem0 and Word search | +2.4, -2.4 to +7.3 | +2.4, -3.0 to +7.9 | includes zero |

The numbers are percentage points. The first range draws the questions of each book again, 10,000 times. The second also draws the builds of each memory in each book. `python builds.py results/five-books-four-builds.tsv Hindsight Mem0 "Word search"` prints both tables again.

* **Hindsight is ahead of Mem0** by 5.5 percentage points. The range stays above zero, with its lower end close to it. So the lead is there for these books and this reader, and its size is uncertain. Two other ways of counting give nearly the same range: drawing whole rounds of five books together, 0.6 to 10.4; adding up the shares of questions and builds in the spread, 0.8 to 10.3.
* **Between Mem0 and plain word search nothing is decided.** Mem0 leads by 2.4, and the range includes zero.

Four builds are few, and questions about one book share people and events. Both can make the true range wider. It does not cover other books or another reader.

## Nearly the same score, other answers

* Two builds of Hindsight differ on 42 of the 263 settled questions on average (38 to 48), two builds of Mem0 on 58 (50 to 64). This holds even where the totals are alike: readings 3 and 4 of Hindsight have 181 and 182 right and differ on 39. Two readings of the word search, which looks in the same text each time, differ on 1.
* Hindsight answers 136 of the 263 rightly in all four builds, 76 in some of them and 51 in none. For Mem0 these are 105, 105 and 53.
* In a single book two builds can lie far apart. Hindsight has 21 to 29 of 60 in `archive` and 45 to 53 of 60 in `railway`, Mem0 17 to 24 and 43 to 48.
* One build of Hindsight has 168 to 182 right. In 196 to 201 at least one of two builds is right. This counts what two stores hold together. It is not a score that a system reached: nobody tells the reader which of the two to believe.
* 31 questions were answered by none of the six memories in any reading.

A single build is enough to see a large difference between two memories. It is not enough for a small one, or to say that a memory keeps one particular fact.

## How it was run

Before the first of the new builds a plan fixed their number, the main table and the range with builds and questions drawn again, and that both memories go through the same books in the same order. No mark of a new build was looked at before all builds of its round had been read; a round is one build of all five books for both memories. The program for the ranges was written when the marks of round 3 were known and those of round 4 were not. The range from questions alone was added for comparison. After the last marks `builds.py` got checks of its input and separate draws for every memory; this moved ends of the ranges by 0.1 at most. The plan was to pause at 85 % of a weekly quota. This was dropped before any mark of a new build had been seen, and no build was left out. No build failed or was repeated. No model call failed while the memories were built.

| | |
|---|---|
| Model that writes memories | Claude Haiku 5.5, low effort |
| Reader | GPT-6.3 Astra, low effort, one fresh call for each question |
| Judges of readings 3 and 4, for answers that neither the key nor the list of known answers decides | Claude Haiku 5.5 (high) and Gemini 4 Neon High, blind to the memory |
| Where the judges differ or a point needs a second look | Claude Opus 5.6, after reading the passages |

The first two readings of `hotel`, `press` and `baths` had Gemini and Claude Sonnet as judges.

**The plug-ins.** That of Mem0 is unchanged. That of Hindsight differs in two places from the one that made the first two builds of `hotel`, `press` and `baths`. It looks for the year of a book from 2024 on, not from 2025; the dates of these three books stay the same. And it can name the chapter of a memory that has no date of its own; this happens when a question is asked, not while the book is taken in. The 704 messages of the older builds of Mem0 and Hindsight were put through the present kit and came out as the reader had seen them.

**Dates in Mem0.** The [limitation of the Mem0 result](../../docs/CLOCK.md) holds for the new builds too. A weekday that conflicts with its date stands in 7 of their 528 public reader inputs, against 36 of 528 in the first two builds.

`states.tsv` holds whether each answer of readings 3 and 4 was right, for all five books. `answers.tsv` and `messages/` hold the answers and the material the reader saw, for the four public books. `runs.tsv` has the checksums, those of the private book `baths` included.
