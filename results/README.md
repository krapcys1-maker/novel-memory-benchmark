# Results, 29 December 2026

This page covers `hotel`, `press` and the hidden `baths`. [`archive`, `railway` and the table of all five books](archive-railway/README.md) came a day later.

Edition `wrong` of these three books. Everything was run by the author of the benchmark.

These are the original results, before the Hotel Q06 excerpt correction in kit 1.1.0. The stored messages, marks and table remain unchanged. [Reproduce the table or recover earlier inputs](../docs/VERSIONS.md).

<!-- TABLE -->
| Place | Memory | Right, mean of the books | 95 of 100 | baths, of 50 | hotel, of 44 | press, of 49 | late remark, of 42 | one name, of 10 | two names, of 28 | not in the book, of 32 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|  | (the right passages) | 100 % |  | 50 | 44 | 49 | 42 | 10 | 28 | 32 |
| 1 | Hindsight | 72 % | 66 to 78 | 27.5 | 39.5 | 35.5 | 23.5 | 9.5 | 8.5 | 32 |
| 1 | Word search | 69 % | 61 to 76 | 22 | 33 | 42.5 | 25 | 10 | 0 | 32 |
| 1 | Mem0 | 68 % | 62 to 74 | 25 | 39.5 | 32 | 25 | 8.5 | 5.5 | 32 |
| 4 | Word search and meaning | 59 % | 52 to 67 | 18 | 33 | 33 | 24 | 10 | 0 | 32 |
| 5 | Search by meaning | 43 % | 35 to 50 | 9 | 26 | 25 | 16 | 6 | 0 | 32 |
| 6 | Rolling notes | 20 % | 16 to 25 | 1.5 | 20.5 | 5 | 7 | 1 | 0.5 | 32 |
|  | (guessing, no memory) | 5 % |  | 2 | 4 | 1 | 2 | 1 | 1 | 0 |
<!-- TABLE -->

**How to read it.** The score is the share of settled questions answered rightly, first within each book, then the mean of the three books. "95 of 100" is the range in which the score stays when the questions of these books are drawn again 10,000 times. The same draws are used for every memory. Questions about one book share people and events, so the true range may be wider; it does not cover other books, another build of the memory or another reader. The place is one plus the number of memories that are *clearly* better: in at least 97.5 of 100 draws, for each pair on its own. Two neighbours with different places need not differ clearly, and the same place does not prove that two memories are equal.

"One name" and "two names" concern the changing things of `baths` alone (see [design](../docs/DESIGN.md)). The two lines in brackets are limits, not competitors: what the reader answers from the right passages, and with nothing at all.


## Why the memories missed

Every miss, "not known" included, was opened and followed back: was the deciding fact kept, was it found, was it shown? This covers the first reading of each search and both builds of Mem0 and Hindsight, so their two lines count twice as many answers. The notes were left out.

| Memory | misses | not in the store | written wrong | not found | only the old value shown | shown, but not used |
|---|---:|---:|---:|---:|---:|---:|
| Word search | 46 | | | 6 | 37 | 3 |
| Word search and meaning | 59 | | | 17 | 42 | 0 |
| Search by meaning | 83 | | | 40 | 43 | 0 |
| Mem0, two builds | 93 | 25 | 11 | 9 | 43 | 5 |
| Hindsight, two builds | 81 | 22 | 24 | 6 | 19 | 10 |

The lines between the steps are not sharp, and each book was sorted by another helper, so read the table for the large differences only. Labels in brackets can be looked up in `answers.tsv`, `messages/` and `key/`.

* **The question uses other words than the story.** In `hotel` the order is "if anything burns, you beat the brass gong"; the question asks for the alarm in case of fire (Q46). Word search misses it. Mem0 and Hindsight wrote down what the gong is for and were right. They also put names where the story says only "he" or "she" (`hotel` Q47, `press` Q57).
* **Two names for one thing.** 28 questions of the hidden book, four builds of Mem0 and Hindsight, so 112 cases. The change was somewhere in the store in 109 of them, in at least 22 of these distorted or without its link to the thing. It was among the shown items in 28, and 27 of those were answered rightly. When the stored sentence also held an ordinary word for the thing, it was shown in 10 of 11 cases, otherwise in 18 of 98.
* **Small facts are not in the store.** In `press`, 34 of the 61 misses of Mem0 and Hindsight are facts that we could not find in the store with several search words, such as who taught Jo to swim (Q42). Two builds of the same memory lose different facts. Word search keeps every paragraph and cannot lose any.
* **The sign that something is old gets lost.** Somebody names a deposit of twelve pounds from last year's slip (`press` Q50). The stored sentence keeps the twelve pounds and today's date, but not always the slip, and then looks newer than the true nine.
* **Large pieces leave room for fewer.** Our search by meaning uses pieces of about 200 words, so only seven or eight fit. In 16 of its 18 misses in `hotel` the right piece had rank 8 to 18, just below the cut. This is one plain setting, not the best such a search can do. The same holds for the mix, which is therefore not "word search plus something".
* **Some points are lucky.** A memory that never stored a misleading remark cannot be misled by it. In three questions of `hotel` (Q06, Q44, Q57) the last value equals the first, so an old passage can earn the point. The score counts the answer, not the proof.

This was done by Claude models with the books, the stores and the messages open. About twenty of the cases were checked a second time against the book and the store, and held.

## How it was run

| | |
|---|---|
| Model that writes memories (notes, Mem0, Hindsight) | Claude Haiku 5.5, low effort |
| Reader | GPT-6.3 Astra, low effort, one fresh call for each question |
| Judges | Gemini 4 Neon High and Claude Sonnet 5.6 (medium), blind to the memory |
| Differences and second looks | settled by Claude Opus 5.6 after reading the passages |
| Two search engines and their mix | one text each, read twice |
| Notes, Mem0, Hindsight | built twice from nothing, each build read once |
| Access | subscriptions through the makers' own programs, not an API. A different access may behave a little differently |

The plan (entries, settings, score, rule for places) was written down before the first build. The choice of the reader and of the judges was changed before any memory had been read; both changes are described below.

## The reader's own test

The supplied excerpts often put an update in a predictable position. This [possible cue](../docs/DESIGN.md#position-cues-in-the-reader-check) concerns the reader check. We did not measure its effect on any reader or ranking.

Each reader got the right passages, 2,000 tokens at most. A reader counts only if it answers nine of ten settled questions of each book and nine of ten that are not in the book. All readings said "not known" to every question that is not in the book, except one of Haiku in `press` (11 of 12).

| Reader | hotel, of 44 | press, of 49 | baths (hidden), of 50 | late remarks of press, of 14 | |
|---|---:|---:|---:|---:|---|
| GPT-6.3 Astra, low (3 readings) | 44, 44, 44 | 49, 49, 49 | 50, 50, 50 | 14, 14, 14 | used |
| Claude Haiku 5.5, low (3 readings) | 41, 42, 42 | 38, 40, 38 | 49, 47, 49 | 5, 5, 5 | fails on press |
| Claude Haiku 5.5, high (1 reading) | | 39 | | 6 | fails on press |
| GPT-6 Luna, high (1 reading) | | 32 | | 2 | fails on press |

This is a finding of its own. In `press` the smaller models mostly take the last thing that was said for the truth, although the passage in front of them shows that the speaker had been away. In the other two books Haiku does this rarely. With such a reader the `press` column would show the reader more than the memory.

## The judges' own test

454 answers whose truth is known, 190 of them wrong on purpose and as tricky as we could make them (half an answer, a condition, a question back, a former value in new words).

| Judge | wrong answers that got a point, of 190 | right answers that lost it, of 264 |
|---|---:|---:|
| Gemini 4 Neon High | 2 | 0 |
| Claude Sonnet 5.6, medium | 6 | 2 |
| Claude Haiku 5.5, high | 6 | 4 |
| Gemini and Sonnet together, after the second look | 0 | 0 |

The rules for judges were made clearer after a first try on the same answers, and the second look was added because of them. So this test is no longer independent of the rules. On all 1,065 different answers of this table and of the readers' tests the two judges differed 7 times, 3 of these about a point. 49 more got a second look, because part of the right answer was missing although both had said good; the third model let all 49 stand. In 2 answers the judges chose another state than the program (stale or wrong); no point changed. In this first ranking both judges saw every answer, also those the key decides. The key decided 487 of the 1,065 and was never overruled about a point, so `judge.py` now asks judges only about the rest. All readings were marked again in this way: no point changed. A second program, written apart, counted all 2,816 states again from the raw replies and the judges' files and found no difference. That checks the counting, not the keys.

**The whole marking on fresh answers.** Claude Sonnet 5.6 wrote 1,056 new answers for all three books without seeing the program, half of them right and half wrong. The key decided 188. The rest went to Claude Sonnet 5.6 and GPT-6.3 Astra as judges and Claude Opus 5.6 as the third. All 1,056 got the state they should: no point given wrongly, none taken.

## Files

* `states.tsv`: the state of every question, for every memory, book and reading. `python rank.py table results/states.tsv` makes the table again. For the hidden book the labels stand without the questions.
* `answers.tsv`: for the two public books every answer, what the program said, what each judge said and the final state.
* `messages/`: for the two public books exactly what the reader saw. With these files another reader can be tried without building a memory.
* `runs.tsv`: digests of messages, answers and marks of all readings, also of the hidden book.

## Limits of this table

* Three books by one author's plan, written by language models.
* **The wording helps word search in `press`.** By a rough count, the paragraph that decides stands among the first three of a word search in 35 of 49 questions of `press`, in 7 of 36 of `hotel` and in 14 of 46 of `baths` (the rest could not be counted by program). We saw this after the runs and did not change the questions.
* **28 of the 50 settled questions of `baths` test one thing**, two names. Its column says mostly how a memory copes with that.
* One small writing model, one reader, two builds. Two builds of one memory differ by up to four points in a book, and the notes by seven. A stronger writing model may change the order.
* The products ran with the settings in `engines/`, and these differ: size of what goes in, number of memories, search budget. Their makers were not asked.
* The page of notes sometimes grew beyond 2,000 tokens (up to about 2,600). The writing model saw all of it in the next chapter, the reader only the first 2,000.
* In 3 of 1,088 blocks Mem0 stored nothing. No call to a model had failed.
* The Mem0 OSS 2.0.18 writer used the runtime day as Observation Date even though each block included a chapter date. In the first public `press` build, 36 of 62 reader inputs contain incompatible weekday and calendar dates. The table cannot tell us how a writer using chapter dates would score. [Reproduce the check and see its scope](../docs/CLOCK.md).
* The questions of `hotel` and `press` were known to the author when the plug-ins were written. The plug-ins were not changed after a result.
