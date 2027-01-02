# Reproducing results across kit versions

## 1.7.0 · 2 January 2027

Data and tools for research on the four public books. The questions came from a project that studies how a memory should date its entries.

* New: `facts/` with [every statement about every fact](FACTS.md) behind the 214 settled questions, and `facts.py`. New: `pairs.py` and `published.py`.
* New results: [where the answer was lost](../results/evidence/README.md), [the same messages with a small reader](../results/second-reader/README.md), [the three editions](../results/editions/README.md).
* The public books, questions, keys, known answers, passages and the programs that measure are byte-identical to 1.6.0, so the kit digest stays the same and readings of both versions may be compared. The ranking is the same.

For the last checkout without these files, run the following in a full clone.

```sh
git worktree add --detach ../novel-before-facts 427a01ff8729e03975552702dd29b61c6de96d20
```

## 1.6.0 · 1 January 2027

The engine of the author of this benchmark, AME Plain, is in the table. The owner decided to publish it after seeing the result. [What it is, how it was run and what came out](../results/ame-plain/README.md). Its code is not public.

* The public books, questions, keys, known answers, passages and the programs that measure are byte-identical to 1.5.0, so the kit digest stays the same and readings of both versions may be compared.
* No score or range of another memory changed. The last three memories moved from places 4, 5 and 6 to 5, 6 and 7. `python rank.py table results/six-books.tsv` prints the table of 1.5.0.
* `rank.py` and `builds.py` now add fractions in the same way under every Python. Before, the end of one range could be rounded to 48 or to 49, depending on the version. The tables published before come out unchanged.
* The front page named an older file as the source of its table and spoke of five novels. Both are corrected.

For the last checkout without this entry, run the following in a full clone.

```sh
git worktree add --detach ../novel-six-books b50a8806b7c69bfb39a1dcbd4f7f49db1b213aaa
```

## 1.5.0 · 1 January 2027

Results of a sixth book, which stays private. [What it asks, how it was tested and what came out](../results/hidden-book/README.md).

* The public books, questions, keys, known answers, passages and the programs that measure are byte-identical to 1.4.0, so the kit digest stays the same and readings of both versions may be compared.
* The table on the front page now counts six books. The six memories have a lower mean than in 1.4.0, because each of them scores lower on the new book than on the five before. The results of those five are unchanged. `python rank.py table results/five-books-four-builds.tsv` prints the table of 1.4.0.

For the last checkout before the sixth book, run the following in a full clone.

```sh
git worktree add --detach ../novel-five-books 5cd5e58f3c215af2a286f8acdbc3981dafe7a27f
```

## 1.4.0 · 31 December 2026

A third and a fourth build of Mem0 and of Hindsight in all five books. [Every build, and what the order of the two depends on](../results/four-builds/README.md).

* Books, questions, keys, known answers, passages and the programs that measure are byte-identical to 1.3.0, so the kit digest stays the same and readings of both versions may be compared.
* `builds.py` is new. It prints every reading of an entry and the range of a difference when the builds are drawn again as well as the questions.
* `audit_clock.py published` also reads the Mem0 inputs of builds three and four.
* The table on the front page now counts four builds of Mem0 and Hindsight. The earlier tables and result files are unchanged: `python rank.py table results/five-books.tsv` prints the table of 1.3.0.

For the last checkout before the new builds, run the following in a full clone.

```sh
git worktree add --detach ../novel-two-builds ac16c7225ec66666a92a8b7365d24e8004552ba3
```

## 1.3.0 · 30 December 2026

Two novels are new, `archive` and `railway`, each with 75 questions, keys, known answers and passages in three editions. [What they ask and how they were tested](ARCHIVE-AND-RAILWAY.md).

* `rank.py kinds` prints every kind of question apart. In `rank.py table` the column "late remark" now also counts the 23 questions of `archive` that rest on an outdated remark. `railway` names its kinds otherwise and has none in this column. The published table of 29 December comes out unchanged.
* `engines/hindsight.py` looked for the year of a book only from 2025 on. `archive` plays in 2024 and would have been given the years 2029 and 2030. The search now begins with 2024. The dates of the other books stay the same.
* The books, questions, keys, known answers and passages of `hotel` and `press` are byte-identical to 1.2.0, and so are their results.
* [Results for the new books and a table of all five](../results/archive-railway/README.md). The readings were made with the same settings, writing model and reader as those of 29 December.

For the last checkout with two books, run the following in a full clone.

```sh
git worktree add --detach ../novel-two-books dd879ed824bc43d4b65fa97d11f4a63d9d65fca4
```

## 1.2.0 · 29 December 2026

A judge could vote `refusal` on a question with the key `not known` and the software would turn that vote into `good`, even when the answer offered a value. The same conversion applied to the deciding vote. Separately, a judge could see only the first 4,000 characters of a longer answer, including on the deciding pass. [The current review rules](JUDGING.md#incomplete-or-incompatible-verdicts) leave those cases open until they get an applicable decision on the full answer.

The kit now includes `judge.py` in the manifest and binds cached votes to the kit. Use a fresh judging directory and a fresh results table. The separate historical pattern utility in `parts/stories/grade.py` now sends partial and reordered matches to review. Its patterns do not score the public leaderboard.

`hotel` and `press`, their questions, keys, known answers and supplied passages are byte-identical to 1.1.0. No result file changed. For the last checkout before the review changes, run the following in a full clone.

```sh
git worktree add --detach ../novel-before-review 65bf1619ef261703775c0d11e18cfab88ba3560c
```

## 1.1.0 · 29 December 2026

Hotel Q06 had two quotations under one chapter 18 heading. They were separated by nine paragraphs in the novel. The next line after a question about soup appeared to be a reply about a cake tower. A second heading now marks the start of the later quotation. The selection of paragraphs stays the same.

This changes three of the 342 supplied reader messages for the two public books. An unresolved answer to Hotel Q06 can also reach the judges with this updated excerpt. The question, answer key, books, memory interface and scoring rules stay the same. No new reader or judge scores are reported.

| Hotel Q06 | Before | 1.1.0 |
|---|---:|---:|
| `wrong` | 1,675 tokens | 1,683 tokens |
| `silent` | 1,669 tokens | 1,677 tokens |
| `twin` | 1,675 tokens | 1,683 tokens |

## Reproduce the original table

Run this from the repository root. It uses the archived marks, with no reader or judge calls.

```sh
python rank.py table results/states.tsv
```

The [published results](../results/README.md) predate the change. To work with the last public kit before the correction, keep it in a separate directory. From a full clone with the dependencies installed, run

```sh
git worktree add --detach ../novel-before-q06 04f44e7ed7ea671fc92b0d7e7b6a659dcc8d297b
cd ../novel-before-q06
python run.py check
python rank.py table results/states.tsv
```

## Match a saved run to its inputs

Use the `kit` field in `run.json`. It is the SHA-256 digest of `files.json`, printed by `python run.py check`. Several commits used the 1.0.0 citation label. The table below identifies the public inputs more precisely. A digest covers the files listed in the manifest. Record the Git commit as well for the code outside it.

| Public snapshot | Kit digest |
|---|---|
| [First public commit](https://github.com/krapcys1-maker/novel-memory-benchmark/tree/00adb75b7e0f1508b5f410075a017ff648dd12d3) | `2d4127f5969010530cc3643726e032fb5b7bd48ca21b41b60729203ac118527f` |
| [Last before the correction](https://github.com/krapcys1-maker/novel-memory-benchmark/tree/04f44e7ed7ea671fc92b0d7e7b6a659dcc8d297b) | `0f2759b3f656bee84965523d8a032f74974e76fe8433ab927403333e5ee4a88c` |
| 1.1.0 | `9df187bf7a52cbb0f9b68df0add9f07e7bb685735fc817645ed07ca24bb7076b` |
| 1.2.0 | `ad57a755a96d0402ff863615b782c9a51ea2e00193d9fde99b794baddff8d446` |
| 1.3.0 to 1.6.0 | `b5740dede7987eb0bc40d16515a9b3cc2c488864f86ef2bd212a554d90a52fcd` |

Keep separate output and judging directories for each kit. Finish existing readings with the matching checkout. New tables from `rank.py add` carry the kit digest on every row. The command rejects a different kit or a table with no digest. `rank.py table` still reads the original eight-column format, which cannot establish the input version by itself. Use a fresh table for [new comparisons](ADD-YOUR-MEMORY.md).
