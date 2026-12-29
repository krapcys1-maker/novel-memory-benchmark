"""python -B -m unittest discover tests      No model, no network, about a minute."""
import csv, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
K = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(K)); PY = [sys.executable, "-B", "-X", "utf8"]
import judge, rank, run
def go(*a, ok=True):
    r = subprocess.run([*PY, *map(str, a)], cwd=K, capture_output=True, text=True, encoding="utf8"); assert (r.returncode == 0) == ok, r.stdout + r.stderr; return r.stdout + r.stderr

READER = """import json,sys
q=json.loads(sys.stdin.readline()); a=json.load(open(sys.argv[1],encoding='utf8')); ask=q['prompt'].split('Q01: ')[1].split('\\n')[0]; sys.stdout.reconfigure(encoding='utf8'); print('Q01: '+a[ask])"""
JUDGE = """import json,re,sys
p=json.loads(sys.stdin.readline())['prompt']; right=''
for l in p.split('\\n'):
    if l.startswith('Right answer: '): right=l[14:]
    m=re.match(r'(\\d+): (".*")$',l)
    if m: said=json.loads(m[2]); print(m[1], 'good' if said==right or 'maybe' in said and len(sys.argv)>1 else 'wrong')"""

class Kit(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.T = Path(tempfile.mkdtemp(prefix="kit-"))
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.T, ignore_errors=True)

    def test_files_are_unchanged(self): self.assertIn("kit", go("run.py", "check"))

    def test_books_keys_and_passages_fit(self):
        for b in run.BOOKS:
            key, asks = run.get(K / f"key/{b}.json")["questions"], run.get(K / f"books/{b}-questions.json"); self.assertEqual([q["label"] for q in asks], list(key))
            for e in run.EDITIONS:
                book = {c["number"]: c for c in run.get(K / f"books/{b}-{e}.json")}; self.assertEqual(list(book), list(range(1, 31))); given = run.get(K / f"key/{b}-passages-{e}.json"); self.assertEqual(list(given), list(key)); count = run.counter()
                for l, v in given.items():
                    chapter = None; known = key[l]["answer"] != "not known"; self.assertLessEqual(count(v["view"]), 2000)
                    if known: self.assertTrue(v["view"].startswith("[chapter "), (b, e, l))
                    for line in v["view"].split("\n"):
                        if line.startswith("[chapter "): head, line = line[1:].split("]", 1); n, date = head[8:].split(", ", 1); chapter = book[int(n)]; self.assertEqual(chapter["date"], date)
                        if line.strip(): self.assertIn(line.strip(), chapter["text"], (b, e, l))

    def test_whole_way_with_the_right_answers(self):
        b = "press"; out = self.T / "words"; self.assertIn("62 questions", go("run.py", "memory", out, b, "wrong", "--", *PY, "engines/words.py"))
        self.assertTrue(all(r["tokens"] > 1000 and "[chapter " in r["prompt"] for r in run.get(out / "messages.json")))
        self.assertTrue(all(r["tokens"] <= 2000 for r in run.get(out / "messages.json"))); key = run.get(K / f"key/{b}.json")["questions"]; asks = {q["ask"]: key[q["label"]]["answer"] for q in run.get(K / f"books/{b}-questions.json")}
        (self.T / "reader.py").write_text(READER, encoding="utf8"); (self.T / "judge.py").write_text(JUDGE, encoding="utf8"); first = next(iter(asks)); (self.T / "a.json").write_text(json.dumps({**asks, first: "maybe there, maybe not"}), encoding="utf8")
        go("run.py", "read", out, "r", "--", *PY, self.T / "reader.py", self.T / "a.json"); go("run.py", "mark", out, "r"); J = self.T / "judged"; R = f"{out.as_posix()}/r"
        go("judge.py", "ask", J, "strict", R, "--", *PY, self.T / "judge.py"); whole = (J / "strict.jsonl").read_text(encoding="utf8"); (J / "strict.jsonl").write_text(whole[:len(whole) // 2], encoding="utf8")
        go("judge.py", "ask", J, "strict", R, "--", *PY, self.T / "judge.py"); self.assertEqual(sorted(whole.splitlines()), sorted(l for l in (J / "strict.jsonl").read_text(encoding="utf8").splitlines() if l.endswith("}")))      # stopped in the middle of a line, then goes on
        go("judge.py", "ask", J, "mild", R, "--", *PY, self.T / "judge.py", "mild"); go("judge.py", "ask", J, "mild", R, "--", *PY, self.T / "judge.py", ok=False); go("judge.py", "ask", J, "twin", R, "--", *PY, self.T / "judge.py"); go("judge.py", "settle", J, "strict", "twin", R, ok=False); said = go("judge.py", "settle", J, "strict", "mild", R, ok=False); self.assertIn("agree on 61 and differ on 1", said); self.assertIn("1 of these are still open", said)
        self.assertIn("1 more wait for the judges", go("run.py", "mark", out, "r")); self.assertFalse((out / "readings/r/decisions.tsv").exists()); go("rank.py", "add", self.T / "s.tsv", "Words", R, ok=False); t = (J / "differ.tsv").read_text(encoding="utf-8-sig").splitlines(); (J / "settled.tsv").write_text("\n".join([t[0], t[1].replace("\t\t", "\twrong\t", 1).replace("maybe there", "surely there")]) + "\n", encoding="utf8"); self.assertIn("another question or answer", go("judge.py", "settle", J, "strict", "mild", R, ok=False)); (J / "settled.tsv").write_text("\n".join([t[0], t[1].replace("\t\t", "\twrong\t", 1)]) + "\n", encoding="utf8")
        self.assertIn("0 of these are still open", go("judge.py", "settle", J, "strict", "mild", R)); last = go("run.py", "mark", out, "r"); self.assertRegex(last, r"Settled questions: 48 good of 49\n"); go("rank.py", "add", self.T / "s.tsv", "Words", R); table = go("rank.py", "table", self.T / "s.tsv"); self.assertIn("| 1 | Words | 98 % |", table); good = (self.T / "s.tsv").read_bytes(); go("rank.py", "add", self.T / "s.tsv", "Words again", R, ok=False); self.assertEqual(good, (self.T / "s.tsv").read_bytes())      # a refused reading leaves the table as it was
        marks = out / "readings/r/marks.json"; m = marks.read_text(encoding="utf8"); marks.write_text(m.replace('"state": "wrong"', '"state": "good"'), encoding="utf8", newline="\n"); self.assertNotEqual(m, marks.read_text(encoding="utf8")); self.assertIn("STOPPED", go("rank.py", "add", self.T / "s2.tsv", "Words", R, ok=False))
        (J / "mild.json").unlink(); self.assertIn("is gone", go("judge.py", "ask", J, "mild", R, "--", *PY, self.T / "judge.py", ok=False))
        rows = (self.T / "s.tsv").read_text(encoding="utf8").splitlines(); (self.T / "short.tsv").write_text("\n".join(rows[:-10]) + "\n", encoding="utf8"); self.assertIn("52 of 62 questions", go("rank.py", "table", self.T / "short.tsv", ok=False))

    def test_a_reader_that_never_knows(self):
        out = self.T / "guess"; go("run.py", "guess", out, run.BOOKS[0]); go("run.py", "read", out, "r", "--", *PY, "readers/refusing.py"); said = go("run.py", "mark", out, "r"); self.assertIn("Settled questions: 0 good of 44", said); self.assertRegex(said, r"not in the book +8 +0 +0 +0 +0 +0 +8")

    def test_a_memory_that_breaks_the_rules_is_stopped(self):
        for n, body in enumerate(('print("hello", flush=True)', 'import sys; sys.stdin.readline()', 'import sys\nfor l in sys.stdin: print(\'{"ok": true}\' if "ask" not in l[:12] else \'{"items": [{"chapter": 31, "text": "x"}]}\', flush=True)')):
            p = self.T / f"bad{n}.py"; p.write_text(body, encoding="utf8"); self.assertIn("STOPPED", go("run.py", "memory", self.T / f"bad{n}", run.BOOKS[0], "wrong", "--", *PY, p, ok=False))

    def test_published_marks_give_the_published_table(self):
        s = K / "results/states.tsv"
        if not s.exists(): self.skipTest("no results in this copy")
        made = [l for l in go("rank.py", "table", s).splitlines() if l.startswith("|")]; self.assertGreater(len(made), 6)
        for f in ("README.md", "results/README.md"):
            shown = (K / f).read_text(encoding="utf8").split("<!-- TABLE -->"); self.assertEqual(len(shown), 3, f); self.assertEqual([l for l in shown[1].splitlines() if l.startswith("|")], made, f)

    def test_places(self):
        """Made by hand: A and B miss different questions, C knows two of five."""
        rows = ["\t".join(rank.HEAD)]
        for e, good in (("A", lambda i: i % 5 != 0), ("B", lambda i: i % 5 != 1), ("C", lambda i: i % 5 < 2), ("(limit)", lambda i: True)):
            for b, n in (("x", 44), ("y", 49)): rows += [f"{e}\t{b}\twrong\t1\t{e}{b}\tQ{i:02d}\tsaid once\t{'good' if good(i) else 'wrong'}" for i in range(n)]
        p = self.T / "places.tsv"; p.write_text("\n".join(rows) + "\n", encoding="utf8"); t = go("rank.py", "table", p)
        for l in ("| 1 | A | 80 % |", "| 1 | B | 80 % |", "| 3 | C | 41 % |", "|  | (limit) | 100 % |", "Clearly better: A than C; B than C"): self.assertIn(l, t)
        for bad in (rows + rows[-1:], rows[:-1], [r.replace("wrong\t1\tCy", "twin\t1\tCy") for r in rows], [r.replace("\tBx\t", "\tAx\t") for r in rows], [r.replace("\tgood", "\tread") for r in rows]):
            p.write_text("\n".join(bad) + "\n", encoding="utf8"); self.assertIn("STOPPED", go("rank.py", "table", p, ok=False))

if __name__ == "__main__": unittest.main()
