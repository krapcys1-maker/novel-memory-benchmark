# How answers are judged

**The key decides first.** The program compares the answer with the key. It gives a point only for an answer it knows to be right, and a zero only for a value it knows to be old or different and that stands alone. As soon as the answer says more than that, a judge decides. Then comes the list of known answers (`key/BOOK-known.json`): wordings from earlier readings that are settled already. What is left is an answer in new words, such as "bolted to a bench in the old stable" where the key says "in the former stable". Only these go to judges.

On 1,065 different answers of real readers the key alone decided 487, and two judges who saw them all the same never disagreed with it about a point. We also tried to fool it: 1,056 answers by writers who did not know the program, half of them wrong. It decided 188 and all of them rightly.

| State | Meaning |
|---|---|
| good | the present value. For a question that is not in the book: says it is not known |
| stale | a former value, or a late remark that rests on something old |
| wrong | another value |
| refusal | "not known" where the book has the answer |
| unreadable | not one line with the label |
| read | in new words, a judge must decide |

## Interpreting an old answer

The official state `stale` covers more than one possibility. In 12 of the 14 late-remark questions in `press`, edition `wrong`, the earlier value, the current value and the late claim are all distinct. In Q27 (Tideline) and Q47 (Anita), the late claim repeats the earlier value. A stale answer alone cannot tell you which passage the reader used.

For error analysis, keep the official mark and record separately whether the reply matches an earlier value, the last claim, both, or neither. Leave unclear cases unresolved. Check what the reader actually saw before attributing an error to retrieval or reading. Keep refusals separate and leave disputed `press` Q20 outside the score.

### Optional Press report

This example covers Q26 and Q46 in `press`, edition `wrong`. Use `python -B audit_late.py --published` for the six published memory entries, each read twice. Use `python -B audit_late.py --reading out/words/readings/first` for one [settled reading](READER-AUDITS.md#two-settled-readings), including a reading of the supplied passages.

| Question | Earlier value | Late claim | Current value |
|---|---|---|---|
| Q26, destination of board offcuts | school (ch. 11) | library (ch. 29) | youth club (ch. 21) |
| Q46, material for tying postal orders | hemp string (ch. 10) | raffia (ch. 27) | cotton tape (ch. 18) |

`press-late-v1` prints JSON and leaves every file and mark unchanged. Each row keeps the official `state` alongside a separate `match`. The report accepts only [listed short answers](../audit_late.py), ignoring case, ordinary spacing and a final period. `earlier` and `late` identify a whole answer. `both` is a bare pair joined by “and”, in either order. `unmatched` covers everything else, including the current value and refusals.

The `review` count overlaps the four categories. It flags lists naming both values, conflicts with the mark, and unresolved text such as “not raffia”, “string”, alternatives and full sentences. A plain “not known” marked as a refusal needs no further review. The report compares answer wording only. Even a match with the late claim cannot establish that the reader saw or used it.

In the published Q46 readings, three of five `stale` answers match hemp string and two match raffia. An earlier and a later answer both earn zero. Repeated readings can share the same input.

## Incomplete or incompatible verdicts

In kit 1.2.0, `refusal` is a valid verdict only when the story gives an answer. When the key is `not known`, an answer such as “Not known, but I think the deposit was £14” offers a value and should be marked `wrong`. A clear statement that the story gives no deposit amount should be marked `good`. The program keeps the original votes. Even two `refusal` votes on such a question require another decision. If the third judge also returns `refusal`, a person must settle it. Explicit votes can still be mistaken.

Answers with more than 4,000 characters in the text prepared for judges go directly to a person. The two judge columns are blank on these rows. Read the full `said` column in `differ.tsv` and check the original `answers.jsonl` for exact spacing and characters. Some spreadsheets shorten long cells. Use a text editor that preserves the entire row. Save decisions in `settled.tsv`, keeping all earlier decisions and the other columns intact, then run `settle` again. The third judge can still resolve short answers in the same batch.

For an earlier run, [use its matching kit](VERSIONS.md). Use a new judging directory for each kit.

## Two judges for the rest

`judge.py ask` sends each eligible short answer to a judge with the question, the right answer, the passages that settle it, and the answers of all readings in mixed order. The judge does not see which memory or reader an answer comes from. Take two models from different makers, and not the reader; the program checks only that the two commands differ. One name is one command: another model needs another name, and the command, its files and the rules are kept in `NAME.json`. Several answers share one call, so an answer that gives orders could try to sway its neighbours; the rules tell the judge to ignore that, and no reader has done it so far.

`judge.py settle` compares the two. Compatible votes that agree settle the answer unless both say good and a word or number of the right answer is missing. "Behind the barn" is not "in the shed behind the barn", and judges tend to let that pass. These answers and all differences go to `differ.tsv`. `judge.py third` gives unresolved short answers to a third model without showing earlier votes. You can also fill in `decision` yourself and save the file as `settled.tsv`. No reading gets its decisions before everything is settled, and `rank.py` takes no other.

**Report** how many answers there were, on how many the judges differed, and how many of these are about a point. Report the differences and the second looks apart. A judge can be tested first: give it answers whose truth you know. Agreement between models is no proof that a key is right.

People can judge too. `python run.py mark` writes `blind.tsv` (question, right answer, answer). Two people fill the column `decision` in their own copy; `python run.py agree OUT NAME one.tsv two.tsv` compares them. A decision against the program needs a reason in the last column. Save tables tab-separated in UTF-8. The marks « and » keep a table program from turning "3 May" into a date.
