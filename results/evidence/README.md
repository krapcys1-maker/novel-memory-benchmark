# Where the answer was lost

A wrong answer can have two causes: the memory did not hand over the fact, or the reader had it and chose something else. This table separates them for every question with an answer in the four public books, 214 in all, the disputed one of `press` included.

| Memory | `current` | `both` | `older` | `none` | right, when the fact was there | right, when it was not | took the older value, when both were there |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hindsight | 43.5 | 117 | 14.5 | 39 | 145.5 of 160.5 | 1.5 of 53.5 | 8.5 of 117 |
| Mem0 | 45.5 | 101 | 22 | 45.5 | 135.5 of 146.5 | 0.5 of 67.5 | 5.5 of 101 |
| AME Plain | 45 | 93 | 30 | 46 | 132 of 138 | 2 of 76 | 2 of 93 |
| Word search | 43 | 93 | 32 | 46 | 132 of 136 | 2 of 78 | 0 of 93 |
| Word search and meaning | 44 | 59 | 38 | 73 | 102 of 103 | 3 of 111 | 0 of 59 |
| Search by meaning | 44 | 31 | 45 | 94 | 73 of 75 | 4 of 139 | 1 of 31 |
| Rolling notes | 35.5 | 14 | 9 | 155.5 | 39.5 of 49.5 | 1.5 of 164.5 | 1 of 14 |

`current`: every fact that the question needs is there with the value that counts. `both`: the same, and an older or mistaken value as well. `older`: of some fact only another value is there. `none`: some fact is missing. Edition `wrong`, reader GPT-6.3 Astra (low). Hindsight, Mem0 and the notes: mean of builds one and two. The others: the first reading.

**With this reader the answer is mostly lost in the memory.** When the fact is there, the answer is right in 91 to 99 of 100 cases for every memory but the notes, also when the older value stands beside it. When it is not there, almost nothing is right.

**Hindsight and Mem0 are ahead because they hand over more,** not because their text is easier to read. Of the questions where the fact was there, the reader misses a larger part with them (15 of 160.5 and 11 of 146.5) than with the searches that hand over the words of the book (4 of 136 for word search).

**A weaker reader loses answers in the second way,** too. [The same messages with a small reader](../second-reader/README.md).

## How it was done

The facts, their values and the quotations come from [`facts/`](../../docs/FACTS.md).

* **Searches and AME Plain** hand over the words of the book. `python facts.py shown --published` looks for the quotations and prints the same counts, one line for each book; added up they give these four lines. The last column needs the states in `evidence.tsv`. The program counts only the sentences that are listed as statements about the fact, so the eleven answers that are right "without" evidence rest on other sentences or on a guess.
* **Hindsight, Mem0 and the notes** write their own sentences. Claude Haiku 5.5 (high) read what each had handed over and said for every fact whether the value that counts is there, and whether another is. It saw the value and did not see the reader's answer or the mark.
* **Haiku overlooks facts.** It decided 1,284 times: three memories, two builds, 214 questions. Among the 617 questions that it put under `older` or `none`, 31 had been answered rightly, and in most of the 22 that we read the fact was there in other words. So Claude Opus 5.6 (medium) decided again about all 617, whether the answer had been right or wrong, without seeing the first decision, and about 100 drawn from the other 667. It changed 46 of the 617 to `current` or `both` and moved none of the 100 out of them. The column `evidence` has its decision where it looked.
* **Trial.** On 60 messages of searches, where the program knows the answer, Opus agreed with the program in 59. In the last one Opus is right: the fuses are found behind a mirror in a sentence that is not listed as a statement.

`evidence.tsv` has every question with both decisions and the state of the published answer.

## Limits

* "There" means that a careful reader can find it. It does not say how prominent it is, or that the text says which value is newer.
* Both models that looked are made by Anthropic, and Haiku also wrote the memories of Mem0, Hindsight and the notes.
* One reading for each build.
