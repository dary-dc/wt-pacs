"""Exit 0 when ROWS holds a row of TOKEN and PHASE: has_row.py ROWS TOKEN PHASE"""
import json, sys

rows, token, phase = sys.argv[1:]
try:
    lines = open(rows).read().splitlines()
except FileNotFoundError:
    lines = []
sys.exit(0 if any((r := json.loads(l)).get("token") == token and r.get("phase") == phase for l in lines if l) else 1)
