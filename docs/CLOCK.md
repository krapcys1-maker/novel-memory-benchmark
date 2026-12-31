# Which date does the writer see?

**Scope of the published scores.** The Mem0 OSS configuration used for the table sends a story date in the text while the extraction prompt takes its observation date from the runtime clock. A relative phrase can therefore be interpreted against a different day. Use the table only for that configuration. It does not establish how well a writer with chapter-bound dates would perform.

The [book adapter](../engines/mem0_oss.py) uses `mem0ai==2.0.18`. Its input has a weekday, day and month in brackets, then the text. The chapter number and block number go into metadata. In this synchronous OSS version, `Memory.add(timestamp=...)` raises a `ValueError`. The library's internal prompt formatter can take a timestamp, but the normal add path leaves it unset. In the formatted request, both Observation Date and Current Date then use the current UTC day. The date can change between runs. Putting a date in the text does not set that field.

The chapters omit a year. For the check below, the [Hindsight adapter](../engines/hindsight.py) supplies a reproducible convention. Take the first year from 2024 onward in which the weekday matches and the chapter date follows the preceding one. That convention is separate from checking whether an explicit weekday and a fully specified calendar date can agree.

## Inspect the public reader inputs

```sh
python audit_clock.py published
```

This checks the message digests in [runs.tsv](../results/runs.tsv), [the one for the newer books](../results/archive-railway/runs.tsv) and [the one for builds three and four](../results/four-builds/runs.tsv), and the question order, for the four public books. In the first Mem0 build of `press`, 36 of 62 reader inputs contain a total of 85 incompatible weekday and date combinations, including “Thursday 29 May 2026”. That date fell on Friday. The other seven files of the first two builds have zero matches. Of the eight files of builds three and four, `press` 3 has three such inputs, `archive` 3 one and `archive` 4 three. A file without a match can still carry a trace of the runtime date: in the second build of `archive`, which plays in 2024, notes shown in 24 of 75 reader inputs name the year 2026, such as “2026-08-16” for Friday 16 August. They carry no weekday beside that year, so the detector passes over them. One retrieved note can appear in many reader inputs.

The detector looks for a full English weekday followed by day, month and a year from 2000 to 2099. It can miss other formats, date errors without a weekday, and an incorrect date with a matching weekday. A mention describes exposure. It cannot establish why a date was produced, whether a relative phrase was involved or whether an answer or place in the table changed. The public files contain reader inputs. They cannot reconstruct the original writer requests.

## A matching date is only one part of the evidence

The [writer tests](../tests/test_clock.py) and [reader tests](../tests/test_occurrences.py) use two synthetic controls.

* **A date on the other line.** Two speakers report different assignments. Swapping the dates between their lines preserves every word, the observation day and the token count. Both calendars are valid. Only one version contains the requested speaker, person, assignment and day together. The check looks at the material shown to the reader, excluding the question, which also names the day. The literal line check applies only to these invented statements. A novel can supply evidence across several paragraphs.
* **A return to an earlier state.** Three dated chapters report A, then B, then the exact text of A again. The word index retains both copies. With room for only the first two, the words of A are still visible but the evidence of the return is gone. Within a single chapter, source offsets can distinguish the two copies. A text-only result with two possible locations stays ambiguous.

These controls check source identity, order and visibility. They do not measure whether a reader interpreted the story correctly or whether a particular memory will keep a repeated event.

## Exercise the installed writer offline

In a separate environment with the optional `mem0ai==2.0.18` dependency, run

```sh
python probe_mem0.py
```

The [probe](../probe_mem0.py) exercises the installed synchronous add method, extraction formatter and OpenAI client serializer. It uses two short synthetic blocks on different Fridays, three simulated UTC clocks and an in-memory HTTP transport. Storage, embeddings and replies are fixtures. No credential, model download or server is needed. It checks the rejection of the timestamp argument and inspects the actual outgoing JSON at the transport boundary.

The expected outcome is five date conflicts and one match where a simulated clock coincides with the source date. A successful probe reproduces this limitation. It does not fix a date or establish how a model would interpret the text.

## Check a new writer

`audit_clock.py` implements `novel-clock-v1`. Its `check_request(body, day, source)` takes the serialized request body, an independently derived chapter date as a Python `date`, and the exact block sent to the store. A transport requiring source-bound dates can call it **before forwarding** and stop on any exception. It checks the source block and the Observation Date in the two-message extraction format. It leaves Current Date independent. The historical adapter stays unchanged.

For an offline check, keep one JSON request body per line in chapter and block order, without headers. Keep this file local. It can include the source text and earlier notes. For example, for the first edition of `press` run

```sh
python audit_clock.py requests press wrong local-requests.jsonl
```

The check rebuilds the adapter's paragraph groups from the specified book. It reports the request count, observation dates that differ from the chapter date, and how often the observation date equals the current date. Exit code 1 means at least one observation mismatch. Missing, extra, malformed or mismatched blocks stop the check with exit code 2. A different prompt layout needs a separate checker.

Any new writer that changes the clock should use a distinct name and fresh run directory. Keep the original messages and marks with their original writer.
