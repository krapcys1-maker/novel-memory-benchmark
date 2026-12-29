"""Escalate answers whose meaning can disappear during token normalization.

For the private organizer, after its existing first and second looks. This
function can only request review. Keep both the original and the returned
mark. It does not repair an answer or decide whether a negative is true.
"""
from __future__ import annotations

import re
import unicodedata


# An ASCII hyphen joining the digits in an ordered code is not a leading sign.
# Dashes at a word boundary can also be list punctuation, so defer to a reader.
_LEADING_DASH = re.compile(r"(?:^|[^\w])[-\u2010-\u2015]\s*(?=[^\W_]|[£$])")
_OPERATORS = frozenset("<>=~+%|^*/\\!¬±≠≤≥≈")
_ALLOWED_MONEY = frozenset("£")


def loss_reason(answer: str) -> str | None:
    """Explain one potentially meaning-changing deletion in a short answer."""
    if not isinstance(answer, str):
        raise TypeError("expected the parsed answer")
    # Symmetric Markdown emphasis around the entire answer carries no fields.
    wrapped = re.fullmatch(r"(\*{1,2})([^*]+)\1", answer.strip())
    if wrapped:
        answer = wrapped[2]
    if _LEADING_DASH.search(unicodedata.normalize("NFKC", answer)):
        return "a possible minus sign"
    for char in unicodedata.normalize("NFC", answer):
        category = unicodedata.category(char)
        if char in _OPERATORS or category == "Sm":
            return "a logical or arithmetic sign"
        if category == "Sc" and char not in _ALLOWED_MONEY:
            return "a currency sign outside the grader's vocabulary"
        if (category.startswith("C") and char != "\t") or category.startswith("M"):
            return "an invisible or unattached mark"
        if char.isascii() or char in _ALLOWED_MONEY or char == "½":
            continue
        if category.startswith("L"):
            # A precomposed accented Latin letter keeps its base on decomposition.
            # Do not let a whole word in another script disappear without review.
            decomposed = unicodedata.normalize("NFD", char)
            if (not decomposed[0].isascii() or not decomposed[0].isalpha()
                    or any(unicodedata.category(c) != "Mn" for c in decomposed[1:])):
                return "a letter lost by ASCII normalization"
        elif category.startswith(("N", "S")):
            return "an unrecognized numeral or symbol"
    return None


def escalate(mark: dict) -> dict:
    """Only turn a proposed automatic decision into a request to read it."""
    if mark["state"] not in {"good", "stale", "wrong", "refusal"} or mark["answer"] is None:
        return mark
    reason = loss_reason(mark["answer"])
    if reason is None:
        return mark
    return dict(mark, state="read", why=reason)
