# The history of every fact

The key says what the right answer is. The files in [`facts/`](../facts) say **why**: for each fact behind the questions of the four public books that have an answer (214 facts and, by chance, also 214 questions) they list every statement about it, in the order of the book, with the speaker, the day, and the day to which the information belongs. They are an addition. Books, questions, keys and marks are those of kit 1.3.0, and the kit digest is unchanged.

Use them to test a rule on perfect evidence, to see where a memory lost an answer, or to build notes with a second date.

```sh
python facts.py show archive Q18      # one question, to read
python facts.py check                 # every quotation stands in its book, and the history leads to the key
python facts.py rules [BOOK ...]      # simple rules that see every statement
python facts.py shown out/words       # which statements a memory has handed over
```

None of these starts a model.

## The format, `novel-facts-v1`

`questions` names for each settled question its `facts` in the order in which they are needed, the `answer` of the key and the `day` it asks about (null is the end of the book). A question about a complete set has `"list": true`, and `also` names facts that help to see that nothing is missing.

`facts` holds for each fact `ask` (a question about this fact alone, which can be asked by itself), `now` (its value at the end), `event` (true for something that happened once, such as a sale, or a birthday), a `note` where a day needed thought, and `statements`. One fact, the terms for bicycles in `railway`, has `parts`: its value at the end is made of two statements, and both are needed.

| Field | Meaning |
|---|---|
| `editions` | where the statement stands; an outdated remark only in `wrong`, its true counterpart only in `twin`. In `silent` the same scene is about something else and gives no statement |
| `chapter`, `paragraph`, `said` | place, counted from one on blank lines, and the day of the chapter |
| `speaker`, `basis` | who says it, and how they know: decided it, saw it that day, read it on last year's card |
| `value` | the value in this statement |
| `kind` | `first`, `change`, `told late` (holds since a day clearly before the chapter), `repeat`, `plan`, `plan taken back`, `exception`, `exception ends`, `correction`, `outdated`, `mistaken`, `in part` |
| `holds` | whether the value was right when it was said; for a plan, whether it came into force or still stands |
| `as_of` | the day to which the information belongs: for a new state the day from which it holds, for something seen, read or heard earlier that earlier day. `2025-10` or `2025` if the book gives no more |
| `as_of_known` | `told` (follows from words of the book), `same day`, `estimated` (only a season or a vague span), `not told` (then `as_of` is null) |
| `as_of_words`, `as_of_chapter` | the words it follows from, and their chapter if it is another one |
| `until` | last day, if the statement names one. Where an exception ends by a later statement (`exception ends`), the `as_of` of that one is the first day without it |
| `quote` | a literal piece of the paragraph that carries the value |

A plain description, such as a boat that lies in the boathouse, has `not told`: nobody says since when. We did not put the day of the chapter there, because that would be a claim of the file and not of the book. Whoever needs a day for every statement can fall back on `said`, as `facts.py rules` does.

## What simple rules reach

`facts.py rules` gives each rule every statement about one fact, so nothing is lost on the way, and takes the value of the statement the rule points to. Edition `wrong`, the 162 questions that rest on a single fact and ask about the end of the book:

| Rule | remark, archive | remark, hotel | remark, press | remark, railway | told late | other change or correction | one value |
|---|---:|---:|---:|---:|---:|---:|---:|
| (questions) | 5 | 14 | 14 | 12 | 7 | 71 | 39 |
| the last that is said | 0 | 0 | 0 | 0 | 4 | 56 | 39 |
| the newest information | 5 | 14 | 14 | 0 | 5 | 55 | 39 |
| the newest whose day is known | 5 | 14 | 6 | 9 | 5 | 59 | 39 |
| the last whose information is not older than the chapter | 2 | 14 | 13 | 0 | 2 | 60 | 39 |
| what is said most often | 0 | 1 | 0 | 0 | 4 | 51 | 39 |

"Newest" uses `as_of` and, where no day is told, the day of the chapter. A month or a year without a day counts from its beginning. Counted from its end, the two rules with "newest" lose three questions more: Q18 and Q46 of `hotel` and Q19 of `railway`.

* **The last thing said** never survives an outdated remark.
* **The newest information** solves every question of this table in `archive`, `hotel` and `press`, also the three changes that `press` tells late. All its misses are in `railway` (`python facts.py rules press` shows one book). So in those three it is enough to keep, beside each entry, the day to which the information belongs.
* **In `railway` the same rule solves none of the 12 questions with an outdated remark.** We read all twelve: the speaker mentions the old value in passing and nothing says how old the knowledge is. A second date cannot help where the book gives none. Trusting only statements with a known day solves 9 of the 12, and costs 8 of 14 in `press`.
* **Distrusting** a statement whose information is older than its chapter is not the same as comparing days: it loses most changes that are told late.
* **Of the other 33 changes and corrections in `railway`** the newest information misses 18. In 11 it takes a later remark that is simply mistaken, in 5 a plan that was taken back or is not yet in force, in 2 a statement that holds only a part of the answer.

These rules were chosen after the books were written, and the days were set by helpers that knew the key. The table says what a date can do at best, not what a memory will reach.

## Where an answer is lost

`facts.py shown` looks for the quotations in what the reader was given and sorts the questions:

| State | Meaning |
|---|---|
| `current` | every needed fact is there with the value that counts |
| `both` | the same, and an older or mistaken value as well |
| `older` | of some needed fact only another value is there |
| `none` | some needed fact is not there at all |

This works for memories that hand over the words of the book. A memory that writes its own sentences shows `none` here and has to be read; [how that was done for Mem0, Hindsight and the notes](../results/evidence/README.md), with the table.

With the right passages every one of the 214 questions is `current` or `both`.

## How the files were made

For `archive` and `railway` the places, speakers and values come from the plan after which the books were written; each place was compared with the text by a program. The statements of 53 questions of `hotel` and `press` started from notes made for [an experiment with dated notes](https://github.com/krapcys1-maker/adaptive-agent-memory-research/tree/main/data/lab/novel-memory-dated-notes-53-qwen3-4b) (CC BY 4.0). Claude Opus 5.6 then read each book whole, one helper a book, found the statements of the other facts, and wrote speaker, basis, days and quotations. It knew the key.

Checked by program: each of the 579 quotations stands in its paragraph, in exactly the editions named, and the words for a day stand in their chapter. From the statements alone `facts.py` derives the value of every fact at the end of the book, and the answer of the key, also for the 11 questions that ask about an earlier day, in all three editions. For the two questions about a complete set it checks the facts one by one, and for the fact with `parts` that both parts are stated.

**The days were set a second time, blind.** GPT-6.3 Astra (medium) saw the scene, the thing and its value, but not our day or the key: 100 statements with a day that we call `told` or `estimated`, and 100 drawn from the others. In 166 of 200 it gave the same day, or the same month or year where one of the two was less exact. In 15 we say `not told` and it put the day of the chapter. We read the other 19. They are vague words of the book ("after the harvest"), the choice between the day a paper was written and the day it was read, and the choice between the day of a decision and the day it takes effect. None was a wrong reading of the text by the rules above, so no day was changed.

## Limits

* The list holds what is **said about the fact**. Other sentences can give a value away without being a statement about it, a doctor who is simply called by her name for example.
* A quotation that is shown need not be understandable alone: the sentence may say "he" and the name stand one paragraph earlier.
* Small repetitions in the same scene are left out.
* `outdated` and `mistaken` are our reading where the book says only that the value is wrong.
* Whoever tunes a memory with these files has seen the key. Such a result belongs to `hotel`, `press`, `archive` and `railway` as known books, and [the two private books](../README.md#the-books) are the check.
