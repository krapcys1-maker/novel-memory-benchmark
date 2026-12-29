"""Chronological evidence views and a word baseline for the story reader.

No key, provider, credentials or filesystem conventions. One tokenizer counts
every method, including the header of each passage and the truncation marker.
"""
from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from pathlib import Path

from .reader import check_view

CAP = 2000
TOKENIZER_SHA256 = "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66"
TOKENIZERS_VERSION = "0.22.2"
INTRO = {
    "passages": "You have only these passages found in the story, in order:",
    "memory": "You have only these notes from a memory, in the order of the chapters:",
    "notes": "You have only these notes, kept by somebody who read the story once:",
}
_STOP = set((
    "a an the of to in on at is was were be been it its and or that this for with by from as his her "
    "their he she they who whom what which where when how did does do has have had not one now many much will if"
).split())


def tokenizer(path):
    """Use only the supplied local tokenizer. Never download a substitute."""
    import tokenizers

    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != TOKENIZER_SHA256 or tokenizers.__version__ != TOKENIZERS_VERSION:
        raise ValueError("unexpected tokenizer file or library version")
    engine = tokenizers.Tokenizer.from_str(data.decode("utf-8"))
    engine.no_truncation()
    engine.no_padding()

    def count(text):
        return len(engine.encode(text, add_special_tokens=False).ids)

    return count


def _terms(text):
    return [re.sub(r"(ing|ed|es|s|'s)$", "", w) if len(w) > 4 else w
            for w in re.findall("[a-z]+", text.lower()) if w not in _STOP]


class BM25:
    """Paragraph baseline. Ties follow source order, including chapter titles."""

    kind = "passages"

    def __init__(self):
        self.offsets = []
        self.postings = []
        self.frequency = Counter()
        self.lengths = []

    def add(self, number, date, text):
        start = 0
        for paragraph in text.split("\n\n"):
            end = start + len(paragraph)
            if paragraph.strip():
                self.offsets.append([number, start, end])
                tf = Counter(_terms(paragraph))
                self.postings.append(tf)
                self.frequency.update(tf.keys())
                self.lengths.append(sum(tf.values()))
            start = end + 2

    def finish(self):
        if not sum(self.lengths):
            raise ValueError("no searchable terms")
        self.avg = sum(self.lengths) / len(self.lengths)

    def retrieve(self, question):
        terms = sorted(set(_terms(question)))
        n = len(self.lengths)
        idf = {w: math.log(1 + (n - self.frequency[w] + .5) / (self.frequency[w] + .5)) for w in terms}
        ranked = []
        for tf, length, passage in zip(self.postings, self.lengths, self.offsets):
            score = sum(idf[w] * tf[w] * 2.2 / (tf[w] + 1.2 * (.25 + .75 * length / self.avg))
                        for w in terms if tf[w])
            if score > 0:
                ranked.append((score, passage))
        return [row for _, row in sorted(ranked, key=lambda x: -x[0])]


def _truncate(text, room, count):
    """Keep the original space-separated cutoff, including its short-tail rule."""
    words = text.split(" ")
    lo, hi = 0, len(words)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if count(" ".join(words[:mid]) + " [cut]") <= room:
            lo = mid
        else:
            hi = mid - 1
    return " ".join(words[:lo]) + " [cut]" if lo else ""


def _items(chapters, kind, hits):
    """Resolve each passage by source offset. Derived notes are explicitly distinct."""
    if not isinstance(hits, list):
        raise ValueError("expected ranked list")
    for rank, hit in enumerate(hits):
        if not isinstance(hit, list) or len(hit) != (3 if kind == "passages" else 2):
            raise ValueError("unexpected retrieval fields")
        chapter = hit[0]
        if type(chapter) is not int or not 1 <= chapter <= len(chapters):
            raise ValueError("unknown chapter")
        document = chapters[chapter - 1]
        if kind == "passages":
            _, start, end = hit
            if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(document["text"]):
                raise ValueError("invalid passage offsets")
            text = document["text"][start:end]
        else:
            _, text = hit
            start = rank
        if not isinstance(text, str) or not text.strip():
            raise ValueError("empty retrieval item")
        yield chapter, start, f"[chapter {chapter}, {document['date']}] ", text, rank


def render(chapters, kind, hits, count):
    """Take the best hits first, then show the retained ones chronologically."""
    if kind not in INTRO:
        raise ValueError("unexpected display kind")
    if kind == "notes":
        return hits, dict(tokens=check_view(hits, count, CAP), ranks=[], cut=False, exhausted=False)
    kept = []
    used = 0
    cut = exhausted = False
    for chapter, start, header, text, rank in _items(chapters, kind, hits):
        if exhausted:
            continue  # Still validate the unshown suffix.
        length = count(header + text)
        if used + length > CAP:
            exhausted = True
            text = _truncate(text, CAP - used - count(header), count)
            if len(text.split()) < 8:
                continue
            cut = True
        kept.append((chapter, start, rank, header + text))
        if not exhausted:
            used += length
    kept.sort()
    sep = "\n\n" if kind == "passages" else "\n"
    view = sep.join(item for _, _, _, item in kept)
    return view, dict(tokens=check_view(view, count, CAP), ranks=[x[2] for x in kept],
                      cut=cut, exhausted=exhausted)
