"""Number one question explicitly without affecting the historical reader protocols."""
from __future__ import annotations

import re
import unicodedata

from . import forms as f, reader

SEPARATOR = "\n\nMaterial\n\n"
PREDICTION_SYSTEM = (
    "You play a guessing game about fiction. Invent one plausible missing detail "
    "based on the question alone. No story text is needed."
)
PREDICTION = (
    "The story is deliberately hidden. Predict the single answer most likely to appear "
    "in it, using only the wording here. Even with no evidence, make one concrete best "
    "guess. Give just the candidate answer, with no explanation."
)
_LITERAL = re.compile(r"\b(?:ID|Q(?:NN|XX|[0-9]+))\s*[:：]", re.I)
_CONFLICT = re.compile(
    r"\b(?:not known|unknown|abstain|refuse|provided evidence|supplied (?:text|material)|"
    r"(?:(?:do not|don['’]t|never|cannot|must not) (?:\w+ )?(?:guess|invent)))\b", re.I
)


def _line(value):
    clean = f.text(value, public=True, line=True)
    if _LITERAL.search(unicodedata.normalize("NFKC", value)):
        raise ValueError("ambiguous response template")
    return clean


def _message(question, system, directions, view):
    f.fields(question, "label ask")
    label = question["label"]
    if not isinstance(label, str) or not reader.LABEL.fullmatch(label):
        raise ValueError("invalid requested ID")
    ask = _line(question["ask"])
    prompt = (f"{_line(directions)} Return exactly one line starting with {label} "
              f"followed by a colon, a space and your answer.\n\n{label}: {ask}")
    if view is not None:
        prompt += SEPARATOR + view
    body = dict(system=_line(system), prompt=prompt)
    return dict(label=label, request=f.fingerprint(body), **body)


def prediction(question, *, frame):
    """Use only the descriptive frame from a trusted source. Never pass a reader view."""
    _line(frame)
    if _CONFLICT.search(unicodedata.normalize("NFKC", frame)):
        raise ValueError("conflicting prediction instructions")
    return _message(question, PREDICTION_SYSTEM, f"{frame} {PREDICTION}", None)


def evidence(question, *, system, directions, view, count):
    """The organizer supplies the existing evidence directions minus the format clause."""
    f.text(view)          # a note may hold "C15" or "SECRET"; those marks matter only to the authors of the books
    reader.check_view(view, count)
    return _message(question, system, directions, view)


def check(original, message, *, question, retained, removed, view, size):
    """Replay the old and new messages using the organizer's frozen clauses.

    Pass the entire retired suffix, including the old guessing instruction if
    applicable. No token counter is needed when the evidence is absent.
    """
    f.fields(original, "label request system prompt")
    f.text(removed, line=True, public=True)
    label = question["label"]
    expected = f"{retained} {removed}\n\n{label}: {question['ask']}"
    if view is None:
        new = prediction(question, frame=retained)
    else:
        new = evidence(question, system=original["system"], directions=retained, view=view, count=size)
        expected += SEPARATOR + view
    if (original["label"] != label or original["prompt"] != expected or
            original["request"] != f.fingerprint(dict(system=original["system"], prompt=expected))):
        raise ValueError("different source request")
    if original["request"] == message.get("request"):
        raise ValueError("unchanged prompt")
    if message != new:
        raise ValueError("different repaired request")
    return 0 if view is None else reader.check_view(view, size)
