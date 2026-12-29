"""Search over the unchanged text, no language model.

  python engines/search.py meaning     by likeness of meaning (embeddings, BAAI/bge-small-en-v1.5 on the processor)
  python engines/search.py both        word search and likeness of meaning, joined by reciprocal rank (constant 60)

Pieces are whole paragraphs, together at least 200 words. EMBEDDER=FOLDER takes the model from a folder instead of the network. Needs: pip install sentence-transformers"""
import collections, math, os, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "parts")]
import _shared
from stories.display import _terms
how = sys.argv[1] if len(sys.argv) == 2 else ""
if how not in ("meaning", "both"): sys.exit(__doc__)
import torch; torch.set_num_threads(2)
from sentence_transformers import SentenceTransformer
model = SentenceTransformer(os.environ.get("EMBEDDER", "BAAI/bge-small-en-v1.5"), device="cpu"); pieces = []; made = {}

def add(number, date, text):
    cur = []; ps = text.split("\n\n")
    for i, p in enumerate(ps):
        cur.append(p)
        if sum(len(x.split()) for x in cur) >= 200 or i == len(ps) - 1: pieces.append((number, "\n\n".join(cur))); cur = []

def finish():
    T = [collections.Counter(_terms(t)) for _, t in pieces]
    made.update(E=model.encode([t for _, t in pieces], normalize_embeddings=True, batch_size=16), T=T, L=[sum(t.values()) for t in T], DF=collections.Counter(w for t in T for w in t))

def ask(question):
    like = [float(x) for x in made["E"] @ model.encode("Represent this sentence for searching relevant passages: " + question, normalize_embeddings=True)]; scores = [like]
    if how == "both":
        T, L, DF = made["T"], made["L"], made["DF"]; mean = sum(L) / len(L)
        scores.append([sum(math.log(1 + (len(T) - DF[w] + .5) / (DF[w] + .5)) * t[w] * 2.2 / (t[w] + 1.2 * (.25 + .75 * l / mean)) for w in sorted(set(_terms(question))) if t[w]) for t, l in zip(T, L)])
    rank = [0.] * len(pieces)
    for s in scores:
        for k, j in enumerate(sorted(range(len(s)), key=lambda j: -s[j])): rank[j] += (s[j] > 0) / (60 + k + 1)
    return [pieces[j] for j in sorted(range(len(pieces)), key=lambda j: -rank[j])[:20]]

_shared.serve(add, finish, ask)
