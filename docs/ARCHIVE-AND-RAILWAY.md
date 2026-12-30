# Archive and Railway

Two novels added in kit 1.3.0. They use the same commands, the same 2,000 tokens and the same three editions as `hotel` and `press`. Each asks 75 questions: 60 with a settled answer and 15 whose answer the story does not give.

`archive` asks whether a memory can **join** facts that were told far apart. `railway` asks whether it knows **when** something holds.

## Archive: joining facts

A town archive moves house. Keys, papers and duties pass from hand to hand. A question may name a thing by its description and ask for something that hangs on it. An invented example: "What does the keeper of the lighthouse key have for breakfast?" needs who has the key now and what that person eats, told in different chapters.

| Kind | Questions |
|---|---:|
| one link, for comparison | 18 |
| two links | 27 |
| three links | 12 |
| a complete set of two or three | 3 |
| not in the book | 15 |

The names of the kinds also say what happens on the way: nothing changes, the last link changes, an earlier link changes, or somebody makes a late remark about a link. When an earlier link changes, the last fact was told once and never touched again, and the answer still becomes another one.

The deciding chapters of a joined question lie 3 to 24 chapters apart, 12 in the middle. In 20 of 39 joined questions the last link is told before the first.

## Railway: what holds, and from when

A small railway in a valley, where an order stands until somebody withdraws it. Unless a question names another day, it asks about the evening of the last chapter.

| Kind | What it asks | Questions |
|---|---|---:|
| nothing special | a plain fact, for comparison | 8 |
| told late or in the wrong order | the day something happened, not the day it was told | 8 |
| now and later | an announced change is not in force yet, and will be on the day asked about | 8 |
| exceptions | one that ended with its day, one that still runs | 9 |
| corrections and plans taken back | what holds after a plan was dropped before its day | 8 |
| back again | the value after two or three changes, or in between | 7 |
| two voices | the one who may decide, or the paper of the day, against rank and the last word | 7 |
| reach | a permission together with its limits | 5 |
| not in the book | | 15 |

## Late remarks

In each book 12 remarks near the end are out of date in `wrong`, about something else in `silent` and true in `twin`. Other late news is true in every edition, so "ignore whatever comes late" loses points here. In `archive` 28 changes decide an answer: 13 of them are told by outsiders, and 13 are told some time after they happened.

## What was tested before any memory read the books

The limits were fixed before the text was written. The reader and the model that answered from the whole book are GPT-6.3 Astra; the texts were written by Claude models.

| Test | Archive | Railway |
|---|---:|---:|
| the whole book, answered without the key: agrees with the key | 75 of 75 | 75 of 75 |
| the right passages, edition `wrong` | 60 of 60, and 15 of 15 | 58 of 60, and 15 of 15 |
| no text at all, of 60 | 2 | 4 |
| one needed fact left out of the passages: still right | 1 of 90 trials | 4 of 62 trials |
| largest share of deciding paragraphs in one fixed place | 29 % | 17 % |
| words | 116,722 | 116,674 |

For the last test but one, every deciding paragraph got its number in the excerpt around it, counted from the front and from the end. The share is that of the most frequent number, over all of them and within every kind of question with at least ten deciding paragraphs; front, end and exact middle are looked at apart, and the table gives the largest value. It is the answer to a [weakness of the first two books](DESIGN.md#position-cues-in-the-reader-check), where the update nearly always stands in the fifth paragraph. For the three questions of `archive` that ask for a complete set the share is 50 %.

In `railway` the reader lost the same two questions in `wrong` and in `silent`: it believed a late remark about an old fare (Q21), and it left open the year of a viaduct for which two papers differ (Q42). Text, questions and keys stayed as they were.

## Known weaknesses

* The groups are small. Read three or five questions as examples, not as a score.
* The questions of one book share people, places and one memory.
* The reader that tested the books and the one that answered for the ranking are the same model.
* Facts said in the words of the question are easier for a word search. The settled questions of `archive` rest on 65 single facts, each a value of one person or thing, counted once even when several questions need it. Each was also asked for alone, outside the 75 questions, and the word search showed the deciding paragraph for 27 of the 29 that are said plainly and for 14 of the 36 that are said in other words. Both sorts are there on purpose.
