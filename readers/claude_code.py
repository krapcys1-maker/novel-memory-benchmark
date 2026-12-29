"""One question to a Claude model through the installed and signed-in command `claude` (Claude Code): no tools, no settings, an empty folder, nothing kept.
  python readers/claude_code.py MODEL EFFORT      for example claude-haiku-5-5 high"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.stdin.reconfigure(encoding="utf8"); sys.stdout.reconfigure(encoding="utf8")
if len(sys.argv) != 3: sys.exit(__doc__)
found = shutil.which("claude") or sys.exit("the command claude is not installed"); exe = Path(found).parent / "node_modules/@anthropic-ai/claude-code/bin/claude.exe"      # on Windows the program itself, its wrapper mangles line ends
q = json.loads(sys.stdin.readline()); env = {k: v for k, v in os.environ.items() if not re.search("KEY|TOKEN|SECRET|PASSWORD|BASE_URL", k, re.I) and not k.upper().startswith("CLAUDE")}
with tempfile.TemporaryDirectory(prefix="reader-") as d:
    Path(d, "system.txt").write_text(q["system"], encoding="utf8", newline="\n")
    r = subprocess.run([str(exe if exe.exists() else found), "-p", "--model", sys.argv[1], "--effort", sys.argv[2], "--tools", "", "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence", "--output-format", "json", "--system-prompt-file", str(Path(d, "system.txt"))],
                       input=q["prompt"], capture_output=True, text=True, encoding="utf8", cwd=d, env=env, timeout=600)
try: e = json.loads(r.stdout)
except ValueError: sys.exit(f"the client gave no answer, exit code {r.returncode}: {r.stderr[-300:]}")
if e.get("is_error") or not isinstance(e.get("result"), str) or set(e.get("modelUsage") or {}) != {sys.argv[1]}: sys.exit(f"no usable answer: {e.get('subtype')} {str(e.get('result'))[:200]} {list(e.get('modelUsage') or {})}")
print(e["result"]); print(json.dumps(dict(seconds=e.get("duration_ms", 0) / 1000, usage=e.get("usage"))), file=sys.stderr)
