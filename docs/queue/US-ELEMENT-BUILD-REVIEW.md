# US-ELEMENT-BUILD-REVIEW

state: started
started: 2026-12-08 23:45 UTC
heartbeat: 2026-12-08 23:38 UTC
by: YaDDPVBQ
outputs: this file

## Resume
Claimed. Next: a fresh clone of claude/us-element-play at 9015766b7; the gate; the switch-off byte check against its
base 56d5d12ec (claude/release-v0 4c07d34da); the harness (lab/element/paths/) read for both arms alike.
Running (since 23:47): a fresh clone at /home/user/fresh, its setup (ingest/tools.sh, wasm-pack, openjph) and `scripts/gate.sh --quick`.
Read so far: the diff 56d5d12ec..9015766b7 of the product files; the switch-off paths are guarded. Found: every --lossy series'
metadata gains `sequenceHeader`; `--grey8 420` lossless now writes BT.709 (the committed grey420 golden predates it).
