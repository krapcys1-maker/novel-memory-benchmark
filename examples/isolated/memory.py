"""A memory that can run in isolated.py: Python's standard library only, and everything it knows lies in its folder.

It is started once for the whole book and then again for every question, each time with the folder as its argument. Keeps every paragraph and ranks by the rare words it shares with the question."""
import collections, json, math, re, sys
from pathlib import Path
sys.stdin.reconfigure(encoding="utf8"); sys.stdout.reconfigure(encoding="utf8")
STORE = Path(sys.argv[1]) / "paragraphs.jsonl"
words = lambda t: re.findall(r"\w+", t.lower())

def search(question):
    rows = [json.loads(l) for l in STORE.read_text(encoding="utf8").splitlines()]
    seen = collections.Counter(w for r in rows for w in set(words(r["text"]))); asked = set(words(question))
    score = lambda r: sum(math.log(len(rows) / seen[w]) for w in asked & set(words(r["text"])))
    return sorted((r for r in rows if score(r) > 0), key=score, reverse=True)[:60]

for line in sys.stdin:
    m = json.loads(line); answer = {"ok": True}
    if m["op"] == "chapter":
        with STORE.open("a", encoding="utf8") as f:
            for p in m["text"].split("\n\n"): f.write(json.dumps({"chapter": m["number"], "text": p}, ensure_ascii=False) + "\n")
    elif m["op"] == "ask": answer = {"items": search(m["question"])}
    print(json.dumps(answer, ensure_ascii=False), flush=True)
