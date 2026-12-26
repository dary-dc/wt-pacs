# usage: mut.py TESTFILE K — drops the K-th line holding "await answerAll(" (1-based); prints the line dropped
import sys
p, k = sys.argv[1], int(sys.argv[2])
lines = open(p).read().split("\n")
hits = [i for i, l in enumerate(lines) if "await answerAll(" in l]
i = hits[k - 1]
print(f"line {i+1}: {lines[i].strip()[:90]}")
lines[i] = "" if lines[i].strip().startswith("for (") or lines[i].strip().startswith("await") else None
assert lines[i] is not None, "unexpected shape"
open(p, "w").write("\n".join(lines))
