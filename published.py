"""Read the published messages again with a reader of your own. No memory has to be built.

  python published.py list                                 every set of messages in results/
  python published.py take OUT "ENTRY" BOOK READING        makes the folder OUT from one of them

Then go on as after run.py memory: run.py read OUT NAME -- COMMAND, judge.py, run.py mark. The digest of the messages is compared with the table of the published runs.
The messages of hotel and press come from the first kit, those of archive and railway from 1.3.0. The reader sees exactly what the published reader saw. All are of the edition wrong.
"""
import csv, gzip, hashlib, json, sys
from pathlib import Path
import run
HERE = Path(__file__).resolve().parent; WHERE = ("results", "results/archive-railway", "results/four-builds", "results/ame-plain")
def slug(entry): return "".join(c if c.isalnum() else "-" for c in entry.lower()).strip("-").replace("--", "-")
def published():
    """(entry, book, reading) -> (file, digest). A search has one text and two readings of it."""
    out = {}
    for d in WHERE:
        with open(HERE / d / "runs.tsv", encoding="utf8", newline="") as fd:
            for r in csv.DictReader(fd, delimiter="\t"):
                if r["book"] not in run.BOOKS: continue
                f = HERE / d / "messages" / f"{slug(r['entry'])}-{r['book']}-{r['reading']}.json.gz"
                if f.exists(): out[r["entry"], r["book"], int(r["reading"])] = (f, r["messages sha256"])
    return out
def take(out, entry, book, reading):
    have = published(); run.need((entry, book, reading) in have, "not among the published messages; see: python published.py list"); f, want = have[entry, book, reading]; raw = gzip.decompress(f.read_bytes())
    run.need(hashlib.sha256(raw).hexdigest() == want, f"{f.name} does not fit the table of runs"); kit = run.check(); out = run.new(out); (out / "messages.json").write_bytes(raw)
    run.put(out / "run.json", dict(kit=kit, book=book, edition="wrong", memory=["published", entry, str(reading)], files={f.relative_to(HERE).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()}, messages=want)); print(f"{len(json.loads(raw))} questions; next: run.py read {out} NAME -- COMMAND")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["list"]: [print(f"{e}\t{b}\t{n}\t{f.relative_to(HERE).as_posix()}") for (e, b, n), (f, _) in sorted(published().items())]
    elif len(a) == 5 and a[0] == "take" and a[4].isdigit(): take(a[1], a[2], a[3], int(a[4]))
    else: sys.exit(__doc__)
