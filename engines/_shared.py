"""What the engines here share: the line protocol, the language model that writes memories, and a clean standard output."""
import json, os, sys, time, urllib.error, urllib.request
sys.dont_write_bytecode = True
sys.stdin.reconfigure(encoding="utf8"); OUT = os.fdopen(os.dup(1), "w", encoding="utf8"); os.dup2(2, 1); sys.stdout = sys.stderr      # a library that prints must not disturb the protocol

def serve(add, finish, ask):
    """add(number, date, text), finish(), ask(question) -> [(chapter, text), ...] best first."""
    for line in sys.stdin:
        m = json.loads(line)
        if m["op"] == "chapter": add(m["number"], m["date"], m["text"]); answer = {"ok": True}
        elif m["op"] == "finish": finish(); answer = {"ok": True}
        else: answer = {"items": [{"chapter": int(c), "text": t} for c, t in ask(m["question"]) if t.strip()]}
        print(json.dumps(answer, ensure_ascii=False), file=OUT, flush=True)

def llm():
    """Address, key and name of the writing model: any service that speaks the chat completions form of OpenAI."""
    base, model = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/"), os.environ.get("LLM_MODEL")
    if not model or not os.environ.get("LLM_API_KEY"): sys.exit("set LLM_MODEL and LLM_API_KEY, and LLM_BASE_URL unless it is OpenAI")
    return base, os.environ["LLM_API_KEY"], model

def chat(system, prompt):
    base, key, model = llm(); body = json.dumps(dict(model=model, messages=[dict(role="system", content=system), dict(role="user", content=prompt)])).encode()
    r = urllib.request.Request(base + "/chat/completions", data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
    for wait in (5, 20, 60, None):
        try:
            with urllib.request.urlopen(r, timeout=600) as x: c = json.load(x)["choices"][0]; said = c["message"].get("content")
            if not isinstance(said, str) or not said.strip() or c.get("finish_reason") not in ("stop", None): sys.exit(f"no complete answer from the writing model: finish_reason {c.get('finish_reason')}")
            return said.strip()
        except urllib.error.HTTPError as e:
            if wait is None or e.code not in (408, 409, 429, 500, 502, 503, 504, 529): sys.exit(f"the model answers {e.code}: {e.read()[:300]!r}")
        except OSError as e:
            if wait is None: sys.exit(f"the model cannot be reached: {e}")
        time.sleep(wait)
