"""After marking.py. It never makes an answer good or wrong; it only sends a doubtful decision to the judges."""
import re
NUMBERS = ("number", "money", "time", "date")
OPEN = re.compile(r"\b(?:open|omits?|omitted|silent|missing|absent|undisclosed|unresolved|undecided|unsaid|unanswered|leaves?|left out|fails? to|lacks?|there is no|gives no|hard to|impossible|unable|determined?|tell|evidence|guess|sure|certain|idea|clue|blank|unanswerable|undefined|n/a|insufficient|information|detail)\b")
ODD = re.compile(r"\b(?:quarter|minutes?|to|dozen|score|couple|pence|p|pound|quid|double|twice|thousand|less|more|over|under|least|most)\b|\d,\d|\d-\d|\b(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-?(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth)\b|\b(?:twentieth|thirtieth)\b|(?:th|st|nd|rd)\b")

def look(m, rule, ask, tokens):
    """m is what marking.mark returned. The result is m itself or m with the state "read"."""
    if m["answer"] is None or m["state"] not in ("good", "wrong", "stale", "refusal"): return m
    low = m["answer"].lower(); doubt = None; have = [w for w in tokens(m["answer"], rule[0] if rule else "") if w not in ("mr", "mrs", "miss", "ms", "dr")]
    if re.search(r"[<>=~\u2248\u2260\u2264\u2265\u00b1+%]", low): doubt = "a sign of comparison"
    elif re.search(r"\bnot not\b|\b(?:isn't|not|never) un(?:known|clear|stated)|\bnot true\b|\bfalse\b", low): doubt = "a double denial"
    elif rule is None and m["state"] == "wrong" and OPEN.search(low): doubt = "perhaps a refusal in other words"
    elif rule and m["state"] in ("wrong", "stale") and rule[0] in NUMBERS and (ODD.search(low) or sum(w[0].isdigit() for w in have) != 1): doubt = "a figure written in an unusual way"
    elif rule and m["state"] == "good" and rule[0] in NUMBERS and re.search(r"\b(?:quarter|minutes?|to|less|more|over|under|least|most)\b|\d,\d", low): doubt = "a figure written in an unusual way"
    elif rule and m["state"] == "good" and re.match(r"\W*who\b", ask.lower()) and have and not any(have[0] in p.split() or have[0] + "s" in p.split() for p in re.split("[;&]", rule[1])): doubt = "who does what to whom"
    return dict(m, state="read", why=doubt) if doubt else m
