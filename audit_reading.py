"""Read settled Novel evidence runs without running a reader, marker or repair step."""

import csv
import gzip
import io
import json
import re
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

import run


def require(ok, message):
    if not ok:
        raise ValueError(message)


def decode(data):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate JSON key")
        return obj

    def invalid(_):
        raise ValueError("nonfinite JSON value")

    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique,
                      parse_constant=invalid, parse_float=Decimal)


@dataclass(frozen=True)
class Observation:
    label: str
    group: str
    wire: bytes
    seen: str
    view: str
    answer: str | None
    reply: str | None
    state: str


@dataclass(frozen=True)
class Reading:
    book: str
    edition: str
    messages: str
    answers: str
    reader: tuple | None
    rows: tuple[Observation, ...]


@lru_cache(maxsize=1)
def counter():
    return lru_cache(maxsize=1)(run.counter())


def questions(book):
    require(book in run.BOOKS, "unsupported book")
    key = run.get(run.HERE / f"key/{book}.json")["questions"]
    for q in run.get(run.HERE / f"books/{book}-questions.json"):
        k = key[q["label"]]
        group = "disputed" if k["apart"] else "unknown" if k["kind"] == "not in the book" else "settled"
        yield q, k, group


def observe(q, group, message, answer, reply, state):
    label = q["label"]
    require(message["label"] == label and state in (*run.STATES, "unreadable"),
            "wrong question or unfinished mark")
    require(message["prompt"].count(run.rp.SEPARATOR) == 1, "expected ordinary evidence prompt")
    view = message["prompt"].split(run.rp.SEPARATOR)[1]
    expected = run.rp.evidence(dict(label="Q01", ask=q["ask"]), system=run.pv.SYSTEM,
                               directions=run.pv.DIRECTIONS, view=view, count=counter())
    body = {key: message[key] for key in ("system", "prompt")}
    require(all(body[k] == expected[k] for k in body), "reader instructions or question changed")
    require(type(message["tokens"]) is int and counter()(view) == message["tokens"],
            "material count mismatch")
    # Same serialization as run.read, including role boundaries and final newline.
    wire = (json.dumps(body) + "\n").encode("utf8")
    return Observation(label, group, wire, run.seen(message), view, answer, reply, state)


def load(path):
    folder = Path(path).resolve()
    require(folder.parent.name == "readings", "expected a run/readings/name directory")
    base = folder.parent.parent
    meta = decode((base / "run.json").read_bytes())
    require(meta["kit"] == run.check(), "kit mismatch")
    book, edition = meta["book"], meta["edition"]
    require(book in run.BOOKS and edition.removesuffix(", the right passages") in run.EDITIONS,
            "expected a memory or supplied-passage run")
    messages = (base / "messages.json").read_bytes()
    require(run.sha(messages) == meta["messages"], "changed messages")
    seal = decode((folder / "judged.json").read_bytes())
    require("unfinished" not in seal, "unfinished settlement")

    def checked(filename, field):
        data = (folder / filename).read_bytes()
        require(run.sha(data) == seal[field], "settlement digest mismatch")
        return data

    checked("decisions.tsv", "decisions")
    marks = decode(checked("marks.json", "marks"))
    data = checked("answers.jsonl", "answers")
    # run.answers can truncate a partial line. These diagnostics must never write.
    require(data.endswith(b"\n"), "incomplete answers")
    rows, reader = [], None
    for (q, key, group), m, line, mark in zip(
            questions(book), decode(messages), data[:-1].split(b"\n"), marks, strict=True):
        a = decode(line)
        require(a["label"] == mark["label"] == q["label"] and a["seen"] == run.seen(m),
                "answer or mark belongs to another request")
        command, files = a["reader"], a["files"]
        require(isinstance(command, list) and command and all(isinstance(s, str) for s in command)
                and command[0] and isinstance(files, dict)
                and all(isinstance(h, str) and re.fullmatch("[0-9a-f]{64}", h) for h in files.values()),
                "bad reader receipt")
        invocation = (tuple(command), tuple(sorted(files.items())))
        require(reader is None or reader == invocation, "reader changed within one reading")
        reader = invocation
        reply = a["reply"]
        answer = run.marking.parse(reply)
        if answer and not run.plain(answer).strip():
            answer = None
        expected_kind = "kept apart (disputed)" if key["apart"] else key["kind"]
        require(mark["kind"] == expected_kind, "wrong scoring group")
        require(mark["right"] == key["answer"] and mark["answer"] == run.brief(run.flat(answer or reply)),
                "mark does not describe this answer")
        rows.append(observe(q, group, m, answer, reply, mark["state"]))
    return Reading(book, edition, meta["messages"], seal["answers"], reader, tuple(rows))


# The published tables predate per-reading settlement receipts. Pin the original
# public files separately. Never manufacture a client command or an old raw reply.
TABLES = {
    "answers": "2c050fb0b5fec0b37e670d230ce2133d94ffcadbe03452a0e59d666df0f4197e",
    "runs": "cf18d25f9d995c2fcd38de291780d611e20f5c492c9fde9f8a391d570ed4de1c",
    "states": "38f66ffd26d8a6befb1693bcda4d2d90498a4223e2a0afd71bbe698b68a715af",
}


def published():
    """Yield the two original readings for each public book and competitive entry."""
    run.check()
    root = run.HERE / "results"

    def table(name):
        data = (root / f"{name}.tsv").read_bytes()
        require(run.sha(data) == TABLES[name], "expected the original published tables")
        for r in csv.DictReader(io.StringIO(data.decode("utf8"), newline=""), delimiter="\t"):
            if r["book"] in ("hotel", "press") and not r["entry"].startswith("("):
                yield (r["entry"], r["book"], r["reading"]), r

    runs = dict(table("runs"))
    answers = {(k, r["label"]): r for k, r in table("answers")}
    states = {(k, r["label"]): r for k, r in table("states")}
    archives = {}
    for path in (root / "messages").glob("*.json.gz"):
        raw = gzip.decompress(path.read_bytes())
        archives[run.sha(raw)] = raw

    def one(entry, book, number):
        k = entry, book, number
        meta = runs[k]
        digest = meta["messages sha256"]
        require(digest in archives, "missing or changed message archive")
        rows = []
        for (q, _, group), message in zip(questions(book), decode(archives[digest]), strict=True):
            i = k, q["label"]
            a, s = answers[i], states[i]
            require(a["final"] == s["state"] and s["answers"] == meta["answers sha256"][:16]
                    and s["edition"] == "wrong", "mismatched published answer")
            rows.append(observe(q, group, message, a["answer"], None, s["state"]))
        return Reading(book, "wrong", digest, meta["answers sha256"], None, tuple(rows))

    for entry, book, number in runs:
        if number == "1":
            yield entry, one(entry, book, "1"), one(entry, book, "2")
