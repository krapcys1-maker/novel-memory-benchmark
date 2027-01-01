# AME Plain, the engine of the author of this benchmark

**The engine and this benchmark have the same owner.** The owner asked for the measurement and decided to publish it after seeing the result; publication had not been promised before. **The code is not public,** so readers can count the score again from the files here, but cannot run the engine. Answers and the material the reader saw are given for `hotel`, `press`, `archive` and `railway`, and only numbers for `baths` and `hidden`.

It is a word search over paragraphs: the plainest form of the engine. It keeps the text itself, and no language model takes part in writing or searching. The result says nothing about other forms of the engine.

## All six books

| Place | Memory | Right, mean of the books | 95 of 100 | archive, of 60 | baths, of 50 | hidden, of 84 | hotel, of 44 | press, of 49 | railway, of 60 | late remark, of 65 | one name, of 10 | two names, of 28 | not in the book, of 78 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|  | (the right passages) | 99 % |  | 60 | 50 | 84 | 44 | 49 | 58 | 65 | 10 | 28 | 78 |
| 1 | Hindsight | 63 % | 60 to 67 | 25 | 29 | 32.5 | 39.5 | 34 | 50 | 32.5 | 9.5 | 9 | 76 |
| 2 | Mem0 | 58 % | 54 to 61 | 19.2 | 26.5 | 26.8 | 38.8 | 32.5 | 45 | 31.5 | 8.2 | 7 | 77 |
| 2 | AME Plain | 55 % | 50 to 60 | 19 | 22 | 24 | 31.5 | 42.5 | 39.5 | 28.5 | 10 | 0 | 77.5 |
| 2 | Word search | 54 % | 50 to 59 | 17 | 22 | 20.5 | 33 | 42.5 | 41 | 30 | 10 | 0 | 77 |
| 5 | Word search and meaning | 44 % | 39 to 48 | 11 | 18 | 16.5 | 33 | 33 | 27 | 28 | 10 | 0 | 78 |
| 6 | Search by meaning | 30 % | 25 to 34 | 7 | 9 | 7 | 26 | 25 | 18 | 18 | 6 | 0 | 78 |
| 7 | Rolling notes | 14 % | 12 to 17 | 3.5 | 1.5 | 1 | 20.5 | 5 | 12 | 8.5 | 1 | 0.5 | 78 |
|  | (guessing, no memory) | 5 % |  | 2 | 2 | 5 | 4 | 1 | 4 | 3 | 1 | 1 | 0 |

[How to read the columns](../../README.md#ranking-1-january-2027). `python rank.py table results/six-books-with-ame.tsv` prints the table again.

* **Between AME Plain and the word search of this kit nothing is settled.** AME Plain is 0.3 percentage points ahead over six books, with a range from -2.3 to +2.8. In the first five books, those of its own plan, it was 0.5 behind (-3.4 to +2.3); `hidden` turned the order round. Both look for words in paragraphs: of the 347 questions both have 166 right in both readings and 159 in none.
* **Hindsight is ahead of AME Plain** by 8.7 points (+3.6 to +13.9).
* **Mem0 is 3.0 points ahead of AME Plain,** and the range includes zero (-1.9 to +7.8). In the books that AME Plain was not prepared with, the lead is larger (below).
* **Both word searches are weak at the same kinds of question.** AME Plain and the word search have 0 and 0 of the 28 questions of `baths` with two names, 4 and 3 of the 40 of `hidden` that join facts, 5 and 4 of the 39 of `archive` that do, and 1 and 1 of the 7 in `railway` where a value changes and comes back.

| Pair | questions drawn again | questions and builds drawn again | |
|---|---:|---:|---|
| Hindsight and Mem0 | +5.8, +2.5 to +9.0 | +5.8, +1.4 to +10.3 | does not include zero |
| Hindsight and AME Plain | +8.7, +4.2 to +13.4 | +8.7, +3.6 to +13.9 | does not include zero |
| Hindsight and Word search | +9.0, +4.5 to +13.6 | +9.0, +4.0 to +14.0 | does not include zero |
| Mem0 and AME Plain | +3.0, -1.3 to +7.4 | +3.0, -1.9 to +7.8 | includes zero |
| Mem0 and Word search | +3.3, -0.9 to +7.4 | +3.3, -1.5 to +7.9 | includes zero |
| AME Plain and Word search | +0.3, -2.2 to +2.7 | +0.3, -2.3 to +2.8 | includes zero |

The numbers are percentage points, the first memory minus the second. AME Plain and the word search have one store for each book and two readings of it, so for them the second range draws readings, not builds.

## The books it was not prepared with

The engine project knew `hotel` and `press`, with their questions and keys, when it made the package. It compared forms of the search by the material they showed for these two books, not by the reader's answers, and kept this one. It had not seen `baths`, `archive` or `railway`. `hidden` was written after the package had been handed over. The plan asked for the three books apart:

| Place | Memory | Right, mean of the books | 95 of 100 | archive, of 60 | baths, of 50 | railway, of 60 | late remark, of 37 | one name, of 10 | two names, of 28 | not in the book, of 42 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|  | (the right passages) | 99 % |  | 60 | 50 | 58 | 37 | 10 | 28 | 42 |
| 1 | Hindsight | 61 % | 55 to 67 | 25 | 29 | 50 | 13.2 | 9.5 | 9 | 40.2 |
| 2 | Mem0 | 53 % | 48 to 59 | 19.2 | 26.5 | 45 | 11 | 8.2 | 7 | 41 |
| 3 | AME Plain | 47 % | 40 to 55 | 19 | 22 | 39.5 | 7 | 10 | 0 | 41.5 |
| 3 | Word search | 47 % | 40 to 54 | 17 | 22 | 41 | 8 | 10 | 0 | 41 |
| 5 | Word search and meaning | 33 % | 26 to 40 | 11 | 18 | 27 | 7 | 10 | 0 | 42 |
| 6 | Search by meaning | 20 % | 14 to 26 | 7 | 9 | 18 | 4 | 6 | 0 | 42 |
| 7 | Rolling notes | 10 % | 6 to 13 | 3.5 | 1.5 | 12 | 1.5 | 1 | 0.5 | 42 |
|  | (guessing, no memory) | 5 % |  | 2 | 2 | 4 | 2 | 1 | 1 | 0 |

With `hidden` there are four:

| Place | Memory | Right, mean of the books | 95 of 100 | archive, of 60 | baths, of 50 | hidden, of 84 | railway, of 60 | late remark, of 37 | one name, of 10 | two names, of 28 | not in the book, of 58 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|  | (the right passages) | 99 % |  | 60 | 50 | 84 | 58 | 37 | 10 | 28 | 58 |
| 1 | Hindsight | 55 % | 50 to 60 | 25 | 29 | 32.5 | 50 | 13.2 | 9.5 | 9 | 56 |
| 2 | Mem0 | 48 % | 43 to 53 | 19.2 | 26.5 | 26.8 | 45 | 11 | 8.2 | 7 | 57 |
| 3 | AME Plain | 43 % | 37 to 48 | 19 | 22 | 24 | 39.5 | 7 | 10 | 0 | 57.5 |
| 3 | Word search | 41 % | 36 to 47 | 17 | 22 | 20.5 | 41 | 8 | 10 | 0 | 57 |
| 5 | Word search and meaning | 30 % | 24 to 35 | 11 | 18 | 16.5 | 27 | 7 | 10 | 0 | 58 |
| 6 | Search by meaning | 17 % | 12 to 22 | 7 | 9 | 7 | 18 | 4 | 6 | 0 | 58 |
| 7 | Rolling notes | 8 % | 5 to 10 | 3.5 | 1.5 | 1 | 12 | 1.5 | 1 | 0.5 | 58 |
|  | (guessing, no memory) | 5 % |  | 2 | 2 | 5 | 4 | 2 | 1 | 1 | 0 |

In both tables Mem0 stands ahead of AME Plain. Its lead is 6.2 percentage points in the three books and 5.5 in the four. With the questions drawn again the ranges go from 0.4 to 12.0 and from 0.7 to 10.3. With the builds drawn again too they go from -0.5 to 12.8 and from -0.04 to 11.1, so they just include zero.

## Both readings

| Memory | reading | mean of the books | archive, of 60 | baths, of 50 | hidden, of 84 | hotel, of 44 | press, of 49 | railway, of 60 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AME Plain | 1 | 54.9 % | 19 | 22 | 24 | 32 | 42 | 40 |
| AME Plain | 2 | 54.6 % | 19 | 22 | 24 | 31 | 43 | 39 |

## How it was run

The plan for AME Plain was written on 30 December 2026, before its first answer. It fixed the package, the edition `wrong`, 2,000 tokens, two readings, that all of the first five books count whatever comes out, and that no other form of the engine is tried on them after a result. It left publication to the owner. The plan for `hidden`, written later that day, named AME Plain too. The package was not changed, and the messages for `hotel` and `press` have the digests that the engine project had recorded before.

It ran in [`isolated.py`](../../docs/ISOLATED.md): no network, no key, no files of the kit, and a new container for every question. The reader is that of the other memories, GPT-6.3 Astra, low effort. The judges of the first five books are those of builds three and four of Mem0 and Hindsight, Claude Haiku 5.5 and Gemini 4 Neon High; those of `hidden` are Claude Haiku 5.5 and GPT-6 Luna. Claude Opus 5.6 took the second look.

The package is fixed by a list of its files with their SHA-256. The digest of this list is `2544bcd7227627c1628135ce53d73c3b17b061c745310e50a9a4bd5bf61b377c`.

`states.tsv` holds whether each answer was right, for all six books. `answers.tsv` and `messages/` hold the answers and the material the reader saw, for the four public books. `runs.tsv` has the checksums, those of the private books included.
