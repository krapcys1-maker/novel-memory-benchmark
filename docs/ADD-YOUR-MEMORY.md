# Add your own memory

Your program is started once for a book. It reads one JSON line at a time from standard input and answers each with one JSON line on standard output, in UTF-8. **Flush after every line**, or both sides wait for each other. Print anything else to standard error.

| It gets | It answers |
|---|---|
| `{"op": "chapter", "number": 1, "date": "Monday 6 October", "text": "..."}`, 30 times in order | `{"ok": true}` |
| `{"op": "finish"}` | `{"ok": true}` |
| `{"op": "ask", "question": "..."}` | `{"items": [{"chapter": 3, "text": "..."}]}`, best first |

Paragraphs in `text` are separated by an empty line. An item has these two fields and no others.

`engines/words.py` is the shortest complete example. `engines/_shared.py` takes care of the lines and of a library that prints; with it a memory is three functions:

```python
import _shared
_shared.serve(add, finish, ask)      # add(number, date, text), finish(), ask(question) -> [(chapter, text), ...]
```

```sh
python run.py memory out/mine press wrong -- python engines/my_memory.py
```

`out/mine/messages.json` shows what the reader will see for each question. Look at a few before you pay for a reader.

## Read, judge, compare

Do this for `press` and `hotel` (`out/mine-hotel`), with the reader and the judges of [the real run](../README.md#a-real-run):

```sh
python run.py read out/mine first -- python readers/openai_compatible.py READER-MODEL
python judge.py ask judged one out/mine/first out/mine-hotel/first -- python readers/openai_compatible.py JUDGE-MODEL
python judge.py ask judged two out/mine/first out/mine-hotel/first -- python readers/openai_compatible.py OTHER-MODEL https://ADDRESS/v1 SECOND_KEY
python judge.py third judged last one two out/mine/first out/mine-hotel/first -- python readers/openai_compatible.py THIRD-MODEL
```

Start a fresh table for this kit. Use a new entry name and the same two books when adding another memory.

```sh
python rank.py add out/states.tsv "My memory" out/mine/first out/mine-hotel/first
python rank.py table out/states.tsv hotel press
python rank.py kinds out/states.tsv
```

For all four public books, build, read and judge `archive` and `railway` in the same way and name all four readings in one `add` command.

Keep the reader and judges fixed across entries. The first published table, of 29 December, predates kit 1.1.0. To work with that table, use [the earlier kit](VERSIONS.md). The published memories were read by GPT-6.3 Astra. You can inspect their original messages in `results/messages/`.

## Rules

* The questions come only after `finish`. Keep nothing from one question for the next: questions of one book can tell about each other. `run.py` cannot check this; `isolated.py` prevents it.
* An item is a passage or a note in your own words. A note may already be the answer. It may not give the reader orders. You can see what was shown in `messages.json`.
* Items are taken best first until 2,000 tokens are full. The one that no longer fits is cut at a space and marked `[cut]`, or left out if fewer than seven words remain. Nothing after it is shown. Then everything is shown in the order of the chapters, each with its date.
* Within a chapter, items keep the order in which you returned them. This applies even to exact quotations. If you send the later event first, the reader sees it first. [How ordering works](DESIGN.md#order-within-a-chapter).
* An empty list is allowed. The reader then sees that there is nothing.
* One chapter or answer may take 15 minutes; `--wait SECONDS` before `--` allows more.
* Say what your memory uses: model, settings, version. The command and the digests of the files named in it are saved in `run.json`.

## Send a result

Open an issue or a pull request with: your plug-in or a link to it, `run.json`, the marks (`marks.json`) of two readings for each public book, the reader and its own test, and the judges. For the two private books the memory has to be run by the maintainer; that works today for programs that need nothing but Python's standard library ([isolated](ISOLATED.md)), others by agreement.
