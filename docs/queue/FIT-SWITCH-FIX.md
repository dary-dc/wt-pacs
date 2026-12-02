state: started
started: 2026-12-02 21:52 UTC
heartbeat: 2026-12-02 21:58 UTC
by: pNP1nvK5
outputs: claude/fit-switch 4f2a679af (merge of claude/eval-release 8233112a7 at b06b10e48); no PR yet
## Resume

Done: the merge (b06b10e48); a late level picture let go (a6512f3a0); the level check on 24 frames with a revisit read
from the cache and ?window=v0 refused (4f2a679af); mutants: 23 of 24 killed, C2 equivalent (FIT-SWITCH-FIX/mutants.log,
runner mutants.py). Next: timed interleaved against claude/eval-release 8233112a7 with an A/A (default delivery) and
level on dbts_b1 (lab/resolution-preview/time.mjs; data: lab/av1/data, demo series via scripts/demo-series.sh);
scripts/gate.sh; the draft PR; FIT-SWITCH to done.
