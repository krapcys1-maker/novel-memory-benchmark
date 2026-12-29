"""Development edition. Runs last, after marking.py, second_look.py and answer_guard.py.

Like the two before it, it can only send a decision to the judges. It never makes an answer good, stale, wrong or refused.
Every rule comes from a twisted answer that passed, or a right one that failed, in checks/probe_*.py or in the review of 28 December
(tests/review_cases.py, tests/review_two.py, tests/review_three.py). None comes from the result of a method.
"""
import re, unicodedata

LEAD = re.compile(r"^\W*(?:(?:it|this|that|he|she|they)(?: is|'s| are|'re|\u2019s|\u2019re)? )?(for|from|to|with|without)\b", re.I)
HERE = {"material", "materials", "supplied", "shown", "available", "here"}      # other words for the pages the reader was given
SPAN = re.compile(r"\b(second|minute|hour|day|week|month|year)s?\b")

NOT = re.compile(r"\bnot (\w+) (?:known|stated|named|given|settled|said|specified|mentioned|established|determined|clear|recorded|revealed|provided|identified|available)\b")
PLAIN = set("explicitly clearly directly specifically expressly actually yet been otherwise fully definitively ever stated currently made even anywhere definitely".split())
UN = re.compile(r"\b(?:un(?:mentioned|stated|named|given|told|recorded|revealed|disclosed|identified|explained|established|confirmed|reported|resolved)|undisclosed|unavailable|unsettled|ambiguous|withheld|omitted|missing|absent|silent|mute|nothing|none|n/a)\b")

SIGNS = set("\u2018\u2019\u201c\u201d\u2013\u2014\u2010\u2011\u2026")                   # quotes, dashes, dots: they carry no value of their own
OTHER = set("room house hotel story press name set".split())            # marking.py lets these pass beside any value

def doubtful(m, rule, ask, right, marking):
    """Reasons that do not depend on the kind of value, then those that do. None: no doubt."""
    low = " ".join(m["answer"].replace("\u2019", "'").lower().split()); plain = re.sub(r"n't\b", " not", low.replace("can't", "cannot"))
    if m["state"] in ("good", "refusal") and any(w not in PLAIN for w in NOT.findall(plain)) and marking.ABSTAIN.search(plain): return "a word between \"not\" and the rest may turn the meaning"
    if any(not c.isascii() and c not in SIGNS and unicodedata.category(c)[0] == "P" for c in low): return "a sign the program does not know"
    if m["state"] == "refusal" and any(re.search(r"\bhere\b", x) and not marking.ABSTAIN.search(x) for x in re.split(r"[.,;:!()\u2013\u2014]", plain)): return "a refusal that also says \"here\""
    if m["state"] == "wrong" and UN.search(low): return "perhaps a refusal in other words"
    if rule is None: return None
    kind, good = rule[:2]; key = right.lower()
    if m["state"] == "good":
        if kind in ("money", "number", "time") and re.search(r"(?<!\d)\.\d", low): return "a figure that begins with a point"
        if kind in ("money", "number", "time") and re.search(r"\w\s*[\u2010-\u2015\u2026]\s*\w", low): return "a dash or dots between two words, which the program drops"
        figures = lambda t: sum(w[0].isdigit() for w in marking.tokens(t, kind))
        if kind in ("money", "number", "time") and figures(low) > max(1, figures(key)): return "more figures than the answer has"
        if kind in ("money", "number", "time") and re.search(r"\d\s*[-/x]\s*\d|\b(\d+) \1\b", marking.even(low)) and not re.search(r"\d\s*[-/]\s*\d", key): return "a sum or a range"
        if kind == "money" and re.search(r"\d.*\bfor\b.*\d", marking.even(low)): return "a price for a number of things"
        if kind == "name" and re.search(r"\b(?:is|was)\s+whom?\b", low): return "a sentence that may turn who does what"
        known = set(re.findall(r"[a-z]+", " ".join((ask.lower(), key, *rule[1:]))))
        if kind != "place" and (w := (set(re.findall(r"[a-z]+", low)) & OTHER) - known): return "another kind of thing: " + " ".join(sorted(w))
        if kind in ("money", "number", "time"):
            if kind != "time" and re.search(r"\bo'?\s?clock\b|\b\d{1,2}:\d\d\b", low) or re.search(r"\d\s?s\b", low): return "another unit"
            if re.search(r"\d(?:st|nd|rd|th)\b", low) or (set(re.findall(r"[a-z]+", low)) & set(marking.ORD)) - known: return "an ordinal"
        if (w := re.search(r"\b(from|without)\b", low.replace("from now on", ""))) and w[1] not in known: return f"the word \"{w[1]}\" may turn the meaning"
    elif m["state"] in ("wrong", "stale") and kind in ("money", "number", "date"):
        have = marking.tokens(re.sub(r"\b(\d+)\.0+\b", r"\1", re.sub(r"(\.\d*?[1-9])0+\b", r"\1", re.sub(r"\b0+(?=\d)", "", re.sub(r"(?<!\d)\.(?=\d)", "0.", low)))), kind)
        for v in filter(None, good.split(";")):
            want = [w for x in v.split("&") for w in marking.tokens(x, kind)]
            if want and all(any(marking.same(w, x) for x in have) for w in want): return "the right figure is in it"
    return None

def look(m, rule, ask, right, marking):
    """m: the mark so far. right: the answer in the key. The result is m itself or m with the state "read"."""
    if m["answer"] is None or m["state"] not in ("good", "wrong", "stale", "refusal"): return m
    if doubt := doubtful(m, rule, ask, right, marking): return dict(m, state="read", why=doubt)
    if rule is None: return m
    kind, good, stale, rival, detail = rule; low = " ".join(m["answer"].replace("\u2019", "'").lower().split()); doubt = None
    if m["state"] == "refusal":                                    # "Not known, probably the attic" is an offer, not a plain refusal
        plain = re.sub(r"n't\b", " not", low.replace("can't", "cannot")); one = not re.search(r"[.,;:!()\u2013\u2014-]\s*\S", plain)
        rest = [w for w in marking.tokens(marking.ABSTAIN.sub(" ", plain), "") if w not in marking.SOURCE | HERE and not (one and w in marking.tokens(ask, ""))]
        if rest: doubt = "a refusal that says something more: " + " ".join(rest)
    elif m["state"] == "good":
        lead = LEAD.match(low)
        if lead and not right.lower().startswith(lead[1].lower() + " "): doubt = f"the word \"{lead[1].lower()}\" may turn the meaning"
        elif re.search(r"\bat first\b", low): doubt = "perhaps a former state"
    else:
        if kind == "money" and re.search(r"\d\s*p\b", low): doubt = "pence"
        elif kind == "time" and re.search(r"\b\d{3,4}\b|\d\s?h\b|\dh\d", low): doubt = "a time written in an unusual way"
        elif kind == "number" and (u := SPAN.search(low)) and (SPAN.search(ask.lower()) or re.search(r"\bhow long\b", ask.lower())) and u[1] not in " ".join((good, detail)): doubt = "another unit of time"
    return dict(m, state="read", why=doubt) if doubt else m
