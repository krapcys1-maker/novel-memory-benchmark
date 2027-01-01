"""The table of memories, made only from a file of marks, so that everybody can make it again.

  python rank.py add   STATES.tsv "ENTRY" OUT/NAME [OUT/NAME ...]      adds marked readings of one entry (one book each; the same number in every book)
  python rank.py table STATES.tsv [BOOK ...]                             prints the table, of these books only if any are named
  python rank.py kinds STATES.tsv [BOOK ...]                             prints for each book how many of every kind of question each entry has right (mean of its readings)

STATES.tsv has one line per entry, book, reading and question. New tables include the kit digest from run.json. Older tables can still be displayed. Use the original kit to extend one. `add` takes only readings that `judge.py settle` has finished.
Place = 1 + how many entries are clearly better. Clearly better means: the questions of each book are drawn again 10,000 times, and at least 97.5 of 100 draws must give the same sign for the difference of the mean over the books.
Two entries with different places need not differ clearly from each other; the last line of the output names every clear difference. Questions about one book share people and events, so the ranges may be too narrow; they do not cover other books, other builds of a memory or another reader. Entries whose name starts with "(" are limits, not competitors, and get no place."""
import collections, csv, random, re, sys
from math import fsum      # sum() adds fractions another way from Python 3.12 on, which can move a rounded number
from pathlib import Path
HEAD = ["entry", "book", "edition", "reading", "answers", "label", "kind", "state"]; STATES = {"good", "stale", "wrong", "refusal", "unreadable"}; APART = ("not in the book", "kept apart (disputed)"); SIZE = {"hotel": 52, "press": 62, "baths": 62, "archive": 75, "railway": 75}      # questions of each book
VERSIONED = HEAD + ["kit"]


def load(path):
    """Reads the file and stops at everything that would make a comparison unfair."""
    with open(path, encoding="utf8", newline="") as fd:
        reader = csv.DictReader(fd, delimiter="\t")
        header = reader.fieldnames
        rows = list(reader)
    def need(ok, text): ok or sys.exit("STOPPED: " + text)
    need(header in (HEAD, VERSIONED) and rows and all(list(r) == header and None not in r.values() for r in rows),
         f"{path}: expected " + ", ".join(HEAD) + " and optionally kit")
    if header == VERSIONED:
        kits = {r["kit"] for r in rows}
        need(len(kits) == 1, "readings from different kits cannot share a table")
        need(re.fullmatch(r"[a-f0-9]{64}", rows[0]["kit"]), "invalid kit digest")
    need(all(r["state"] in STATES for r in rows), "a state that does not exist")
    need(len({r["edition"] for r in rows}) == 1, "readings of different editions cannot stand in one table"); seen = collections.Counter((r["entry"], r["book"], r["reading"], r["label"]) for r in rows); need(max(seen.values()) == 1, f"twice: {seen.most_common(1)[0][0]}")
    asked, kinds, files = {}, {}, collections.defaultdict(set)
    for r in rows: asked.setdefault((r["book"], r["entry"], r["reading"]), set()).add(r["label"]); need(kinds.setdefault((r["book"], r["label"]), r["kind"]) == r["kind"], f"{r['book']} {r['label']} has two kinds"); files[r["answers"]].add((r["entry"], r["book"], r["reading"]))
    for (b, e, n), l in asked.items(): need(l == {x for y, x in kinds if y == b}, f"{e}, {b}, reading {n}: not every question")
    for (b, e, n), l in asked.items(): need(len(l) == SIZE.get(b, len(l)), f"{e}, {b}, reading {n}: {len(l)} of {SIZE.get(b)} questions")
    times = collections.defaultdict(lambda: collections.defaultdict(set)); [times[e][b].add(n) for b, e, n in asked]; need(all(len(set(map(len, v.values()))) == 1 for v in times.values()), "an entry has more readings of one book than of another"); need(len({(r["entry"], r["book"], r["reading"], r["answers"]) for r in rows}) == len(asked), "one reading made of two files of answers")
    need(all(len(v) == 1 for v in files.values()), "one reading is counted twice: " + str(next((sorted(v) for v in files.values() if len(v) > 1), ""))); return rows

def add(path, entry, readings):
    import run; run.need(entry.strip() and not any(c in entry for c in "\t\n|"), "a simple name for the entry"); rows = load(path) if Path(path).exists() else []; run.need(all(r["entry"] != entry for r in rows), f"{entry} is there already"); n = collections.Counter()
    kit = run.check()
    if rows:
        run.need("kit" in rows[0], "the table has no kit digest. Start a new table or use the original release")
        run.need(rows[0]["kit"] == kit, "the table belongs to another kit")
    for r in readings:
        base, name = Path(r).parent, Path(r).name
        base = base.parent if base.name == "readings" else base
        receipt, _, place = run.opened(base, name)
        run.need(receipt["kit"] == kit, "the kit changed while adding readings")
        book = receipt["book"]
        edition = receipt["edition"].split(",")[0]
        edition = edition if edition in run.EDITIONS else "wrong"
        marks = run.get(place / "marks.json")
        n[book] += 1
        left = [m["label"] for m in marks if m["state"] == "read"]
        run.need(not left, f"{r}: {len(left)} answers are not decided")
        sha = lambda f: run.sha((place / f).read_bytes())
        judged = run.get(place / "judged.json") if (place / "judged.json").exists() else {}
        run.need(judged and judged.get("answers") == sha("answers.jsonl") and judged["decisions"] == sha("decisions.tsv") and judged.get("marks") == sha("marks.json"), f"{r}: judge.py settle has not finished this reading, or something was changed afterwards (run settle also when nothing is open; then it needs no judges)")
        rows += [dict(entry=entry, book=book, edition=edition, reading=str(n[book]), answers=run.sha(f"{base.resolve().name}/{name} {sha('answers.jsonl')}".encode())[:16], label=m["label"], kind=m["kind"], state=m["state"], kit=kit) for m in marks]
    run.need(len(set(n.values())) == 1, f"not the same number of readings in every book: {dict(n)}")
    new = Path(str(path) + ".new")
    with open(new, "w", encoding="utf8", newline="") as fd: w = csv.DictWriter(fd, VERSIONED, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows)
    try: load(new); new.replace(path)                                              # the old table stays if the new one is not fair
    finally: new.unlink(missing_ok=True)

def table(path, only=(), draws=10000):
    rows = load(path); none = set(only) - {r["book"] for r in rows}; rows = [r for r in rows if not only or r["book"] in only]
    if none: sys.exit(f"STOPPED: no readings of {', '.join(sorted(none))}")
    entries = list(dict.fromkeys(r["entry"] for r in rows)); books = sorted({r["book"] for r in rows}); good = collections.defaultdict(list); kind = {}
    for r in rows: good[r["entry"], r["book"], r["label"]].append(r["state"] == "good"); kind[r["book"], r["label"]] = r["kind"]
    def labels(book, want): return sorted(l for (b, l), k in kind.items() if b == book and want(k))
    def share(e, b, ls): return fsum(sum(good[e, b, l]) / len(good[e, b, l]) for l in ls)
    settled = {b: labels(b, lambda k: k not in APART) for b in books}; whole = [e for e in entries if all((e, b, l) in good for b in books for l in settled[b])]; missing = [e for e in entries if e not in whole]
    mean = {e: fsum(share(e, b, settled[b]) / len(settled[b]) for b in books) / len(books) for e in whole}; running = [e for e in whole if not e.startswith("(")]; rnd = random.Random(20261229); wins = collections.Counter()
    value = {(e, b): [sum(good[e, b, l]) / len(good[e, b, l]) for l in settled[b]] for e in running for b in books}; spread = collections.defaultdict(list)
    for _ in range(draws):
        pick = {b: rnd.choices(range(len(settled[b])), k=len(settled[b])) for b in books}; score = {e: fsum(fsum(value[e, b][i] for i in pick[b]) / len(pick[b]) for b in books) / len(books) for e in running}
        for e in running: spread[e].append(score[e])
        for e in running:
            for f in running: wins[e, f] += score[e] > score[f] + 1e-12
    better = {(e, f): wins[e, f] >= .975 * draws for e in running for f in running}; place = {e: 1 + sum(better[f, e] for f in running) for e in running}
    groups = [("late remark", lambda k: "late remark" in k), ("one name", lambda k: k.endswith(", 1 name")), ("two names", lambda k: k.endswith(", 2 names")), ("not in the book", lambda k: k == "not in the book")]; groups = [g for g in groups if any(labels(b, g[1]) for b in books)]
    print("| Place | Memory | Right, mean of the books | 95 of 100 | " + " | ".join(f"{b}, of {len(settled[b])}" for b in books) + " | " + " | ".join(f"{n}, of {sum(len(labels(b, w)) for b in books)}" for n, w in groups) + " |"); print("|---:|---|---:|---:|" + "---:|" * (len(books) + len(groups)))
    f1 = lambda x: f"{x:.1f}".removesuffix(".0")
    for e in sorted(whole, key=lambda e: -mean[e]):
        s = sorted(spread[e]); print(f"| {place.get(e, '')} | {e} | {100 * mean[e]:.0f} % | " + (f"{100 * s[int(.025 * draws)]:.0f} to {100 * s[int(.975 * draws) - 1]:.0f}" if s else "") + " | " + " | ".join(f1(share(e, b, settled[b])) for b in books) + " | " + " | ".join(f1(fsum(share(e, b, labels(b, w)) for b in books)) for _, w in groups) + " |")
    for e in missing: print(f"\n{e}: not in every book, therefore without a place; name the books it has: rank.py table {path} " + " ".join(b for b in books if (e, b, settled[b][0]) in good))
    print("\nClearly better: " + ("; ".join(f"{e} than {', '.join(f for f in running if better[e, f])}" for e in running if any(better[e, f] for f in running)) or "none"))

def kinds(path, only=()):
    rows = load(path)
    none = set(only) - {r["book"] for r in rows}
    if none: sys.exit(f"STOPPED: no readings of {', '.join(sorted(none))}")
    for book in sorted({r["book"] for r in rows if not only or r["book"] in only}):
        mine = [r for r in rows if r["book"] == book]
        entries = list(dict.fromkeys(r["entry"] for r in mine))
        readings = {e: len({r["reading"] for r in mine if r["entry"] == e}) for e in entries}
        labels = {r["label"]: r["kind"] for r in mine}
        size = collections.Counter(labels.values())
        good = collections.Counter((r["kind"], r["entry"]) for r in mine if r["state"] == "good")
        print(f"\n**{book}**\n\n| Kind | Questions | " + " | ".join(entries) + " |\n|---|---:|" + "---:|" * len(entries))
        for kind in sorted(size, key=lambda k: (k in APART, k)):
            print(f"| {kind} | {size[kind]} | " + " | ".join(f"{good[kind, e] / readings[e]:.1f}".removesuffix(".0") for e in entries) + " |")


if __name__ == "__main__":
    a = sys.argv[1:]; sys.stdout.reconfigure(encoding="utf8")
    if a[:1] == ["add"] and len(a) > 3: add(a[1], a[2], a[3:])
    elif a[:1] == ["table"] and len(a) > 1: table(a[1], a[2:])
    elif a[:1] == ["kinds"] and len(a) > 1: kinds(a[1], a[2:])
    else: sys.exit(__doc__)
