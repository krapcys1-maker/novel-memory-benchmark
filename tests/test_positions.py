"""Synthetic author checks for paragraph selection in a new reader test."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_positions as positions


def example(windows):
    # All questions use the same chapter. Each marked row has a unique source position.
    paragraphs = [f"The ferry now docks at pier {n}." for n in range(1, 21)]
    book = [dict(number=1, date="Monday 3 March", text="\n\n".join(paragraphs))]
    questions, passages, marks = [], {}, {}
    for i, (start, length, target) in enumerate(windows, 1):
        label = f"Q{i:02}"
        question = f"Which pier is named in notice {target}?"
        questions.append(dict(label=label, ask=question))
        body = "\n\n".join(paragraphs[start - 1:start - 1 + length])
        passages[label] = dict(ask=question, view="[chapter 1, Monday 3 March]\n" + body)
        marks[label] = dict(group="updates", chapter=1, paragraph=target)
    return book, questions, passages, marks


class Positions(unittest.TestCase):
    def test_middle_even_when_ordinal_changes(self):
        report = positions.audit(*example([(1, 3, 2), (5, 5, 7), (11, 7, 14)]))
        self.assertEqual(report["overall"]["from_start"], {2: 1, 3: 1, 4: 1})
        self.assertEqual(report["overall"]["middle_left"], 3)
        self.assertTrue(positions.exceeds(report, 0.8))

    def test_vary_the_window_around_the_same_marked_sources(self):
        # Moving only the outer two hides a shared position three from the end.
        partial = positions.audit(*example([(2, 3, 2), (5, 5, 7), (8, 7, 14)]))
        self.assertEqual(partial["overall"]["from_end"][3], 2)
        self.assertTrue(positions.exceeds(partial, 0.5))
        report = positions.audit(*example([(2, 3, 2), (6, 5, 7), (8, 7, 14)]))
        self.assertEqual(report["overall"]["peak_share"], 1 / 3)
        self.assertFalse(positions.exceeds(report, 1 / 3))
        with self.assertRaises(ValueError):
            positions.exceeds(report, float("nan"))

    def test_fixed_from_end_and_even_middle(self):
        tail = positions.audit(*example([(1, 3, 3), (4, 4, 7), (9, 6, 14)]))
        self.assertEqual(tail["overall"]["from_end"], {1: 3})
        even = positions.audit(*example([(1, 4, 3), (5, 6, 8)]))
        self.assertEqual(even["overall"]["middle_left"], 0)
        self.assertEqual(even["overall"]["middle_right"], 2)

    def test_one_group_can_hide_another(self):
        args = example([(1, 4, 1), (6, 4, 6), (11, 4, 14), (16, 4, 19)])
        for label in ("Q03", "Q04"):
            args[-1][label]["group"] = "reports"
        report = positions.audit(*args)
        self.assertEqual(report["overall"]["peak_share"], 0.5)
        self.assertTrue(positions.exceeds(report, 0.8))

    def test_missing_duplicate_and_excluded_labels(self):
        args = example([(1, 4, 2), (6, 4, 7)])
        args[-1].pop("Q02")
        with self.assertRaises(ValueError):
            positions.audit(*args)
        args[-1]["Q02"] = {"exclude": "no update"}
        self.assertEqual(positions.audit(*args)["excluded"], 1)
        args[-1]["Q01"] = {"exclude": "no update"}
        with self.assertRaises(ValueError):
            positions.audit(*args)
        with self.assertRaises(ValueError):
            json.loads('{"Q01": {}, "Q01": {}}', object_pairs_hook=positions.unique)

    def test_bad_heading_clipped_missing_or_repeated_target(self):
        for kind in ("heading", "clip", "other", "duplicate", "ambiguous"):
            args = example([(1, 3, 3)])
            row = args[2]["Q01"]
            if kind == "heading":
                row["view"] = row["view"].replace("Monday", "Tuesday")
            elif kind == "clip":
                row["view"] = row["view"][:-1]
            elif kind == "other":
                args[-1]["Q01"]["paragraph"] = 4
            elif kind == "duplicate":
                row["view"] += "\n\n" + row["view"]
            else:
                args[0][0]["text"] += "\n\n" + args[0][0]["text"]
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                positions.audit(*args)
