# Novel memory benchmark

**Does a memory know how things stand at the end of a long story?**

A memory system reads a whole novel once, chapter by chapter, about 100,000 words. In the novel things change: somebody else gets the key, the shop moves, a price goes up. Sometimes a person who has been away repeats, much later, how it used to be. Then the memory is asked short questions such as "Who feeds the goat now?" (an invented example) and hands over at most 2,000 tokens. A language model that sees nothing else answers.

So this measures whether a memory brings the **present** state, not just something similar that was said once.

**Version 1.7.0** adds data for research: [the history of every fact](docs/FACTS.md) behind the questions, [where each answer was lost](results/evidence/README.md), [a small reader on the same messages](results/second-reader/README.md) and [the cost of a late remark](results/editions/README.md). The ranking is unchanged. Version 1.6.0 added [AME Plain](results/ame-plain/README.md), the engine of the author of this benchmark. Version 1.5.0 added a sixth book, [in which the memories score lowest on average](results/hidden-book/README.md). It is called `hidden` and stays private, as `baths` does. The public books, questions, keys and programs that measure are those of 1.3.0. [What changed between the versions and how to reproduce an earlier table](docs/VERSIONS.md).

## Ranking, 1 January 2027

<!-- TABLE -->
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
<!-- TABLE -->

**AME Plain and this benchmark have the same owner,** who decided to publish the entry after seeing its result. It is a plain word search over paragraphs. Its code is not public, so readers cannot run it. Its form was chosen with `hotel` and `press`; [the other books are also counted apart](results/ame-plain/README.md#the-books-it-was-not-prepared-with), and there Mem0 is further ahead of it.

**How to read it.** 347 questions have a settled answer; the score is the share answered rightly, first in each book, then the mean of the six books. A **build** is one store that a memory writes from a book, a **reading** is one set of answers. A number of Mem0 or Hindsight is the mean of four builds with one reading each, a number of the notes the mean of two builds, a number of a search the mean of two readings of the same text, therefore the fractions. "95 of 100" is the middle range of the score when the questions are drawn again 10,000 times. The place is one plus the number of memories that are clearly better by these draws. Neither takes the difference between builds into account. The same place does not prove that two memories are equal. "Late remark", "one name" and "two names" are parts of the 347 and overlap: "late remark" counts the 42 questions of the first three books and the 23 of `archive` whose answer rests on something that is last mentioned in an outdated remark, and none of `railway` and `hidden`, which name their kinds otherwise. It counts questions, not remarks: one remark can touch several; the names concern the changing things of `baths`, a private book, where the question may use another name than the story mostly does. The 78 questions that the book does not answer count apart; right is "not known". The lines in brackets are checks of the reader and get no place.

**What the ranges leave out.** Questions about one book share people and events, so drawing single questions may understate the uncertainty. They do not cover other books or another reader. Nor do they cover another build, which matters: in `railway` the four builds of Hindsight have 52, 45, 53 and 50 of 60. With the builds drawn again as well, the lead of Hindsight over Mem0 is 5.8 percentage points, with a range from 1.4 to 10.3. Every build and all ranges: [five books](results/four-builds/README.md), [the sixth and all six](results/hidden-book/README.md#every-build).

Mem0, Hindsight and the notes wrote with Claude Haiku 5.5. GPT-6.3 Astra answered. The readings come from four rounds of work. On 29 December `hotel`, `press` and `baths` were read, before kit 1.1.0 corrected one excerpt of the right passages; the judges were Gemini and Claude Sonnet. On 30 December came `archive` and `railway`, on 30 and 31 December builds three and four of Mem0 and Hindsight in these five books; the judges were Gemini and Claude Haiku. The sixth book was read on 31 December and 1 January; the judges were Claude Haiku and GPT-6 Luna. AME Plain was read on 30 December and, for `hidden`, in the night to 31 December; [its judges](results/ame-plain/README.md#how-it-was-run) in the first five books were Claude Haiku and Gemini. Settings, writing model and reader are the same. [What changed in one plug-in](results/four-builds/README.md#how-it-was-run). How this was measured, every answer for the public books, and what it does not show: [AME Plain](results/ame-plain/README.md), [the sixth book](results/hidden-book/README.md), [builds three and four](results/four-builds/README.md), [`archive` and `railway`](results/archive-railway/README.md), [`hotel`, `press` and `baths`](results/README.md).

**A limitation of the Mem0 result.** The writer received the chapter date in the text and the runtime date in its observation field. In the first build of `press`, 36 of 62 reader inputs contain a weekday that conflicts with a calendar date; in the second build of `archive`, 24 of 75 contain the year of the run instead of the year of the story. Builds three and four have the same fault: in the four public books a conflicting weekday stands in 7 of 528 inputs, against 36 of 528 in the first two builds. The effect on answers is unknown. [Check the dates and the installed writer offline](docs/CLOCK.md).

**What came out**

* **Hindsight has the first place alone,** for these six books and this reader. Its lead over Mem0 also holds when the four builds of both are drawn again, though in the sixth book alone the range of the lead includes zero. Its mean over the six books is 63 %. Mem0, AME Plain and the word search of this kit show no clear difference from each other.
* **Two builds of one memory get different questions right.** In the first five books two builds of Hindsight differ on 42 of 263 questions on average, two builds of Mem0 on 58, even where their scores are nearly the same. One build does not tell whether a memory keeps a particular fact.
* **Every memory does badly when facts must be joined.** Of the 40 questions in `hidden` that join two or more facts, Hindsight has 4, Mem0 3.2, AME Plain 4 and word search 3. Of the 26 about a single fact, they have 22.5, 18.2, 15 and 14. In `archive` it is 8.8, 4.5, 5 and 4 of 39 against 14.8, 13, 12 and 12 of 18. With the right passages the reader has all of them.
* **All score higher on `railway` than on `archive` and `hidden`.** It asks when something holds. The same four have 50, 45, 39.5 and 41 of 60. A value that changes and comes back is the hard case for word search and AME Plain, 1 of 7 each.
* **The order changes with the book.** Hindsight and Mem0 are nearly level in `hotel`, the word search and AME Plain lead in `press`, where our questions often repeat the words of the passage.
* **Another name is hard.** On the 28 questions of `baths` with two names the three searches and AME Plain have 0 right, the notes 0.5, Mem0 7 and Hindsight 9.
* **Rolling notes,** one page rewritten after every chapter, have 14 %.

**New in 1.7.0, for the four public books**

* **With a strong reader the answer is lost in the memory.** When the needed facts were in the message, 91 to 99 of 100 answers are right for every memory but the notes. When they were not, almost none. Hindsight and Mem0 are ahead because they hand over more. [Table](results/evidence/README.md).
* **A small reader keeps the order** and loses 3 to 10 points, mostly where an old value stands beside the new one. [Table](results/second-reader/README.md).
* **Taking the newest information** solves every question about a single fact in `archive`, `hotel` and `press`, if nothing is lost on the way, and none of the 12 with an outdated remark in `railway`, where nobody says how old the knowledge is. [Simple rules](docs/FACTS.md#what-simple-rules-reach).

Why the memories missed, with cases to look up: [first three books](results/README.md#why-the-memories-missed), [`archive` and `railway`](results/archive-railway/README.md#where-the-fact-was-lost).

## Run it in five minutes

No model, account or key is needed for this part, and it costs nothing. You need Git and Python 3.11 or 3.12 (`python --version` after the steps below shows which one is used).

**Windows** (PowerShell)

```powershell
git clone https://github.com/krapcys1-maker/novel-memory-benchmark
cd novel-memory-benchmark
py -3.12 -m venv .venv        # or: py -3.11
.venv\Scripts\Activate.ps1
```

If PowerShell refuses to run the last line, leave it out and write `.venv\Scripts\python.exe` wherever `python` stands below.

**Mac and Linux** (Debian and Ubuntu first need `sudo apt install python3-venv`)

```sh
git clone https://github.com/krapcys1-maker/novel-memory-benchmark
cd novel-memory-benchmark
python3 -m venv .venv         # or: python3.12, python3.11
. .venv/bin/activate
```

**Then the same everywhere:**

```sh
python -m pip install -r requirements.txt
python run.py check
python run.py memory out/words press wrong -- python engines/words.py
python run.py read out/words first -- python readers/refusing.py
python run.py mark out/words first
```

The last command should say `Settled questions: 0 good of 49`, and 12 good of 12 that are not in the book. The reader in this example always says "not known". It shows why the two numbers must never be added up.

To inspect the order of the quotations, run `python audit_order.py out/words`. This [optional check](docs/DESIGN.md#inspect-a-saved-memory-run) reads the saved messages and traffic locally. It leaves the reader input and marks untouched.

Two [offline reader checks](docs/READER-AUDITS.md) compare repeated answers and inspect the evidence available for a correct “not known”. Try `python audit_repeats.py --published` or `python audit_refusals.py --published` on `hotel` and `press`. The checks leave the scores unchanged.

For Press Q26 and Q46, `python audit_late.py --published` [compares short answers with the earlier value and the late claim](docs/JUDGING.md#optional-press-report). The report keeps the original marks.

## A real run

**What it costs, for one book:** 52 to 75 calls of the reader (about 2,300 tokens each) and up to 5 calls for each judge (about 10,000 each). A memory that writes with a model needs more: 180 to 210 calls with Mem0, 300 to 355 with Hindsight, 90 to 160 with the notes, a few thousand tokens each. The texts go to the services you name. If a run stops, the same `read` or `ask` command goes on where it stopped.

This example takes the word search as the memory, one model as the reader and others as judges. Put in names your provider knows, and take judges from different makers, a third one for their differences.

```sh
# the keys
export READER_API_KEY=...        # the reader and the first judge, at api.openai.com
export SECOND_KEY=...            # the second judge, at another address

# 1. a memory reads the book and is asked every question
python run.py memory out/words2 press wrong -- python engines/words.py

# 2. a language model answers from what the memory handed over, one fresh call a question
python run.py read out/words2 first -- python readers/openai_compatible.py READER-MODEL

# 3. the key marks; two judges decide about answers in new words. The last command settles the marks,
#    and asks a third judge only where the two differ. Run it also when they agree on everything
python judge.py ask judged one out/words2/first -- python readers/openai_compatible.py JUDGE-MODEL
python judge.py ask judged two out/words2/first -- python readers/openai_compatible.py OTHER-MODEL https://ADDRESS/v1 SECOND_KEY
python judge.py third judged last one two out/words2/first -- python readers/openai_compatible.py THIRD-MODEL

# 4. the result
python run.py mark out/words2 first
```

A model on your own computer needs no key: `python readers/openai_compatible.py MODEL http://localhost:11434/v1`. In PowerShell every `export NAME=value` is `$env:NAME = "value"`.

The key decides about half of the answers by itself. [How the rest is judged](docs/JUDGING.md).

`readers/openai_compatible.py` works with services that speak the chat completions form of OpenAI, also on your own computer. `readers/claude_code.py` and `readers/codex.py` use the signed-in commands `claude` and `codex` instead of a key.

**Test your reader first.** Run `python run.py passages out/right press wrong`, then read, judge and mark as above. Repeat with a fresh folder for every other book you want to compare on. Apply the 90% minimum separately to settled questions and to correct refusals in each book. For `press` this requires 45/49 and 11/12 respectively, with disputed Q20 set aside. For `hotel` it requires 40/44 and 8/8, for `archive` and for `railway` 54/60 and 14/15. Several readers [fell short on this check](results/README.md#the-readers-own-test).

The check uses hand-picked excerpts. [Paragraph position can help locate relevant information](docs/DESIGN.md#position-cues-in-the-reader-check), so a high score here may not carry over to material returned by a memory. Authors can [check a new book for position cues](docs/DESIGN.md#check-a-new-book-for-position-cues) before using it.

For a memory that writes with a model, set `LLM_MODEL`, `LLM_API_KEY` and, unless it is OpenAI, `LLM_BASE_URL`, install what the table names, and allow time:

```sh
python -m pip install mem0ai==2.0.18 sentence-transformers fastembed qdrant-client
python run.py memory out/mem0 press wrong --wait 21600 -- python engines/mem0_oss.py
```

## The memories

| File | What it is | Needs |
|---|---|---|
| `engines/words.py` | keeps every paragraph, word search (BM25) | nothing |
| `engines/search.py meaning` | search by meaning, small embedding model on the processor | `pip install sentence-transformers` |
| `engines/search.py both` | word search and meaning joined | the same |
| `engines/notes.py` | one page of notes, rewritten by a model after every chapter | a model |
| `engines/mem0_oss.py` | [Mem0](https://github.com/mem0ai/mem0), the open library | a model, `pip install mem0ai==2.0.18 sentence-transformers fastembed qdrant-client` |
| `engines/hindsight.py` | [Hindsight](https://github.com/vectorize-io/hindsight), the open server | a model, Docker |

**Add your own** by copying `engines/words.py`. It reads and writes one JSON line at a time. [How to compare memories on the same kit](docs/ADD-YOUR-MEMORY.md).

## The books

| Book | Place | Chapters | Words | Questions with an answer | Not in the book |
|---|---|---:|---:|---:|---:|
| `hotel` | a hotel by a mountain lake | 30 | 101,670 | 44 | 8 |
| `press` | a small printing house | 30 | 107,529 | 49, and 1 disputed | 12 |
| `archive` | a town archive that moves house | 30 | 116,722 | 60 | 15 |
| `railway` | a small railway in a valley | 30 | 116,674 | 60 | 15 |
| `baths` | private | 30 | 113,693 | 50 | 12 |
| `hidden` | private | 36 | 122,923 | 84 | 16 |

`baths` and `hidden` stay private. A model may one day have learned the public books by heart, and somebody may tune a memory to them. The private books are the check on material that is hard to prepare for. They are also harder in their own way: most changing things in `baths` have a nickname that the question does not use, and nearly half of the questions in `hidden` join facts from different places. So a lower number there alone is no proof of tuning.

Each book has three editions. Late remarks (fourteen in each of the first three books, twelve in `archive` and in `railway`) are out of date in `wrong`, about something else in `silent` and true in `twin`. The tables use `wrong`. [Other questions can share the edited passages](docs/DESIGN.md#comparing-editions).

## What a result does not show

* It is about six novels, written and checked by language models under a plan, and mostly about what holds at the end of them. It does not measure speed, price or many users.
* A result belongs to a memory together with its writing model, its settings and the reader. Settings are in `engines/`. Better ones are welcome: open an issue or a pull request.
* Look at the kinds of questions, not only at the order. A simple rule, such as ignoring late remarks, can explain a good number.

A memory run with `run.py` has the rights of your account. For a stranger's memory use [`isolated.py`](docs/ISOLATED.md).

## Files and licence

`run.py` feeds, reads and marks. `judge.py` asks the judges. `rank.py` makes the tables: `python rank.py table results/six-books-with-ame.tsv` prints the one above, `results/six-books.tsv` holds it without AME Plain, `results/five-books-four-builds.tsv` the first five books, `results/five-books.tsv` the first two builds alone, `results/states.tsv` the first three books, and `rank.py kinds` shows each kind of question apart. `builds.py` shows every build and how far a difference depends on them. `pairs.py` sets two memories side by side, question by question. `facts.py` shows the history of a fact and what a memory handed over of it ([how](docs/FACTS.md)). `published.py` takes the published messages for a reader of your own ([how](results/second-reader/README.md#try-your-own-reader)). `isolated.py` runs a stranger's memory without network and without access to your files ([how](docs/ISOLATED.md)).

Programs: [MIT](LICENSE). Books, questions, keys, passages and results: [CC BY 4.0](LICENSE-DATA.md). The tokenizer file belongs to its authors ([MIT](parts/TOKENIZER-LICENSE.txt)).

Please do not train on the books and questions. They carry this mark so that they can be found and left out: `novel-memory-benchmark canary 8fdc459b-96fe-40c4-befd-ea5626760e10`.
