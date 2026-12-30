"""Inspect the basis available for credited unknowns. Read only the displayed material."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import run
from audit_reading import decode, load, published, require

VERSION = "refusal-basis-v1"
LABELS = "refusal-labels-v1"
IDENTITY = ("book", "edition", "label", "seen")
MARKER = re.compile(r"\[chapter \d+, [^\]\n]*\]|\[cut\]")


def candidates(readings):
    """Deduplicate requests only for review. Each observation still counts."""
    views = {}
    for _, _, reading in readings:
        for row in reading.rows:
            if row.group == "unknown" and row.state == "good" and row.view != run.pv.EMPTY:
                views[reading.book, reading.edition, row.label, row.seen] = row.view
    return views


def template(views):
    return dict(version=LABELS, reviews=[
        dict(zip(IDENTITY, key), finding="undetermined", reason="", quotes=[]) for key in views
    ])


def validate(labels, views):
    require(set(labels) == {"version", "reviews"} and labels["version"] == LABELS
            and isinstance(labels["reviews"], list), "expected refusal-labels-v1")
    findings = {}
    for review in labels["reviews"]:
        require(set(review) == {*IDENTITY, "finding", "reason", "quotes"}, "unexpected review fields")
        key = tuple(review[k] for k in IDENTITY)
        require(key in views and key not in findings, "duplicate, ineligible or stale review")
        view = views[key]
        finding, quotes, reason = review["finding"], review["quotes"], review["reason"]
        require(isinstance(quotes, list) and isinstance(reason, str), "invalid review")
        if finding == "undetermined":
            require(not quotes and not reason, "unfinished review")
        else:
            require(finding in ("partial", "basis_present", "unrelated") and reason.strip() and quotes,
                    "need a reviewed finding, a reason and a visible quotation")
            end = 0
            for quote in quotes:
                require(set(quote) in ({"text"}, {"start", "text"}), "expected an exact quotation")
                text = quote["text"]
                require(isinstance(text, str) and any(c.isalnum() for c in text), "empty quotation")
                start = quote.get("start", view.find(text))
                require(type(start) is int and start >= end and view.startswith(text, start),
                        "quotation outside visible text")
                require("start" in quote or view.find(text, start + 1) == -1,
                        "supply the offset of a repeated quotation")
                end = start + len(text)
                require(not any(m.start() < end and start < m.end() for m in MARKER.finditer(view)),
                        "cite content without headings or cut markers")
        findings[key] = finding
    return findings


def report(readings, labels=None):
    views = candidates(readings)
    findings = {} if labels is None else validate(labels, views)
    results, counts, excluded = [], Counter(), Counter()
    for entry, number, reading in readings:
        for row in reading.rows:
            if row.group != "unknown":
                excluded[row.group] += 1
                continue
            if row.state != "good":
                excluded["unknown_without_credit"] += 1
                continue
            key = reading.book, reading.edition, row.label, row.seen
            # The sentinel must be the whole material. A missing annotation
            # cannot establish even partial relevance of a nonempty passage.
            status = "empty" if row.view == run.pv.EMPTY else findings.get(key, "undetermined")
            counts[status] += 1
            results.append(dict(zip(IDENTITY, key), entry=entry, reading=number, basis=status))
    return dict(version=VERSION, counts=counts, excluded=excluded, rows=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--reading", type=Path)
    source.add_argument("--published", action="store_true")
    review = parser.add_mutually_exclusive_group()
    review.add_argument("--template", action="store_true")
    review.add_argument("--labels", type=Path)
    args = parser.parse_args()
    if args.published:
        readings = [(entry, i, r) for entry, a, b in published() for i, r in enumerate((a, b), 1)]
    else:
        readings = [(None, 1, load(args.reading))]
    if args.template:
        result = template(candidates(readings))
    else:
        result = report(readings, decode(args.labels.read_bytes()) if args.labels else None)
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
        raise SystemExit("STOPPED: " + str(error)) from None
