"""The simplest memory: keeps every paragraph and searches for the words of the question. Copy this file to start your own."""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "parts")); sys.stdin.reconfigure(encoding="utf8"); sys.stdout.reconfigure(encoding="utf8")
from stories.display import BM25
index, text = BM25(), {}
for line in sys.stdin:
    m = json.loads(line)
    if m["op"] == "chapter": index.add(m["number"], m["date"], m["text"]); text[m["number"]] = m["text"]; answer = {"ok": True}
    elif m["op"] == "finish": index.finish(); answer = {"ok": True}
    else: answer = {"items": [{"chapter": c, "text": text[c][a:b]} for c, a, b in index.retrieve(m["question"])]}
    print(json.dumps(answer, ensure_ascii=False), flush=True)
