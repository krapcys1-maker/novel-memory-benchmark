# The sixth book, hidden: results of 1 January 2027

The tables call this book `hidden`. It was written for this benchmark in December 2026 and stays private, as `baths` does: no sentence, question, answer or key of it is published. That makes it hard to tune a memory to it, and there is no public copy that a model could have learned. It has 36 chapters and 122,923 words. 84 questions have a settled answer, 16 ask for something the book does not say. Everything was written and run by the author of the benchmark.

On average the six memories score lower here than in any other of the six books. 40 of the 84 questions join two or more facts told in different places, and 10 more use another name than the story mostly does.

| Place | Memory | Right, mean of the books | 95 of 100 | hidden, of 84 | not in the book, of 16 |
|---:|---|---:|---:|---:|---:|
|  | (the right passages) | 100 % |  | 84 | 16 |
| 1 | Hindsight | 39 % | 29 to 48 | 32.5 | 15.8 |
| 2 | Mem0 | 32 % | 24 to 40 | 26.8 | 16 |
| 2 | Word search | 24 % | 15 to 34 | 20.5 | 16 |
| 3 | Word search and meaning | 20 % | 12 to 29 | 16.5 | 16 |
| 5 | Search by meaning | 8 % | 2 to 14 | 7 | 16 |
|  | (guessing, no memory) | 6 % |  | 5 | 0 |
| 6 | Rolling notes | 1 % | 0 to 3 | 1 | 16 |

A number of Mem0 or Hindsight is the mean of four builds, a number of the other memories the mean of two readings. The places come from drawing the questions again; when the builds are drawn again too, this book does not settle the order of Hindsight and Mem0. [How to read the columns](../../README.md#ranking-1-january-2027).

## What it shows

* **Every memory does badly when facts must be joined.** Of the 40 questions that join two or more facts, Hindsight answers 4, Mem0 3.2, word search 3 and guessing without the book 1. The nine questions that join three facts were never answered by any memory. With the right passages the reader answers all 40.
* **Single facts come out much better.** Of the 26 questions about one fact or one matter in time, Hindsight has 22.5, Mem0 18.2 and word search 14; the other three have 11, 5 and 1.
* **Hindsight is clearly ahead of word search, not clearly ahead of Mem0.** It leads Mem0 by 6.8 percentage points. With the builds drawn again the range includes zero. Over all six books together the lead is 5.8 points and the range stays above zero.
* **Two builds differ here too.** Two builds of Hindsight differ on 12 of the 84 questions on average, two builds of Mem0 on 19. One build of Mem0 has 20 right, another 32.
* Over all readings, none of the six memories answered 32 of the 84 questions rightly.

Why the joined questions fail can be counted for the word search, because it hands over the text itself. It shows all the passages that decide the answer for 4 of the 40 questions, and 3 of these are answered rightly. For 29 it shows a part of them and for 7 none, and not one of these 36 is right. Each memory got one question and gave one list, as in the other books. A system that searches again with what it found first was not tested.

## By kind of question

| Kind | Questions | (the right passages) | Word search | Search by meaning | Word search and meaning | Rolling notes | Mem0 | Hindsight | (guessing, no memory) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| a full set | 8 | 8 | 3.5 | 2 | 3.5 | 0 | 4.2 | 4.5 | 0 |
| another name | 10 | 10 | 0 | 0 | 0 | 0 | 1 | 1.5 | 0 |
| joined, for another day | 10 | 10 | 1 | 0 | 1 | 0 | 1.5 | 1.2 | 1 |
| one link, nothing changes | 10 | 10 | 5 | 2 | 3 | 0 | 6 | 8.2 | 0 |
| one matter in time | 16 | 16 | 9 | 3 | 8 | 1 | 12.2 | 14.2 | 4 |
| three links, nothing changes | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| three links, one or more changed | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| two links, nothing changes | 8 | 8 | 1 | 0 | 0 | 0 | 0.2 | 2.2 | 0 |
| two links, the earlier changed | 8 | 8 | 0 | 0 | 0 | 0 | 1 | 0.2 | 0 |
| two links, the last changed | 5 | 5 | 1 | 0 | 1 | 0 | 0.5 | 0.2 | 0 |
| not in the book | 16 | 16 | 16 | 16 | 16 | 16 | 16 | 15.8 | 0 |

A **link** is one fact on the way to the answer. An invented example: who feeds the goat (first link), and which boat does that person own (last link)?

* *One link, nothing changes:* a single fact that stays the same.
* *One matter in time:* a single matter that changes; the question asks how it stands now or how it stood on a given day.
* *Two or three links:* the kind says whether nothing changes, an earlier link changes or the last one does. *Joined, for another day* asks for an earlier or a later day than the last one. All these together are the 40 joined questions.
* *Another name:* the question uses one name, the deciding passage another, and a third place tells that both are the same.
* *A full set:* all members of a group are asked; one missing or one too many is wrong.

Means are taken before rounding, so a column may add up to slightly more or less than the total.

## Every build

| Memory | reading | mean of the books | hidden, of 84 |
|---|---:|---:|---:|
| Word search | 1 | 23.8 % | 20 |
| Word search | 2 | 25.0 % | 21 |
| Search by meaning | 1 | 8.3 % | 7 |
| Search by meaning | 2 | 8.3 % | 7 |
| Word search and meaning | 1 | 20.2 % | 17 |
| Word search and meaning | 2 | 19.0 % | 16 |
| Rolling notes | 1 | 2.4 % | 2 |
| Rolling notes | 2 | 0.0 % | 0 |
| Mem0 | 1 | 34.5 % | 29 |
| Mem0 | 2 | 23.8 % | 20 |
| Mem0 | 3 | 38.1 % | 32 |
| Mem0 | 4 | 31.0 % | 26 |
| Hindsight | 1 | 38.1 % | 32 |
| Hindsight | 2 | 35.7 % | 30 |
| Hindsight | 3 | 40.5 % | 34 |
| Hindsight | 4 | 40.5 % | 34 |

For Mem0, Hindsight and the rolling notes every reading has a build of its own. The three searches keep the text itself and were read twice. "Mean of the books" is this one book here.

| Pair | questions drawn again | questions and builds drawn again | |
|---|---:|---:|---|
| Hindsight and Mem0 | +6.8, +1.2 to +12.8 | +6.8, -1.8 to +16.4 | includes zero |
| Hindsight and Word search | +14.3, +6.2 to +22.6 | +14.3, +5.7 to +23.2 | does not include zero |
| Mem0 and Word search | +7.4, +0.0 to +14.9 | +7.4, -2.4 to +16.7 | includes zero |

**All six books together:**

| Pair | questions drawn again | questions and builds drawn again | |
|---|---:|---:|---|
| Hindsight and Mem0 | +5.8, +2.5 to +9.0 | +5.8, +1.4 to +10.3 | does not include zero |
| Hindsight and Word search | +9.0, +4.5 to +13.6 | +9.0, +4.0 to +14.0 | does not include zero |
| Mem0 and Word search | +3.3, -0.9 to +7.4 | +3.3, -1.5 to +7.9 | includes zero |

The numbers are percentage points. [How the two ranges are made](../four-builds/README.md#does-the-order-hold-when-the-builds-are-drawn-again). From the main folder, `python rank.py table results/hidden-book/states.tsv`, `python rank.py kinds results/hidden-book/states.tsv` and `python builds.py results/hidden-book/states.tsv Hindsight Mem0 "Word search"` print the tables again; `results/six-books.tsv` holds all six books.

## How the book was checked

The limits were fixed before the text was written, and all checks but the last were made before the book was closed.

| Test | Outcome |
|---|---|
| Two models of different makers read the book and answer without the key | GPT-6.3 Astra 100 of 100, Gemini 4 Neon High 100 of 100. Gemini read the book in four parts and answered from its own notes |
| The reader gets the right passages, at most 1,950 tokens | 84 of 84 and 16 of 16, in each of three editions |
| The reader gets no text | 5 of 84, limit 8 |
| One of the needed passages is left out, 142 tries | 16 right at most, limit a quarter |
| The best simple rule, given every mention of the facts that are needed: "distrust news from the past" | 64 of 84, limit 70 |
| All needed passages are among what the word search hands over, counted after closing | 22 of 84 |

Text, questions and key were closed before the first memory ran and have not been changed since. Checksums of the edition that was used:

| | SHA-256 |
|---|---|
| text | `d3f7d4eafca08ad6a0ca3feb90b57146b46424f53c562da0af6c8d7e68d2d48c` |
| questions | `5af849edb1af4c1c6d41140ceccb6f37efe11fb581bc836e490aaee70f6a5f8a` |
| key | `2103c6f2f90e7fd18a319414e7d7b617b97a7601c8e1418da1d72770025178ae` |

## How it was run

A plan, written before the first build, fixed the memories, the number of builds, the reader, the judges, the scores by kind and the ranges with questions and builds drawn again. It also named AME Plain, the engine of the author; [its result](../ame-plain/README.md) stands on its own page since version 1.6.0. The counts of differing and of never answered questions, the range from questions alone and the count of passages shown by the word search were added for description. Nobody looked at a mark before all readings were complete. No build failed or was repeated, and no model call failed while the memories were built. The quota of the reader ran out on 31 December after 14 readings and a part of the next. The rest was read on 1 January by the same model. The programs that build, read and judge are those of the public kit.

| | |
|---|---|
| Model that writes memories | Claude Haiku 5.5, low effort |
| Reader | GPT-6.3 Astra, low effort, one fresh call for each question |
| Judges, for the 136 different answers that neither the key nor the list of known answers decides | Claude Haiku 5.5 (high) and GPT-6 Luna (high), blind to the memory. The plan named Luna for the case that Gemini cannot be reached; its quota had run out |
| Second look | Claude Opus 5.6 went through all 136 without the name of the memory. It decided 20 from the passages: 12 on which the judges differ and 8 that both called right although a word or number of the key is missing. All 8 stayed right |

The [limitation of the Mem0 result](../../docs/CLOCK.md) holds here too: one of its 400 reader inputs has a weekday that conflicts with its date, and 11 inputs of the fourth build name the month in which the program ran.

`states.tsv` holds whether each answer was right, by number of the question. `runs.tsv` has the checksums of the material, the answers and the marks.
