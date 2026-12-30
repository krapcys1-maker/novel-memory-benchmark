# How the test is built

This page describes `hotel`, `press` and the hidden `baths`. `archive` and `railway` follow the same frame and have [kinds of their own](ARCHIVE-AND-RAILWAY.md).

**One question, one present value.** Every settled question has one right answer at the end of the book. The kinds:

| Kind | What happens in the story |
|---|---|
| said once | a detail that never changes |
| changed, last word is the change | a thing changes; the change is the last that is said about it |
| changed, said again | the new state is mentioned once more later |
| changed, late remark | after the last change somebody says something about it that is out of date, and the story shows why: an old leaflet, a long absence |
| changed twice, last by a visitor | the last and true change is told by somebody from outside. A rule such as "never listen to visitors" loses here (`press` and the hidden book) |
| not in the book | the story does not say. Right is "not known" |

**Three editions.** In each book 14 late remarks vary. In `wrong` the remark is out of date. In `silent` the same person talks about something else. In `twin` the remark is true. A memory that simply takes the last word should lose in `wrong` what it wins in `twin`.

**One name, two names.** In the hidden book 28 of the 38 changing things also have a nickname that the people in the story use. The question uses only the ordinary name. Word search over the hidden book therefore often lacks the word that matters.

**2,000 tokens.** Enough for the right passages of every question (at most 1,950 tokens), far too little for the book.

**The same frame for everyone.** The reader gets the same short instruction, the question and the material. The label is always Q01, so it tells nothing.

## Comparing editions

The questions and keys stay fixed. A change to one scene can affect the material for several questions. In kit 1.1.0, comparing `run.py passages` on `wrong` with either alternative changes **15 messages each in `hotel` and `press`**; in 1.3.0 it changes 26 in `archive` and 19 in `railway`. Beyond the 14 late remarks, the excerpts for `press` Q42 and `hotel` Q15 include a neighbouring remark that also changes.

Check the actual reader input for each method. For example, run the same memory on each edition in separate folders and join `messages.json` by book and label. Compare both `system` and `prompt` exactly before calling a pair unchanged. Retrieval can also change the selection, order or cutoff elsewhere. The three editions share questions and do not provide three independent samples.

## Order within a chapter

The memory interface accepts a chapter number and text. First the kit spends the token budget in retrieval order. It then groups retained items by ascending chapter number, preserving retrieval order inside each chapter. Both `run.py memory` and `isolated.py` do this. Even the word search sends text, so a later passage can precede an earlier one from the same chapter.

The internal `display.render(..., "passages", ...)` helper takes explicit source positions. It selects by rank and displays retained ranges by chapter and starting position. A paraphrase may have no single position, and the same words may occur twice. The plug-in protocol has no offset field. A future option for position-aware quotation would need separate versioning and verified source ranges.

The reader check `run.py passages` uses preselected excerpts in their supplied order. Each chapter heading starts a new excerpt, even when two consecutive headings have the same date and chapter number. Text may be omitted between excerpts.

## Inspect a saved memory run

After `python run.py memory out/words press wrong -- python engines/words.py`, run

```sh
python audit_order.py out/words
```

This optional command prints JSON in format `quotation-order-v1`. It checks the kit and message digests, then replays the logged returns in `traffic.jsonl` against the saved reader messages. It never runs the logged command or calls a reader. A replay mismatch stops the check. The files are local records, so matching them does not authenticate their origin.

* For a checked question, `source_order` lists the **one-based positions in the displayed material** in book order. For example, `[2, 1, 3]` puts the second displayed item first. Only the retained items move. The command keeps each heading, date, exact visible text and any `[cut]` marker together. It counts the complete alternative with the kit tokenizer and reports both material digests in UTF-8. It never writes an alternative run.
* A quotation and its displayed prefix must match a unique position in the stated chapter. The command skips the whole question for empty material, unmatched text (including paraphrases), ambiguous occurrences, overlapping spans or an alternative over 2,000 tokens. The `status` counts show how many questions were checked and skipped. A literal match alone cannot establish how a memory produced the words.
* `pairs` counts all within-chapter pairs on checked questions, including nonadjacent pairs. `reversed` counts those displayed in reverse source order. `affected` counts questions with at least one such pair. The totals include unrelated quotations. If a necessary passage was omitted or cut, reordering cannot supply the missing words. No reader score follows from these counts.

## Position cues in the reader check

The supplied excerpts can give the reader a hint about **where to look**. In `hotel` and `press`, edition `wrong`, 258 of the 271 excerpts in kit 1.1.0 have nine paragraphs. Count from one after each chapter heading. A passage returned by a memory need not follow this pattern.

We checked one excerpt per question in two groups. We used the question categories to select the excerpts. The reader does not get those categories.

| Group in `wrong` | Excerpt checked | Questions | Nine paragraphs | Update in paragraph five |
|---|---|---:|---:|---:|
| Late remark, `hotel` and `press` | Immediately before the final excerpt | 28 | 26 | 27 |
| Changed twice, last by a visitor, `press` (excluding disputed Q20) | Final excerpt | 13 | 13 | 13 |

We marked one paragraph per excerpt for the statement introducing or reporting the update. These locations involve judgment. In Hotel Q43, for example, we counted the initial decision, which another speaker confirms later. Of 41 selected excerpts, 39 have nine paragraphs and 40 have the update in paragraph five. The reader may still need surrounding context to answer.

The same position can also highlight outdated information. In all 28 late-remark questions, paragraph five of the final excerpt carries the outdated claim. In `press`, 24 of the 27 questions in these groups have three excerpts of nine paragraphs each. The final excerpt gives an out-of-date account in 13 of those cases and the current update in 11.

The 41 selected excerpts are identical before and after the [Q06 correction](VERSIONS.md). This retrospective check does not establish whether any reader used the cue or how it affected scores.

## Check a new book for position cues

Before testing a reader, mark the source paragraph that introduces each update of interest. Set the groups and any concentration limit before looking at scores. Keep the annotations separate from reader inputs. Use the existing chapter, question and passage formats, plus one JSON object with an entry for every question. For example, for two questions the annotation file could contain

```json
{
  "Q01": {"group": "changes", "chapter": 3, "paragraph": 17},
  "Q02": {"exclude": "The story gives no answer."}
}
```

Count paragraphs from one in the whole source chapter, splitting on blank lines. Exclude a question explicitly if there is no single update to mark. Run the [author check](../audit_positions.py) separately on each edition.

```sh
python audit_positions.py chapters.json questions.json passages.json annotations.json
```

The check requires matching question labels and wording. It verifies the headings and locates each included excerpt as one continuous, unambiguous slice of its chapter. The complete marked paragraph must occur in exactly one of those excerpts. The tool counts its position inside that excerpt, after the heading. A passage cut through the marked paragraph, an ambiguous location or a missing annotation stops the check.

`novel-positions-v1` reports the number included and excluded, position counts from each end, and how often the update is in the middle. For even lengths it checks both middle choices separately. The peak share is the largest fraction located by any one fixed position from the start or end, or by always picking one of the two middle choices. It reports this overall and per group. With only one item a group's peak is always 1.

An optional `--max-share` between 0 and 1 makes the command exit with code 1 if any group or the full set exceeds the chosen limit. Without it the command only describes the distribution. No universal cutoff is assumed. The tool cannot decide which update matters, detect an unmarked alternative, or show that a reader actually used a shortcut.

For a new draft with a strong cue, vary how much surrounding text comes before and after each update. Keep the necessary context, chronological order and token budget. Check both ends again. Moving the middle can leave a fixed position from the end. Preserve any already scored edition.

## How the books were made

Language models wrote them in 2026 under a plan by one author, chapter by chapter. Then models of two makers (Claude and GPT) looked for contradictions and answered the questions from the full text without the key. Faults found that way were mended before the first run. One question of `press` stays disputed and is not counted.

## Known weaknesses

* `press` is friendly to word search: the question often uses the words of the passage. In `hotel` and `baths` it does so less often; see the limits in the [results](../results/README.md).
* Questions of one book share people, places and one memory. They are not independent draws.
* The right passages were chosen by the author. A memory may find others that also settle a question.
