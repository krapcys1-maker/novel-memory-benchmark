# Reproducing results across kit versions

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

Keep separate output and judging directories for each kit. Finish existing readings with the matching checkout. New tables from `rank.py add` carry the kit digest on every row. The command rejects a different kit or a table with no digest. `rank.py table` still reads the original eight-column format, which cannot establish the input version by itself. Use a fresh table for [new comparisons](ADD-YOUR-MEMORY.md).
