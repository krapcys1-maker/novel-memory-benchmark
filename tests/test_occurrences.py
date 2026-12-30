"""Synthetic checks of dated evidence in the material actually shown to a reader."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run
import audit_order
from stories import passage_trace


def book(*texts):
    return [dict(number=i, date=f"Friday {3 + 7 * (i - 1)} January", text=text)
            for i, text in enumerate(texts, 1)]


def words(chapters, question):
    messages = [dict(op="chapter", **row) for row in chapters]
    messages.extend([dict(op="finish"), dict(op="ask", question=question)])
    result = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", ROOT / "engines/words.py"],
        input="".join(json.dumps(m) + "\n" for m in messages),
        capture_output=True, encoding="utf8", check=True, timeout=30,
    )
    *acks, reply = map(json.loads, result.stdout.splitlines())
    if acks != [{"ok": True}] * (len(chapters) + 1):
        raise AssertionError("incomplete write sequence")
    return reply["items"]


class Occurrences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.count = staticmethod(run.counter())

    def material(self, chapters, hits, question):
        view = run.show(chapters, hits, self.count, "Q01")
        message = run.rp.evidence(dict(label="Q01", ask=question), system=run.pv.SYSTEM,
                                  directions=run.pv.DIRECTIONS, view=view, count=self.count)
        # Exclude the question itself. It also names the requested date.
        _, material = message["prompt"].split(run.rp.SEPARATOR)
        self.assertEqual(material, view)
        return material

    def test_same_terms_and_clock_different_dated_statement(self):
        day, other = "Friday 3 January 2025", "Friday 10 January 2025"
        question = f"Who did Ada report as the west gate keeper on {day}?"
        west = "Ada reported that Tess was the west gate keeper on "
        east = "Lio reported that Hugh was the east gate keeper on "
        views = []
        for x, y in ((day, other), (other, day)):
            text = f"{west}{x}.\n{east}{y}."
            chapters = [dict(number=1, date="Friday 17 January", text=text)]
            view = self.material(chapters, words(chapters, question), question)
            self.assertEqual(view, "[chapter 1, Friday 17 January] " + text)
            self.assertIn(day, view)
            self.assertIn(west, view)
            # Exact line witness for these two invented statements only.
            self.assertEqual(any(line.endswith(west + day + ".") for line in view.splitlines()), x == day)
            views.append(view)
        self.assertEqual(Counter(views[0].split()), Counter(views[1].split()))
        self.assertEqual(self.count(views[0]), self.count(views[1]))

    def test_same_words_different_chapters_survive_until_the_budget_binds(self):
        a, b = "Mira now runs the print room.", "Owen now runs the print room."
        chapters = book(a, b, a)
        question = "Who runs the print room?"
        hits = words(chapters, question)
        self.assertEqual(hits, [dict(chapter=i, text=t) for i, t in enumerate((a, b, a), 1)])
        lines = [f"[chapter {c['number']}, {c['date']}] {c['text']}" for c in chapters]
        self.assertEqual(self.material(chapters, hits[::-1], question).splitlines(), lines)
        limit = self.count("\n".join(lines[:2]))
        with patch.object(run.display, "CAP", limit):
            short = self.material(chapters, hits, question)
        self.assertEqual(short.splitlines(), lines[:2])
        self.assertIn(a, short)
        self.assertNotIn(lines[2], short)

    def test_only_the_later_offset_can_witness_a_return_within_one_chapter(self):
        a, b = "Mira now runs the print room.", "Owen now runs the print room."
        chapters = book("\n\n".join((a, b, a)))
        index = run.display.BM25()
        index.add(**chapters[0])
        index.finish()
        hits = index.retrieve("Who runs the print room?")
        self.assertEqual(len(hits), 3)
        latest = [1, len(a) + len(b) + 4, len(chapters[0]["text"])]
        self.assertEqual(hits[2], latest)
        for selected, status in ((hits, "full"), (hits[:2], "absent")):
            view, meta = run.display.render(chapters, "passages", selected, self.count)
            self.assertIn(a, view)
            trace = passage_trace.trace(chapters, selected, self.count, view=view, metadata=meta)
            self.assertEqual(passage_trace.locate(trace, latest)["status"], status)
        # A text-only memory gives no offset to distinguish the two identical occurrences.
        memory = [dict(chapter=1, text=a)]
        material = run.show(chapters, memory, self.count, "Q01")
        self.assertEqual(audit_order.inspect_view(chapters, memory, material, self.count)["status"], "ambiguous")
