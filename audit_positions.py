"""Measure paragraph positions in proposed reader excerpts before using a new book."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

VERSION = "novel-positions-v1"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def locate(chapters, view, mark):
    """Use one-based source addresses. Identical words alone cannot identify an occurrence."""
    chapter, para = mark["chapter"], mark["paragraph"]
    require(type(chapter) is int and type(para) is int and chapter in chapters, "invalid chapter")
    source = chapters[chapter]["text"]
    paragraphs = source.split("\n\n")
    require(1 <= para <= len(paragraphs) and paragraphs[para - 1].strip(), "invalid paragraph")
    start = sum(len(p) + 2 for p in paragraphs[:para - 1])
    end = start + len(paragraphs[para - 1])
    found = []
    for block in re.split(r"\n\n(?=\[chapter )", view):
        heading, _, body = block.partition("\n")
        match = re.fullmatch(r"\[chapter ([1-9][0-9]*), (.+)\]", heading)
        require(match and body.strip(), "malformed excerpt")
        number = int(match[1])
        require(number in chapters and chapters[number]["date"] == match[2], "wrong heading")
        text = chapters[number]["text"]
        body = body.strip()
        offset = text.find(body)
        require(offset >= 0 and text.find(body, offset + 1) == -1, "missing or ambiguous excerpt")
        if number == chapter and offset <= start and end <= offset + len(body):
            index = body[:start - offset].count("\n\n") + 1
            found.append((index, body.count("\n\n") + 1))
    require(len(found) == 1, "need one complete occurrence of the marked paragraph")
    return found[0]


def describe(rows):
    ordinal = Counter(p for p, n in rows)
    reverse = Counter(n - p + 1 for p, n in rows)
    middle_left = sum(p == (n + 1) // 2 for p, n in rows)
    middle_right = sum(p == n // 2 + 1 for p, n in rows)
    best = max(*ordinal.values(), *reverse.values(), middle_left, middle_right)
    return dict(count=len(rows), from_start=dict(ordinal), from_end=dict(reverse),
                middle_left=middle_left, middle_right=middle_right, peak_share=best / len(rows))


def audit(book, questions, passages, marks):
    chapters = {row["number"]: row for row in book}
    require(list(chapters) == list(range(1, len(book) + 1)), "chapter order")
    labels = [q["label"] for q in questions]
    require(len(set(labels)) == len(labels) and set(labels) == set(passages) == set(marks),
            "questions, excerpts and annotations must cover the same labels exactly once")
    groups = defaultdict(list)
    excluded = 0
    for q in questions:
        label = q["label"]
        item, mark = passages[label], marks[label]
        require(item["ask"] == q["ask"], "question mismatch")
        if set(mark) == {"exclude"}:
            require(isinstance(mark["exclude"], str) and mark["exclude"].strip(), "missing exclusion reason")
            excluded += 1
            continue
        require(set(mark) == {"chapter", "paragraph", "group"}, "invalid annotation")
        group = mark["group"]
        require(isinstance(group, str) and group.strip() == group and group, "invalid group")
        groups[group].append(locate(chapters, item["view"], mark))
    require(groups, "empty selection")
    rows = [r for group in groups.values() for r in group]
    return dict(version=VERSION, excluded=excluded, overall=describe(rows),
                groups={k: describe(v) for k, v in groups.items()})


def exceeds(report, maximum):
    require(0 <= maximum <= 1, "expected a share between zero and one")
    return any(s["peak_share"] > maximum for s in [report["overall"], *report["groups"].values()])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("chapters", "questions", "passages", "annotations"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--max-share", type=float, help="stop if any group or the full set exceeds this share")
    args = cli.parse_args()
    try:
        paths = (args.chapters, args.questions, args.passages, args.annotations)
        report = audit(*(json.loads(path.read_bytes(), object_pairs_hook=unique) for path in paths))
        fail = args.max_share is not None and exceeds(report, args.max_share)
    except (OSError, ValueError, KeyError, TypeError) as error:
        cli.error(str(error))
    print(json.dumps(report, indent=2))
    if fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
