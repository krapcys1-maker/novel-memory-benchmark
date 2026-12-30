"""Hindsight (vectorize-io), the unchanged server in its own container; only the writing model is outside.

Every chapter goes in whole and in order, with its date. After the last one the program waits until the server has finished everything it does in the background (this can take an hour: use --wait 21600). A question is one recall with
2,048 tokens, budget "mid" and the day after the last chapter as its time; everything else is left to the server. OBSERVATIONS=1 asks for the server's own summaries first.
Needs Docker. Set LLM_MODEL, LLM_API_KEY and, unless it is OpenAI, LLM_BASE_URL. KEEP=FOLDER keeps a list of everything stored and the server's log."""
import datetime, json, os, secrets, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import _shared
IMAGE = "ghcr.io/vectorize-io/hindsight@sha256:a0e937366261b8a8f20ebcaf13758c689c381dcbbf01684e4375c2787c8c666d"
base, key, name = _shared.llm(); keep = os.environ.get("KEEP"); box = "story-hindsight-" + secrets.token_hex(4); bank = "/v1/default/banks/story"; days = []; web = None
if keep: Path(keep).mkdir(parents=True)
def docker(*a, **k): return subprocess.run(["docker", *a], capture_output=True, text=True, encoding="utf8", errors="replace", **k)
def api(method, path, body=None, wait=900):
    r = urllib.request.Request(f"http://127.0.0.1:{web}{path}", method=method, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=wait) as x: return json.load(x)
def when(date):
    """The books give weekday, day and month. The year is the first from 2024 on in which the weekday fits and the days still rise."""
    word, day, month = date.split(); month = "January February March April May June July August September October November December".split().index(month) + 1
    for year in range(2024, 2040):
        try: t = datetime.datetime(year, month, int(day), 12)
        except ValueError: continue
        if t.strftime("%A") == word and (not days or t > days[-1]): return t
    sys.exit("no year fits " + date)
def start():
    global web; u = urllib.parse.urlsplit(base); inside, forward = base, ""
    if u.hostname in ("127.0.0.1", "localhost"):                                  # a model on this computer: the container reaches it through a small forwarder
        inside = f"http://127.0.0.1:{u.port}{u.path}"
        forward = f'''import socket,threading
s=socket.create_server(("127.0.0.1",{u.port}))
def pipe(a,b):
    try:
        while (x:=a.recv(65536)): b.sendall(x)
    except OSError: pass
    try: b.shutdown(1)
    except OSError: pass
while True:
    c,_=s.accept(); u=socket.create_connection(("host.docker.internal",{u.port}))
    for a,b in ((c,u),(u,c)): threading.Thread(target=pipe,args=(a,b),daemon=True).start()'''
    E = dict(HINDSIGHT_API_LLM_PROVIDER="openai", HINDSIGHT_API_LLM_MODEL=name, HINDSIGHT_API_LLM_BASE_URL=inside, HINDSIGHT_API_LLM_MAX_CONCURRENT="2", HINDSIGHT_API_LLM_TIMEOUT="300", HINDSIGHT_ENABLE_CP="false", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", DO_NOT_TRACK="1", LITELLM_LOCAL_MODEL_COST_MAP="True", OMP_NUM_THREADS="2", FWD=forward)
    r = docker("run", "-d", "--name", box, "--cpus", "2", "--memory", "4g", "--add-host", "host.docker.internal:host-gateway", "-p", "127.0.0.1::8888", "-e", "HINDSIGHT_API_LLM_API_KEY", *[x for k, v in E.items() for x in ("-e", f"{k}={v}")], "--entrypoint", "/bin/bash", IMAGE,
               "-c", 'if [ -n "$FWD" ]; then /app/api/.venv/bin/python -c "$FWD" & fi; exec /app/start-all.sh', env={**os.environ, "HINDSIGHT_API_LLM_API_KEY": key})
    if r.returncode: sys.exit("no container: " + r.stderr.replace(key, "[key]")[-400:])
    web = int(docker("port", box, "8888").stdout.split(":")[-1])
    for _ in range(150):
        try: api("GET", "/health", wait=5); return
        except OSError: time.sleep(2)
    sys.exit("the server did not start")
def stats():
    s = api("GET", bank + "/stats"); n = {k: s.get(k) for k in ("pending_operations", "pending_consolidation", "failed_operations", "failed_consolidation", "total_documents")}
    if any(type(v) is not int for v in n.values()) or n["failed_operations"] or n["failed_consolidation"]: sys.exit("Hindsight reports: " + json.dumps(n))
    return n
def add(number, date, text):
    days.append(when(date)); r = api("POST", bank + "/memories", dict(items=[dict(content=f"[{date}]\n\n{text}", timestamp=days[-1].isoformat() + "Z", document_id=f"chapter-{number:02d}", metadata=dict(chapter=str(number)))]))
    if r.get("success") is not True: sys.exit(f"chapter {number} was not taken: {r}")
    print("chapter", number, "taken", flush=True)
def finish():
    quiet = 0
    while quiet < 4: s = stats(); quiet = 0 if s["pending_operations"] + s["pending_consolidation"] else quiet + 1; time.sleep(8)
    if s["total_documents"] != len(days): sys.exit(f"Hindsight holds {s['total_documents']} of {len(days)} chapters")
    if keep: Path(keep, "stored.json").write_text(json.dumps(api("GET", bank + "/memories/list?limit=100000&offset=0"), ensure_ascii=False, indent=1), encoding="utf8")
def ask(question):
    more = dict(types=["world", "experience", "observation"], prefer_observations=True) if os.environ.get("OBSERVATIONS") == "1" else {}
    found = api("POST", bank + "/memories/recall", dict(query=question, max_tokens=2048, budget="mid", query_timestamp=(days[-1] + datetime.timedelta(days=1)).isoformat() + "Z", **more))["results"]
    chapter = {d.date().isoformat(): n for n, d in enumerate(days, 1)}; out = []
    for x in found:
        n = chapter.get((x.get("mentioned_at") or x.get("occurred_start") or "")[:10]) or (x.get("metadata") or {}).get("chapter")
        if not n: sys.exit("a memory without a chapter: " + json.dumps(x)[:300])
        out.append((int(n), x["text"]))
    return out
try: start(); _shared.serve(add, finish, ask)
finally:
    if keep: x = docker("logs", box); Path(keep, "server.txt").write_text((x.stdout + x.stderr).replace(key, "[key]"), encoding="utf8")
    docker("rm", "-f", "-v", box)
