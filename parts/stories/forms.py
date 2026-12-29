"""Separate book, scoring and transport formats. No model or engine access."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

from . import grade

BOOK = "story-book/1"
RULES = "story-rules/1"
ABSTENTIONS = {"not known", "unknown"}
_RESERVED = re.compile(
    r"(?<![A-Za-z0-9])(?:[FCTOURQ][0-9]{2})(?![A-Za-z0-9])"
    r"|(?:questions|labels|rules|anchors|events)(?:-SECRET)?\.json|SECRET"
)


def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON field {key!r}")
        out[key] = value
    return out


def _bad_number(value):
    raise ValueError("nonfinite JSON value")


def decode(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_bad_number)
    encode(obj)  # Reject escaped lone surrogates and numbers that overflow on load.
    return obj


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    return digest(encode(value))


def write_new(path, value):
    with Path(path).open("xb") as file:
        file.write(encode(value) + b"\n")


def lines(raw):
    # JSON strings may contain literal line and paragraph separators.
    if not raw:
        return []
    return [decode(line) for line in raw.removesuffix(b"\n").split(b"\n")]


def fields(value, names):
    if not isinstance(value, dict) or set(value) != set(names.split()):
        raise ValueError(f"expected exactly {names}")


def text(value, *, line=False, public=False):
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise ValueError("expected nonempty text")
    if line and (value.strip() != value or len(value.splitlines()) != 1):
        raise ValueError("expected one line")
    if public and _RESERVED.search(unicodedata.normalize("NFKC", value)):
        raise ValueError("possible working ID or private filename")
    return value


def check_book(book):
    fields(book, "format system instruction chapters questions")
    if book["format"] != BOOK:
        raise ValueError("unknown book format")
    text(book["system"], public=True)
    if not text(book["instruction"], public=True).endswith("\n\n"):
        raise ValueError("instruction requires final blank line")
    chapters, questions = book["chapters"], book["questions"]
    if not isinstance(chapters, list) or not chapters:
        raise ValueError("missing chapters")
    for number, chapter in enumerate(chapters, 1):
        fields(chapter, "number date text")
        if type(chapter["number"]) is not int or chapter["number"] != number:
            raise ValueError("unexpected chapter number")
        date = text(chapter["date"], line=True, public=True)
        if "[" in date or "]" in date:
            raise ValueError("ambiguous date header")
        text(chapter["text"], public=True)
    if not isinstance(questions, list) or not 1 <= len(questions) <= 99:
        raise ValueError("expected 1 to 99 questions")
    asked = set()
    for i, question in enumerate(questions, 1):
        fields(question, "label ask")
        if question["label"] != f"Q{i:02d}":
            raise ValueError("missing, duplicate or out of order ID")
        ask = short(text(question["ask"], public=True, line=True))
        if ask in asked:
            raise ValueError("repeated question")
        asked.add(ask)
    return book


def short(value):
    """Keep signs, decimal points, units, order, accents, qualifiers and alternatives."""
    folded = unicodedata.normalize("NFC", value).casefold().replace("’", "'")
    return re.sub(r"(?<=\w)\.$", "", " ".join(folded.split()))


def check_rules(book, rules):
    fields(rules, "format book mode rows")
    if rules["format"] != RULES or rules["mode"] not in ("legacy", "review"):
        raise ValueError("unexpected scoring mode")
    if rules["book"] != fingerprint(book):
        raise ValueError("key belongs to another edition")
    rows = rules["rows"]
    if not isinstance(rows, list) or len(rows) != len(book["questions"]):
        raise ValueError("incomplete key")
    for q, row in zip(book["questions"], rows):
        fields(row, "label question group right old")
        if row["label"] != q["label"] or row["question"] != fingerprint(q):
            raise ValueError("question and key out of alignment")
        text(row["group"], line=True)
        seen = set(ABSTENTIONS)
        for key in ("right", "old"):
            if not isinstance(row[key], list):
                raise ValueError("expected a list of patterns or short forms")
            for form in row[key]:
                value = short(text(form, line=True))
                if rules["mode"] == "review" and value in seen:
                    raise ValueError("ambiguous or repeated short form")
                seen.add(value)
        if not row["right"] and row["old"]:
            raise ValueError("open item with a former state")
    return rows


def decision(mode, rule, answer):
    """Use the legacy pattern format or the review format for exact short forms."""
    if mode == "legacy":
        return grade.mark(rule, answer)
    if mode != "review":
        raise ValueError("unknown scoring mode")
    value = short(answer)
    if value in ABSTENTIONS:
        return "none" if rule["right"] else "right"
    if value in {short(x) for x in rule["right"]}:
        return "right"
    if value in {short(x) for x in rule["old"]}:
        return "old"
    return "review"
