"""Run somebody else's memory where it can reach neither this folder, the network nor its own earlier questions.

  python isolated.py memory OUT BOOK EDITION FOLDER     FOLDER: the participant's files, with memory.py
  python isolated.py reader FOLDER                      prints the command to put after "--" in: python run.py read
  python isolated.py clean                              removes what this copy of the kit has left in Docker, nothing else
You may add --wait SECONDS (900, for one chapter or one answer), --total SECONDS (21600, for the whole run) and
--base IMAGE (python:3.12-slim, must be on this computer).

The book goes to one container. When the memory has ended, its store is taken out and sealed and the container is
deleted. Every question gets a new container with its own copy of the sealed store, one question, and is then
deleted with its copy. Containers have no network, no folder of this computer, a read-only system, no privileges and
no rights of root. They have no disk to write on: the store and /tmp lie in the container's own limited memory.
A container is a strong fence, not a proof: a fault in Docker or in the system could still be used against it.
"""
import io, json, queue, subprocess, sys, tarfile, threading, time, uuid
from pathlib import Path
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf8")
import run
from run import need, get, put, sha
LABEL = "novel-memory-benchmark=" + sha(str(run.HERE).lower().encode())[:16]; RUN = "novel-memory-run=" + uuid.uuid4().hex; NAME = "novel-memory-box:" + uuid.uuid4().hex[:16]; TESTED = "sha256:09f7da3bc104798d0afb40bc08d23ab2da20a76130cec1f2ef170848f5d85217"; END = [None]; LEFT = []
MIB = 1024 * 1024; REPLY, STORE, ERRORS = 4 * MIB, 256 * MIB, MIB      # one answer; all files of the store; what one container may write as errors
FENCE = ["--network", "none", "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "70", "--memory", "768m", "--memory-swap", "768m", "--cpus", "1",
         "--ulimit", "core=1:1",                                                # 1, not 0: with 0 Docker Desktop still saves the memory of a crashed program on Windows
         "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m,nr_inodes=10000", "--hostname", "box", "--log-driver", "none", "--label", LABEL, "--pull", "never"]
HOLD = ["--tmpfs", f"/store:rw,nosuid,nodev,size={STORE},nr_inodes=20010,uid=65534,gid=65534,mode=0700"]
SETUP = "FROM {base}\nCOPY --chown=0:0 app/ /app/\nRUN mkdir /store && chown 65534:65534 /store && chmod 700 /store\nENV HOME=/tmp http_proxy= https_proxy= no_proxy= HTTP_PROXY= HTTPS_PROXY= NO_PROXY=\nUSER 65534:65534\nWORKDIR /store\n"
PYTHON = ["python", "-I", "-B", "-X", "utf8"]; THEIRS = ["python", "-E", "-s", "-B", "-X", "utf8"]      # the submitted program may import the files beside it
# These three run inside, as the same powerless user as the memory. The first keeps the container, and with it the store, alive.
KEEP = "import time\nwhile True: time.sleep(3600)"
FILL = "import sys, tarfile\nt = tarfile.open(fileobj=sys.stdin.buffer, mode='r|'); t.extraction_filter = lambda m, p: m; t.extractall('/store')"
# First everything the memory left running is ended, so that the store cannot change while it is taken out. The first process of the container cannot be reached from inside.
STOP = "import os, signal, sys, time\ndef others():\n    n = []\n    for p in os.listdir('/proc'):\n        if p.isdigit() and int(p) not in (1, os.getpid()):\n            try: n += [p] if open(f'/proc/{p}/stat').read().rsplit(')', 1)[1].split()[0] not in 'ZX' else []\n            except OSError: pass\n    return n\nfor _ in range(100):\n    if not others(): break\n    try: os.kill(-1, signal.SIGKILL)\n    except ProcessLookupError: pass\n    time.sleep(0.05)\nelse: sys.exit('something of the memory cannot be ended')\n"
TAKE = STOP + "import tarfile\nt = tarfile.open(fileobj=sys.stdout.buffer, mode='w|'); t.add('/store', 'store'); t.close()"

def room(wait):
    """No single wait may outlive the whole run."""
    s = wait if END[0] is None else min(wait, END[0] - time.monotonic()); need(s > 0, "the whole run takes longer than --total allows"); return s

def over(why): need(False, "the whole run takes longer than --total allows" if END[0] is not None and time.monotonic() >= END[0] - 0.1 else why)

def docker(*a, data=None):
    try: p = subprocess.run(["docker", *a], input=data, capture_output=True, timeout=min(600, room(600)))
    except subprocess.TimeoutExpired: over(f"docker {a[0]} does not answer. Look at Docker, then run: python isolated.py clean")
    need(p.returncode == 0, f"docker {a[0]}: {p.stderr.decode('utf8', 'replace').strip()[-400:]}"); return p.stdout

def pack(folder, main):
    """Only plain files of the submission go in. A link could point at a key."""
    folder = Path(folder).resolve(); need(folder.is_dir() and (folder / main).is_file(), f"{folder} has no {main}"); need(folder != run.HERE and run.HERE not in folder.parents and folder not in run.HERE.parents, "a submission may not lie in this kit, nor this kit in it")
    found, size = [], 0
    for p in folder.rglob("*"):
        need(p.resolve() == p and (p.is_dir() or p.is_file()), f"{p.name}: links are not taken")
        if p.is_file() and "__pycache__" not in p.parts: found.append(p); size += p.stat().st_size; need(len(found) <= 2000 and size <= 100 * MIB, "a submission may have 2,000 files and 100 MB. Is an environment or a data folder in it?")
    files = {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(found)}
    return files

def image(files, base):
    """The base and the submitted files. Nothing else of this computer is sent."""
    seen = json.loads(docker("image", "inspect", base))[0]; found = TESTED if any(d.endswith("@" + TESTED) for d in seen.get("RepoDigests") or []) else seen["Id"]; stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as tar:
        for name, raw in {"Dockerfile": SETUP.format(base=base).encode(), **{"app/" + n: r for n, r in files.items()}}.items(): i = tarfile.TarInfo(name); i.size = len(raw); i.mode = 0o644; tar.addfile(i, io.BytesIO(raw))
    return docker("build", "-q", "--network", "none", "--label", LABEL, "-t", NAME, "-", data=stream.getvalue()).decode().strip(), found

def inner(raw):
    """The files below store/. Plain files and folders only."""
    out = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(raw)) as old, tarfile.open(fileobj=out, mode="w") as new:
        for m in old:
            need(m.isfile() or m.isdir(), f"{m.name}: a store may hold only plain files and folders"); m.name = m.name.partition("/")[2]; m.pax_headers.pop("path", None)
            if m.name: new.addfile(m, old.extractfile(m) if m.isfile() else None)
    return out.getvalue()

class Box:
    """One container. It lives as long as the `with` block."""
    def __init__(self, img, main, wait, log, store=None):
        self.wait, self.log = wait, log; self.trouble = None; self.id = docker("run", "-d", "--label", RUN, *FENCE, *HOLD, img, *PYTHON, "-c", KEEP).decode().strip()
        try:
            if store is not None: docker("exec", "-i", self.id, *PYTHON, "-c", FILL, data=store)
            self.child = subprocess.Popen(["docker", "exec", "-i", self.id, *THEIRS, f"/app/{main}", "/store"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE); self.lines = queue.Queue(2); self.errors = threading.Thread(target=self.complain, daemon=True); threading.Thread(target=self.listen, daemon=True).start(); self.errors.start()
        except BaseException: self.remove(); raise
    def __enter__(self): return self
    def __exit__(self, kind, *_):
        self.remove(); need(kind or not LEFT, "a container could not be removed, so no further question is asked")
    def remove(self):
        gone = False
        for _ in range(3):
            try: p = subprocess.run(["docker", "rm", "-f", "-v", self.id], capture_output=True, timeout=60); gone = p.returncode == 0 or b"No such container" in p.stderr
            except subprocess.TimeoutExpired: pass
            if gone: break
        if not gone: LEFT.append(self.id); print(f"NOT REMOVED: container {self.id[:12]}. Run: python isolated.py clean", file=sys.stderr)
        child = getattr(self, "child", None)
        if child:
            try: child.wait(timeout=20)
            except subprocess.TimeoutExpired: child.kill()
            self.errors.join(20)
    def complain(self):
        """Keeps the first MiB. The rest is read, so that the program is not held up, and thrown away."""
        space, cut = ERRORS, False
        while part := self.child.stderr.read1(65536):
            keep, space = part[:space], space - min(space, len(part))
            try:
                self.log.write(keep)
                if len(keep) < len(part) and not cut: cut = True; self.log.write(b"\n[the rest of these errors was not kept]\n")
                self.log.flush()
            except (OSError, ValueError) as e: self.trouble = self.trouble or f"stderr.txt could not be written: {e}"      # go on reading, or the program is held up
    def listen(self):
        while line := self.child.stdout.readline(REPLY + 1): self.lines.put(line)
        self.lines.put(b"")
    def talk(self, message, what):
        def send():
            try: self.child.stdin.write((json.dumps(message, ensure_ascii=False) + "\n").encode("utf8")); self.child.stdin.flush()
            except (OSError, ValueError): pass                                    # it has ended; the reading side sees that
        threading.Thread(target=send, daemon=True).start()
        limit = room(self.wait)
        try: back = self.lines.get(timeout=limit)
        except queue.Empty: over(f"{what}: no answer in {limit:.0f} seconds")
        need(back, f"{what}: the memory ended early, see stderr.txt"); need(back.endswith(b"\n") and len(back) <= REPLY, f"{what}: the answer is longer than 4 MiB or its line does not end")
        try: return json.loads(back.decode("utf8"))
        except ValueError: need(False, f"{what}: not one JSON line in UTF-8: {back[:200]!r}")
    def end(self, what):
        def close():
            try: self.child.stdin.close()
            except (OSError, ValueError): pass
        threading.Thread(target=close, daemon=True).start()                       # it waits as long as a message is still being sent
        try: code = self.child.wait(timeout=room(self.wait))
        except subprocess.TimeoutExpired: over(f"{what}: the memory does not end when its input closes")
        need(code == 0, f"{what}: the memory ended with an error ({code}), see stderr.txt"); 
        try: rest = self.lines.get(timeout=room(30))
        except queue.Empty: over(f"{what}: something of the memory still holds its output open")
        need(rest == b"", f"{what}: more output than one line for each message"); self.errors.join(room(30)); self.errors.is_alive() and over(f"{what}: something of the memory still holds its error output open"); need(not self.trouble, self.trouble)
    def store(self):
        p = subprocess.Popen(["docker", "exec", self.id, *PYTHON, "-c", TAKE], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); late = threading.Timer(room(self.wait), p.kill); late.daemon = True; late.start(); raw = p.stdout.read(2 * STORE + 1); late.cancel()
        if len(raw) > 2 * STORE: p.kill(); need(False, "the store is larger than it may be")      # a file can claim more than it holds
        try: code = p.wait(timeout=room(30))
        except subprocess.TimeoutExpired: p.kill(); code = None
        need(code == 0, "the store could not be taken out"); return inner(raw)

def memory(*a):
    try: memory_(*a)
    finally: subprocess.run(["docker", "rmi", NAME], capture_output=True)         # only the name of this run; an image that another run uses stays

def memory_(out, book, edition, folder, base, wait, total):
    END[0] = time.monotonic() + total; need(book in run.BOOKS and edition in run.EDITIONS, "which book, which edition?"); kit = run.check(); files = pack(folder, "memory.py"); chapters = get(run.HERE / f"books/{book}-{edition}.json"); questions = get(run.HERE / f"books/{book}-questions.json"); count = run.counter(); img, found = image(files, base); print("note: this is not the image that was tested, see docs/ISOLATED.md") if found != TESTED else None; out = run.new(out); rows, boxes = [], []
    with open(out / "stderr.txt", "xb") as log, open(out / "traffic.jsonl", "x", encoding="utf8", newline="\n") as traffic:
        def note(box, sent, back): traffic.write(json.dumps(dict(box=box.id[:12], sent={k: v for k, v in sent.items() if k != "text"}, back=back)) + "\n"); traffic.flush()
        with Box(img, "memory.py", wait, log) as box:
            for m in [dict(op="chapter", **c) for c in chapters] + [dict(op="finish")]: what = f"chapter {m['number']}" if m["op"] == "chapter" else "finish"; back = box.talk(m, what); note(box, m, back); need(back == {"ok": True}, f"{what} was not taken")
            box.end("the book"); store = box.store()
        with tarfile.open(fileobj=io.BytesIO(store)) as tar: inside = [m.name for m in tar if m.isfile()]
        need(inside, "the memory saved nothing in its folder; every question starts from that folder"); (out / "store.tar").write_bytes(store); seal = sha(store)
        for q in questions:                                                          # no question has left this program before this line
            with Box(img, "memory.py", wait, log, store) as box:
                m = dict(op="ask", question=q["ask"]); a = box.talk(m, q["label"]); note(box, m, a); box.end(q["label"]); boxes.append(box.id); hits = a.get("items") if isinstance(a, dict) else None
            need(isinstance(hits, list) and all(isinstance(h, dict) and set(h) == {"chapter", "text"} and type(h["chapter"]) is int and 1 <= h["chapter"] <= len(chapters) and isinstance(h["text"], str) and h["text"].strip() for h in hits), f"{q['label']}: expected items with chapter and text")
            view = run.show(chapters, hits, count, q["label"]); m = run.rp.evidence(dict(label="Q01", ask=q["ask"]), system=run.pv.SYSTEM, directions=run.pv.DIRECTIONS, view=view, count=count); rows.append(dict(label=q["label"], given=len(hits), tokens=count(view), system=m["system"], prompt=m["prompt"]))
    need(not LEFT and not docker("ps", "-aq", "--filter", f"label={RUN}").split(), "a container of this run is still there. Run: python isolated.py clean"); need(sha(store) == seal and len(set(boxes)) == len(questions), "a store or a container was used twice"); put(out / "messages.json", rows)
    put(out / "run.json", dict(kit=kit, book=book, edition=edition, memory=["isolated.py", img], files={n: sha(r) for n, r in files.items()}, messages=sha((out / "messages.json").read_bytes()), isolation=dict(base=base, base_id=found, fence=FENCE + HOLD, store=seal, files_in_store=inside[:50], containers=len(boxes) + 1)))
    t = sorted(r["tokens"] for r in rows); print(f"{len(rows)} questions, {len(boxes)} containers, one sealed store {seal[:16]}; tokens shown {t[0]} to {t[-1]}, middle {t[len(t) // 2]}; next: python run.py read")

def reader(folder, base): img, _ = image(pack(folder, "reader.py"), base); print(" ".join(["docker", "run", "--rm", "-i", *FENCE, img, *THEIRS, "/app/reader.py"]))

def clean():
    ids = docker("images", "-aq", "--no-trunc", "--filter", f"label={LABEL}").decode().split(); rest = docker("ps", "-aq", "--filter", f"label={LABEL}").decode().split()
    if rest: docker("rm", "-f", "-v", *rest)
    for i in sorted(set(ids)): docker("rmi", "-f", i)
    print(len(set(ids)), "images and", len(rest), "containers removed")

if __name__ == "__main__":
    a = sys.argv[1:]; o = {"--wait": "900", "--total": "21600", "--base": "python:3.12-slim"}
    for k in o:
        if k in a: i = a.index(k); need(len(a) > i + 1, f"{k} what?"); o[k] = a[i + 1]; del a[i:i + 2]
    need(all(o[k].isdigit() and int(o[k]) > 0 for k in ("--wait", "--total")), "--wait and --total take SECONDS")
    if len(a) == 5 and a[0] == "memory": memory(*a[1:], o["--base"], int(o["--wait"]), int(o["--total"]))
    elif len(a) == 2 and a[0] == "reader": reader(a[1], o["--base"])
    elif a == ["clean"]: clean()
    else: sys.exit(__doc__)
