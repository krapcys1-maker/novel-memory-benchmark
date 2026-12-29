"""One question to a GPT model through the installed and signed-in command `codex` (Codex CLI): tools off, no settings, an empty folder, nothing kept.
  python readers/codex.py MODEL EFFORT [PROGRAM]      for example gpt-6-luna high. PROGRAM is the path of codex if it is not on the PATH"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.stdin.reconfigure(encoding="utf8"); sys.stdout.reconfigure(encoding="utf8")
if len(sys.argv) not in (3, 4): sys.exit(__doc__)
exe = sys.argv[3] if len(sys.argv) == 4 else shutil.which("codex") or sys.exit("the command codex is not installed")
OFF = "code_mode_host shell_tool shell_snapshot in_app_browser browser_use browser_use_external computer_use apps plugins remote_plugin tool_suggest multi_agent image_generation".split()
q = json.loads(sys.stdin.readline()); env = {k: v for k, v in os.environ.items() if not re.search("KEY|TOKEN|SECRET|PASSWORD|BASE_URL", k, re.I)}
with tempfile.TemporaryDirectory(prefix="reader-") as d:
    last = Path(d, "last.md"); a = [exe, "exec", "--json", "--sandbox", "read-only", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check", "--color", "never", "--cd", d, "-c", 'approval_policy="never"', "-c", 'forced_login_method="chatgpt"',
        "-c", 'web_search="disabled"', "-c", f'model_reasoning_effort="{sys.argv[2]}"', "--model", sys.argv[1], *[x for f in OFF for x in ("--disable", f)], "--output-last-message", str(last), "-"]
    r = subprocess.run(a, input=(q["system"] + "\n\n" + q["prompt"]).encode("utf8"), capture_output=True, cwd=d, env=env, timeout=600)
    events = [json.loads(x) for x in r.stdout.decode("utf8", "replace").splitlines() if x.startswith("{")]; said = last.read_text(encoding="utf8").strip() if last.exists() else ""
used = {(e.get("item") or {}).get("type") for e in events if e.get("item")} - {"agent_message", "reasoning", "error"}
if r.returncode or not said or used: sys.exit(f"no usable answer: exit {r.returncode} {sorted(map(str, used))} {[e for e in events if 'error' in str(e.get('type'))][-1:]} {r.stderr.decode('utf8', 'replace')[-300:]}")
print(said); print(json.dumps(next((e["usage"] for e in events if e.get("usage")), None)), file=sys.stderr)
