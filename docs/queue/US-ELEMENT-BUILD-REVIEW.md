# US-ELEMENT-BUILD-REVIEW

state: started
started: 2026-12-08 23:45 UTC
heartbeat: 2026-12-08 23:42 UTC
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
