"""The history of the facts, the paired view and the published messages as a run. No model."""
import contextlib, copy, io, json, shutil, sys, tempfile, unittest
from pathlib import Path
K = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(K))
import facts as F, pairs, published, rank, run

def said(f, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): f(*a)
    return out.getvalue()

class Facts(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.T = Path(tempfile.mkdtemp(prefix="facts-"))
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.T, ignore_errors=True)

    def test_every_quotation_and_every_key(self): self.assertEqual(said(F.check).count("keys reached"), 4)

    def test_the_check_sees_a_fault(self):
        real = F.facts
        def broken(change):
            def get(book):
                d = copy.deepcopy(real(book))
                if book == "archive": change(d)
                return d
            return get
        late = lambda d: next(s for f in d["facts"] for s in f["statements"] if s["editions"] == ["wrong"])
        for change in (lambda d: d["facts"][0]["statements"][0].update(quote="words that stand nowhere"), lambda d: late(d).update(editions=["wrong", "twin"]), lambda d: late(d).update(holds=True), lambda d: d["facts"][0].update(now="somebody else"), lambda d: d["questions"].pop("Q18")):
            try:
                F.facts = broken(change)
                with self.assertRaises(SystemExit): said(F.check)
            finally: F.facts = real

    def test_days(self):
        d = F.facts("railway"); f = lambda ask: next(x for x in d["facts"] if x["ask"].startswith(ask)); lunch, train = f("At what time was the ticket office"), f("At what time is the first train")
        self.assertEqual([F.value_on(lunch, x) for x in ("2025-03-01", "2025-09-03", "2025-09-06")], ["one o'clock", "half past eleven", "half past twelve"]); self.assertEqual([F.value_on(train, x) for x in ("2025-12-14", "2025-12-15")], ["6.50", "7.15"])

    def test_form(self):
        for b in F.BOOKS:
            d = F.facts(b); chapters = F.load(K / f"books/{b}-wrong.json")
            for f in d["facts"]:
                for s in f["statements"]:
                    self.assertEqual(s["as_of"] is None, s["as_of_known"] == "not told"); self.assertTrue(s["speaker"] and s["basis"] and s["quote"]); self.assertEqual(int(s["said"][8:]), int(chapters[s["chapter"] - 1]["date"].split()[1]))
                    if s["as_of"] and s["kind"] not in ("plan", "exception"): self.assertLessEqual(s["as_of"], s["said"])

    def test_right_passages_hold_the_evidence_and_an_empty_view_does_not(self):
        for b in F.BOOKS:
            given = F.load(K / f"key/{b}-passages-wrong.json"); doc = F.facts(b)
            for l in doc["questions"]: self.assertIn(F.look(doc, l, "wrong", F.flat(given[l]["view"])), ("current", "both"), (b, l)); self.assertEqual(F.look(doc, l, "wrong", ""), "none")

    def test_only_the_old_value(self):
        d = F.facts("press"); f = next(x for x in d["facts"] if x["questions"] == ["Q04"]); old = F.flat(f["statements"][0]["quote"]); new = F.flat(f["statements"][1]["quote"]); self.assertEqual([F.look(d, "Q04", "wrong", t) for t in (old, new, old + " " + new, old[:-8])], ["older", "current", "both", "none"])

    def test_published_messages_become_a_run(self):
        P = published.published(); self.assertEqual(len(P), len(list((K / "results").rglob("messages/*.json.gz")))); out = self.T / "again"; said(published.take, out, "Mem0", "press", 2); receipt, rows, _ = run.opened(out, "x"); self.assertEqual((receipt["book"], len(rows)), ("press", 62))
        with self.assertRaises(SystemExit): said(published.take, self.T / "none", "Mem0", "baths", 1)

    def test_pairs(self):
        rows = rank.load(K / "results/six-books-with-ame.tsv"); a, b = pairs.compare(rows, "Hindsight", "Mem0"), pairs.compare(rows, "Mem0", "Hindsight"); self.assertEqual(a[0]["questions"], 347); self.assertEqual([(x["first"], x["always"]) for x in a], [(x["second"], x["never"]) for x in b])
        A, _ = pairs.marks(rows, "Hindsight"); B, _ = pairs.marks(rows, "Mem0"); mean = lambda X: sum(sum(v) / len(v) for x in X.values() for v in x.values()); self.assertAlmostEqual(a[0]["first"] - a[0]["second"], mean(A) - mean(B)); self.assertEqual(pairs.between([True, True], [False, True]), (0.5, 0.0))

    def test_an_exception_on_its_last_day_and_after(self):
        S = [dict(editions=list(F.EDITIONS), kind=k, holds=True, value=v, said=d, as_of=d, until=u) for k, v, d, u in (("first", "one", "2025-01-01", None), ("exception", "two", "2025-02-01", "2025-02-10"), ("exception", "three", "2025-03-01", None), ("exception ends", None, "2025-03-10", None))]
        self.assertEqual([F.value_on(dict(statements=S), d) for d in ("2025-02-10", "2025-02-11", "2025-03-09", "2025-03-10")], ["two", "one", "three", "one"])

    def test_the_check_sees_a_missing_part_and_a_wrong_day(self):
        real = F.facts
        for change in (lambda d: next(f for f in d["facts"] if f.get("parts"))["parts"].append("for nothing"), lambda d: d["questions"]["Q02"].update(day="2025-03-01")):
            d = copy.deepcopy(real("railway")); change(d)
            try:
                F.facts = lambda b: d if b == "railway" else real(b)
                with self.assertRaises(SystemExit): said(F.check)
            finally: F.facts = real

    def test_open_answers_are_not_counted_as_wrong(self):
        out = self.T / "two-readings"; said(published.take, out, "Word search", "press", 1); labels = [m["label"] for m in F.load(out / "messages.json") if m["label"] in F.facts("press")["questions"]]
        for name, state in (("a", "open"), ("b", "good")): (out / "readings" / name).mkdir(parents=True); (out / "readings" / name / "marks.json").write_text(json.dumps([dict(label=l, state=state if i < 10 else "good") for i, l in enumerate(labels)]), encoding="utf8")
        a, b = [x.split("\t") for x in said(F.shown, [str(out)]).splitlines()[1:]]; self.assertEqual((a[0], a[3], b[0], b[3]), ("two-readings/a", "40", "two-readings/b", "50")); n, of = a[8].split(" of "); self.assertEqual(n, of)

    def test_new_tables(self):
        import csv
        def table(p):
            with open(K / "results" / p, encoding="utf8", newline="") as fd: return list(csv.DictReader(fd, delimiter="\t"))
        S, A, E, V = table("second-reader/states.tsv"), table("second-reader/answers.tsv"), table("editions/states.tsv"), table("evidence/evidence.tsv"); key = lambda r: (r["entry"], r["book"], r["reading"], r["label"])
        self.assertEqual({key(r): r["state"] for r in S}, {key(r): r["final"] for r in A}); self.assertEqual(len(S), len({key(r) for r in S})); self.assertLessEqual({r["book"] for t in (S, A, E, V) for r in t}, set(F.BOOKS))
        self.assertTrue({key(r) for r in V} <= {key(r) for r in S}); self.assertEqual(len(E), 3 * 3 * 213); self.assertEqual(sum(r["state"] == "good" for r in E if (r["entry"], r["edition"], r["rests on an edited passage"]) == ("Word search", "twin", "yes")), 45)

if __name__ == "__main__": unittest.main()
