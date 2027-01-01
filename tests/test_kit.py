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
    if m: said=json.loads(m[2]); print(m[1], 'good' if right in said or 'maybe' in said and 'mild' in sys.argv else 'wrong')"""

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
        self.assertTrue(all(1000 < r["tokens"] <= 2000 and "[chapter " in r["prompt"] for r in run.get(out / "messages.json"))); key = run.get(K / f"key/{b}.json")["questions"]; asks = {q["ask"]: key[q["label"]]["answer"] for q in run.get(K / f"books/{b}-questions.json")}
        (self.T / "reader.py").write_text(READER, encoding="utf8"); (self.T / "judge.py").write_text(JUDGE, encoding="utf8"); first = next(iter(asks)); said = {q: a if n % 2 or a == "not known" else f"{a}, as somebody mentions while the rain comes down" for n, (q, a) in enumerate(asks.items())}; said[first] = "maybe there, maybe not"; (self.T / "a.json").write_text(json.dumps(said), encoding="utf8")
        go("run.py", "read", out, "r", "--", *PY, self.T / "reader.py", self.T / "a.json"); go("run.py", "mark", out, "r"); J = self.T / "judged"; R = f"{out.as_posix()}/r"; program = {m["label"]: m["program"] for m in run.get(out / "readings/r/marks.json")}; open_ = sum(s == "read" for s in program.values()); self.assertGreater(open_, 15); self.assertLess(open_, 45)
        self.assertIn(f"strict: {open_} different answers judged", go("judge.py", "ask", J, "strict", R, "--", *PY, self.T / "judge.py")); whole = (J / "strict.jsonl").read_text(encoding="utf8"); (J / "strict.jsonl").write_text(whole[:len(whole) // 2], encoding="utf8")
        go("judge.py", "ask", J, "strict", R, "--", *PY, self.T / "judge.py"); self.assertEqual(sorted(whole.splitlines()), sorted(l for l in (J / "strict.jsonl").read_text(encoding="utf8").splitlines() if l.endswith("}")))      # stopped in the middle of a line, then goes on
        go("judge.py", "ask", J, "mild", R, "--", *PY, self.T / "judge.py", "mild"); go("judge.py", "ask", J, "mild", R, "--", *PY, self.T / "judge.py", ok=False); go("judge.py", "ask", J, "twin", R, "--", *PY, self.T / "judge.py"); go("judge.py", "settle", J, "strict", "twin", R, ok=False); told = go("judge.py", "settle", J, "strict", "mild", R, ok=False); self.assertIn(f"of the other {open_} the judges agree on {open_ - 1} and differ on 1", told); self.assertIn("1 of these are still open", told)
        self.assertFalse((out / "readings/r/decisions.tsv").exists()); go("rank.py", "add", self.T / "s.tsv", "Words", R, ok=False); t = (J / "differ.tsv").read_text(encoding="utf-8-sig").splitlines(); (J / "settled.tsv").write_text("\n".join([t[0], t[1].replace("\t\t", "\twrong\t", 1).replace("maybe there", "surely there")]) + "\n", encoding="utf8"); self.assertIn("another question or answer", go("judge.py", "settle", J, "strict", "mild", R, ok=False)); (J / "settled.tsv").unlink()
        go("judge.py", "third", J, "mild", "strict", "mild", R, "--", *PY, self.T / "judge.py", "x", ok=False); go("judge.py", "third", J, "last", "strict", "mild", R, "--", *PY, self.T / "judge.py", ok=False); self.assertIn("last: 1 different answers judged", go("judge.py", "third", J, "last", "strict", "mild", R, "--", *PY, self.T / "judge.py", "strict"))
        self.assertIn("0 of these are still open", go("judge.py", "settle", J, "strict", "mild", R)); last = go("run.py", "mark", out, "r"); self.assertRegex(last, r"Settled questions: 48 good of 49\n"); self.assertEqual({m["label"]: m["state"] for m in run.get(out / "readings/r/marks.json") if m["by"] == "program"}, {l: s for l, s in program.items() if s != "read"}); go("rank.py", "add", self.T / "s.tsv", "Words", R); table = go("rank.py", "table", self.T / "s.tsv"); self.assertIn("| 1 | Words | 98 % |", table)
        good = (self.T / "s.tsv").read_bytes(); go("rank.py", "add", self.T / "s.tsv", "Words again", R, ok=False); self.assertEqual(good, (self.T / "s.tsv").read_bytes())      # a refused reading leaves the table as it was
        marks = out / "readings/r/marks.json"; raw = marks.read_bytes(); m = marks.read_text(encoding="utf8"); marks.write_text(m.replace('"state": "wrong"', '"state": "good"'), encoding="utf8", newline="\n"); self.assertNotEqual(m, marks.read_text(encoding="utf8")); self.assertIn("STOPPED", go("rank.py", "add", self.T / "s2.tsv", "Words", R, ok=False))
        go("rank.py", "add", self.T / "s3.tsv", "Words", f"{out.as_posix()}/readings/r", ok=False); marks.write_bytes(raw); go("rank.py", "add", self.T / "s3.tsv", "Words", f"{out.as_posix()}/readings/r")
        go("run.py", "read", out, "again", "--", *PY, self.T / "reader.py", self.T / "a.json"); go("judge.py", "settle", J, "strict", "mild", f"{out.as_posix()}/again"); go("rank.py", "add", self.T / "s4.tsv", "Words", R, f"{out.as_posix()}/again")      # a reader that says the same twice has still read twice
        (out / "readings/r/judged.json").write_text('{"unfinished": true}', encoding="utf8"); go("rank.py", "add", self.T / "s5.tsv", "Words", R, ok=False); go("judge.py", "settle", J, "strict", "mild", R); go("rank.py", "add", self.T / "s5.tsv", "Words", R)      # settle was stopped halfway and is run again
        self.assertIn("could not be run", go("judge.py", "ask", J, "typo", R, "--", "no-such-program", ok=False)); go("judge.py", "ask", J, "typo", R, "--", *PY, self.T / "judge.py", "corrected")
        (J / "mild.json").unlink(); self.assertIn("is gone", go("judge.py", "ask", J, "mild", R, "--", *PY, self.T / "judge.py", "mild", ok=False))
        rows = (self.T / "s.tsv").read_text(encoding="utf8").splitlines(); (self.T / "short.tsv").write_text("\n".join(rows[:-10]) + "\n", encoding="utf8"); self.assertIn("52 of 62 questions", go("rank.py", "table", self.T / "short.tsv", ok=False))

    def test_a_bad_judge_cannot_take_what_the_key_gives(self):
        """Every answer is the key's own; a judge that calls everything wrong is not even asked."""
        out = self.T / "right"; b = "press"; go("run.py", "passages", out, b, "wrong"); key = run.get(K / f"key/{b}.json")["questions"]; first = lambda k: k["marking"][1].split(";")[0] if k["marking"] and k["marking"][0] in ("name", "title", "day") and k["answer"] != "not known" else None
        said = {q["ask"]: key[q["label"]]["answer"] for q in run.get(K / f"books/{b}-questions.json") if first(key[q["label"]])}; self.assertGreater(len(said), 15); (self.T / "b.json").write_text(json.dumps({q["ask"]: said.get(q["ask"], "not known") for q in run.get(K / f"books/{b}-questions.json")}), encoding="utf8"); (self.T / "reader.py").write_text(READER, encoding="utf8")
        go("run.py", "read", out, "r", "--", *PY, self.T / "reader.py", self.T / "b.json"); go("run.py", "mark", out, "r"); got = {m["label"]: m["state"] for m in run.get(out / "readings/r/marks.json")}; self.assertEqual({got[q["label"]] for q in run.get(K / f"books/{b}-questions.json") if q["ask"] in said}, {"good"})
        (self.T / "no.py").write_text("import re,sys\nfor n in re.findall(r'^(\\d+): ', eval(sys.stdin.readline())['prompt'], re.M): print(n, 'wrong')", encoding="utf8"); J = self.T / "bad"; R = f"{out.as_posix()}/r"
        for n, name in enumerate(("one", "two")): go("judge.py", "ask", J, name, R, "--", *PY, self.T / "no.py", n)
        go("judge.py", "settle", J, "one", "two", R); self.assertEqual(got, {m["label"]: m["state"] for m in run.get(out / "readings/r/marks.json")})

    def test_decisions_of_other_readings_stay(self):
        """Two readings are settled by hand one after the other, with the file saved as the program says."""
        J = self.T / "hand"; (self.T / "no2.py").write_text("import json,re,sys\nfor n in re.findall(r'^(\\d+): ', json.loads(sys.stdin.readline())['prompt'], re.M): print(n, sys.argv[1])", encoding="utf8"); (self.T / "say.py").write_text("import sys; sys.stdin.readline(); print('Q01: ' + sys.argv[1])", encoding="utf8"); R = []
        for n, said in enumerate(("Something that nobody expected at all", "Quite another thing that nobody expected")):
            out = self.T / f"h{n}"; go("run.py", "guess", out, "press"); go("run.py", "read", out, "r", "--", *PY, self.T / "say.py", said); R.append(f"{out.as_posix()}/r")
            for j in ("good", "wrong"): go("judge.py", "ask", J, j, R[-1], "--", *PY, self.T / "no2.py", j)
            go("judge.py", "settle", J, "good", "wrong", R[-1], ok=False)
            with open(J / "differ.tsv", encoding="utf-8-sig", newline="") as fd: lines = list(csv.reader(fd, "excel-tab"))
            with open(J / "settled.tsv", "w", encoding="utf-8-sig", newline="") as fd: csv.writer(fd, "excel-tab").writerows([lines[0]] + [[l[0], l[1] or ("wrong" if run.bare(l[5]) == "not known" else "refusal"), *l[2:]] for l in lines[1:]])
            go("judge.py", "settle", J, "good", "wrong", R[-1])
        self.assertIn("0 of these are still open", go("judge.py", "settle", J, "good", "wrong", *R)); self.assertEqual({m["state"] for m in run.get(self.T / "h0/readings/r/marks.json") if m["kind"] == "not in the book" and m["by"] == "judge"}, {"wrong"})

    def test_the_key_takes_no_point_it_is_not_sure_about(self):
        """Right answers that also name a former value, or say the right one in other words: a judge must decide."""
        for b, l, said in (("hotel", "Q18", "In Tilda's blue teapot, in her own room. Osric still thinks it hangs behind the kitchen door."), ("hotel", "Q01", "Below the terrace, brought up from the hay barn in June."), ("hotel", "Q36", "Anselm"), ("hotel", "Q19", "A dark shade of red."), ("hotel", "Q29", "3:30 hours"), ("press", "Q05", "Beechwood, because the ash kept springing."), ("press", "Q18", "Smallfry, renamed from Shingle.")):
            self.assertEqual(run.by_key(b, [dict(label=l, reply=f"Q01: {said}")])[l]["state"], "read", said)
        for b, l, said, state in (("hotel", "Q39", "8", "good"), ("press", "Q21", "Friday", "stale"), ("press", "Q10", "The Pocket", "stale"), ("hotel", "Q08", "\u200b", "unreadable")):
            self.assertEqual(run.by_key(b, [dict(label=l, reply=f"Q01: {said}")])[l]["state"], state, said)

    def test_known_answers_agree_with_the_key(self):
        for b in run.BOOKS:
            key = run.get(K / f"key/{b}.json")["questions"]; known = run.get(K / f"key/{b}-known.json"); self.assertTrue(set(known) <= set(key))
            for l, a in known.items():
                for m in [run.by_key(b, [dict(label=l, reply=f"Q01: {said}")])[l] for said in a]: self.assertEqual(m["state"], "read", (b, l, m))      # only what the key itself leaves open
                self.assertTrue(set(a.values()) <= set(run.STATES))

    def test_a_reader_that_never_knows(self):
        out = self.T / "guess"; go("run.py", "guess", out, "hotel"); go("run.py", "read", out, "r", "--", *PY, "readers/refusing.py"); said = go("run.py", "mark", out, "r"); self.assertIn("Settled questions: 0 good of 44", said); self.assertRegex(said, r"not in the book +8 +0 +0 +0 +0 +0 +8")

    def test_the_example_for_isolated_answers_from_its_folder(self):
        """As in isolated.py, but without Docker: one process for the book, a new one for every question."""
        store = self.T / "store"; store.mkdir(); b = "press"; one = lambda *m: [json.loads(l) for l in subprocess.run([*PY, K / "examples/isolated/memory.py", store], input="".join(json.dumps(x) + "\n" for x in m), capture_output=True, text=True, encoding="utf8", check=True).stdout.splitlines()]
        self.assertEqual(one(*[dict(op="chapter", **c) for c in run.get(K / f"books/{b}-wrong.json")], dict(op="finish")), [{"ok": True}] * 31); hit = one(dict(op="ask", question="What did Alf find when the lining of his school bag gave way?"))[0]["items"]; self.assertEqual({tuple(sorted(h)) for h in hit}, {("chapter", "text")}); self.assertIn("domino", hit[0]["text"])

    def test_two_public_books_alone_give_places(self):
        s = K / "results/states.tsv"
        if not s.exists(): self.skipTest("no results in this copy")
        t = go("rank.py", "table", s, "hotel", "press"); self.assertNotIn("baths", t); self.assertIn("| 1 | ", t); self.assertIn("STOPPED", go("rank.py", "table", s, "hotels", ok=False))

    def test_nothing_open_needs_no_judge(self):
        out = self.T / "none"; go("run.py", "guess", out, "press"); go("run.py", "read", out, "r", "--", *PY, "readers/refusing.py"); go("run.py", "mark", out, "r"); R = f"{out.as_posix()}/r"; go("judge.py", "settle", self.T / "nobody", "one", "two", R); go("rank.py", "add", self.T / "n.tsv", "Refusing", R)

    def test_table_versions(self):
        out = self.T / "versioned"
        reading = out / "first"
        table = self.T / "versioned.tsv"
        go("run.py", "guess", out, "hotel")
        go("run.py", "read", out, "first", "--", *PY, "readers/refusing.py")
        go("judge.py", "settle", self.T / "version-judges", "first", "second", reading)
        go("rank.py", "add", table, "Refusing", reading)
        kit = run.check()
        other = "0" * 64
        self.assertEqual({row["kit"] for row in rank.load(table)}, {kit})
        original = table.read_bytes()
        lines = original.decode().splitlines()
        old = self.T / "old.tsv"
        old.write_bytes(("\n".join(line.rsplit("\t", 1)[0] for line in lines) + "\n").encode())
        self.assertEqual(go("rank.py", "table", old), go("rank.py", "table", table))
        before = old.read_bytes()
        self.assertIn("no kit digest", go("rank.py", "add", old, "More", reading, ok=False))
        self.assertEqual(old.read_bytes(), before)

        mixed = self.T / "mixed.tsv"
        for value in (other, "", "bad"):
            mixed.write_bytes(original.replace(kit.encode(), value.encode(), 1))
            self.assertIn("STOPPED", go("rank.py", "table", mixed, ok=False))
        mixed.write_bytes(original.replace(kit.encode(), b"bad"))
        self.assertIn("invalid kit digest", go("rank.py", "table", mixed, ok=False))
        mixed.write_bytes(original.replace(kit.encode(), other.encode()))
        before = mixed.read_bytes()
        self.assertIn("another kit", go("rank.py", "add", mixed, "More", reading, ok=False))
        self.assertEqual(mixed.read_bytes(), before)

        receipt = out / "run.json"
        receipt.write_bytes(receipt.read_bytes().replace(kit.encode(), other.encode()))
        self.assertIn("another kit", go("rank.py", "add", table, "More", reading, ok=False))
        self.assertEqual(table.read_bytes(), original)
        new = self.T / "foreign.tsv"
        self.assertIn("another kit", go("rank.py", "add", new, "More", reading, ok=False))
        self.assertFalse(new.exists())

    def test_a_memory_that_breaks_the_rules_is_stopped(self):
        for n, body in enumerate(('print("hello", flush=True)', 'import sys; sys.stdin.readline()', 'import sys\nfor l in sys.stdin: print(\'{"ok": true}\' if "ask" not in l[:12] else \'{"items": [{"chapter": 31, "text": "x"}]}\', flush=True)')):
            p = self.T / f"bad{n}.py"; p.write_text(body, encoding="utf8"); self.assertIn("STOPPED", go("run.py", "memory", self.T / f"bad{n}", run.BOOKS[0], "wrong", "--", *PY, p, ok=False))

    def test_published_marks_give_the_published_table(self):
        if not (K / "results/states.tsv").exists(): self.skipTest("no results in this copy")
        def made(what, name): return [l for l in go("rank.py", what, K / "results" / name).splitlines() if l.startswith("|")]
        def text(name): return (K / name).read_text(encoding="utf8")
        five = made("table", "five-books.tsv")
        four = made("table", "five-books-four-builds.tsv")
        for name, table in (("README.md", made("table", "six-books-with-ame.tsv")), ("results/README.md", made("table", "states.tsv"))):
            shown = text(name).split("<!-- TABLE -->"); self.assertEqual(len(shown), 3, name); self.assertGreater(len(table), 6)
            self.assertEqual([l for l in shown[1].splitlines() if l.startswith("|")], table, name)
        self.assertIn("\n".join(four), text("results/four-builds/README.md"))
        page = text("results/archive-railway/README.md")
        for table in (five, made("table", "archive-railway/states.tsv")): self.assertIn("\n".join(table), page)
        for line in made("kinds", "archive-railway/states.tsv"): self.assertIn(line, page)

    def test_the_five_books_are_the_two_published_files(self):
        def rows(name): return (K / "results" / name).read_text(encoding="utf8").splitlines()
        old, new = rows("states.tsv"), rows("archive-railway/states.tsv")
        once = [r for r in old[1:] if not (r.startswith("(the right passages)") and r.split("\t")[3] != "1")]
        self.assertEqual(rows("five-books.tsv"), old[:1] + once + new[1:])
        more = rows("four-builds/states.tsv")
        self.assertEqual({(r.split("\t")[0], r.split("\t")[3]) for r in more[1:]}, {(e, n) for e in ("Mem0", "Hindsight") for n in "34"})
        self.assertEqual(rows("five-books-four-builds.tsv"), rows("five-books.tsv") + more[1:])

    def test_the_engine_of_the_author(self):
        if not (K / "results/ame-plain/states.tsv").exists(): self.skipTest("no results in this copy")
        def rows(name): return (K / "results" / name).read_text(encoding="utf8").splitlines()
        own = rows("ame-plain/states.tsv"); self.assertEqual(rows("six-books-with-ame.tsv"), rows("six-books.tsv") + own[1:]); self.assertEqual({r.split("\t")[0] for r in own[1:]}, {"AME Plain"})
        for r in rows("ame-plain/answers.tsv")[1:]: self.assertIn(r.split("\t")[1], run.BOOKS)
        page = (K / "results/ame-plain/README.md").read_text(encoding="utf8"); s = K / "results/six-books-with-ame.tsv"
        for line in (go("rank.py", "table", s) + go("rank.py", "table", s, "baths", "archive", "railway") + go("rank.py", "table", s, "baths", "archive", "railway", "hidden") + go("builds.py", s, "Hindsight", "Mem0", "AME Plain", "Word search").split("| Pair |")[1] + go("builds.py", K / "results/ame-plain/states.tsv").split("| Pair |")[0]).splitlines():
            if line.startswith("| ") and not line.startswith("| Pair"): self.assertIn(line, page)

    def test_the_sixth_book(self):
        if not (K / "results/hidden-book/states.tsv").exists(): self.skipTest("no results in this copy")
        def rows(name): return (K / "results" / name).read_text(encoding="utf8").splitlines()
        hidden = rows("hidden-book/states.tsv"); self.assertEqual(rows("six-books.tsv"), rows("five-books-four-builds.tsv") + hidden[1:]); self.assertEqual({r.split("\t")[1] for r in hidden[1:]}, {"hidden"})
        page = (K / "results/hidden-book/README.md").read_text(encoding="utf8"); s = K / "results/hidden-book/states.tsv"
        for line in (go("rank.py", "table", s) + go("rank.py", "kinds", s) + go("builds.py", s).split("| Pair |")[0] + go("builds.py", s, "Hindsight", "Mem0", "Word search")).splitlines():
            if line.startswith("|"): self.assertIn(line, page)

    def test_every_build_is_shown_with_its_range(self):
        if not (K / "results/four-builds/README.md").exists(): self.skipTest("no results in this copy")
        page = (K / "results/four-builds/README.md").read_text(encoding="utf8")
        lines = [l for l in go("builds.py", K / "results/five-books-four-builds.tsv", "Hindsight", "Mem0", "Word search").splitlines() if l.startswith("|")]
        self.assertEqual(len(lines), 2 + 10 + 2 + 3)
        for line in lines: self.assertIn(line, page)

    def test_drawing_builds_again_widens_the_range(self):
        """Made by hand: A has a good and a bad build, C is always the same. With fixed builds the range has no width, since every question of a build is alike."""
        import builds
        marks = {"A": {"x": {"1": {"Q1": True, "Q2": True}, "2": {"Q1": False, "Q2": False}}}, "C": {"x": {"1": {"Q1": False, "Q2": False}, "2": {"Q1": False, "Q2": False}}}}
        self.assertEqual(builds.ranges(marks, ["A", "C"], False)["A", "C"], (50, 50, 50))
        self.assertEqual(builds.ranges(marks, ["A", "C"], True)["A", "C"], (50, 0, 100))
        self.assertEqual(builds.ranges(dict(marks, B=marks["A"]), ["B", "A", "C"], True)["A", "C"], (50, 0, 100))
        self.assertIn("not in this file", go("builds.py", K / "results/five-books-four-builds.tsv", "Nobody", ok=False))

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
