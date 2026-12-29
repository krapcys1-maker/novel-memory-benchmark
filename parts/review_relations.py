"""Organizer only. Runs last. The right words may still say the wrong thing: who did it to whom, on or in, beside or inside.

Pass the mark so far, its rule, the unmodified question, the answer in the key and the book's list of people.
Only good -> read is possible: the judges decide. The earlier mark stays in the list of steps.
Revision of the first review_relations.py (sha256 65e6d33e...), after tests/pairs*.tsv. It does not understand English: it asks
whether an answer keeps the order and the small words of the question, and whether each place keeps the preposition of the key.
"""
import re

FAMILY = {"in": "inside", "inside": "inside", "within": "inside", "on": "on", "upon": "on", "onto": "on",
          "under": "under", "beneath": "under", "underneath": "under", "below": "under", "behind": "behind", "above": "above", "over": "above",
          "from": "from", "to": "to", "at": "at", "through": "through", "by": "by", "beside": "beside", "outside": "outside", "against": "against", "with": "with"}
BREAK = {"and", "or", "but", "is", "was", "were", "are", "been", "being", "has", "have", "of", "who", "which", "that", "as", "|"}
SMALL = {"the", "a", "an", "his", "her", "its", "our", "their", "my", "your", "own"}
OBJECTS = {"it", "them", "him"}
AUX = {"is", "are", "was", "were", "do", "does", "did"}
PART = {"floor", "shelf", "corner", "middle", "end", "wall", "hook"}              # "on the floor of the room" is in the room
SETTLED = re.compile(r"\b(?:from now on|for good|for now|at present)\b")           # they say when, not who or where


def _words(text, split=False):
    """Small words stay, possessive endings go, "lean-to" is one word. With split a sign between two parts is kept as |."""
    t = re.sub(r"'s\b|(?<=s)'(?!\w)", "", text.lower().replace("\u2019", "'")); t = re.sub(r"(?<=[a-z])-(?=[a-z])", "", t)
    return re.findall(r"[a-z]+|\|", re.sub(r"[,;:.!()\u2013\u2014]", " | ", t) if split else t)


def _same(a, b):
    return a == b or a + "s" == b or b + "s" == a or {a, b} == {"has", "have"}


def _within(small, large):
    """The words of small stand in large in the same order."""
    rest = iter(large)
    return all(any(_same(w, x) for x in rest) for w in small)


def _phrases(words):
    """(relation, words after it, relation before an "of") in their order."""
    rel, terms, before = None, [], None
    for w in (*words, "|"):
        if w in FAMILY or w in BREAK:
            if terms and (rel or before):
                yield rel, terms, before
            before = (rel, terms[-1]) if w == "of" and rel and terms else None
            rel, terms = FAMILY.get(w), []
        elif w not in SMALL:
            terms.append(w)


def _variants(patterns, head):
    """Other words the key allows in the place of head: ";" parts equal answers, "&" parts what has to be there together."""
    forms = [[_words(v) for v in group.split("&")] for group in patterns.split(";")]
    slots = {(len(row), i) for row in forms for i, words in enumerate(row) if words and words[-1] == head}
    return {head} | {words[-1] for row in forms for i, words in enumerate(row) if words and (len(row), i) in slots}


def _name(rule, answer, ask, right, people):
    names = {w for v in re.split("[;&]", rule[1]) for w in _words(v)} | set(_words(right)) - SMALL
    text = SETTLED.sub(" ", answer.lower().replace("\u2019", "'"))
    if any(re.search(rf"\b{re.escape(n)}(?:'s|(?<=s)')(?!\w)", text) for n in names) and "'s" not in right.lower().replace("\u2019", "'"):
        return "something or somebody of the right person, not the person"
    given, question = _words(text), _words(ask); others = (set(given) & set(question) & set(people.lower().split())) - names
    if "by" in given:
        return "check who acted and who received the action"
    if any(a in names and b in others for a, b in zip(given, given[1:])):
        return "check a second person immediately after the answer"
    if others and question[:1] == ["which"]:
        return "check a person repeated beside the name of another entity"
    if any(a in others and b in AUX | {"has", "have"} for a, b in zip(given, given[1:])):
        return "check what is said of the other person"
    at = [i for i, w in enumerate(given) if w in names]
    if not at:
        return None
    if any(a == "it" and b in AUX for a, b in zip(given[at[0]:], given[at[0] + 1:])):
        return "check what is said after the name"
    free = SMALL | AUX | set(_words(rule[4])) | names | {"it", "them", "him", "of", "mr", "mrs", "miss", "dr"} | {"now", "current", "currently", "regular", "regularly"}
    first = next((w for w in question[1:] if w not in SMALL | AUX), "")
    if any(w not in free and not _same(w, first) for w in given[:at[0]]):
        return "check who does what: the answer begins with another part of the sentence"
    tail = re.sub(r"\bto (?:him|her|them)\b", " ", " ".join(given[at[-1] + 1 if len(at) == at[-1] - at[0] + 1 else at[0]:])).split()
    tail = [w for w in tail if w not in ("who", "which", "that") and (w not in free or w in others)]
    if any(not any(_same(w, x) for x in question) for w in tail):
        return "check who does what: a small word that the question does not have"
    after = [w for w in question[1:] if w not in SMALL | AUX | {"if", "anyone", "any"} and w not in free]           # the verb comes first, then what is done
    if question[0] == "what" and not _within(tail, question):
        return "check who does what: the words are not in the order of the question"
    if len(after) < (2 if question[0] == "which" else 1):
        return "check who does what: the question has no verb that this program can follow" if tail else None
    if question[0] == "which" and tail and _same(tail[0], after[0]):
        tail = tail[1:]
    verb = after[1] if question[0] == "which" else after[0]
    if question[0] != "what" and tail and verb not in people.lower().split() and not _same(tail[0], verb):
        return "check who does what: somebody else stands before the verb"
    return None


def _place(rule, answer, ask, right, people):
    given, question, key = _words(SETTLED.sub(" ", answer.lower()), True), _words(ask), _words(right)
    spaced = {w.replace("-", " "): w.replace("-", "") for w in re.findall(r"[a-z]+-[a-z]+", right.lower())}
    for a, b in spaced.items():
        given = re.sub(rf"\b{a}\b", b, " ".join(given)).split()
    if [w for w in given if w != "|"] == key:
        return None
    others = (set(given) & set(question) & set(people.lower().split())) - set(key)
    content = [w for w in given if any(_same(w, x) for x in question) and w not in SMALL | AUX | set(FAMILY) | {"and", "has", "have"} | set(key) and w not in _words(rule[4])]
    if others and not _within(content, question):
        return "check the role of the person repeated with the location"
    if {"has", "have"} & set(given) and not {"has", "have"} & set(question) or any(a in ("has", "have") and b in OBJECTS for a, b in zip(given, given[1:])):
        return "check what has what"
    found = [(rel, terms) for rel, terms, _ in _phrases(key) if rel]
    if not found:                                                                   # the key names the place only
        found = [(rel, [w for w in key if w not in SMALL]) for rel in (("inside", "through", "to", "at") if question[:1] == ["which"] else ("inside",))]
    pairs = {(rel, v) for rel, terms in found for v in _variants(rule[1], terms[-1])}; anchors = {a for _, a in pairs}
    asked = {(rel, w) for rel, terms, _ in _phrases(question) if rel for w in terms}
    extra = set(question) - set(key) - set(_words(rule[1])) - set(_words(rule[4]))
    for rel, terms, before in _phrases(given):
        if before:                                                                  # "on the glass of the conservatory"
            if terms[-1] in anchors and (before[0], terms[-1]) not in pairs and before[1] not in PART | anchors:
                return "check which part of the place is meant"
            continue
        if terms[-1] in OBJECTS:
            return "check what \"" + terms[-1] + "\" stands for"
        last = terms[-1] in anchors
        hit = next((i for i, w in enumerate(terms) if (rel, w) in pairs), None) if not last or (rel, terms[-1]) in pairs else None
        if hit is not None:
            if set(terms[:hit]) & extra:
                return "check which object the additional words describe"
            continue
        if any(w in anchors for w in terms):
            return "check which location goes with each preposition"
        if any(_same(terms[-1], x) for x in extra) and (rel, terms[-1]) not in asked:
            return "check what is where: the thing asked about stands in the place of the location"
        if rel in ("above", "behind", "under", "through") and any(want == rel for want, _ in pairs):
            return "check the object of the directional phrase"
    return None


def look(mark, rule, ask, right, people):
    if mark["state"] != "good" or not rule or rule[0] not in ("place", "name"):
        return mark
    why = (_name if rule[0] == "name" else _place)(rule, mark["answer"], ask, right, people)
    return dict(mark, state="read", why=why) if why else mark
