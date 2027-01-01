# Results for Archive and Railway, 30 December 2026

Edition `wrong` of the [two novels added in kit 1.3.0](../../docs/ARCHIVE-AND-RAILWAY.md). Everything was run by the author of the benchmark. Entries, settings, writing model and reader are those of the [first three books](../README.md).

| Place | Memory | Right, mean of the books | 95 of 100 | archive, of 60 | railway, of 60 | late remark, of 23 | not in the book, of 30 |
|---:|---|---:|---:|---:|---:|---:|---:|
|  | (the right passages) | 98 % |  | 60 | 58 | 23 | 30 |
| 1 | Hindsight | 59 % | 52 to 66 | 22.5 | 48.5 | 8 | 28.5 |
| 1 | Mem0 | 53 % | 46 to 60 | 18 | 45.5 | 6 | 28.5 |
| 2 | Word search | 48 % | 40 to 57 | 17 | 41 | 5 | 29 |
| 4 | Word search and meaning | 32 % | 23 to 40 | 11 | 27 | 4 | 30 |
| 5 | Search by meaning | 21 % | 14 to 28 | 7 | 18 | 2 | 30 |
| 5 | Rolling notes | 13 % | 8 to 18 | 3.5 | 12 | 1.5 | 30 |
|  | (guessing, no memory) | 5 % |  | 2 | 4 | 1 | 0 |

Every number of a memory is the mean of two readings. [How to read the columns](../README.md). "Late remark" counts the 23 questions of `archive` that rest on one of its outdated remarks; one remark can touch several questions. `railway` has such remarks too, but its kinds have other names, so none of its questions is in this column.

## All five books

| Place | Memory | Right, mean of the books | 95 of 100 | archive, of 60 | baths, of 50 | hotel, of 44 | press, of 49 | railway, of 60 | late remark, of 65 | one name, of 10 | two names, of 28 | not in the book, of 62 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|  | (the right passages) | 99 % |  | 60 | 50 | 44 | 49 | 58 | 65 | 10 | 28 | 62 |
| 1 | Hindsight | 67 % | 63 to 72 | 22.5 | 27.5 | 39.5 | 35.5 | 48.5 | 31.5 | 9.5 | 8.5 | 60.5 |
| 2 | Mem0 | 62 % | 58 to 67 | 18 | 25 | 39.5 | 32 | 45.5 | 31 | 8.5 | 5.5 | 60.5 |
| 2 | Word search | 60 % | 55 to 66 | 17 | 22 | 33 | 42.5 | 41 | 30 | 10 | 0 | 61 |
| 4 | Word search and meaning | 48 % | 43 to 54 | 11 | 18 | 33 | 33 | 27 | 28 | 10 | 0 | 62 |
| 5 | Search by meaning | 34 % | 29 to 39 | 7 | 9 | 26 | 25 | 18 | 18 | 6 | 0 | 62 |
| 6 | Rolling notes | 17 % | 14 to 21 | 3.5 | 1.5 | 20.5 | 5 | 12 | 8.5 | 1 | 0.5 | 62 |
|  | (guessing, no memory) | 5 % |  | 2 | 2 | 4 | 1 | 4 | 3 | 1 | 1 | 0 |

This table joins the readings above with the published ones of 29 December. The readings come from two runs. `hotel`, `press` and `baths` were read on 29 December, before one excerpt of the reader check was corrected in kit 1.1.0, and judged by Gemini and Claude Sonnet; `archive` and `railway` on 30 December, judged by Gemini and Claude Haiku. Settings, writing model and reader are the same. The score is the mean of the five books, so each book weighs the same. `python rank.py table results/five-books.tsv` prints it again, together with every clear difference.

## By kind of question

**`archive`**

| Kind | Questions | (the right passages) | Word search | Search by meaning | Word search and meaning | Rolling notes | Mem0 | Hindsight | (guessing, no memory) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| a full set | 3 | 3 | 1 | 0 | 0 | 0 | 2 | 2 | 0 |
| one link, changed, last link | 5 | 5 | 5 | 2 | 3 | 1 | 4 | 5 | 0 |
| one link, late remark | 5 | 5 | 2 | 1 | 4 | 1.5 | 3 | 3.5 | 0 |
| one link, nothing changes | 8 | 8 | 5 | 3 | 3 | 1 | 5 | 5 | 1 |
| three links, changed, earlier link | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0.5 | 0 |
| three links, changed, last link | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| three links, late remark | 7 | 7 | 1 | 0 | 0 | 0 | 0.5 | 1 | 1 |
| two links, changed, earlier link | 6 | 6 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| two links, changed, last link | 3 | 3 | 0 | 0 | 0 | 0 | 0.5 | 0 | 0 |
| two links, late remark | 11 | 11 | 2 | 1 | 0 | 0 | 2.5 | 3.5 | 0 |
| two links, nothing changes | 7 | 7 | 0 | 0 | 1 | 0 | 0.5 | 1 | 0 |
| not in the book | 15 | 15 | 15 | 15 | 15 | 15 | 14.5 | 15 | 0 |

**`railway`**

| Kind | Questions | (the right passages) | Word search | Search by meaning | Word search and meaning | Rolling notes | Mem0 | Hindsight | (guessing, no memory) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| back again | 7 | 7 | 1 | 1 | 0 | 1 | 3 | 5 | 0 |
| corrections and plans taken back | 8 | 7 | 7 | 0 | 2 | 2.5 | 6 | 6.5 | 0 |
| exceptions | 9 | 9 | 5 | 3 | 3 | 2.5 | 6 | 7 | 1 |
| nothing special | 8 | 7 | 7 | 1 | 5 | 2.5 | 7 | 6 | 0 |
| now and later | 8 | 8 | 7 | 3 | 6 | 1.5 | 7.5 | 7 | 0 |
| reach | 5 | 5 | 4 | 2 | 2 | 0 | 5 | 5 | 1 |
| told late or in the wrong order | 8 | 8 | 5 | 4 | 4 | 0.5 | 5.5 | 7 | 0 |
| two voices | 7 | 7 | 5 | 4 | 5 | 1.5 | 5.5 | 5 | 2 |
| not in the book | 15 | 15 | 14 | 15 | 15 | 15 | 14 | 13.5 | 0 |

`python rank.py kinds results/archive-railway/states.tsv` prints these tables. The groups are small: one question is a fifth or an eighth of most of them.

## What the two books show

* **Joining facts is much harder than finding one.** Of the 18 questions in `archive` that need one fact, Hindsight answers 13.5, Mem0 12 and word search 12. Of the 39 that need two or three facts, Hindsight answers 7, Mem0 4 and word search 4. The right passages give all 57.
* **The question is handed over once.** Each plug-in calls its memory a single time with the words of the question and starts no second search with what the first has found. We did not look at what the products do inside that call. "What does the person who drew up the plans for the Granary collect?" (Q36) finds the plans and the Granary. The sentence about the collection names neither. Looking up the name first and then searching for that person might reach it; this was not tried.
* **All score higher on `railway` than on `archive`.** The books differ in more than their subject, so this does not prove that time is easier than joining. In `railway` Hindsight has 48.5 of 60, Mem0 45.5 and word search 41. An announced change (now and later) is hardly ever mistaken for the present by these three.
* **A value that comes back is hard for a word search.** After two or three changes (back again) word search has 1 of 7, Mem0 3 and Hindsight 5.
* **This page of rolling notes** answers 3.5 and 12 of 60. Most of its misses are "not known". Whether the size of the page or the rewriting is to blame was not tested.

## Where the fact was lost

Every missed settled question of the first build of Mem0 and of Hindsight, 99 in all, was followed back by Claude Haiku 5.5 with the passages, the stored sentences and the material in front of it.

| Memory | misses | not in the store | stored wrongly or without its owner | stored, not shown | only an older value shown | shown, not used |
|---|---:|---:|---:|---:|---:|---:|
| Mem0, `archive` | 43 | 10 | 6 | 22 | 4 | 1 |
| Hindsight, `archive` | 36 | 11 | 0 | 15 | 6 | 4 |
| Mem0, `railway` | 12 | 2 | 2 | 1 | 7 | 0 |
| Hindsight, `railway` | 8 | 2 | 0 | 1 | 1 | 4 |

A program looked up the sentence quoted for each decision. In 91 of 99 cases it stands where it should, in the store or in the material, or nothing was quoted because the fact is missing. Nine cases of "not in the store" were searched again by hand and held. Read the table for the large differences only.

Two examples. Mem0 stored that Samira keeps some papers "until Christmas"; the story says that they will not go back at Christmas (`archive` Q34). It stored that "the Beadle" is afraid of swans, but not that this is what the staff call Callum (Q49).

## How it was run

| | |
|---|---|
| Model that writes memories (notes, Mem0, Hindsight) | Claude Haiku 5.5, low effort |
| Reader | GPT-6.3 Astra, low effort, one fresh call for each question |
| Judges, for what the key and the known answers leave open | Claude Haiku 5.5 (high) and Gemini 4 Neon High, blind to the memory |
| Differences and second looks | settled by Claude Opus 5.6 after reading the passages |
| Search engines | one text each, read twice |
| Notes, Mem0, Hindsight | built twice from nothing, each build read once |

The plan was written before the first build. Claude Haiku 5.5 was to be the reader as well. With the right passages it reached 57 and 58 of 60 in `archive` at low and high effort, but 47 of 60 in `railway` at both, where 54 were needed: it believes a late remark or leaves out half of an answer. So the reader of the published ranking read these books too, as the plan had fixed.

Of 614 different answers the key decided 413 and the list of known answers (`key/*-known.json`) 11; for those the columns of the judges in `answers.tsv` are empty. On the other 190 the judges agreed 177 times and differed 13 times: 8 times about a point, 5 times only about whether a wrong answer was old or simply wrong. Eight answers got a second look although both had said good, because a word of the right answer was missing; all eight stood. No model call failed while the memories were built.

## Limits

* Two builds of one memory differ by up to seven of 60 questions (Hindsight in `railway`: 52 and 45). The ranges in the tables do not cover that.
* One writing model, one reader. The reader that tested the books is the one that answered here.
* The judges are not the same pair as in the first three books. The key decides most answers in both.
* A few answers to open questions name true limits and add that the exact value is not known, such as the months between which a clock was mended (`railway` Q28). They count as wrong, because they offer a value. These questions are outside the main score.
* The [date that the Mem0 writer sees](../../docs/CLOCK.md) is the day of the run here too. In the second build of `archive`, a book of 2024, notes with the year 2026 stand in 24 of 75 reader inputs. The first build and both builds of `railway` have no such date from the clock. The effect on the answers is unknown.

## Files

* `states.tsv`: the state of every question for every entry and reading. `../five-books.tsv` holds these rows and those of the first three books, with one control reading for each book.
* `answers.tsv`: every answer, what the program said, what each judge said and the final state.
* `messages/`: exactly what the reader saw.
* `runs.tsv`: digests of messages, answers and marks.

The readings were made with a private kit that also contains the private book `baths`. Its files for `archive` and `railway` are byte-identical to the published ones.
