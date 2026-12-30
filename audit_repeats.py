"""Compare two settled readings at the kit's reader boundary. No model calls."""

import argparse
import json
from collections import Counter
from pathlib import Path

from audit_reading import decode, load, published, require

VERSION = "reader-repeats-v1"
SETTINGS = "reader-settings-v1"


def typed(value):
    """Keep JSON types and array order, independent of object key order."""
    if isinstance(value, dict):
        return (dict, tuple((k, typed(value[k])) for k in sorted(value)))
    if isinstance(value, list):
        return (list, tuple(map(typed, value)))
    return (type(value), value)


def settings(path, reading):
    """One explicit, constant, non-secret configuration per reading."""
    if path is None:
        return None
    data = decode(Path(path).read_bytes())
    require(set(data) == {"version", "messages", "answers", "constant", "model", "client", "options"}
            and data["version"] == SETTINGS and data["constant"] is True,
            "expected complete, constant reader-settings-v1")
    require((data["messages"], data["answers"]) == (reading.messages, reading.answers),
            "settings belong to another reading")
    require(all(isinstance(data[k], str) and data[k].strip() for k in ("model", "client"))
            and isinstance(data["options"], dict) and data["options"], "missing reader settings")
    # Include every option. In particular False and 0 must not compare equal.
    return data["model"], data["client"], typed(data["options"])


def compare(left, right, left_settings=None, right_settings=None):
    require((left.book, left.edition) == (right.book, right.edition), "different book or edition")
    reader = None
    if left.reader is not None and right.reader is not None:
        if left.reader[0] != right.reader[0]:
            reader = False
        elif left.reader[1] and right.reader[1]:
            reader = left.reader[1] == right.reader[1]
    known = left_settings is not None and right_settings is not None
    params = left_settings == right_settings if known else None
    rows = []
    for a, b in zip(left.rows, right.rows, strict=True):
        require((a.label, a.group) == (b.label, b.group), "different question or scoring group")
        if a.wire != b.wire:
            status = "message_changed"
        elif reader is False:
            status = "reader_changed"
        elif params is False:
            status = "settings_changed"
        elif reader is None or not known:
            status = "parameters_unknown"
        else:
            status = "identical"
        rows.append(dict(
            label=a.label, group=a.group, input=status,
            reply_changed=None if a.reply is None or b.reply is None else a.reply != b.reply,
            answer_changed=None if a.answer is None or b.answer is None else a.answer != b.answer,
            states=[a.state, b.state], state_changed=a.state != b.state,
            credit_delta=None if a.group == "disputed" else int(b.state == "good") - int(a.state == "good"),
        ))
    require(rows, "no questions")
    return dict(book=left.book, edition=left.edition, same_reader=reader, same_settings=params,
                same_answer_file_content=left.answers == right.answers, rows=rows)


def report(pairs):
    counts = {}
    for pair in pairs:
        for r in pair["rows"]:
            c = counts.setdefault(r["input"], {}).setdefault(r["group"], Counter())
            c.update(pairs=1, answer_changed=int(r["answer_changed"] is True),
                     answer_unavailable=int(r["answer_changed"] is None),
                     reply_changed=int(r["reply_changed"] is True),
                     reply_unavailable=int(r["reply_changed"] is None),
                     state_changed=int(r["state_changed"]), gained=int(r["credit_delta"] == 1),
                     lost=int(r["credit_delta"] == -1))
    return dict(version=VERSION, counts=counts, comparisons=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("readings", type=Path, nargs="*")
    parser.add_argument("--left-settings", type=Path)
    parser.add_argument("--right-settings", type=Path)
    parser.add_argument("--published", action="store_true")
    args = parser.parse_args()
    if args.published:
        require(not (args.readings or args.left_settings or args.right_settings),
                "published readings have no per-call settings receipts")
        pairs = [dict(entry=entry, **compare(a, b)) for entry, a, b in published()]
    else:
        require(len(args.readings) == 2, "provide two reading directories or --published")
        x, y = args.readings
        require(not (x / "answers.jsonl").samefile(y / "answers.jsonl"), "same reading twice")
        a, b = load(x), load(y)
        pairs = [compare(a, b, settings(args.left_settings, a), settings(args.right_settings, b))]
    print(json.dumps(report(pairs), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
        raise SystemExit("STOPPED: " + str(error)) from None
