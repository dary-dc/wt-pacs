"""Claim: a hold whose heartbeat line is empty is taken by another row 10 minutes after its `since`."""
import sys
from datetime import datetime, timezone
sys.path.insert(0, sys.argv[1])
import host
old = open(sys.argv[2]).read()
now = datetime(2026, 12, 11, 22, 20, tzinfo=timezone.utc)
try:
    f = host.held(old, "OTHER-ROW", now)
    print("taken:", f["held by"], "|", f["taken"])
except host.Refused as e:
    print("refused:", e)
