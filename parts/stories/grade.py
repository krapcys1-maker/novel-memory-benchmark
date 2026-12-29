"""Historical pattern format for short answers, separate from run.py.

In kit 1.2.0 patterns can nominate a value for review. Automatic credit
additionally requires a complete literal match in the declared order.
For example, "2 9 6" accepts those three digits in order with spaces.
A spelling change, sign or extra field can require human review. For exact
replay of the previous pattern grader, use the earlier kit.

    python -m stories.grade rules.json answers.json

`rules.json` holds for every question its kind and two lists of patterns, `right` and `old`
(a former state). In a pattern every word must occur in the answer, `a|b` means either,
`!a` that it must not occur and `a+b` that the words stand next to each other in this order. Figures and figures in words are the same: "twenty past
seven", "7.20 p.m." and "7:20"; "two and a half"; "thirty-eight".

An answer is `right`, `old`, `none` (says that it is not known), `other`, or `mixed`: it fits
more than one of these, or it fits but denies or hedges ("not", "no longer", "or"). Mixed
answers are not right and are printed, for a person to read.
A question with no `right` pattern is open: right is to say that it is not known.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

UNITS = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * n for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
ORDINALS = {w: n for n, w in enumerate("first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split(), 1)}
TOLD = "known|stated|named|given|settled|said|specified|mentioned|established|determined|clear|recorded|revealed"
ABSTAIN = re.compile(rf"\b(?:not (?:\w+ )?(?:{TOLD})|never (?:{TOLD}|says?|tells?)|unknown|unclear|undetermined|unspecified|no (?:information|mention|answer)|(?:nobody|no one) knows|(?:does|do|did) not (?:say|know|tell)|can ?not (?:say|tell|be (?:{TOLD})))\b")
HEDGE = re.compile(r"\b(?:not|no longer|or|formerly|previously)\b")


def plain(text):
    """Lower case, no marks, figures for words."""
    t = unicodedata.normalize("NFKD", text.replace("½", " and a half").replace("’", "'")).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"\bcan't\b", "cannot", t)
    t = re.sub(r"n't\b", " not", t)
    t = re.sub(r"'s\b", "", t)
    t = re.sub(r"(\d+)(?:st|nd|rd|th)\b", r"\1", t)
    t = re.sub(r"\b(" + "|".join(TENS) + r")(?:[- ](" + "|".join(list(UNITS)[1:10]) + r"))?\b", lambda m: str(TENS[m[1]] + (UNITS[m[2]] if m[2] else 0)), t)
    t = re.sub(r"\b(" + "|".join(sorted({**UNITS, **ORDINALS}, key=len, reverse=True)) + r")\b", lambda m: str({**UNITS, **ORDINALS}[m[1]]), t)
    t = re.sub(r"\b(?:a|(\d+)) hundred(?: and)?(?: (\d+))?\b", lambda m: str(100 * int(m[1] or 1) + int(m[2] or 0)), t)
    t = re.sub(r"\b(\d+)(?: and a half\b| 1/2\b| ?h ?30\b)", r"\1.5", t)
    t = re.sub(r"(?<![\d,])(\d+),(\d)(?![\d,])", r"\1.\2", t)
    t = re.sub(r"\bhalf (?:past )?(\d+)\b", r"\1:30", t)
    t = re.sub(r"\b(\d+) past (\d+)\b", lambda m: f"{m[2]}:{int(m[1]):02d}", t)
    t = re.sub(r"\b(\d{1,2})[.:](\d\d)(?=\D|$)", lambda m: str((int(m[1]) - 1) % 12 + 1) + ("" if m[2] == "00" else ":" + m[2]), t)
    return t


def words(text):
    return re.findall(r"\d+(?::\d\d|\.\d+)?|[a-z]+", plain(text))


def fits(pattern, have):
    line = " " + " ".join(have) + " "
    has = lambda x: " " + x.replace("+", " ") + " " in line
    return all(not has(p[1:]) if p[0] == "!" else any(map(has, p.split("|"))) for p in pattern.lower().split())


def whole(pattern, answer):
    """Match complete ordered alternatives without discarding signs or qualifiers."""
    groups = []
    for token in pattern.casefold().split():
        if token.startswith("!"):
            continue  # fits() already checked this exclusion
        options = [re.escape(option).replace(r"\+", " ") for option in token.split("|")]
        groups.append("(?:" + "|".join(options) + ")")
    return bool(groups) and re.fullmatch(" ".join(groups), answer) is not None


def mark(rule, answer):
    have, found = words(answer), []
    if any(fits(p, have) for p in rule["right"]):
        found.append("right")
    if any(fits(p, have) for p in rule.get("old", ())):
        found.append("old")
    if ABSTAIN.search(plain(answer)):
        found.append("none")
    literal = " ".join(answer.casefold().split()).removesuffix(".")
    if not rule["right"]:
        if found == ["none"] and literal in {"not known", "unknown"}:
            return "right"
        return "mixed" if "none" in found else "old" if found else "other"
    if found == ["right"]:
        if HEDGE.search(plain(answer)) or not any(
            fits(p, have) and whole(p, literal) for p in rule["right"]
        ):
            return "mixed"
    return "other" if not found else found[0] if len(found) == 1 else "mixed"


def grade(rules, answers):
    missing = sorted(set(rules) - set(answers))
    if missing:
        raise SystemExit(f"no answer for: {' '.join(missing)}")
    return {q: mark(rules[q], answers[q]) for q in rules}


def main(rules_file, answers_file):
    rules, answers = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (rules_file, answers_file))
    marks = grade(rules, answers)
    for kind in dict.fromkeys(r["kind"] for r in rules.values()):
        some = [marks[q] for q, r in rules.items() if r["kind"] == kind]
        print(f"{kind}: {some.count('right')} of {len(some)} right;", ", ".join(f"{m} {some.count(m)}" for m in ("old", "none", "other", "mixed")))
    for q, m in marks.items():
        if m == "mixed":
            print("read by hand:", q, "|", answers[q])


if __name__ == "__main__":
    main(*sys.argv[1:])
