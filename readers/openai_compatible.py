"""One question to any service that speaks the chat completions form of OpenAI.
  python readers/openai_compatible.py MODEL [ADDRESS [KEYNAME]]      ADDRESS is https://api.openai.com/v1 unless given; the key is read from the environment variable KEYNAME, or READER_API_KEY. A model on this computer needs no key"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdin.reconfigure(encoding="utf8"); sys.stdout.reconfigure(encoding="utf8")
here = len(sys.argv) > 2 and urllib.parse.urlparse(sys.argv[2]).hostname in ("localhost", "127.0.0.1", "::1"); name = sys.argv[3] if len(sys.argv) == 4 else "READER_API_KEY"
if len(sys.argv) not in (2, 3, 4) or not (os.environ.get(name) or here): sys.exit(__doc__ + f"\n{name} is not set" * (len(sys.argv) in (2, 3, 4)))
q = json.loads(sys.stdin.readline()); base = (sys.argv[2] if len(sys.argv) > 2 else "https://api.openai.com/v1").rstrip("/")
r = urllib.request.Request(base + "/chat/completions", data=json.dumps(dict(model=sys.argv[1], messages=[dict(role="system", content=q["system"]), dict(role="user", content=q["prompt"])])).encode(), headers={"Content-Type": "application/json", "Authorization": "Bearer " + (os.environ.get(name) or "none")})
for wait in (5, 20, 60, None):
    try:
        with urllib.request.urlopen(r, timeout=300) as x: c = json.load(x)["choices"][0]
        said = c["message"].get("content")
        if not isinstance(said, str) or not said.strip() or c.get("finish_reason") not in ("stop", None): sys.exit(f"no complete answer: finish_reason {c.get('finish_reason')}")      # a fault of the service must not count against a memory
        print(said); break
    except urllib.error.HTTPError as e:
        if wait is None or e.code not in (408, 409, 429, 500, 502, 503, 504, 529): sys.exit(f"the model answers {e.code}: {e.read()[:300]!r}")
    except OSError as e:
        if wait is None: sys.exit(f"the model cannot be reached: {e}")
    time.sleep(wait)
