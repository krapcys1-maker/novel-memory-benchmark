"""Two memories side by side, question by question. Made only from a file of marks.

  python pairs.py results/six-books-with-ame.tsv "Hindsight" "Mem0"

For every book and kind of question: how many questions only the first has right, how many only the second, averaged over all pairs of their readings. Two readings of one memory differ too
(another build, or another reading of the same text). So for pairs of readings inside each memory it is printed on how many questions the two differ, in both directions. Compare that with the sum of the two
columns `Only`: where the sum is no larger, the two memories differ no more than two readings of one. `always against never` counts the questions that one memory has right in every reading and the other in none; these are named and can be looked up in answers.tsv.
"""
import sys
from collections import defaultdict
from itertools import combinations
from math import fsum
from rank import APART, load

def marks(rows, entry):
    """book -> label -> [right or not, one for every reading]; and the kinds"""
    out, kind = defaultdict(lambda: defaultdict(dict)), {}
    for r in rows:
        if r["entry"] == entry and r["kind"] not in APART: out[r["book"]][r["label"]][r["reading"]] = r["state"] == "good"; kind[r["book"], r["label"]] = r["kind"]
    return {b: {l: [v[k] for k in sorted(v)] for l, v in x.items()} for b, x in out.items()}, kind
def between(a, b): return fsum(x and not y for x in a for y in b) / (len(a) * len(b)), fsum(y and not x for x in a for y in b) / (len(a) * len(b))
def inside(a): p = list(combinations(a, 2)); return fsum(x != y for x, y in p) / len(p) if p else None
def compare(rows, one, two):
    A, kind = marks(rows, one); B, _ = marks(rows, two); books = sorted(set(A) & set(B))
    for b in books: assert set(A[b]) == set(B[b]), f"{b}: other questions"
    def line(name, qs):
        g = [between(A[b][l], B[b][l]) for b, l in qs]; i = [[inside(X[b][l]) for b, l in qs] for X in (A, B)]
        return dict(name=name, questions=len(qs), first=fsum(x for x, _ in g), second=fsum(y for _, y in g), inside_first=None if None in i[0] else fsum(i[0]), inside_second=None if None in i[1] else fsum(i[1]), always=[(b, l) for b, l in qs if all(A[b][l]) and not any(B[b][l])], never=[(b, l) for b, l in qs if all(B[b][l]) and not any(A[b][l])])
    every = [(b, l) for b in books for l in sorted(A[b])]; out = [line("all", every)] + [line(b, [q for q in every if q[0] == b]) for b in books]
    return out + [line(f"{b}: {k}", [q for q in every if q[0] == b and kind[q] == k]) for b in books for k in sorted({kind[q] for q in every if q[0] == b})]
def main(path, one, two):
    rows = load(path); names = {r["entry"] for r in rows}
    for e in (one, two): e in names or sys.exit(f"STOPPED: no entry {e!r}; there are: {', '.join(sorted(names))}")
    one != two or sys.exit("STOPPED: two different entries, please"); f = lambda x: "-" if x is None else f"{x:.1f}"
    print(f"| | Questions | Only {one} | Only {two} | Two readings of {one} differ | Two readings of {two} differ | {one} always, {two} never | {two} always, {one} never |\n|---|---:|---:|---:|---:|---:|---:|---:|"); T = compare(rows, one, two)
    for r in T: print(f"| {r['name']} | {r['questions']} | {f(r['first'])} | {f(r['second'])} | {f(r['inside_first'])} | {f(r['inside_second'])} | {len(r['always'])} | {len(r['never'])} |")
    for who, k in ((one, "always"), (two, "never")): print(f"\n{who} always, the other never: " + (", ".join(f"{b} {l}" for b, l in T[0][k]) or "none"))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); len(sys.argv) == 4 or sys.exit(__doc__); main(*sys.argv[1:])
