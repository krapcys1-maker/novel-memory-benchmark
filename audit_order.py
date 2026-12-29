"""Inspect a finished run.py memory directory without changing or scoring it."""

import argparse
import collections
import contextlib
import io
import itertools
import json
import re
from pathlib import Path

import run

FORMAT = "quotation-order-v1"
BOUNDARY = re.compile(r"\n(?=\[chapter \d+, )")


def inspect_view(chapters, hits, view, count):
    """Match only the retained prefix, in the order actually displayed."""
    if view == run.pv.EMPTY:
        return {"status": "empty"}

    lines = BOUNDARY.split(view)
    ranked = list(enumerate(hits[: len(lines)]))
    if len(ranked) != len(lines):
        return {"status": "unmatched"}
    ranked.sort(key=lambda pair: pair[1]["chapter"])
    positions = []
    for line, (rank, item) in zip(lines, ranked, strict=True):
        number, raw = item["chapter"], item["text"]
        chapter = chapters[number - 1]
        heading = f"[chapter {number}, {chapter['date']}] "
        if not line.startswith(heading) or BOUNDARY.search(raw):
            return {"status": "unmatched"}
        shown = line[len(heading) :]
        if shown != raw:
            # Only the last retained rank may have lost its suffix.
            prefix = shown.removesuffix(" [cut]")
            if rank != len(lines) - 1 or prefix == shown or not raw.startswith(prefix + " "):
                return {"status": "unmatched"}
            shown = prefix
        source = chapter["text"]
        start = source.find(shown)
        if not shown or start < 0:
            return {"status": "unmatched"}
        if source.find(shown, start + 1) >= 0:
            return {"status": "ambiguous"}
        if not source.startswith(raw, start):
            return {"status": "unmatched"}
        positions.append((number, start, start + len(raw)))

    order = sorted(range(len(lines)), key=positions.__getitem__)
    for i, j in itertools.pairwise(order):
        if positions[i][0] == positions[j][0] and positions[i][2] > positions[j][1]:
            return {"status": "overlap"}

    proposed = "\n".join(lines[i] for i in order)
    size = count(proposed)
    if size > run.display.CAP:
        return {"status": "over_limit"}
    pairs = [a > b for a, b in itertools.combinations(positions, 2) if a[0] == b[0]]
    return dict(
        status="checked",
        pairs=len(pairs),
        reversed=sum(pairs),
        source_order=[i + 1 for i in order],
        source_tokens=size,
        source_sha256=run.sha(proposed.encode("utf8")),
    )


def replay(chapters, questions, messages, traffic, count):
    """Check the wire against the book and saved prompt before measuring it."""
    for expected in [dict(op="chapter", number=c["number"], date=c["date"]) for c in chapters] + [
        {"op": "finish"}
    ]:
        event = next(traffic, None)
        run.need(
            event and event["sent"] == expected and json.loads(event["back"]) == {"ok": True},
            "missing or mismatched chapter or finish",
        )
    for q, row, event in zip(questions, messages, traffic, strict=True):
        label = q["label"]
        run.need(event["sent"] == dict(op="ask", question=q["ask"]), f"{label}: different question")
        hits = json.loads(event["back"])["items"]
        run.need(
            isinstance(hits, list)
            and all(
                isinstance(i, dict)
                and set(i) == {"chapter", "text"}
                and type(i["chapter"]) is int
                and 1 <= i["chapter"] <= len(chapters)
                and isinstance(i["text"], str)
                and i["text"].strip()
                for i in hits
            ),
            f"{label}: invalid memory items",
        )
        # A run with no usable text can print a notice. Reserve stdout for JSON.
        with contextlib.redirect_stdout(io.StringIO()):
            view = run.show(chapters, hits, count, label)
        m = run.rp.evidence(
            dict(label="Q01", ask=q["ask"]),
            system=run.pv.SYSTEM,
            directions=run.pv.DIRECTIONS,
            view=view,
            count=count,
        )
        tokens = count(view)
        run.need(
            row
            == dict(label=label, given=len(hits), tokens=tokens, system=m["system"], prompt=m["prompt"]),
            f"{label}: traffic does not reproduce the saved message",
        )
        result = inspect_view(chapters, hits, view, count)
        yield dict(label=label, tokens=tokens, view_sha256=run.sha(view.encode("utf8")), **result)


def audit(folder):
    meta, messages, _ = run.opened(folder, "audit")
    book, edition = meta["book"], meta["edition"]
    run.need(
        book in run.BOOKS and edition in run.EDITIONS and meta["memory"],
        "use a finished run.py memory directory with traffic.jsonl",
    )
    chapters = run.get(run.HERE / f"books/{book}-{edition}.json")
    questions = run.get(run.HERE / f"books/{book}-questions.json")
    with (folder / "traffic.jsonl").open(encoding="utf8") as traffic:
        rows = list(replay(chapters, questions, messages, map(json.loads, traffic), run.counter()))
    checked = [r for r in rows if r["status"] == "checked"]
    return dict(
        format=FORMAT,
        kit=meta["kit"],
        book=book,
        edition=edition,
        messages=meta["messages"],
        status=collections.Counter(r["status"] for r in rows),
        pairs=sum(r["pairs"] for r in checked),
        reversed=sum(r["reversed"] for r in checked),
        affected=sum(r["reversed"] > 0 for r in checked),
        questions=rows,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    try:
        print(json.dumps(audit(parser.parse_args().folder), indent=2))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
