# What the late remark costs

Each book exists in three editions. They differ only in a few scenes: in `wrong` somebody repeats an outdated value late in the book, in `twin` the same scene names the value that holds, in `silent` the scene is about something else. Word search and AME Plain read all three. What they hand over depends on the text alone. The reader can still answer two similar messages differently, so a difference of one or two questions means nothing. Four public books, reader GPT-6.3 Astra (low).

| | Questions | `silent` | `wrong` | `twin` |
|---|---:|---:|---:|---:|
| **Questions that rest on an edited scene** | | | | |
| (the right passages) | 71 | 70 | 70 | 71 |
| Word search | 71 | 35 | 34 | 45 |
| AME Plain | 71 | 35 | 33 | 45 |
| **All others** | | | | |
| (the right passages) | 142 | 141 | 141 | 141 |
| Word search | 142 | 99 | 99 | 99 |
| AME Plain | 142 | 100 | 100 | 101 |

**The outdated remark costs these two memories almost nothing with this reader:** 1 and 2 questions of 71, no more than chance can do.

**Without the remark half of these questions are lost already.** In `silent` word search gives an older value in 16 of the 71 and AME Plain in 15. The old value was said earlier in the book, and the search brings it instead of the change.

**A true late mention helps much more than a false one hurts:** 10 questions each. One more sentence with the value that counts is one more chance to find it. So these two lose far more by not finding the change than by finding the remark as well.

**This holds for a strong reader and for memories that hand over the words of the book.** A small reader misses many of these questions even with the right passages: [29 of 45 that rest on one fact](../second-reader/README.md). A memory that writes its own notes may replace the right value by the remark; that was not measured here.

## How it was run

* 2 January 2027, 2,000 tokens, the settings of the ranking.
* Only messages that differ from edition `wrong` were answered anew, 611 in all. Where the message was the same, the published answer of the first reading counts, with its published state. So the lower half of the table says mainly that the unchanged scenes stayed unchanged; it is no measure of how much two readings of the same message differ.
* More messages change than scenes: another scene changes the order of a search. The column `asked` in `answers.tsv` marks the new answers.
* New answers were judged together with [the second reader's](../second-reader/README.md#how-it-was-run).
* Mem0 and Hindsight are not here. Two builds of one of them differ in more questions than an edition changes, so one build for each edition would show chance.

`states.tsv` has every question in the three editions and says whether it rests on an edited scene, by the files in [`facts/`](../../facts).
