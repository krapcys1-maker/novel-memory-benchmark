"""Continuity of supplied excerpts and ordering of ranked memory returns."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run  # noqa: E402


class Passages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.count = staticmethod(run.counter())

    def check_blocks(self, chapters, view):
        # A heading starts a new excerpt even when the chapter number repeats.
        blocks = re.split(r"\n\n(?=\[chapter )", view)
        for index, block in enumerate(blocks, 1):
            heading, _, body = block.partition("\n")
            match = re.fullmatch(r"\[chapter ([1-9][0-9]*), (.+)\]", heading)
            self.assertIsNotNone(match, f"invalid heading in block {index}")
            number = int(match[1])
            self.assertIn(number, chapters)
            chapter = chapters[number]
            self.assertEqual(match[2], chapter["date"])
            self.assertTrue(body.strip(), f"empty block {index}")
            self.assertTrue(
                body.strip() in chapter["text"],
                f"block {index} is not continuous in chapter {number}",
            )

    def test_reference_blocks(self):
        for book in run.BOOKS:
            for edition in run.EDITIONS:
                chapters = run.get(ROOT / f"books/{book}-{edition}.json")
                by_number = {c["number"]: c for c in chapters}
                given = run.get(ROOT / f"key/{book}-passages-{edition}.json")
                for label, item in given.items():
                    with self.subTest(book=book, edition=edition, label=label):
                        self.check_blocks(by_number, item["view"])
                        self.assertEqual(self.count(item["view"]), item["tokens"])

    def test_two_true_lines_can_hide_a_gap(self):
        head = "[chapter 1, Friday]\n"
        text = "Is the ferry running?\n\nNo.\n\nCan we cross by train?\n\nYes."
        book = {1: {"date": "Friday", "text": text}}
        self.check_blocks(book, head + text)
        self.check_blocks(book, head + "Is the ferry running?\n\n" + head + "Yes.")
        with self.assertRaisesRegex(AssertionError, "not continuous"):
            self.check_blocks(book, head + "Is the ferry running?\n\nYes.")

    def test_within_chapter_rank_and_source_order(self):
        first, last = "The curtains are white.", "The curtains are blue."
        text = first + "\n\n" + last
        book = [dict(number=1, date="Sunday", text=text)]
        head = "[chapter 1, Sunday] "
        for ranked in ((last, first), (first, last)):
            with self.subTest(ranked=ranked):
                hits = [dict(chapter=1, text=s) for s in ranked]
                offsets = [[1, text.index(s), text.index(s) + len(s)] for s in ranked]
                actual = run.show(book, hits, self.count, "example")
                self.assertEqual(actual, head + ranked[0] + "\n" + head + ranked[1])
                literal, meta = run.display.render(book, "passages", offsets, self.count)
                self.assertEqual(literal, head + first + "\n\n" + head + last)
                self.assertEqual(meta["ranks"], [ranked.index(first), ranked.index(last)])

    def test_chapter_order_and_derived_notes(self):
        chapters = [dict(number=1, date="May", text="Rain."), dict(number=2, date="June", text="Sun.")]
        hits = [dict(chapter=2, text="Dry now."), dict(chapter=1, text="Wet."), dict(chapter=2, text="Warm.")]
        self.assertEqual(
            run.show(chapters, hits, self.count, "example"),
            "[chapter 1, May] Wet.\n[chapter 2, June] Dry now.\n[chapter 2, June] Warm.",
        )

    def test_budget_is_spent_in_rank_order_before_display(self):
        long = "Sun " * 3000
        chapters = [dict(number=1, date="May", text="Rain."), dict(number=2, date="June", text=long)]
        hits = [dict(chapter=2, text=long), dict(chapter=1, text="Rain.")]
        memory = run.show(chapters, hits, self.count, "example")
        literal, meta = run.display.render(chapters, "passages", [[2, 0, len(long)], [1, 0, 5]], self.count)
        self.assertEqual(meta["ranks"], [0])
        self.assertTrue(meta["cut"])
        self.assertEqual(memory, literal)
        self.assertTrue(memory.startswith("[chapter 2, June] Sun "))
        self.assertTrue(memory.endswith(" [cut]"))
        self.assertLessEqual(self.count(memory), 2000)
