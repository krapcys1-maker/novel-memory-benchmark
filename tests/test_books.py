import ast
import collections
import csv
import datetime
import io
import json
import re
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import rank

YEARS = {"archive": {2024}, "hotel": {2025, 2026}, "press": {2025}, "railway": {2025}}


def year_finder():
    """The function of the Hindsight plug-in alone: importing the file would start a server."""
    tree = ast.parse((ROOT / "engines/hindsight.py").read_text(encoding="utf8"))
    code = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "when")
    space = {"datetime": datetime, "sys": sys, "days": []}
    exec(compile(ast.Module([code], []), "when", "exec"), space)
    return space["when"], space["days"]


class Books(unittest.TestCase):
    def test_hindsight_gets_the_year_in_which_each_book_plays(self):
        for book, expected in YEARS.items():
            for edition in ("wrong", "silent", "twin"):
                when, days = year_finder()
                for chapter in json.loads((ROOT / f"books/{book}-{edition}.json").read_text(encoding="utf8")):
                    days.append(when(chapter["date"]))
                self.assertEqual(expected, {d.year for d in days}, (book, edition))
                self.assertEqual(days, sorted(days))
                self.assertLess(max(b - a for a, b in zip(days, days[1:])).days, 60, (book, edition))
                if book == "hotel":     # the only book that crosses a new year: chapters 8 and 9
                    self.assertEqual([datetime.date(2025, 12, 29), datetime.date(2026, 1, 10)], [d.date() for d in days[7:9]])

    def test_a_year_named_in_a_book_agrees_with_its_weekday(self):
        months = "January February March April May June July August September October November December".split()
        form = re.compile(r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),? (\d{1,2}) (" + "|".join(months) + r"),? (\d{4})\b")
        for edition in ("wrong", "silent", "twin"):
            seen = collections.Counter()
            for book in YEARS:
                for chapter in json.loads((ROOT / f"books/{book}-{edition}.json").read_text(encoding="utf8")):
                    for word, day, month, year in form.findall(chapter["text"]):
                        date = datetime.date(int(year), months.index(month) + 1, int(day))
                        self.assertEqual(word, date.strftime("%A"), (book, chapter["number"], str(date)))
                        seen[book] += 1
            self.assertEqual({"archive": 2, "railway": 1}, dict(seen), edition)

    def test_every_question_has_a_key_and_passages(self):
        for book in YEARS:
            asked = [q["label"] for q in json.loads((ROOT / f"books/{book}-questions.json").read_text(encoding="utf8"))]
            key = json.loads((ROOT / f"key/{book}.json").read_text(encoding="utf8"))["questions"]
            self.assertEqual(len(asked), rank.SIZE[book])
            self.assertEqual(sorted(asked), sorted(key))
            for edition in ("wrong", "silent", "twin"):
                self.assertEqual(sorted(asked), sorted(json.loads((ROOT / f"key/{book}-passages-{edition}.json").read_text(encoding="utf8"))))

    def test_the_kinds_add_up_to_the_table(self):
        for name, book, settled in (("states.tsv", "hotel", 44), ("archive-railway/states.tsv", "archive", 60), ("archive-railway/states.tsv", "railway", 60)):
            path = ROOT / "results" / name
            out = io.StringIO()
            with redirect_stdout(out):
                rank.kinds(path, [book])
            lines = [[c.strip() for c in line.strip("|").split("|")] for line in out.getvalue().splitlines() if line.startswith("|")]
            entries, body = lines[0][2:], lines[2:]
            with open(path, encoding="utf8", newline="") as fd:
                rows = [r for r in csv.DictReader(fd, delimiter="\t") if r["book"] == book]
            labels, readings, good = collections.defaultdict(set), collections.defaultdict(set), collections.Counter()
            for r in rows:
                labels[r["kind"]].add(r["label"])
                readings[r["entry"]].add(r["reading"])
                good[r["entry"], r["kind"]] += r["state"] == "good"
            self.assertEqual({k: len(v) for k, v in labels.items()}, {r[0]: int(r[1]) for r in body}, book)
            self.assertEqual(settled, sum(len(v) for k, v in labels.items() if k not in rank.APART), book)
            self.assertEqual(rank.SIZE[book] - settled, sum(len(v) for k, v in labels.items() if k in rank.APART), book)
            for r in body:
                for i, entry in enumerate(entries):
                    self.assertEqual(good[entry, r[0]] / len(readings[entry]), float(r[i + 2]), (book, entry, r[0]))

    def test_the_late_remark_column_counts_the_right_questions(self):
        for name, total in (("states.tsv", 42), ("archive-railway/states.tsv", 23), ("five-books.tsv", 65)):
            out = io.StringIO()
            with redirect_stdout(out):
                rank.table(ROOT / "results" / name, [], 200)
            self.assertIn(f"| late remark, of {total} |", out.getvalue(), name)


if __name__ == "__main__":
    unittest.main()
