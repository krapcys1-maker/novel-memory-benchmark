# The same messages, a small reader

The ranking on the front page has one reader, GPT-6.3 Astra. Here Claude Haiku 5.5 (low) answers from exactly the messages that Astra saw: four public books, edition `wrong`, builds one and two of Mem0, Hindsight and the notes, the first material of the others. Nothing was built again. **This is a second table and not a part of the ranking,** because Haiku does not pass our test for a reader: with the right passages it has 87 %, not 99 %.

| Place | Memory | Right, mean of the books | 95 of 100 | archive, of 60 | hotel, of 44 | press, of 49 | railway, of 60 | late remark, of 51 | not in the book, of 50 | Astra, same messages |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|  | (the right passages) | 87 % |  | 57 | 40 | 41 | 47 | 39 | 48 | 99 % |
| 1 | Hindsight | 63 % | 58 to 68 | 21 | 38 | 33 | 38.5 | 24.5 | 48.5 | 70 % |
| 2 | AME Plain | 57 % | 51 to 63 | 19 | 30 | 37 | 32 | 19 | 48 | 64 % |
| 2 | Mem0 | 56 % | 51 to 61 | 16.5 | 35.5 | 30.5 | 31.5 | 22.5 | 49.5 | 65 % |
| 2 | Word search | 54 % | 48 to 61 | 15 | 29 | 34 | 34 | 17 | 49 | 64 % |
| 5 | Word search and meaning | 46 % | 40 to 52 | 10 | 31 | 27 | 25 | 18 | 50 | 51 % |
| 6 | Search by meaning | 33 % | 27 to 39 | 5 | 25 | 21 | 15 | 11 | 50 | 38 % |
| 7 | Rolling notes | 18 % | 14 to 22 | 3.5 | 17.5 | 4 | 10.5 | 7 | 50 | 21 % |

`python rank.py table results/second-reader/states.tsv` prints it without the last column. [How to read the columns](../README.md).

**The order holds.** Hindsight stays first alone; AME Plain, Mem0 and word search stay level. So for these memories the choice would not change with the smaller reader. Every memory loses, between 3 and 10 points.

**The small reader loses where an old value stands beside the new one.** With [the evidence table](../evidence/README.md) the questions can be split by what was in the message:

| Memory | only the value that counts: Astra, Haiku | both values: Astra, Haiku |
|---|---:|---:|
| Hindsight | 41.5, 40 of 43.5 | 104, 91.5 of 117 |
| Mem0 | 42.5, 39.5 of 45.5 | 93, 75.5 of 101 |
| AME Plain | 43, 42 of 45 | 89, 76 of 93 |
| Word search | 41, 42 of 43 | 91, 70 of 93 |
| Word search and meaning | 44, 41 of 44 | 58, 52 of 59 |
| Search by meaning | 43, 40 of 44 | 30, 26 of 31 |
| Rolling notes | 31, 28.5 of 35.5 | 8.5, 7 of 14 |

This table counts the disputed question of `press`, as the evidence table does. The first one leaves it out.

**An outdated remark is the hard case, also on perfect evidence.** With the right passages, on questions that rest on one fact and ask about the end of the book:

| Case ([`facts.py`](../../docs/FACTS.md)) | Questions | Astra | Haiku |
|---|---:|---:|---:|
| changed, and an outdated remark comes later | 45 | 44 | 29 |
| changed, and told late | 6 | 6 | 4 |
| other changes and corrections | 71 | 70 | 67 |
| one value only | 39 | 39 | 38 |

The disputed question of `press` is left out here. The 45 are not the 51 of the first table: those are the questions of the kind "late remark" in `press`, `hotel` and `archive`, also where two or three facts have to be joined. For such a reader it is worth writing beside an entry what the files in [`facts/`](../../facts) know: since when it holds, and how the speaker knows.

## How it was run

* 2 January 2027. The messages were taken with `published.py`; all 40 files equal the published ones, label by label. The right passages come from `run.py passages`.
* A program compared each answer with the key and with the list of known answers. What it could not decide went to Claude Haiku 5.5 (high) and Gemini 4 Neon High, together with the answers for [the three editions](../editions/README.md): 995 different answers. The two disagreed on 40, in 20 of them on whether the answer is right, in the others only on what kind of mistake it is. These 40, and 88 on which both had said good although a part of the key's words was missing, went to Claude Opus 5.6 (high).
* One judge is the same model as the reader, with more effort. It never saw which reader had answered, and no answer got a point from it alone.

`answers.tsv` has every answer with all decisions, `states.tsv` the states, `runs.tsv` the digests.

## Try your own reader

No memory has to be built for that.

```sh
python published.py list
python published.py take out/hindsight-press "Hindsight" press 1
python run.py read out/hindsight-press mine -- python your_reader.py
python run.py mark out/hindsight-press mine
```

`run.py mark` counts what the key decides and lists the answers that are still open. Those go to `judge.py` first, [as in every run](../../docs/JUDGING.md).

Read the right passages too (`python run.py passages out/right press wrong`) and give that number beside the others.

## Limits

One small reader, one reading, four books that are public. Another small model may fail in another way.
