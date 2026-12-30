# Novel memory benchmark

**Does a memory know how things stand at the end of a long story?**

A memory system reads a whole novel once, chapter by chapter, about 100,000 words. In the novel things change: somebody else gets the key, the shop moves, a price goes up. Sometimes a person who has been away repeats, much later, how it used to be. Then the memory is asked short questions such as "Who feeds the goat now?" (an invented example) and hands over at most 2,000 tokens. A language model that sees nothing else answers.

So this measures what an assistant with a memory needs most: the **present** state, not just something similar that was said once.

**Kit 1.2.0** requires an explicit decision when the story has no answer and a judge votes `refusal`. A person reviews answers over 4,000 characters in full. The ranking below predates both this change and the Hotel Q06 excerpt correction in 1.1.0. [Which files changed and how to reproduce the original table](docs/VERSIONS.md).

## Ranking, 29 December 2026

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

**How to read it.** 143 questions have a settled answer; the score is the share answered rightly, first in each book, then the mean of the three books. Every number of a memory is the mean of two readings, therefore the halves. "95 of 100" is the middle range of the score when the questions are drawn again 10,000 times. The place is one plus the number of memories that are clearly better by these draws. The same place does not prove that two memories are equal. "Late remark", "one name" and "two names" are parts of the 143 and overlap: after a late remark the last thing said is out of date; the names concern the changing things of the hidden book `baths`, where the question may use another name than the story mostly does. The 32 questions that are not in the book count apart; right is "not known". The lines in brackets are checks of the reader and get no place.

Mem0, Hindsight and the notes wrote with Claude Haiku 5.5. GPT-6.3 Astra answered. [How this was measured, every answer for the two public books, and what it does not show](results/README.md).

**A limitation of the Mem0 result.** The writer received the chapter date in the text and the runtime date in its observation field. In the first build of `press`, 36 of 62 reader inputs contain a weekday that conflicts with a calendar date. The effect on answers is unknown. [Check the dates and the installed writer offline](docs/CLOCK.md).

**What came out**

* **Three memories share the first place.** No clear difference shows between Hindsight, plain word search and Mem0. None of them reaches three quarters.
* **The order changes with the book.** Hindsight and Mem0 have the same score in `hotel`, Hindsight has the highest in the hidden book, word search in `press`. In `press` our questions often repeat the words of the passage, which suits word search.
* **Another name is the hardest case.** On the 28 questions with two names the three searches have 0 right, the notes 0.5, Mem0 5.5 and Hindsight 8.5. On the other 22 of that book word search has all 22, Mem0 19.5 and Hindsight 19.
* **They miss in different ways.** In the misses we opened, a search over the text mostly showed only the old value. In `press`, Mem0 and Hindsight mostly had not kept the fact at all.
* **This one page of rolling notes** had 20 %.

[Why the memories missed](results/README.md#why-the-memories-missed), with cases to look up.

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

Two [offline reader checks](docs/READER-AUDITS.md) compare repeated answers and inspect the evidence available for a correct “not known”. Try `python audit_repeats.py --published` or `python audit_refusals.py --published` on the two public books. The checks leave the scores unchanged.

For Press Q26 and Q46, `python audit_late.py --published` [compares short answers with the earlier value and the late claim](docs/JUDGING.md#optional-press-report). The report keeps the original marks.

## A real run

**What it costs, for one book:** 52 or 62 calls of the reader (about 2,300 tokens each) and up to 5 calls for each judge (about 10,000 each). A memory that writes with a model needs more: about 180 calls with Mem0, 300 to 330 with Hindsight, 90 to 160 with the notes, a few thousand tokens each. The texts go to the services you name. If a run stops, the same `read` or `ask` command goes on where it stopped.

This example takes the word search as the memory, one model as the reader and two others as judges. Put in names your provider knows, and take judges from different makers.

```sh
# the keys
export READER_API_KEY=...        # the reader and the first judge, at api.openai.com
export SECOND_KEY=...            # the second judge, at another address

# 1. a memory reads the book and is asked every question
python run.py memory out/words2 press wrong -- python engines/words.py

# 2. a language model answers from what the memory handed over, one fresh call a question
python run.py read out/words2 first -- python readers/openai_compatible.py READER-MODEL

# 3. the key marks; two judges decide about answers in new words, a third one where they differ
python judge.py ask judged one out/words2/first -- python readers/openai_compatible.py JUDGE-MODEL
python judge.py ask judged two out/words2/first -- python readers/openai_compatible.py OTHER-MODEL https://ADDRESS/v1 SECOND_KEY
python judge.py third judged last one two out/words2/first -- python readers/openai_compatible.py THIRD-MODEL

# 4. the result
python run.py mark out/words2 first
```

A model on your own computer needs no key: `python readers/openai_compatible.py MODEL http://localhost:11434/v1`. In PowerShell every `export NAME=value` is `$env:NAME = "value"`.

The key decides about half of the answers by itself. [How the rest is judged](docs/JUDGING.md).

`readers/openai_compatible.py` works with services that speak the chat completions form of OpenAI, also on your own computer. `readers/claude_code.py` and `readers/codex.py` use the signed-in commands `claude` and `codex` instead of a key.

**Test your reader first.** Run `python run.py passages out/right press wrong`, then read, judge and mark as above. Repeat for `hotel` with a fresh folder. Apply the 90% minimum separately to settled questions and to correct refusals in each book. For `press` this requires 45/49 and 11/12 respectively, with disputed Q20 set aside. For `hotel` it requires 40/44 and 8/8. Several readers [fell short on this check](results/README.md#the-readers-own-test).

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
| `baths` | hidden, not published | 30 | 113,693 | 50 | 12 |

The third book stays private. A model may one day have learned the two public ones by heart, and somebody may tune a memory to them. The hidden book is the check on material nobody could prepare for. It is also harder in its own way: most changing things in it have a nickname that the question does not use. So a lower number there alone is no proof of tuning.

Each book has three editions. Fourteen late remarks per book are out of date in `wrong`, about something else in `silent` and true in `twin`. The table uses `wrong`. [Other questions can share the edited passages](docs/DESIGN.md#comparing-editions).

## What a result does not show

* It is about three novels, written and checked by language models under a plan, and about what holds at the end of them. It does not measure speed, price or many users.
* A result belongs to a memory together with its writing model, its settings and the reader. Settings are in `engines/`. Better ones are welcome: open an issue or a pull request.
* Look at the kinds of questions, not only at the order. A simple rule, such as ignoring late remarks, can explain a good number.

A memory run with `run.py` has the rights of your account. For a stranger's memory use [`isolated.py`](docs/ISOLATED.md).

## Files and licence

`run.py` feeds, reads and marks. `judge.py` asks the judges. `rank.py` makes the table from [`results/states.tsv`](results/states.tsv). `isolated.py` runs a stranger's memory without network and without access to your files ([how](docs/ISOLATED.md)).

Programs: [MIT](LICENSE). Books, questions, keys, passages and results: [CC BY 4.0](LICENSE-DATA.md). The tokenizer file belongs to its authors ([MIT](parts/TOKENIZER-LICENSE.txt)).

Please do not train on the books and questions. They carry this mark so that they can be found and left out: `novel-memory-benchmark canary 8fdc459b-96fe-40c4-befd-ea5626760e10`.
