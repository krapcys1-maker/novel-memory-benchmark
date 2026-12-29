"""The inspection command must preserve the evidence the reader actually got."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_order as audit  # noqa: E402
import run  # noqa: E402


def hit(text, chapter=1):
    return dict(chapter=chapter, text=text)


def book(*texts):
    return [
        dict(number=i, date=day, text=t) for i, (day, t) in enumerate(zip(("Tuesday", "Friday"), texts), 1)
    ]


class Inspect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.count = staticmethod(run.counter())

    def render(self, chapters, hits):
        return run.show(chapters, hits, self.count, "unit")

    def inspect(self, chapters, hits):
        return audit.inspect_view(chapters, hits, self.render(chapters, hits), self.count)

    def test_nonadjacent_pairs_and_a_clean_view(self):
        parts = ["Mo took the key.", "It was red.", "The key went to Jo."]
        chapters = book("\n\n".join(parts), "The office closed.")
        correct = [*map(hit, parts), hit("The office closed.", 2)]
        hits = [correct[3], correct[2], correct[0], correct[1]]
        result = self.inspect(chapters, hits)
        self.assertEqual((result["pairs"], result["reversed"]), (3, 2))
        self.assertEqual(result["source_order"], [2, 3, 1, 4])
        self.assertEqual(result["source_sha256"], run.sha(self.render(chapters, correct).encode()))
        clean = self.inspect(chapters, correct)
        self.assertEqual(clean["reversed"], 0)
        self.assertEqual(clean["source_order"], [1, 2, 3, 4])

    def test_real_cut_moves_with_its_heading_and_never_grows(self):
        earlier = "Nora wrote " + "a word " * 2000 + "at midnight."
        later = "She signed."
        chapters = book(earlier + "\n\n" + later, "Yesterday.")
        hits = [hit("Yesterday.", 2), hit(later), hit(earlier), hit("Unseen note.")]
        view = self.render(chapters, hits)
        last, cut, other = view.split("\n")
        self.assertTrue(cut.startswith("[chapter 1, Tuesday] Nora"))
        self.assertTrue(cut.endswith(" [cut]"))
        self.assertNotIn("midnight", view)
        proposed = "\n".join((cut, last, other))
        result = self.inspect(chapters, hits)
        self.assertEqual(result["source_order"], [2, 1, 3])
        self.assertEqual(result["source_sha256"], run.sha(proposed.encode()))
        self.assertEqual(result["source_tokens"], self.count(proposed))
        self.assertLessEqual(result["source_tokens"], 2000)
        self.assertEqual(view, self.render(chapters, hits))

    def test_skip_a_whole_question_if_a_position_is_uncertain(self):
        for text, items, reason in (
            ("Rain. Rain.", ["Rain."], "ambiguous"),
            ("aaaa", ["aaa"], "ambiguous"),
            ("Rain.", ["Rain.", "Rain."], "overlap"),
            ("Cold rain.", ["Cold rain.", "rain."], "overlap"),
            ("It rained.", ["It was wet."], "unmatched"),
            ("Wet.\n[chapter 1, Tuesday] Dry.", ["Wet.\n[chapter 1, Tuesday] Dry."], "unmatched"),
            ("Dry.", [], "empty"),
        ):
            with self.subTest(items=items):
                result = self.inspect(book(text), list(map(hit, items)))
                self.assertEqual(result, {"status": reason})

    def test_hidden_suffix_cannot_disambiguate_or_complete_a_quote(self):
        prefix = "Once upon a time " * 800
        chapters = book(prefix + "blue.\n\n" + prefix + "red.")
        self.assertEqual(self.inspect(chapters, [hit(prefix + "red.")]), {"status": "ambiguous"})
        text = "Nora told us that " + "this " * 3000
        self.assertEqual(self.inspect(book(text + "blue."), [hit(text + "red.")]), {"status": "unmatched"})

    def test_recount_the_entire_alternative_and_decline_any_overrun(self):
        chapters = book("Left.\n\nRight.")
        hits = [hit("Right."), hit("Left.")]
        view = self.render(chapters, hits)
        proposed = self.render(chapters, hits[::-1])

        def count(s):
            return 2001 if s == proposed else self.count(s)

        self.assertEqual(audit.inspect_view(chapters, hits, view, count), {"status": "over_limit"})

    def test_replay_checks_traffic_questions_and_saved_prompts(self):
        chapters = book("Hello.")
        q = dict(label="Q03", ask="What was said?")
        hits = [hit("Hello.")]
        view = self.render(chapters, hits)
        m = run.rp.evidence(
            dict(q, label="Q01"),
            system=run.pv.SYSTEM,
            directions=run.pv.DIRECTIONS,
            view=view,
            count=self.count,
        )
        row = dict(
            label=q["label"], given=1, tokens=self.count(view), system=m["system"], prompt=m["prompt"]
        )
        ok = json.dumps({"ok": True})
        wire = [
            dict(sent=dict(op="chapter", number=1, date="Tuesday"), back=ok),
            dict(sent=dict(op="finish"), back=ok),
            dict(sent=dict(op="ask", question=q["ask"]), back=json.dumps(dict(items=hits))),
        ]

        def replay(data, sent):
            return list(audit.replay(chapters, [q], [sent], iter(data), self.count))

        self.assertEqual(replay(wire, row)[0]["status"], "checked")
        for changed in (dict(row, tokens=1), dict(row, prompt="edited"), dict(row, label="Q01")):
            with self.assertRaises(SystemExit):
                replay(wire, changed)
        for changed in (
            dict(wire[-1], sent=dict(op="ask", question="Different?")),
            dict(wire[-1], back=json.dumps(dict(items=[hit("Other.")]))),
        ):
            with self.assertRaises(SystemExit):
                replay(wire[:-1] + [changed], row)
        with self.assertRaises(SystemExit):
            replay(wire[1:], row)
        for wrong_length in (wire[:-1], wire + wire[-1:]):
            with self.assertRaises(ValueError):
                replay(wrong_length, row)

    def test_two_distinct_old_values_share_a_mark_and_refusal_stays_separate(self):
        questions = run.get(run.HERE / "key/press.json")["questions"]
        self.assertTrue(questions["Q20"]["apart"])
        for label in ("Q26", "Q46"):
            key = questions[label]
            old = key["marking"][2].split(";")
            self.assertEqual(len({old[0], old[-1], key["answer"]}), 3)
            for value, expected in (
                (old[0], "stale"),
                (old[-1], "stale"),
                (key["answer"], "good"),
                ("not known", "refusal"),
            ):
                given = [dict(label=label, reply="Q01: " + value)]
                marked = run.by_key("press", given)[label]
                self.assertEqual(marked["state"], expected)

    def test_actual_reference_messages_outside_the_late_group(self):
        count = self.count
        for book_name, extra in (("press", "Q42"), ("hotel", "Q15")):
            key = run.get(run.HERE / f"key/{book_name}.json")["questions"]
            late = {q for q, v in key.items() if v["late"]}
            self.assertEqual(len(late), 14)

            def messages(ed):
                views = run.get(run.HERE / f"key/{book_name}-passages-{ed}.json")
                return {
                    q: run.seen(
                        run.rp.evidence(
                            dict(label="Q01", ask=v["ask"]),
                            system=run.pv.SYSTEM,
                            directions=run.pv.DIRECTIONS,
                            view=v["view"],
                            count=count,
                        )
                    )
                    for q, v in views.items()
                }

            base = messages("wrong")
            for ed in ("silent", "twin"):
                changed = messages(ed)
                self.assertEqual(set(base), set(changed))
                self.assertEqual({q for q in base if base[q] != changed[q]}, late | {extra})
