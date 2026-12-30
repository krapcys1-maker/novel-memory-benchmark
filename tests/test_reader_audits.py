"""Offline checks for repeatability and the evidential basis of an abstention."""
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

import audit_reading as data
import audit_refusals as basis
import audit_repeats as repeats
import run


def command(*args, ok=True):
    proc = subprocess.run([sys.executable, "-B", "-X", "utf8", *map(str, args)], cwd=KIT,
                          capture_output=True, encoding="utf8")
    if (proc.returncode == 0) != ok:
        raise AssertionError(proc.stdout + proc.stderr)
    return proc.stdout


def observation(view, label="Q05", group="unknown", state="good"):
    q = dict(label=label, ask="Who signed the register?")
    m = run.rp.evidence(dict(q, label="Q01"), system=run.pv.SYSTEM, directions=run.pv.DIRECTIONS,
                        view=view, count=data.counter())
    row = dict(m, label=label, tokens=data.counter()(view))
    return data.observe(q, group, row, "not known", "Q01: not known\n", state)


def reading(*rows):
    return data.Reading("hotel", "wrong", "m", "a", (("reader", "low"), (("reader", "x"),)), rows)


class RepeatChecks(unittest.TestCase):
    def setUp(self):
        self.row = observation("The register is open.", group="settled", state="refusal")
        self.a = reading(self.row)

    def test_text_class_and_points_are_distinct(self):
        for changes, answer, state, credit in (
            ({}, False, False, 0),
            (dict(reply="Q01: not known\r\n"), False, False, 0),
            (dict(answer="unknown", reply="Q01: unknown"), True, False, 0),
            (dict(answer="May", reply="Q01: May", state="stale"), True, True, 0),
            (dict(answer="Jo", reply="Q01: Jo", state="good"), True, True, 1),
            (dict(state="good"), False, True, 1),
        ):
            b = reading(replace(self.row, **changes))
            row, = repeats.compare(self.a, b, "fixed", "fixed")["rows"]
            self.assertEqual(row["input"], "identical")
            self.assertEqual(row["reply_changed"], "reply" in changes)
            self.assertEqual((row["answer_changed"], row["state_changed"], row["credit_delta"]),
                             (answer, state, credit))
            back, = repeats.compare(b, self.a, "fixed", "fixed")["rows"]
            self.assertEqual(back["credit_delta"], -credit)

    def test_each_input_component_and_missing_settings(self):
        for b, x, y, status in (
            (self.a, None, None, "parameters_unknown"),
            (self.a, "a", None, "parameters_unknown"),
            (replace(self.a, reader=None), "a", "a", "parameters_unknown"),
            (replace(self.a, reader=(("reader", "low"), ())), "a", "a", "parameters_unknown"),
            (replace(self.a, reader=(("reader", "high"), self.a.reader[1])), "a", "a", "reader_changed"),
            (replace(self.a, reader=(self.a.reader[0], (("reader", "other"),))), "a", "a", "reader_changed"),
            (self.a, "a", "b", "settings_changed"),
            (reading(replace(self.row, wire=self.row.wire + b" ")), "a", "a", "message_changed"),
            (reading(observation("The register was open.", group="settled")), "a", "a", "message_changed"),
        ):
            row, = repeats.compare(self.a, b, x, y)["rows"]
            self.assertEqual(row["input"], status)
        for b in (replace(self.a, book="press"), replace(self.a, edition="twin"),
                  reading(replace(self.row, label="Q02")), reading(), reading(self.row, self.row)):
            with self.assertRaises(ValueError):
                repeats.compare(self.a, b)

    def test_score_groups_and_missing_raw_text(self):
        held = replace(self.row, group="disputed", reply=None)
        unknown = replace(self.row, label="Q02", group="unknown")
        left = reading(held, unknown)
        right = reading(replace(held, state="good"), replace(unknown, state="good"))
        pair = repeats.compare(left, right, "a", "a")
        self.assertIsNone(pair["rows"][0]["credit_delta"])
        self.assertIsNone(pair["rows"][0]["reply_changed"])
        counts = repeats.report([pair])["counts"]["identical"]
        self.assertEqual(counts["disputed"]["gained"], 0)
        self.assertEqual(counts["unknown"]["gained"], 1)

    def test_sidecar_is_bound_and_typed(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "settings.json"
            original = dict(version=repeats.SETTINGS, messages="m", answers="a", constant=True,
                            model="demo", client="1", options={"temperature": 0, "seed": 1})
            def capture(**kw):
                path.write_bytes(json.dumps(dict(original, **kw)).encode())
                return repeats.settings(path, self.a)

            self.assertEqual(capture(), capture(options={"seed": 1, "temperature": 0}))
            for changes in (dict(model="other"), dict(client="2"), dict(options={"temperature": False, "seed": 1}),
                            dict(options={"temperature": 0, "seed": 2})):
                self.assertNotEqual(capture(), capture(**changes))
            for changes in (dict(version="other"), dict(model=""), dict(constant=False), dict(options={}),
                            dict(messages="stale"), dict(answers="stale"), dict(extra=True)):
                with self.assertRaises(ValueError):
                    capture(**changes)
            with self.assertRaises(ValueError):
                data.decode(b'{"options":{"seed":1,"seed":2}}')
            self.assertNotEqual(repeats.typed(data.decode(b"0.100000000000000001")),
                                repeats.typed(data.decode(b"0.1")))

    def test_instruction_and_evidence_boundary(self):
        q = dict(label="Q05", ask="Who signed the register?")
        body = json.loads(self.row.wire)
        m = dict(body, label="Q05", tokens=data.counter()(self.row.view))
        for change in (dict(system=body["system"] + " "), dict(tokens=1),
                       dict(prompt=body["prompt"].replace("signed", "lost")),
                       dict(prompt=body["prompt"] + run.rp.SEPARATOR + "secret")):
            with self.assertRaises(ValueError):
                data.observe(q, "settled", dict(m, **change), "unknown", None, "refusal")


class BasisChecks(unittest.TestCase):
    def setUp(self):
        self.text = "The signature was blotted out."
        self.view = "[chapter 2, Monday] " + self.text + " [cut]"
        self.item = observation(self.view)
        self.readings = [("fixture", 1, reading(self.item))]
        self.labels = basis.template(basis.candidates(self.readings))
        self.review = self.labels["reviews"][0]
        self.quote = dict(start=self.view.index(self.text), text=self.text)
        self.review.update(finding="basis_present", reason="The signature cannot be read.", quotes=[self.quote])

    def test_no_inference_from_nonempty_text_or_from_the_key(self):
        rows = [observation(run.pv.EMPTY), observation("No passages available. The door is red.", "Q06"),
                observation("Something related.", "Q07"), observation("Blue.", "Q08", state="wrong"),
                observation(run.pv.EMPTY, "Q09", "settled"), observation("Late.", "Q10", "disputed")]
        out = basis.report([(None, 1, reading(*rows))])
        self.assertEqual(out["counts"], {"empty": 1, "undetermined": 2})
        self.assertEqual(out["excluded"], dict(settled=1, disputed=1, unknown_without_credit=1))

    def test_review_is_per_exact_question_and_view(self):
        extra = observation(self.view + " Later.", "Q05")
        readings = self.readings + [("fixture", 2, reading(self.item)), ("other", 1, reading(extra))]
        self.assertEqual(len(basis.candidates(readings)), 2)
        for finding in ("partial", "basis_present", "unrelated"):
            self.review["finding"] = finding
            out = basis.report(readings, self.labels)
            self.assertEqual(out["counts"], {finding: 2, "undetermined": 1})
            self.assertNotIn(self.text, json.dumps(out))
        blank = basis.template(basis.candidates(readings))
        self.assertEqual(basis.report(readings, blank)["counts"], {"undetermined": 3})

    def test_stale_mixed_duplicate_and_invisible_reviews_fail(self):
        def bad(**changes):
            with self.assertRaises(ValueError):
                basis.report(self.readings, dict(self.labels, reviews=[dict(self.review, **changes)]))
        for field in basis.IDENTITY:
            bad(**{field: "different"})
        for changes in (dict(reason=" "), dict(finding="empty"), dict(quotes=[]), dict(finding="undetermined")):
            bad(**changes)
        for quote in (dict(start=0, text="[chapter"), dict(start=1, text="chapter"),
                      dict(start=self.view.index("[cut]"), text="[cut]"), dict(start=True, text="c"),
                      dict(start=-1, text="]"), dict(start=0, text="Who signed the register?"),
                      dict(self.quote, text=self.text + " Missing tail.")):
            bad(quotes=[quote])
        bad(quotes=[self.quote, self.quote])
        with self.assertRaises(ValueError):
            basis.report(self.readings, dict(self.labels, reviews=[self.review, self.review]))
        with self.assertRaises(ValueError):
            basis.report([(None, 1, reading(observation(run.pv.EMPTY)))], self.labels)

    def test_quote_in_two_places_requires_the_visible_occurrence(self):
        self.review["quotes"] = [dict(text=self.text)]
        self.assertEqual(basis.report(self.readings, self.labels)["counts"], {"basis_present": 1})
        item = observation(self.view + " " + self.text)
        readings = [(None, 1, reading(item))]
        self.review["seen"] = item.seen
        with self.assertRaises(ValueError):
            basis.report(readings, self.labels)
        self.review["quotes"] = [dict(text=self.text, start=item.view.rindex(self.text))]
        self.assertEqual(basis.report(readings, self.labels)["counts"], {"basis_present": 1})


class SavedRuns(unittest.TestCase):
    def test_published_messages_have_no_complete_parameter_receipt(self):
        pairs, reads = [], []
        for entry, a, b in data.published():
            pairs.append(repeats.compare(a, b))
            reads.extend(((entry, 1, a), (entry, 2, b)))
        counts = repeats.report(pairs)["counts"]
        self.assertEqual(set(counts), {"parameters_unknown", "message_changed"})
        same = counts["parameters_unknown"]["settled"]
        self.assertEqual([same[x] for x in ("pairs", "answer_changed", "state_changed", "gained", "lost")],
                         [279, 38, 2, 1, 0])
        self.assertEqual(basis.report(reads)["counts"], {"undetermined": 240})

    def test_settled_run_and_negative_controls(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "memory"
            # Ordinary evidence prompts, no calls. The simulated reply changes on one settled question.
            messages = []
            for q, _, _ in data.questions("press"):
                v = run.pv.EMPTY
                m = run.rp.evidence(dict(q, label="Q01"), system=run.pv.SYSTEM, directions=run.pv.DIRECTIONS,
                                    view=v, count=data.counter())
                messages.append(dict(label=q["label"], given=0, tokens=data.counter()(v),
                                     system=m["system"], prompt=m["prompt"]))
            base.mkdir()
            run.put(base / "messages.json", messages)
            digest = run.sha((base / "messages.json").read_bytes())
            run.put(base / "run.json", dict(kit=run.check(), book="press", edition="wrong", messages=digest))
            a, b = [base / "readings" / part for part in ("a", "b")]
            for folder in (a, b):
                folder.mkdir(parents=True)
                with (folder / "answers.jsonl").open("wb") as stream:
                    for m in messages:
                        said = "Rather Late" if folder == b and m["label"] == "Q54" else "not known"
                        row = dict(label=m["label"], seen=run.seen(m), reply=f"Q01: {said}\n",
                                   reader=["example", "--local"], files={"example": "a" * 64})
                        stream.write((json.dumps(row) + "\n").encode())
            command("judge.py", "settle", Path(d) / "review", "one", "two", a, b)
            for folder in (a, b):
                sig = run.get(folder / "judged.json")
                run.put(folder / "settings.json", dict(version=repeats.SETTINGS, messages=digest,
                        answers=sig["answers"], constant=True, model="fixture", client="1", options={"seed": 1}))

            def snapshot():
                return {p: run.sha(p.read_bytes()) for p in base.rglob("*") if p.is_file()}

            before = snapshot()
            pair = json.loads(command("audit_repeats.py", a, b, "--left-settings", a / "settings.json",
                                      "--right-settings", b / "settings.json"))
            self.assertEqual(pair["counts"]["identical"]["settled"]["gained"], 1)
            self.assertEqual(pair["counts"]["identical"]["settled"]["pairs"], 49)
            self.assertNotIn("--local", json.dumps(pair))
            command("audit_repeats.py", a, a, ok=False)
            check = json.loads(command("audit_refusals.py", "--reading", a))
            self.assertEqual(check["counts"], {"empty": 12})
            self.assertEqual(before, snapshot())
            for p in (a / "decisions.tsv", a / "marks.json", a / "answers.jsonl", base / "messages.json"):
                with self.subTest(p=p):
                    original = p.read_bytes()
                    p.write_bytes(original + b" ")
                    with self.assertRaises(ValueError):
                        data.load(a)
                    p.write_bytes(original)
            # Even a new matching file digest may not hide a cut line or a misbound reply.
            path = a / "answers.jsonl"
            original = path.read_bytes()
            seal = a / "judged.json"
            for damaged in (original[:-1], original.replace(run.seen(messages[0]).encode(), b"wrong", 1),
                            original.replace(b"not known", b"Mary", 1), original + original):
                path.write_bytes(damaged)
                seal.write_text(json.dumps(dict(run.get(seal), answers=run.sha(damaged))), encoding="utf8")
                with self.assertRaises(ValueError):
                    data.load(a)
                self.assertEqual(path.read_bytes(), damaged)
            self.assertFalse((a / "cut-off.txt").exists())
