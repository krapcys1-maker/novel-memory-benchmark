"""How much does a result depend on the build? Made only from a file of marks, like the tables of rank.py.

  python builds.py results/five-books-four-builds.tsv [ENTRY ...]

A build is one store that a memory has written from a book. A reading is one set of answers. For Mem0, Hindsight and the notes every reading here has a build of its own. The searches
keep the text itself, so their two readings are two sets of answers from the same material.

First every reading is printed with its score. The books were built one by one: reading 1 of one book has nothing in common with reading 1 of another but its number.
Then comes, for each pair of entries, the difference of the means over the books, in percentage points, with the middle 95 of 100 results when
  * the questions of each book are drawn again 10,000 times, the same draw for all entries,
  * and besides them the readings of each entry in each book.
"includes zero" means: these questions and builds do not show which of the two is better. Four builds are few, so the second range is rough, and more so at its ends.
"""
import random, sys
from math import fsum      # sum() adds fractions another way from Python 3.12 on, which can move a rounded number
from rank import APART, load
DRAWS, SEED = 10000, 20261230


def table(rows):
    """entry -> book -> reading -> label -> right or not, settled questions only"""
    out = {}
    for r in rows:
        if r["kind"] not in APART: out.setdefault(r["entry"], {}).setdefault(r["book"], {}).setdefault(r["reading"], {})[r["label"]] = r["state"] == "good"
    return out


def ranges(marks, entries, again):
    """(entry, entry) -> difference, lower end, upper end, in percentage points"""
    books = sorted(marks[entries[0]]); assert all(sorted(marks[e]) == books for e in entries), "not the same books for every entry"
    rnd = random.Random(SEED); own = {(e, b): random.Random(f"{SEED} {e} {b}") for e in entries for b in books}      # so a pair keeps its range whatever other entries are named
    labels = {b: sorted({l for e in entries for r in marks[e][b].values() for l in r}) for b in books}
    row = {e: {b: [[int(r[l]) for l in labels[b]] for _, r in sorted(marks[e][b].items())] for b in books} for e in entries}; pairs = [(e, f) for i, e in enumerate(entries) for f in entries[i + 1:]]; drawn = {p: [] for p in pairs}
    mean = {e: 100 * fsum(sum(map(sum, row[e][b])) / (len(row[e][b]) * len(labels[b])) for b in books) / len(books) for e in entries}
    for _ in range(DRAWS):
        m = dict.fromkeys(entries, 0)
        for b in books:
            n = len(labels[b]); q = rnd.choices(range(n), k=n)
            for e in entries:
                r = row[e][b]; r = own[e, b].choices(r, k=len(r)) if again else r; m[e] += 100 * sum(sum(x[i] for i in q) for x in r) / (len(r) * n * len(books))
        for e, f in pairs: drawn[e, f].append(m[e] - m[f])
    cut = int(.025 * DRAWS); out = {}
    for (e, f), d in drawn.items(): d.sort(); out[e, f] = mean[e] - mean[f], d[cut], d[-cut - 1]
    return out


def main(path, *only):
    marks = {e: m for e, m in table(load(path)).items() if not e.startswith("(") and (not only or e in only)}; missing = set(only) - set(marks)
    if missing or not marks: sys.exit("STOPPED: not in this file: " + ", ".join(sorted(missing) or ["any memory"]))
    books = sorted(next(iter(marks.values()))); score = {}
    if any(sorted(m) != books or len({tuple(sorted(x)) for x in m.values()}) > 1 for m in marks.values()): sys.exit("STOPPED: every entry needs the same books, and the same readings in each of them")
    size = {b: len(next(iter(next(iter(marks.values()))[b].values()))) for b in books}; print("| Memory | reading | mean of the books | " + " | ".join(f"{b}, of {size[b]}" for b in books) + " |\n|---|---:|---:|" + "---:|" * len(books))
    for e, m in marks.items():
        for r in sorted(m[books[0]], key=lambda x: (len(x), x)):
            g = [sum(m[b][r].values()) for b in books]; score.setdefault(e, []).append(100 * fsum(a / size[b] for a, b in zip(g, books)) / len(books)); print(f"| {e} | {r} | {score[e][-1]:.1f} % | " + " | ".join(map(str, g)) + " |")
    entries = sorted(score, key=lambda e: -fsum(score[e]) / len(score[e])); one, two = ranges(marks, entries, False), ranges(marks, entries, True); f = lambda x: f"{x[0]:+.1f}, {x[1]:+.1f} to {x[2]:+.1f}"
    print("\n| Pair | questions drawn again | questions and builds drawn again | |\n|---|---:|---:|---|")
    for p in one: print(f"| {p[0]} and {p[1]} | {f(one[p])} | {f(two[p])} | {'includes zero' if round(two[p][1], 1) <= 0 <= round(two[p][2], 1) else 'does not include zero'} |")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(*sys.argv[1:])
