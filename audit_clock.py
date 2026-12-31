"""Offline date checks for Mem0 OSS 2.0.18 writer requests and published reader inputs."""
import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
VERSION = "novel-clock-v1"
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
MONTHS = "January February March April May June July August September October November December".split()
FULL_DATE = re.compile(
    r"\b(" + "|".join(DAYS) + r"),? (\d{1,2})(?:st|nd|rd|th)? (?:of )?("
    + "|".join(MONTHS) + r"),? (20\d\d)\b", re.I
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON field")
        result[key] = value
    return result


def chapter_day(heading, previous):
    """Use the same calendar convention as the kit's Hindsight adapter."""
    weekday, number, month = heading.split()
    for year in range(2024, 2040):
        try:
            day = dt.date(year, MONTHS.index(month) + 1, int(number))
        except ValueError:
            continue
        if day > previous and DAYS[day.weekday()] == weekday:
            return day
    raise ValueError("unresolved chapter date")


def blocks(chapters):
    """Rebuild the exact text sent to Memory.add, including the yearless heading."""
    day = dt.date.min
    for number, chapter in enumerate(chapters, 1):
        require(chapter["number"] == number, "unexpected chapter sequence")
        heading = chapter["date"]
        day = chapter_day(heading, day)
        group, size = [], 0
        for paragraph in chapter["text"].split("\n\n"):
            group.append(paragraph)
            size += len(paragraph)
            if size >= 3000:
                yield day, f"[{heading}]\n\n" + "\n\n".join(group)
                group, size = [], 0
        if group:
            yield day, f"[{heading}]\n\n" + "\n\n".join(group)


def request_dates(body, source):
    """Read the outgoing chat-completions JSON bytes. Never return the story or the system prompt."""
    request = json.loads(body, object_pairs_hook=unique)
    require(isinstance(request, dict), "expected a request object")
    messages = request.get("messages")
    require(isinstance(messages, list) and len(messages) == 2, "expected two messages")
    for row, role in zip(messages, ("system", "user")):
        require(isinstance(row, dict) and row.get("role") == role
                and isinstance(row.get("content"), str) and row["content"].strip(), "unexpected message")
    require(request.get("response_format") == {"type": "json_object"}, "unexpected response format")
    text = messages[1]["content"]
    headings = re.findall(r"^## (New Messages|Observation Date|Current Date)\s*$", text, re.M)
    require(headings == ["New Messages", "Observation Date", "Current Date"], "missing or ambiguous clock fields")
    _, marker, tail = text.partition("## New Messages\n")
    expected = "user: " + source + "\n\n\n## Observation Date\n"
    require(marker and tail.startswith(expected), "source block mismatch")
    match = re.fullmatch(
        r"(\d{4}-\d\d-\d\d)\n\n## Current Date\n(\d{4}-\d\d-\d\d)\n\n# Output:",
        tail[len(expected):],
    )
    require(match, "unexpected extraction format")
    return tuple(dt.date.fromisoformat(x) for x in match.groups())


def check_request(body, day, source):
    """Call before transport when a source-bound observation date is required."""
    observation, current = request_dates(body, source)
    require(observation == day, "Observation Date differs from chapter date")
    return current


def audit_requests(chapters, bodies):
    count = wrong = same = 0
    for (day, source), body in zip(blocks(chapters), bodies, strict=True):
        observation, current = request_dates(body, source)
        count += 1
        wrong += observation != day
        same += observation == current
    require(count, "empty request sequence")
    return dict(version=VERSION, requests=count, wrong_observation=wrong, matches_current=same)


def conflicts(text):
    """Only explicit English weekday + day + month + 20xx combinations."""
    for match in FULL_DATE.finditer(text):
        weekday, day, month, year = match.groups()
        try:
            date = dt.date(int(year), MONTHS.index(month.title()) + 1, int(day))
        except ValueError:
            yield match[0]
            continue
        if DAYS[date.weekday()] != weekday.title():
            yield match[0]


def published():
    """Only the public Mem0 reader messages. No raw write requests are distributed."""
    result = {}
    first = [("hotel", "results"), ("press", "results"), ("archive", "results/archive-railway"), ("railway", "results/archive-railway")]
    for book, folder, readings in [(b, f, ("1", "2")) for b, f in first] + [(b, "results/four-builds", ("3", "4")) for b, _ in first]:
        with (ROOT / folder / "runs.tsv").open(encoding="utf8") as file:
            rows = list(csv.DictReader(file, delimiter="\t"))
        names = [q["label"] for q in json.loads((ROOT / f"books/{book}-questions.json").read_bytes())]
        for reading in readings:
            file = ROOT / folder / f"messages/mem0-{book}-{reading}.json.gz"
            raw = gzip.decompress(file.read_bytes())
            row, = [r for r in rows if (r["entry"], r["book"], r["reading"]) == ("Mem0", book, reading)]
            require(hashlib.sha256(raw).hexdigest() == row["messages sha256"], "message digest mismatch")
            messages = json.loads(raw)
            require([m["label"] for m in messages] == names, "question order mismatch")
            counts = [sum(1 for _ in conflicts(m["prompt"])) for m in messages]
            result[file.name] = dict(inputs=len(counts), affected=sum(n > 0 for n in counts), mentions=sum(counts))
    return dict(version=VERSION, files=result)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="mode", required=True)
    commands.add_parser("published")
    writer = commands.add_parser("requests")
    writer.add_argument("book", choices=("press", "hotel", "archive", "railway"))
    writer.add_argument("edition", choices=("wrong", "silent", "twin"))
    writer.add_argument("jsonl", type=Path)
    args = cli.parse_args()
    try:
        if args.mode == "published":
            result = published()
        else:
            book = json.loads((ROOT / f"books/{args.book}-{args.edition}.json").read_bytes())
            with args.jsonl.open("rb") as bodies:
                result = audit_requests(book, bodies)
    except (OSError, ValueError, TypeError, KeyError) as error:
        cli.error(str(error))
    print(json.dumps(result, indent=2))
    if result.get("wrong_observation"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
