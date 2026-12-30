# Reader diagnostics

Use these two offline reports to inspect possible explanations for an answer. Both print JSON to standard output. Neither command starts a reader, repairs files, changes a mark or feeds the ranking. The report versions are independent of the scoring kit.

## Original readings

From the repository root, with the [kit dependencies](../requirements.txt) installed, run either command.

```sh
python -B audit_repeats.py --published
python -B audit_refusals.py --published
```

This checks the six competing entries on Hotel and Press, two readings each. The commands pin the original three tables in [results](../results/README.md), verify decompressed messages against `runs.tsv`, check instructions, question and material size, and join both answer tables by entry, book, reading and label. They use the saved prompts, including the original Hotel Q06, without substituting newer passages or marks. They exclude guessing, the supplied passages and the held-out book.

Of 558 settled pairs, 279 have equal saved messages. In those 279 pairs the recorded answer text differs 38 times. The recorded class differs twice. Press Q54 gains a point between readings 1 and 2. Hotel Q47 goes from refusal to a stale answer, both worth zero. The public files lack full settings and raw replies, so the 279 pairs are in `parameters_unknown`. The two groups also contain different methods. A comparison of their rates cannot isolate an effect of order.

The 240 credited unknowns here all had nonempty views. Without a review their basis is undetermined. This leaves the separate unknown column unchanged.

## Two settled readings

```sh
python -B audit_repeats.py out/words/readings/first out/words/readings/second
python -B audit_repeats.py out/words/readings/first out/words/readings/second --left-settings first.json --right-settings second.json
```

For local runs, finish [judging](JUDGING.md) with `judge.py settle` first, even when the key decides everything. Use the same book, edition and kind of evidence run. Comparing two different memory builds is allowed. The commands check the kit, the messages digest, the answer, decision and mark digests in `judged.json`, the complete question order and the request tied to each reply. A cut line stops the check. The checks establish internal consistency. Keep independent receipts if you need to establish origin.

**What counts as identical.** `reader-repeats-v1` compares the exact JSON line that `run.py` sends to the reader, including the separate system and prompt strings, the reader command with its arguments, the saved program file digests and the supplied reader settings. A reordered object in the settings has the same meaning. Argument order, list order and JSON types matter.

Use a separate local `reader-settings-v1` file for each reading only when a reliable record covers every call. Copy `messages` from its `run.json` and `answers` from its `judged.json`. Replace the illustrative values below. Include all effective client options, including defaults, service or deployment alias, sampling, reasoning, tool policy and any extra instructions. Use only non-secret identifiers. Never put credentials, private URLs or request logs here. If settings varied, were ignored or are missing, omit that file.

```json
{
  "version": "reader-settings-v1",
  "messages": "<message file SHA-256>",
  "answers": "<answer file SHA-256>",
  "constant": true,
  "model": "example-model-revision",
  "client": "example-client-1.0",
  "options": {"deployment": "local", "temperature": 0, "seed": 7, "tools": []}
}
```

Each pair shows `same_reader` and `same_settings`. Each question has the first applicable input status.

| Status | Meaning |
|---|---|
| `message_changed` | The reader input bytes differ. |
| `reader_changed` | The recorded command or program digests differ. |
| `settings_changed` | The two declared configurations differ. |
| `parameters_unknown` | The message matches but command, program identity or settings are incomplete. |
| `identical` | All recorded components match, including both declarations. |

The kit cannot attest to a provider's internal model, session, cache, randomness or actual application of settings. Two equal answer files may reflect a copy or independent calls. Compare the dispatch records before claiming replication.

**What changed.** `reply_changed` compares raw reply strings, including whitespace. `answer_changed` compares the complete parsed answer, or the recorded table text in the published archive. A missing comparison is `null` and counted as unavailable. `state_changed` compares final classes. `credit_delta` is right minus left in points, with gains and losses counted separately. Settled and unknown groups stay separate. Disputed questions have no delta. A change of class on the same answer warrants a look at the judging record.

## Evidence for a credited unknown

```sh
python -B audit_refusals.py --reading out/words/readings/first
python -B audit_refusals.py --reading out/words/readings/first --template > review.json
python -B audit_refusals.py --reading out/words/readings/first --labels review.json
```

Use a new local filename for the template. The same two review options work with `--published` in place of `--reading PATH`. Keep review files private. They may contain quotations. The result prints no quotations, answers or reasons.

`refusal-basis-v1` inspects only final `good` marks on questions of kind `not in the book`. The report counts other questions under `excluded`. A point on this separate check says that the answer agrees with the key. It cannot establish how the reader reached the answer.

| Basis | Required observation |
|---|---|
| `empty` | The entire material is the kit's no-passages notice. This is automatic. |
| `undetermined` | Material exists but the exact view lacks a conclusive review. This is the default. |
| `unrelated` | Review found material but no pertinent information. |
| `partial` | Review found relevant evidence with an unresolved gap. |
| `basis_present` | Review found a sufficient reason for withholding the requested detail in this view. |

For a review, locate the question in `messages.json` or the matching archived message file. Inspect **only what was shown** after the blank-line-delimited `Material` heading. Consider the precise question, identity, date and later changes. A passage about the right person alone cannot establish that the answer is unknown. A document explicitly describing an unreadable signature may justify withholding the signer's name if nothing else in the view identifies the signer. Use `undetermined` if you cannot decide.

The `refusal-labels-v1` template lists one row per distinct eligible nonempty request. Keep the four identity fields unchanged. The `seen` digest covers both system and prompt. Leave an undecided row blank as generated or omit it. To record a finding, edit the three fields below. The example uses fictional material.

```json
{
  "finding": "basis_present",
  "reason": "The only signature was illegible. No other visible record identifies the signer.",
  "quotes": [{"text": "The signature was blotted out."}]
}
```

Cite exact visible words in display order. For repeated text add a zero-based `start` character offset within the material, including headings and line breaks in the count. Citations cannot overlap, include a chapter heading or cut marker, or use a hidden suffix. A changed prompt needs a new review. A review of identical material for the same question can apply to multiple readings. Each reading counts once. The validator checks identity and literal citations. A reviewer must judge their meaning and whether the set of cited passages suffices. Availability cannot prove use or justify a causal claim about retrieval.
