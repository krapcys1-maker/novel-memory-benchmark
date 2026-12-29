"""Locate statements only in the retained part of word-ranked source paragraphs."""
from __future__ import annotations

from . import display, forms


def _check(test, reason):
    if not test:
        raise ValueError(reason)


def paragraphs(chapters):
    """Match the paragraph boundaries used by the word index. Offsets count Unicode characters."""
    result = {}
    for number, chapter in enumerate(chapters, 1):
        _check(type(chapter["number"]) is int and number == chapter["number"], "chapter order")
        start = 0
        for index, text in enumerate(chapter["text"].split("\n\n")):
            end = start + len(text)
            if text.strip():
                result[number, start, end] = index
            start = end + 2
    return result


def trace(chapters, hits, count, *, view, metadata):
    """Rebuild the submitted bytes, then account for source letters, headings, cuts and omissions.

    Only single-paragraph hits are accepted. Retain the original ranked list and the
    actual visible text separately. This verifies rendering, not how ranks were chosen.
    """
    exact, expected = display.render(chapters, "passages", hits, count)
    _check(exact == view and forms.encode(metadata) == forms.encode(expected), "different display")
    table = paragraphs(chapters)
    ranked = [tuple(hit) for hit in hits]
    _check(len(set(ranked)) == len(ranked), "repeated word hit")
    _check(all(hit in table for hit in ranked), "expected whole, ranked paragraphs")
    retained = expected["ranks"]
    _check(sorted(retained) == list(range(len(retained))), "non-prefix selection")
    cut = len(retained) - 1 if expected["cut"] else None
    headers = [f"[chapter {c['number']}, {c['date']}] " for c in chapters]
    # At most the last retained rank is shortened. It need not be last in the display.
    known = sum(len(headers[ranked[r][0] - 1]) for r in retained) + 2 * (len(retained) - 1)
    known += sum(ranked[r][2] - ranked[r][1] for r in retained if r != cut)
    marker = " [cut]"
    short = len(view) - known - len(marker) if cut is not None else None
    out = []
    pos = 0
    for rank in retained:
        n, start, end = hit = ranked[rank]
        header = headers[n - 1]
        if out:
            _check(view[pos:pos + 2] == "\n\n", "invalid separator")
            pos += 2
        _check(view.startswith(header, pos), "invalid heading")
        pos += len(header)
        stop = start + short if rank == cut else end
        _check(start < stop <= end and (stop < end) == (rank == cut), "invalid prefix length")
        finish = pos + stop - start
        shown = view[pos:finish]
        _check(shown == chapters[n - 1]["text"][start:stop] and shown.strip(), "changed source characters")
        out.append(dict(rank=rank, chapter=n, block=table[hit], start=start, stop=stop, full_stop=end,
                        view_start=pos, view_stop=finish, cut=rank == cut))
        pos = finish
        if rank == cut:
            _check(view.startswith(marker, pos), "wrong cut marker")
            pos += len(marker)
    _check(pos == len(view) and out, "unaccounted text")
    return dict(view=forms.digest(view.encode()), ranked=forms.fingerprint(hits),
                visible=out, omitted=len(hits) - len(out), tokens=expected["tokens"])


def locate(trace_record, span):
    """Full, partial or absent in one contiguous shown passage. A hit makes no semantic claim."""
    _check(isinstance(span, (list, tuple)) and len(span) == 3 and
           all(type(x) is int for x in span), "expected a chapter and two source offsets")
    chapter, start, stop = span
    _check(chapter >= 1 and 0 <= start < stop, "invalid target")
    matches = []
    for item in trace_record["visible"]:
        if item["chapter"] != chapter:
            continue
        lo, hi = max(start, item["start"]), min(stop, item["stop"])
        if lo < hi:
            left = item["view_start"] + lo - item["start"]
            matches.append(dict(rank=item["rank"], start=lo, stop=hi, view_start=left, view_stop=left + hi - lo))
    full = any(x["start"] == start and x["stop"] == stop for x in matches)
    return dict(status="full" if full else "partial" if matches else "absent", fragments=matches)
