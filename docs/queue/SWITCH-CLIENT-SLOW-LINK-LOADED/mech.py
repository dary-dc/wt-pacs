"""The mechanism run of protocol.md's addendum: 20 rounds, each `cause.py BIN OUT 1` for before and after in a seeded order.
usage: mech.py BIN_DIR OUT (BIN_DIR holds before-gap.bin and after-gap.bin)"""
import os, random, subprocess, sys
B, OUT = sys.argv[1:3]
here = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(20261227)
for r in range(1, 21):
    arms = ["before", "after"]; rng.shuffle(arms)
    for arm in arms:
        with open(OUT, "a") as f:
            f.write(f"# round {r} {arm}\n")
        subprocess.run([sys.executable, "-I", f"{here}/cause.py", f"{B}/{arm}-gap.bin", OUT, "1"], check=True)
