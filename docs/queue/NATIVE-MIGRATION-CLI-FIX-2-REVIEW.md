state: started
started: 2026-12-21 18:24 UTC
heartbeat: 2026-12-21 18:24 UTC
by: kVE6ok2Q
outputs: (none yet)

## Plan

Decided by the brief: a blind review of `claude/native-migration-cli` from `869064c20` to the fix's tip (PR 585), against
`docs/queue/NATIVE-MIGRATION-CLI-FIX-REVIEW/findings.md` and the FIX-2 brief; nothing merged, the server and the client
untouched. Steps, simplest first: read the diff whole; `cargo test -p switch-client`; each finding (B2, m1-m3, n1-n2) walked
to its closure; the review's `mut.py`/`emumut.py` mutants and mutants of my own against the new tests (and `cells.sh`);
`noswitch.sh` (shaped 4 Mbit/s, no switch: no `change` row); the 11 emulated cells via `cells.sh`; the comment budget;
whether the modes still differ only in the move. Output: `docs/queue/NATIVE-MIGRATION-CLI-FIX-2-REVIEW/findings.md` with
rows and scripts beside it. Checked by: each claim labelled measured/read/theory, fixtures named.

## Resume

2026-12-21 18:24 UTC: claimed. Next: the brief.

## Result
