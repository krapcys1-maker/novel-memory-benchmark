"""Offline checks for complete answers and explicit judge decisions."""
import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import judge
import run
from stories import forms


class Values(unittest.TestCase):
    def test_complete_value_and_near_miss(self):
        for book, label, good, alternatives in (
            ("press", "Q02", "seven", ["seven or 81", "not seven", "seven and 81"]),
            ("press", "Q13", "in Hull", ["not in Hull", "Hull or York"]),
            ("hotel", "Q07", "2-9-6", ["6-9-2", "6 9 2", "2, 6, 9"]),
            ("hotel", "Q39", "8 pm", ["8 am", "8 in the morning"]),
            ("hotel", "Q05", "not known", ["not known, 81", "unknown. My answer is 81"]),
        ):
            def state(text):
                return run.by_key(book, [dict(label=label, reply="Q01: " + text)])[label]["state"]

            with self.subTest(question=(book, label)):
                self.assertEqual(state(good), "good")
                for text in alternatives:
                    self.assertNotEqual(state(text), "good", text)

    def test_pattern_utility_defers_qualifiers_and_order_changes(self):
        for patterns, good, doubtful in (
            (["14"], "14", ["-14", "14 or 81", "14, 81", "14.5", "14%"]),
            (["2 9 6"], "2 9 6", ["6 9 2", "2 9 6 1", "2 or 9 or 6"]),
            (["red+fox|vixen !blue"], "red fox", ["fox red", "red fox blue", "red fox or vixen"]),
            ([], "not known", ["not known, 14", "14 but unknown", "not known or 14"]),
        ):
            rule = {"right": patterns, "old": []}
            self.assertEqual(forms.decision("legacy", rule, good), "right")
            for text in doubtful:
                self.assertNotEqual(forms.decision("legacy", rule, text), "right", text)
                self.assertNotEqual(forms.decision("review", rule, text), "right", text)


class CompleteReview(unittest.TestCase):
    """Use real answer files, review packets and receipts, with fixed judge replies."""
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.calls = []
        stack.enter_context(patch.object(judge.subprocess, "run", side_effect=self.respond))
        self.votes = self.root / "votes"
        self.out = self.root / "out"
        self.readings = [(self.out / "test").as_posix()]

    def respond(self, command, **kwargs):
        self.calls.append(json.loads(kwargs["input"])["prompt"])
        return SimpleNamespace(returncode=0, stdout=f"1 {command[-1]}\n".encode(), stderr=b"")

    def reading(self, entries):
        run.guess(self.out, "hotel")
        _, rows, self.folder = run.opened(self.out, "test")
        self.folder.mkdir(parents=True)
        with (self.folder / "answers.jsonl").open("x", encoding="utf8") as file:
            for row in rows:
                text = entries.get(row["label"], "not known")
                file.write(json.dumps(dict(label=row["label"], seen=run.seen(row),
                                           reply="Q01: " + text, reader=["fixture"], files={})) + "\n")
        _, where = judge.items(self.readings)
        self.ids = where[self.readings[0]][3]

    def ask(self, first, second):
        for name, decision in (("one", first), ("two", second)):
            judge.ask(self.votes, name, self.readings, ["fixture", name, decision])

    def settle(self):
        return judge.settle(self.votes, "one", "two", self.readings)[0]

    def third(self, decision):
        judge.third(self.votes, "last", "one", "two", self.readings, ["fixture", "last", decision])

    def resolve(self, label, decision):
        with (self.votes / "differ.tsv").open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.reader(file, "excel-tab"))
        row, = [r for r in rows if r[0] == self.ids[label]]
        row[1] = decision
        with (self.votes / "settled.tsv").open("w", encoding="utf-8-sig", newline="") as file:
            csv.writer(file, "excel-tab").writerows(rows)
        return row

    def state(self, label):
        return next(m["state"] for m in run.get(self.folder / "marks.json") if m["label"] == label)

    def test_two_refusals_do_not_credit_a_value(self):
        self.reading({"Q05": "Not known, but I think it says Welcome."})
        self.ask("refusal", "refusal")
        self.assertEqual(judge.load(self.votes, "one")[self.ids["Q05"]], "refusal")
        self.assertEqual(self.settle(), [self.ids["Q05"]])
        self.assertEqual(self.state("Q05"), "read")
        self.assertFalse((self.folder / "judged.json").exists())
        self.third("wrong")
        self.assertEqual(self.state("Q05"), "wrong")
        self.assertEqual(self.state("Q08"), "good")

    def test_incompatible_third_vote_needs_an_explicit_decision(self):
        self.reading({"Q05": "Not known, possibly Welcome."})
        self.ask("good", "wrong")
        with self.assertRaisesRegex(SystemExit, "by hand"):
            self.third("refusal")
        self.assertFalse((self.folder / "decisions.tsv").exists())
        self.resolve("Q05", "refusal")
        with self.assertRaisesRegex(SystemExit, "refusal requires"):
            self.settle()
        self.resolve("Q05", "wrong")
        self.assertEqual(self.settle(), [])
        self.assertEqual(self.state("Q05"), "wrong")

    def test_direct_decision_cannot_replace_the_missing_answer_with_a_refusal_vote(self):
        self.reading({"Q05": "Not known, but I think it says Welcome."})
        judge.mark(self.out, "test")
        with (self.folder / "to-decide.tsv").open(encoding="utf-8-sig", newline="") as file:
            row, = [r for r in csv.reader(file, "excel-tab") if r[0] == "Q05"]
        row[1] = "refusal"
        run.table(self.folder / "decisions.tsv", [row])
        with self.assertRaisesRegex(SystemExit, "the story has no answer"):
            judge.mark(self.out, "test")
        self.assertEqual(self.state("Q05"), "read")

    def test_valid_judge_agreement_and_answerable_refusal(self):
        self.reading({"Q05": "The wording is lost to us."})
        self.ask("good", "good")
        self.assertEqual(self.settle(), [])
        self.assertEqual(self.state("Q05"), "good")
        self.assertEqual(self.state("Q02"), "refusal")

    def test_no_point_from_a_truncated_answer(self):
        text = "Not known. " + "x" * 4000 + " My answer is Welcome."
        self.reading({"Q05": text})
        self.ask("good", "good")
        self.assertEqual(self.settle(), [self.ids["Q05"]])
        with self.assertRaisesRegex(SystemExit, "by hand"):
            self.third("good")
        self.assertEqual(self.calls, [])
        self.assertFalse((self.folder / "judged.json").exists())
        row = self.resolve("Q05", "wrong")
        self.assertEqual(run.bare(row[6]), text)
        self.assertEqual(self.settle(), [])
        self.assertEqual(self.state("Q05"), "wrong")

    def test_exact_limit_and_long_answer_in_same_reading(self):
        self.reading({"Q05": "x" * 3999 + "Z", "Q08": "y" * 4000 + "Z"})
        self.ask("good", "wrong")
        with self.assertRaisesRegex(SystemExit, "by hand"):
            self.third("wrong")
        self.assertEqual(len(self.calls), 3)
        for prompt in self.calls:
            self.assertIn("x" * 3999 + "Z", prompt)
            self.assertNotIn("y" * 4000, prompt)
        self.resolve("Q08", "wrong")
        self.assertEqual(self.settle(), [])
        self.assertEqual([self.state(q) for q in ("Q05", "Q08")], ["wrong", "wrong"])

    def test_previous_judge_cache_cannot_settle_new_answers(self):
        self.reading({"Q05": "My answer is Welcome."})
        self.ask("wrong", "wrong")
        path = self.votes / "one.json"
        who = run.get(path)
        del who["kit"]
        path.write_text(json.dumps(who), encoding="utf8")
        with self.assertRaisesRegex(SystemExit, "another kit"):
            self.settle()
        self.assertFalse((self.folder / "judged.json").exists())


if __name__ == "__main__":
    unittest.main()
