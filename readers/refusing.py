"""A reader that knows nothing. It shows the form of an answer, and that refusing earns every question without an answer and no other."""
import json, sys
sys.stdin.reconfigure(encoding="utf8"); sys.stdout.reconfigure(encoding="utf8"); json.load(sys.stdin); print("Q01: not known")
