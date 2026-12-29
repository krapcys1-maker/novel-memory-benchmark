# Novel memory benchmark

**Does a memory know how things stand at the end of a long story?**

A memory system reads a whole novel once, chapter by chapter, about 100,000 words. In the novel things change: somebody else gets the key, the shop moves, a price goes up. Sometimes a person who has been away repeats, much later, how it used to be. Then the memory is asked short questions such as "Who feeds the goat now?" (an invented example) and hands over at most 2,000 tokens. A language model that sees nothing else answers.

So this measures what an assistant with a memory needs most: the **present** state, not just something similar that was said once.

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

Mem0, Hindsight and the notes wrote with Claude Haiku 5.5; GPT-6.3 Astra answered. [How this was measured, every answer for the two public books, and what it does not show](results/README.md).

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

## A real run

> **This costs money and sends text away.** The questions and the passages go to the reader, and with the answers to the judges; a memory that writes with a model sends it the whole book. For one book: 52 or 62 calls of the reader (about 2,300 tokens each), some 10 calls for each judge (about 10,000 tokens each), and for writing about 180 calls with Mem0, 300 to 330 with Hindsight, 90 to 160 with the notes, each a few thousand tokens. A call that fails is tried up to four times, and a judge is asked up to three times for answers it left out; a provider may charge for all of them. If a run stops, the same `read` or `ask` command goes on where it stopped, but a memory that stops has to read the book again from the start, in a new folder. Set a spending limit at your provider first. A key typed as below stays in the history of your shell.

This example takes the word search as the memory, one model as the reader and two others as judges. Put in names your provider knows, and use judges from different makers. The program only checks that the two commands differ.

```sh
# the keys; in PowerShell: $env:READER_API_KEY = "..."
export READER_API_KEY=...        # the reader and the first judge, at api.openai.com
export SECOND_KEY=...            # the second judge, at another address

# 1. a memory reads the book and is asked every question
python run.py memory out/words2 press wrong -- python engines/words.py

# 2. a language model answers from what the memory handed over, one fresh call a question
python run.py read out/words2 first -- python readers/openai_compatible.py READER-MODEL

# 3. two judges decide about the answers; they never see which memory it was
python judge.py ask judged one out/words2/first -- python readers/openai_compatible.py JUDGE-MODEL
python judge.py ask judged two out/words2/first -- python readers/openai_compatible.py OTHER-MODEL https://ADDRESS/v1 SECOND_KEY
python judge.py settle judged one two out/words2/first

# 4. the result
python run.py mark out/words2 first
```

`settle` stops with an error if something is open: the judges differ, or both say good although a part of the right answer is missing. Then open `judged/differ.tsv`, read the passages (`key/press-passages-wrong.json`, by label), write `good`, `stale`, `wrong` or `refusal` into the column `decision`, save it as `judged/settled.tsv`, tab-separated, and run `settle` again.

`readers/openai_compatible.py` works with services that speak the chat completions form of OpenAI, also on your own computer. `readers/claude_code.py` and `readers/codex.py` use the signed-in commands `claude` and `codex` instead of a key.

**Test your reader first.** A reader that cannot answer from the right passages says nothing about a memory: `python run.py passages out/right press wrong`, then read, judge and mark as above. Several of the readers tried here failed; see [results](results/README.md).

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

**Add your own:** copy `engines/words.py`. It is short: one JSON line in, one JSON line out. [How to](docs/ADD-YOUR-MEMORY.md).

## The books

| Book | Place | Chapters | Words | Questions with an answer | Not in the book |
|---|---|---:|---:|---:|---:|
| `hotel` | a hotel by a mountain lake | 30 | 101,670 | 44 | 8 |
| `press` | a small printing house | 30 | 107,529 | 49, and 1 disputed | 12 |
| `baths` | hidden, not published | 30 | 113,693 | 50 | 12 |

The third book stays private. A model may one day have learned the two public ones by heart, and somebody may tune a memory to them. The hidden book is the check on material nobody could prepare for. It is also harder in its own way: most changing things in it have a nickname that the question does not use. So a lower number there alone is no proof of tuning.

Each book has three editions (`wrong`, `silent`, `twin`) that differ only in 14 late remarks: out of date, about something else, or true. The table uses `wrong`. [Why](docs/DESIGN.md).

## What a result does not show

* Three books are three books, and they were **written by language models** under a plan. **No person has read them in full or judged the answers.** Models checked the books and keys, and models judge the answers; [how](docs/JUDGING.md).
* A result belongs to a memory **together with** its writing model, its settings and the reader. The products here ran with a small writing model and few settings of our own, and not with the same ones: Mem0 got blocks of about 3,000 characters as messages of a user (it is made for conversations) and gave its 30 best memories without a second ranking; Hindsight got whole chapters with their dates and was asked with a middle search budget. Only the 2,000 tokens for the reader are the same for all. These scores do not show which product is best with other settings or another model.
* A good result can have a simple reason, such as a rule to ignore late remarks. Look at the kinds of questions, not only at the order.
* Two judges that agree can both be wrong. How they did on answers with a known truth is in the [results](results/README.md).
* A memory run with `run.py` is a program on your computer with all your rights. Look at a stranger's memory first, or use [`isolated.py`](docs/ISOLATED.md). If a run of Hindsight is killed, its container may stay: `docker ps`, then `docker rm -f story-hindsight-...`.
* It says nothing about speed, price, many users, or forgetting on request.
* The author of the benchmark also wrote the plug-ins. If you make one of these products and see a mistake, please open an issue.

## Files and licence

`run.py` feeds, reads and marks. `judge.py` asks the judges. `rank.py` makes the table from [`results/states.tsv`](results/states.tsv). `isolated.py` runs a stranger's memory without network and without access to your files ([how](docs/ISOLATED.md)).

Programs: [MIT](LICENSE). Books, questions, keys, passages and results: [CC BY 4.0](LICENSE-DATA.md). The tokenizer file belongs to its authors ([MIT](parts/TOKENIZER-LICENSE.txt)).

Please do not train on the books and questions. They carry this mark so that they can be found and left out: `novel-memory-benchmark canary 8fdc459b-96fe-40c4-befd-ea5626760e10`.
