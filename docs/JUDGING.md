# How answers are judged

The program marks first. It is careful, not complete: a point only for a short whole answer it knows, a zero only for a value it knows to be old or different. Everything else is `read`, which means: a judge must decide. In real readings that is a third to a half of the answers.

| State | Meaning |
|---|---|
| good | the present value. For a question that is not in the book: says it is not known |
| stale | a former value, or a late remark that rests on something old |
| wrong | another value |
| refusal | "not known" where the book has the answer |
| unreadable | not one line with the label |
| read | open, a judge must decide |

## Two judges

`judge.py ask` gives every different answer to a judge once: the question, the right answer, the passages that settle it, and the answers of all readings in mixed order. The judge does not see which memory or reader an answer comes from. Take two models from different makers, and not the reader; the program checks only that the two commands differ. One name is one command: another model needs another name, and the command, its files and the rules are kept in `NAME.json`. Several answers share one call, so an answer that gives orders could try to sway its neighbours; the rules tell the judge to ignore that, and no reader has done it so far.

`judge.py settle` compares the two. Where they agree, that is the decision, with one exception: if both say good but a word or number of the right answer is missing, it is looked at again. "Behind the barn" is not "in the shed behind the barn", and judges tend to let that pass. These answers and all differences go to `differ.tsv`. Fill in `decision` after reading the passages, or let a third model do it with the passages and the rules at the top of `judge.py`, and save the file as `settled.tsv`. No reading gets its decisions before everything is settled, and `rank.py` takes no other. It also lists every answer where both judges say something else than the program.

**Report** how many answers there were, on how many the judges differed, and how many of these are about a point. Report the differences and the second looks apart. A judge can be tested first: give it answers whose truth you know. A model that fails as a [reader](../results/README.md#the-readers-own-test) is a poor judge too: in a trial run on `press`, GPT-6 Luna (high) as second judge refused four right answers of 62, among them "Thursday" where the right answer is "Thursday". The other judge had them right, so they came to `differ.tsv` and no point was lost. Agreement between models is no proof that a key is right.

People can judge too. `python run.py mark` writes `blind.tsv` (question, right answer, answer). Two people fill the column `decision` in their own copy; `python run.py agree OUT NAME one.tsv two.tsv` compares them. A decision against the program needs a reason in the last column. Save tables tab-separated in UTF-8. The marks « and » keep a table program from turning "3 May" into a date.
