"""Offline date controls that work without the optional memory packages."""
import contextlib
import datetime as dt
import io
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import audit_clock as clock


def request(source, observation, current="2027-01-15"):
    text = (f"## New Messages\nuser: {source}\n\n\n## Observation Date\n{observation}"
            f"\n\n## Current Date\n{current}\n\n# Output:")
    return json.dumps(dict(
        messages=[dict(role="system", content="Extract notes."), dict(role="user", content=text)],
        response_format={"type": "json_object"},
    )).encode()


class Clock(unittest.TestCase):
    def setUp(self):
        self.book = [
            dict(number=1, date="Wednesday 31 December", text="A" * 3000 + "\n\nLast week it was open."),
            dict(number=2, date="Thursday 1 January", text="Last week it was open."),
        ]
        self.blocks = list(clock.blocks(self.book))
        self.good = [request(src, day.isoformat()) for day, src in self.blocks]

    def test_source_time_survives_a_host_clock_change(self):
        self.assertEqual([str(day) for day, _ in self.blocks], ["2025-12-31", "2025-12-31", "2026-01-01"])
        self.assertEqual(clock.audit_requests(self.book, self.good)["wrong_observation"], 0)
        for day, source in self.blocks:
            for host in ("2027-01-15", "2027-01-16"):
                body = request(source, day.isoformat(), host)
                self.assertEqual(clock.check_request(body, day, source), dt.date.fromisoformat(host))
                with self.assertRaisesRegex(ValueError, "differs"):
                    clock.check_request(request(source, host, host), day, source)

    def test_every_request_must_match_its_own_block_once(self):
        wrong = [request(src, "2027-01-15") for _, src in self.blocks]
        report = clock.audit_requests(self.book, wrong)
        self.assertEqual((report["requests"], report["wrong_observation"], report["matches_current"]), (3, 3, 3))
        for bad in ([], self.good[:-1], self.good + [self.good[-1]], self.good[::-1], self.good[:1] * 3):
            with self.assertRaises(ValueError):
                clock.audit_requests(self.book, bad)

    def test_correct_clock_cannot_substitute_a_date_from_the_next_line(self):
        day = "2025-01-17"
        west = "Ada reported that Tess was the west gate keeper on "
        east = "Lio reported that Hugh was the east gate keeper on "
        first, second = "Friday 3 January 2025", "Friday 10 January 2025"
        original = f"[Friday 17 January]\n\n{west}{first}.\n{east}{second}."
        swapped = f"[Friday 17 January]\n\n{west}{second}.\n{east}{first}."
        self.assertEqual(sorted(original.split()), sorted(swapped.split()))
        for own, other in ((original, swapped), (swapped, original)):
            self.assertEqual(list(clock.conflicts(own)), [])
            clock.check_request(request(own, day), dt.date.fromisoformat(day), own)
            with self.assertRaisesRegex(ValueError, "source block mismatch"):
                clock.check_request(request(other, day), dt.date.fromisoformat(day), own)

    def test_return_to_the_same_value_needs_a_third_write(self):
        first, second = "Mira now runs the print room.", "Owen now runs the print room."
        book = [dict(number=i, date=f"Friday {day} January", text=text)
                for i, (day, text) in enumerate(((3, first), (10, second), (17, first)), 1)]
        rows = list(clock.blocks(book))
        self.assertEqual([str(d) for d, _ in rows], ["2025-01-03", "2025-01-10", "2025-01-17"])
        bodies = [request(src, str(day)) for day, src in rows]
        self.assertEqual(clock.audit_requests(book, bodies)["wrong_observation"], 0)
        with self.assertRaises(ValueError):
            clock.audit_requests(book, bodies[:2])
        with self.assertRaisesRegex(ValueError, "source block mismatch"):
            clock.audit_requests(book, [*bodies[:2], bodies[0]])
        # Correct final source text with a copied first timestamp is a different failure.
        stale = request(rows[2][1], str(rows[0][0]))
        self.assertEqual(clock.audit_requests(book, [*bodies[:2], stale])["wrong_observation"], 1)

    def test_malformed_and_ambiguous_clocks(self):
        day, src = self.blocks[-1]
        good = self.good[-1]
        for body in (
            good.replace(b"Observation Date", b"Missing"),
            good.replace(b"2026-01-01", b"2026-02-31"),
            good.replace(b"## New Messages", rb"## Observation Date\n2026-01-01\n\n## New Messages"),
            good.replace(b'"messages":', b'"messages": [], "messages":'),
            good.replace(b'"user"', b'"assistant"'),
            good.replace(b"json_object", b"text"),
        ):
            with self.assertRaises(ValueError):
                clock.check_request(body, day, src)

    def test_weekday_check_and_scope(self):
        self.assertEqual(list(clock.conflicts("Friday 29 May 2026. Thursday 29 May 2025.")), [])
        self.assertEqual(list(clock.conflicts("Thursday, 29 May 2026.")), ["Thursday, 29 May 2026"])
        self.assertEqual(len(list(clock.conflicts("Monday 31 February 2026"))), 1)
        self.assertEqual(list(clock.conflicts("Thursday 29 May. Last week. 2026-05-29.")), [])

    def test_historical_reader_exposure(self):
        files = clock.published()["files"]
        self.assertEqual(len(files), 16)
        self.assertEqual(files["mem0-press-1.json.gz"], dict(inputs=62, affected=36, mentions=85))
        later = {n for n in files if n.split(".")[0].endswith(("-3", "-4"))}
        self.assertEqual(sum(f["mentions"] for n, f in files.items() if n not in later), 85)
        self.assertEqual({n: files[n]["affected"] for n in later if files[n]["affected"]}, {"mem0-press-3.json.gz": 3, "mem0-archive-3.json.gz": 1, "mem0-archive-4.json.gz": 3})

    def test_adapter_inputs_match_reconstructed_blocks(self):
        # Run the released chapter loop with a fake store and no external dependencies.
        chapters = json.loads((ROOT / "books/press-wrong.json").read_bytes())
        calls = []
        store = Mock()
        store.add.side_effect = lambda *a, **k: calls.append((a, k)) or {"results": []}
        modules = {name: Mock() for name in ("_shared", "torch", "mem0")}
        modules["mem0"].Memory.from_config.return_value = store
        modules["_shared"].llm.return_value = ("unused", "unused", "unused")

        def serve(add, finish, ask):
            for row in chapters:
                add(row["number"], row["date"], row["text"])

        modules["_shared"].serve.side_effect = serve
        with (
            tempfile.TemporaryDirectory() as home,
            patch.dict(os.environ, KEEP=str(Path(home) / "store")),
            patch.dict(sys.modules, modules),
            patch.object(sys, "path", list(sys.path)),
            patch("logging.getLogger"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            runpy.run_path(str(ROOT / "engines/mem0_oss.py"))
        expected = list(clock.blocks(chapters))
        self.assertEqual(len(calls), len(expected))
        for i, ((args, kwargs), (_, source)) in enumerate(zip(calls, expected)):
            self.assertEqual(args, ([dict(role="user", content=source)],))
            self.assertEqual(kwargs["metadata"]["block"], i)
            self.assertNotIn("timestamp", kwargs)

    def test_chapter_convention_and_block_sizes(self):
        for book in ("hotel", "press"):
            src = json.loads((ROOT / f"books/{book}-wrong.json").read_bytes())
            rows = list(clock.blocks(src))
            self.assertEqual(len(rows), 180)
            self.assertEqual(len(set(day for day, _ in rows)), 30)
            self.assertEqual(sorted(day for day, _ in rows), [day for day, _ in rows])
