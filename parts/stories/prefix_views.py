"""Reconstruct five isolated reading conditions from a prefix of one book.

No answer, later chapter, terminal date or knowledge of the policies is
needed. The caller must separately authenticate the sources and bindings.
Only the system and prompt fields are reader material. No calls are made.
"""
from __future__ import annotations

from . import display, forms as f, passage_trace, reader_prompt

SYSTEM = "Answer the question about a story, without additional remarks."
DIRECTIONS = (
    "Answer as things stand at the current point in the story. Arrangements can change. "
    "People can be mistaken or out of date. Use only the supplied material. "
    "If it does not settle the question, answer 'not known'. Do not guess. "
    "Give a short answer with all requested details."
)
EMPTY = "No passages available."


def _require(test, reason):
    if not test:
        raise ValueError(reason)


def _windows(chapters, windows, strip_end):
    _require(isinstance(windows, list) and windows and type(strip_end) is bool, "missing window policy")
    parts = []
    last = 0
    for span in windows:
        _require(isinstance(span, list) and len(span) == 4 and all(type(i) is int for i in span), "bad window")
        n, first, center, end = span
        _require(last < n <= len(chapters), "window outside ordered prefix")
        last = n
        chapter = chapters[n - 1]
        blocks = chapter["text"].split("\n\n")
        _require(0 <= first <= center <= end < len(blocks), "bad block range")
        body = "\n\n".join(blocks[first:end + 1])
        if strip_end:
            body = body.removesuffix("\n")
        _require(body.strip() and blocks[center].strip(), "blank window")
        parts.append(f"[chapter {n}, {chapter['date']}]\n{body}")
    _require(last == len(chapters), "missing checkpoint window")
    return parts


def prepare(chapters, question, windows, *, through, strip_end, count):
    """Require only a prefix, a single unchanged question and its current windows.

    Window coordinates are chapter number (one-based), first, center and
    last blocks (zero-based inclusive, including title/date if present).
    No suffix may affect document frequency, length weighting or ranking.
    """
    _require(type(through) is int and through > 0 and isinstance(chapters, list)
             and len(chapters) == through, "supply exactly the prefix")
    f.fields(question, "label ask")
    index = display.BM25()
    for i, chapter in enumerate(chapters, 1):
        f.fields(chapter, "number date text")
        _require(type(chapter["number"]) is int and chapter["number"] == i, "unordered chapters")
        date = f.text(chapter["date"], public=True, line=True)
        _require("[" not in date and "]" not in date, "bad date header")
        index.add(i, date, f.text(chapter["text"], public=True))
    index.finish()
    hits = index.retrieve(f.text(question["ask"], public=True, line=True))
    parts = _windows(chapters, windows, strip_end)
    if hits:
        word, meta = display.render(chapters, "passages", hits, count)
        trace = passage_trace.trace(chapters, hits, count, view=word, metadata=meta)
    else:
        word, trace = EMPTY, None
    views = {}
    choices = {"empty": EMPTY, "earlier": "\n\n".join(parts[:-1]) or EMPTY, "latest": parts[-1],
               "all": "\n\n".join(parts), "words": word}
    for arm, text in choices.items():
        msg = reader_prompt.evidence(question, system=SYSTEM, directions=DIRECTIONS, view=text, count=count)
        views[arm] = dict(message=msg, tokens=count(text), view=f.digest(text.encode()), no_pages=text == EMPTY)
    return dict(through=through, source=f.fingerprint(chapters), question=f.fingerprint(question),
                windows=[list(w) for w in windows], strip_end=strip_end, hits=hits, trace=trace, views=views)


def verify(record, chapters, question, windows, *, through, strip_end, count, pin):
    """Use a separate organizer pin. A changed question or cutoff is a new task."""
    _require(f.fingerprint(record) == pin, "unbound prefix record")
    expected = prepare(chapters, question, windows, through=through, strip_end=strip_end, count=count)
    _require(f.fingerprint(expected) == pin, "different prefix")
    return expected
