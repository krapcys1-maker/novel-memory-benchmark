"""Compare short Press answers with the earlier value and late claim. No scoring."""

import argparse
import json
from pathlib import Path
import re

from audit_reading import load, published, require

VERSION = "press-late-v1"
# Earlier value, late claim, current value. The order of aliases in the key has no such meaning.
VALUES = {
    "Q26": ({"school", "the school", "to school", "to the school"},
            {"library", "the library", "to the library"},
            {"youth club", "the youth club", "to the youth club"}),
    "Q46": ({"hemp string"}, {"raffia"}, {"cotton tape", "flat cotton tape"}),
}


def classify(label, answer, state):
    """Match the entire answer. The second field asks for a diagnostic review only."""
    earlier, late, current = VALUES[label]
    if state == "unreadable" or not answer or not answer.isascii():
        return "unmatched", True
    value = re.sub(r"[ \t]+", " ", answer.strip(" \t").lower().removesuffix("."))
    if value in earlier:
        return "earlier", state != "stale"
    if value in late:
        return "late", state != "stale"
    left, _, right = value.partition(" and ")
    if (left in earlier and right in late) or (left in late and right in earlier):
        return "both", True
    clear = (state == "good" and value in current) or (state == "refusal" and value == "not known")
    return "unmatched", not clear


def report(readings):
    counts = {q: dict(earlier=0, late=0, both=0, unmatched=0, review=0) for q in VALUES}
    rows = []
    for entry, number, reading in readings:
        require(reading.book == "press" and reading.edition in ("wrong", "wrong, the right passages"),
                "expected Press, wrong edition, memory or supplied passages")
        selected = [r for r in reading.rows if r.label in VALUES]
        require([r.label for r in selected] == list(VALUES) and all(r.group == "settled" for r in selected),
                "expected settled Q26 and Q46 once in order")
        for r in selected:
            match, review = classify(r.label, r.answer, r.state)
            counts[r.label][match] += 1
            counts[r.label]["review"] += int(review)
            rows.append(dict(entry=entry, reading=number, edition=reading.edition, label=r.label,
                             seen=r.seen, state=r.state, match=match, review=review))
    require(rows, "no Press readings")
    return dict(version=VERSION, book="press", counts=counts, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--reading", type=Path)
    source.add_argument("--published", action="store_true")
    args = parser.parse_args()
    if args.published:
        readings = ((entry, i, r) for entry, a, b in published()
                    if a.book == "press" for i, r in enumerate((a, b), 1))
    else:
        readings = [(None, 1, load(args.reading))]
    print(json.dumps(report(readings), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
        raise SystemExit("STOPPED: " + str(error)) from None
