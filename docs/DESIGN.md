# How the test is built

**One question, one present value.** Every settled question has one right answer at the end of the book. The kinds:

| Kind | What happens in the story |
|---|---|
| said once | a detail that never changes |
| changed, last word is the change | a thing changes; the change is the last that is said about it |
| changed, said again | the new state is mentioned once more later |
| changed, late remark | after the last change somebody says something about it that is out of date, and the story shows why: an old leaflet, a long absence |
| changed twice, last by a visitor | the last and true change is told by somebody from outside. A rule such as "never listen to visitors" loses here (`press` and the hidden book) |
| not in the book | the story does not say. Right is "not known" |

**Three editions.** They differ only in the 14 late remarks. In `wrong` the remark is out of date. In `silent` the same person talks about something else. In `twin` the remark is true. A memory that simply takes the last word should lose in `wrong` what it wins in `twin`.

**One name, two names.** In the hidden book 28 of the 38 changing things also have a nickname that the people in the story use. The question uses only the ordinary name. Word search over the hidden book therefore often lacks the word that matters.

**2,000 tokens.** Enough for the right passages of every question (at most about 1,850 tokens), far too little for the book.

**The same frame for everyone.** The reader gets the same short instruction, the question and the material. The label is always Q01, so it tells nothing.

## Order within a chapter

The memory interface accepts a chapter number and text. First the kit spends the token budget in retrieval order. It then groups retained items by ascending chapter number, preserving retrieval order inside each chapter. Both `run.py memory` and `isolated.py` do this. Even the word search sends text, so a later passage can precede an earlier one from the same chapter.

The internal `display.render(..., "passages", ...)` helper takes explicit source positions. It selects by rank and displays retained ranges by chapter and starting position. A paraphrase may have no single position, and the same words may occur twice. The plug-in protocol has no offset field. A future option for position-aware quotation would need separate versioning and verified source ranges.

The reader check `run.py passages` uses preselected excerpts in their supplied order. Each chapter heading starts a new excerpt, even when two consecutive headings have the same date and chapter number. Text may be omitted between excerpts.

## How the books were made

Language models wrote them in 2026 under a plan by one author, chapter by chapter. Then models of two makers (Claude and GPT) looked for contradictions and answered the questions from the full text without the key. Faults found that way were mended before the first run. One question of `press` stays disputed and is not counted.

## Known weaknesses

* `press` is friendly to word search: the question often uses the words of the passage. In the other two books it does so less often; see the limits in the [results](../results/README.md).
* Questions of one book share people, places and one memory. They are not independent draws.
* The right passages were chosen by the author. A memory may find others that also settle a question.
