"""The history of every fact behind a settled question: who says it, when, since when it holds, how they know. Files: facts/BOOK.json, format: docs/FACTS.md.

  python facts.py check                       every quotation stands in its book, and the history leads to the key
  python facts.py show BOOK QUESTION          the history of one question, to read
  python facts.py rules [BOOK ...]            how far simple rules come that see every statement and need no model
  python facts.py shown OUT [OUT ...]         which statements a memory run has handed over (kit folders with messages.json)
  python facts.py shown --published           the same for the published messages of the memories that hand over the words of the book
Nothing here starts a model or changes a mark.
"""
import gzip, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent; EDITIONS = ("wrong", "silent", "twin"); BOOKS = ("archive", "hotel", "press", "railway"); BEFORE, AFTER = "0000", "9999"
def load(p):
    p = Path(p); return json.loads(gzip.decompress(p.read_bytes()) if p.suffix == ".gz" else p.read_bytes())
def facts(book): return load(HERE / f"facts/{book}.json")
def same(a, b): return " ".join(str(a).lower().split()) == " ".join(str(b).lower().split())
def need(ok, why):
    if not ok: sys.exit("STOPPED: " + why)
def start(s):
    """The first day on which the value of a true statement is known to hold. A first mention without a day held before the story."""
    return s["as_of"] or (BEFORE if s["kind"] == "first" else s["said"])
def value_on(fact, day, edition="wrong"):
    """What holds on that day by the true statements: a running exception first, otherwise the value with the latest start. `until` is the last day of an exception, `exception ends` names the first day without it."""
    true = [s for s in fact["statements"] if edition in s["editions"] and s["holds"] and s["kind"] not in ("in part", "repeat")]; ends = [s["as_of"] or s["said"] for s in true if s["kind"] == "exception ends"]; best = None
    for s in true:
        if s["value"] is None or start(s) > day: continue
        if s["kind"] == "exception":
            end = min([e for e in ends if e >= start(s)], default=AFTER)
            if day <= s["until"] if s["until"] else day < end: best = (2, start(s), s["value"]) if best is None or best[:2] <= (2, start(s)) else best
        elif best is None or best[:2] <= (1, start(s)): best = (1, start(s), s["value"])
    return best and best[2]
def flat(t): return " ".join(t.split())
def text_of(prompt): return flat(prompt.split("\nMaterial", 1)[1]) if "\nMaterial" in prompt else ""
def wanted(doc, label, edition):
    """For every fact of a question: the value it needs there, and the statements that carry it, all together or any of them."""
    q = doc["questions"][label]; by = {f["id"]: f for f in doc["facts"]}
    for i in q["facts"]:
        f = by[i]; v = value_on(f, q["day"] or doc["last_day"], edition) if q["day"] or not f.get("parts") else f["now"]; yield f, v
def look(doc, label, edition, material):
    """One question: `current` every needed fact is there with the value that counts; `both` the same, and an older or mistaken value as well; `older` of some fact only another value; `none` of some fact nothing at all."""
    out = []
    for f, v in wanted(doc, label, edition):
        seen = [s for s in f["statements"] if edition in s["editions"] and s["value"] and flat(s["quote"]) in material]
        good = all(any(s["holds"] and same(s["value"], p) for s in seen) for p in f["parts"]) if f.get("parts") else any(s["holds"] and s["kind"] != "in part" and same(s["value"], v) for s in seen)
        other = any(not same(s["value"], v) and not any(same(s["value"], p) for p in f.get("parts") or []) and s["kind"] != "in part" for s in seen); out.append("both" if good and other else "current" if good else "older" if other else "none")
    return "none" if "none" in out else "older" if "older" in out else "both" if "both" in out else "current"
STATES = ("current", "both", "older", "none")
def rows(run, messages, marks=None):
    """Label and state of every question with an answer; with marks only the questions that have one."""
    doc = facts(run["book"]); edition = run["edition"].split(",")[0]
    for m in messages:
        if m["label"] in doc["questions"] and (marks is None or m["label"] in marks): yield m["label"], look(doc, m["label"], edition, text_of(m["prompt"]))
VERBATIM = ("Word search", "Search by meaning", "Word search and meaning", "AME Plain")
def shown(paths):
    print("entry\tbook\tedition\tquestions\t" + "\t".join(STATES) + "\tgood while current or both\tgood while older or none")
    if paths == ["--published"]:
        import csv, published
        state = {}
        for t in ("results/states.tsv", "results/archive-railway/states.tsv", "results/ame-plain/states.tsv"):
            with open(HERE / t, encoding="utf8", newline="") as fd: state.update({(r["entry"], r["book"], r["label"]): r["state"] for r in csv.DictReader(fd, delimiter="\t") if r["reading"] == "1" and r["entry"] in VERBATIM})
        todo = [(e, dict(book=b, edition="wrong"), load(f), {l: s for (x, y, l), s in state.items() if (x, y) == (e, b) and s != "open"}) for (e, b, n), (f, _) in sorted(published.published().items()) if e in VERBATIM and n == 1]
    else:
        todo = []
        for p in map(Path, paths):
            need((p / "run.json").exists(), f"{p} holds no finished run"); m = sorted(p.glob("readings/*/marks.json")); base = load(p / "run.json"), load(p / "messages.json")
            todo += [(f"{p.name}/{x.parent.name}", *base, {y["label"]: y["state"] for y in load(x) if y["state"] != "open"}) for x in m] or [(p.name, *base, None)]
    for name, run, messages, marks in todo:
        r = dict(rows(run, messages, marks)); c = Counter(r.values()); good = lambda *s: "" if marks is None else f"{sum(marks.get(l) == 'good' for l, x in r.items() if x in s)} of {sum(x in s for x in r.values())}"
        print(name, run["book"], run["edition"], len(r), *(c[s] for s in STATES), good("current", "both"), good("older", "none"), sep="\t")
RULES = {
 "the last that is said": lambda S: S[-1],
 "the newest information": lambda S: max(enumerate(S), key=lambda x: ((x[1]["as_of"] or x[1]["said"]), x[0]))[1],
 "the newest whose day is known": lambda S: (lambda K: max(enumerate(K), key=lambda x: (x[1]["as_of"], x[0]))[1] if K else S[-1])([s for s in S if s["as_of"]]),
 "the last whose information is not older than the chapter": lambda S: next((s for s in reversed(S) if not s["as_of"] or s["as_of"] >= s["said"][:len(s["as_of"])]), S[-1]),
 "what is said most often": lambda S: max(enumerate(S), key=lambda x: (sum(same(s["value"], x[1]["value"]) for s in S), x[0]))[1]}
def group(f, edition):
    S = [s for s in f["statements"] if edition in s["editions"] and s["value"]]; true = [s for s in S if s["holds"] and s["kind"] not in ("repeat", "in part")]
    if len({s["value"].lower() for s in S}) == 1: return "one value"
    if any(len(s["editions"]) < 3 and not s["holds"] for s in S): return "changed, outdated remark"
    if true and true[-1]["kind"] == "told late": return "changed, told late"
    return "changed or corrected"
def rules(books=BOOKS):
    """Questions about one fact at the end of the book. A rule sees all statements about the fact and takes the value of one. A month or year without a day counts from its beginning."""
    for e in EDITIONS:
        T = defaultdict(Counter)
        for b in books:
            doc = facts(b); by = {f["id"]: f for f in doc["facts"]}
            for l, q in doc["questions"].items():
                if len(q["facts"]) != 1 or q["day"]: continue
                f = by[q["facts"][0]]; S = [s for s in f["statements"] if e in s["editions"] and s["value"]]; g = group(f, e); T[g]["questions"] += 1
                for n, r in RULES.items(): T[g][n] += same(r(S)["value"], f["now"])
        print(f"\nedition {e}\n" + "\t".join(["rule", *sorted(T)])); print("\t".join(["(questions)", *(str(T[g]["questions"]) for g in sorted(T))]))
        for n in RULES: print("\t".join([n, *(str(T[g][n]) for g in sorted(T))]))
def check():
    for b in BOOKS:
        doc = facts(b); key = load(HERE / f"key/{b}.json")["questions"]; text = {e: load(HERE / f"books/{b}-{e}.json") for e in EDITIONS}; n = 0; by = {f["id"]: f for f in doc["facts"]}
        need(set(doc["questions"]) == {l for l, k in key.items() if k["answer"] != "not known"}, f"{b}: other questions than the key")
        for f in doc["facts"]:
            for e in EDITIONS: need(all(any(s["holds"] and e in s["editions"] and same(s["value"], p) for s in f["statements"]) for p in f["parts"]) if f.get("parts") else same(value_on(f, doc["last_day"], e), f["now"]), f"{b} {f['id']} {e}: the history leads to {value_on(f, doc['last_day'], e)}, not to {f['now']}")
            for s in f["statements"]:
                need(s["holds"] == (s["kind"] not in ("outdated", "mistaken")) or s["kind"] == "plan", f"{b} {f['id']} chapter {s['chapter']}: {s['kind']} and holds = {s['holds']}")
                for e in EDITIONS:
                    p = text[e][s["chapter"] - 1]["text"].split("\n\n"); there = len(p) >= s["paragraph"] and s["quote"] in p[s["paragraph"] - 1]; need(there == (e in s["editions"]), f"{b} {f['id']} chapter {s['chapter']} {e}: the quotation {'is missing' if e in s['editions'] else 'stands there too'}"); n += there
                    need(e not in s["editions"] or not s["as_of_words"] or s["as_of_words"] in text[e][(s["as_of_chapter"] or s["chapter"]) - 1]["text"], f"{b} {f['id']}: the words for the day are missing")
        for l, q in doc["questions"].items():
            need(q["answer"] == key[l]["answer"] and q["facts"] and all(i in by for i in q["facts"]), f"{b} {l}: does not fit the key"); f = by[q["facts"][-1]]
            for e in EDITIONS: v = value_on(f, q["day"], e) if q["day"] else f["now"]; need(q.get("list") or same(v, q["answer"]), f"{b} {l} {e}: the history gives {v}, the key {q['answer']}")
        print(f"{b}: {len(doc['facts'])} facts, {sum(len(f['statements']) for f in doc['facts'])} statements, {n} quotations found in the three editions, {len(doc['questions'])} keys reached")
def show(book, label):
    doc = facts(book); q = doc["questions"][label]; print(f"{book} {label}: {next(x['ask'] for x in load(HERE / f'books/{book}-questions.json') if x['label'] == label)}\nanswer: {q['answer']}" + (f"   asked for {q['day']}" if q["day"] else ""))
    for f in doc["facts"]:
        if f["id"] not in q["facts"]: continue
        print(f"\n{f['id']} {f['ask']}   now: {f['now']}" + (f"\n   {f['note']}" if f["note"] else ""))
        for s in f["statements"]: print(f"  chapter {s['chapter']}, {s['said']}{'' if len(s['editions']) == 3 else ', only in ' + ' and '.join(s['editions'])}: {s['value']}  [{s['kind']}{'' if s['holds'] else ', does not hold'}]\n      {s['speaker']}: {s['basis']}. Information of {s['as_of'] or 'no day told'} ({s['as_of_known']})\n      \"{s['quote']}\"")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); a = sys.argv[1:]
    if a == ["check"]: check()
    elif a[:1] == ["rules"] and set(a[1:]) <= set(BOOKS): rules(a[1:] or BOOKS)
    elif len(a) == 3 and a[0] == "show" and a[1] in BOOKS and a[2] in facts(a[1])["questions"]: show(*a[1:])
    elif len(a) > 1 and a[0] == "shown": shown(a[1:])
    else: sys.exit(__doc__)
