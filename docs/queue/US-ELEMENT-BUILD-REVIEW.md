# US-ELEMENT-BUILD-REVIEW

state: started
started: 2026-12-08 23:45 UTC
heartbeat: 2026-12-09 00:04 UTC
by: YaDDPVBQ
outputs: this file

## Resume
Done so far: the switch-off byte check (measured, below); the harness read against us-element.md 7.4 at 130618eaf.
Running: `scripts/gate.sh --quick` on the fresh clone /home/user/fresh at 9015766b7 (PYTHON a venv with ingest/requirements.txt,
meson and ninja from pip for ingest/tools.sh; fetch_xxh3.sh and fetch_openjph.sh run).
Found, a blocker (B1): E's MediaSource, its sourceopen and its init segment are made at the view worker's start, before the
connect that starts measure 1, where the protocol puts them inside; our decoder is made inside. Fix drafted (the source made
at the connect), not pushed: view-worker.js, element.js. Next: the gate's result; the fix on claude/us-element-play with
rules.mjs green and an interleaved E-arm first-picture run, tip against fix, on rules.mjs's synthetic ramp.

## Findings (in progress)

**Gate, fresh clone at 9015766b7, run 1** (`--quick`, PYTHON a venv with `ingest/requirements.txt`): stopped at
`client/viewer/run_check.sh`, `FAIL 50: back to slices, 16 px up moved 48 to 48` (the finger check). The known flake of
`docs/queue/GATE-FLAKES.md` item 5, whose fix a47b2f626 this branch carries; `finger-check.mjs` alone passed 3 of 3 here; the
branch's diff does not touch it. Run 2 started 00:2x UTC, the element's step not yet reached in run 1.

**Switch off, the incumbent** (*measured*, this host, the ingest at 56d5d12ec against 9015766b7, one synthetic 8-bit and one
10-bit set from `lossy_test.py`'s `source()`, 10 frames of 64 x 48): `--lossy 8 8`, `--lossy 8 1` and 10-bit `--lossy 8 8`: every
payload and digest file byte-identical; metadata gains one key, `sequenceHeader`, nothing else changed (read by `element.js`
alone). Lossless AV1 and HTJ2K by default: byte-identical, metadata identical. **`--grey8 420` lossless: 10 of 10 payloads
differ** (now BT.709 written), decoded digests and metadata identical. The page with the switch off: every new path guarded
(read), no element module fetched (`list.test.mjs` and `rules.mjs` claim it).
