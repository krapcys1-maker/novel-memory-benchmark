"""Before an automatic zero counts: the judges look when the zero may be a right answer in other words, or names the old value only to rule it out. Never gives a point.

1. A weekday said by its neighbour ("the day after Tuesday"), where the marking sees only Tuesday.
2. A question that is not in the book, answered with anything but a plain "not known": "It is left a mystery." is no value.
3. A figure in another unit or another form: "300 centimetres" for 3 metres, "two dozen", "250 pence".
4. "Anyone except Ava", "Ava's successor": the old value stands there, but it is not the answer.
1 and 2 were first found by the study's denial_routes.py, 3 and 4 by an outside review of this kit.
"""
import re
DAY = re.compile(r"(on )?(mon|tues|wednes|thurs|fri|satur|sun)days?\W*", re.I)
BUT = re.compile(r"\b(?:except(?:ing)?|excluding|besides|apart from|aside from|other than|(?:any|every|all|some|no)\s?(?:one|body|thing|where)? but|rather than|in place of|instead|replac\w+|succe(?:ss|ed)\w+|"
                 r"took over|taken over|takes over|inherited|previous\w*|until|till|before|after|since|used to|no more|stopped|gave up|given up|handed)\b", re.I)
UNIT = re.compile(r"\b(?:(?:milli|centi|deci|kilo)?met(?:re|er)s?|[mck]?m|inch(?:es)?|feet|foot|ft|yards?|miles?|seconds?|minutes?|mins?|hours?|hrs?|h|days?|weeks?|fortnights?|months?|years?|decades?|"
                  r"dozens?|scores?|pairs?|couples?|half|halves|quarters?|thirds?|thousands?|twice|double|times|per ?cent|pence|penny|p|cents?|shillings?|pounds?|crowns?|euros?|dollars?|quid|grams?|kilos?|kg|"
                  r"stones?|ounces?|lit(?:re|er)s?|pints?)\b|%|\d\s*/\s*\d", re.I)
PART = re.compile(r"\d[.,]\d")
HALF_DAY = re.compile(r"(?<![a-z])[ap]\.?\s?m\b\.?", re.I)
def words(text): return {w.rstrip("s") for w in re.findall(r"[a-z]+", text.lower())}

def look(mark, rule, ask, right):
    if mark["state"] not in ("stale", "wrong", "refusal") or mark["answer"] is None: return mark
    if not rule: return dict(mark, state="read", why="does this give a value, or only say that the book has none?")
    if mark["state"] == "refusal": return mark
    said, kind = mark["answer"], rule[0]
    if kind == "day" and not DAY.fullmatch(said.strip()): return dict(mark, state="read", why="which day is really meant?")
    if BUT.search(said): return dict(mark, state="read", why="is the other value the answer, or only named beside it?")
    if kind in ("number", "money", "time", "date"):
        found = [words(u) for u in UNIT.findall(re.sub(r"(?<=\d)(?=[a-z])", " ", HALF_DAY.sub(" ", said), flags=re.I))]; known = words(ask + " " + right)
        if any(not u or not u <= known for u in found) or kind == "number" and PART.search(said): return dict(mark, state="read", why="is it the right figure in another unit or form?")
    return mark
