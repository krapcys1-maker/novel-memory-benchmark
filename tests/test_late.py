"""Read-only answer matching for two public late remarks."""
import json
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_late as late
from audit_reading import Observation, Reading
import run


class LateClaims(unittest.TestCase):
    def test_distinct_references_share_the_same_official_state(self):
        chapters = run.get(run.HERE / "books/press-wrong.json")
        for label, earlier, current, claim in (
            ("Q26", (11, "school"), (21, "youth club"), (29, "library")),
            ("Q46", (10, "hemp string"), (18, "cotton tape"), (27, "raffia")),
        ):
            for (chapter, value), expected, match in (
                (earlier, "stale", "earlier"), (claim, "stale", "late"), (current, "good", "unmatched")
            ):
                self.assertIn(value, chapters[chapter - 1]["text"])
                given = [dict(label=label, reply="Q01: " + value)]
                self.assertEqual(run.by_key("press", given)[label]["state"], expected)
                self.assertEqual(late.classify(label, value, expected), (match, False))

    def test_whole_answers_only(self):
        self.assertEqual(late.classify("Q46", " Hemp  STRING. ", "stale"), ("earlier", False))
        self.assertEqual(late.classify("Q26", "To the library.", "stale"), ("late", False))
        for label, value in (("Q26", "The school and the library."), ("Q46", "Raffia and hemp string")):
            self.assertEqual(late.classify(label, value, "wrong"), ("both", True))
        for value in ("not raffia", "raffia?", "hemp string or raffia", "hemp string and not raffia",
                      "They use raffia.", "formerly hemp string", "cotton tape, not raffia", "string",
                      "Brown string", "hemp", "raffia\nmore", "raf\u200bfia", "raffia and hemp string and tape"):
            with self.subTest(value=value):
                self.assertEqual(late.classify("Q46", value, "stale"), ("unmatched", True))
        for value in ("school library", "school or library", "It goes to the school.", "raffia"):
            self.assertEqual(late.classify("Q26", value, "wrong"), ("unmatched", True))

    def test_review_is_independent_of_credit(self):
        self.assertEqual(late.classify("Q46", "Raffia.", "good"), ("late", True))
        self.assertEqual(late.classify("Q46", "not known", "refusal"), ("unmatched", False))
        self.assertEqual(late.classify("Q46", "not known, maybe raffia", "refusal"), ("unmatched", True))
        self.assertEqual(late.classify("Q46", None, "unreadable"), ("unmatched", True))

    def test_only_the_two_settled_labels_in_press_wrong(self):
        one = Observation("Q26", "settled", b"raw", "a", "Material", "school", None, "stale")
        two = replace(one, label="Q46", seen="b", answer="They use raffia.", state="wrong")
        other = replace(one, label="Q27")
        base = Reading("press", "wrong", "m", "a", None, (one, other, two))
        for edition in ("wrong", "wrong, the right passages"):
            report = late.report([(None, 1, replace(base, edition=edition))])
            self.assertEqual([(r["label"], r["match"], r["state"]) for r in report["rows"]],
                             [("Q26", "earlier", "stale"), ("Q46", "unmatched", "wrong")])
            self.assertEqual(report["counts"]["Q46"]["review"], 1)
            for raw in ("They use raffia", "Material", "school"):
                self.assertNotIn(raw, json.dumps(report))
        for change in (dict(book="hotel"), dict(edition="silent"), dict(edition="twin, the right passages"),
                       dict(rows=(one,)), dict(rows=(one, one, two)), dict(rows=(one, replace(two, group="disputed")))):
            with self.assertRaises(ValueError):
                late.report([(None, 1, replace(base, **change))])
