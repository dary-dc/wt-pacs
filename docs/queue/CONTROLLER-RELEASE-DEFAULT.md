state: started
started: 2026-12-26 03:44 UTC
heartbeat: 2026-12-26 03:51 UTC
by: s9ZSBxzH
outputs: (none yet)

## Plan

Decided: the release's default controller, from CONTROLLER-DECISION's first line as its review left it (`cubic-restart` in place of `bbr`).
Options, simplest first: (1) move `#[default]` to `CubicRestart` and fix what pins `bbr`; (2) also remove `bbr`/`bbr-bound` (ruled out: the decision keeps `bbr` for the lab and demos, `bbr-bound` opt-in).
What rode on `bbr` only: the initial window (240 000 B under `BbrConfig`, 12 000 B under Cubic: `defaults.md`'s row true again, review m5); the test at `server.rs:2401` that set `cubic-restart` because `bbr` was the default; no flag or deploy file names `bbr` (git grep). Ranked streams have no setting left: their cost under Cubic (B2) is named, not undone.
Edits: `tuning.rs`, `main.rs`, `server.rs` tests; `docs/defaults.md`, `docs/transport/design.md` (Decided row, Open T1), `docs/lines/transport.md`.
Checked by: the default tests fail with `#[default]` back on `Bbr` (mutation); `cargo test` for the server; `scripts/gate.sh --brief`; the line-doc size step on the merged tree.

## Resume

2026-12-26 03:51 UTC: code 4059f7ba7, docs 9a033f47d pushed on claude/controller-release-default. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/CONTROLLER-RELEASE-DEFAULT/gate.log; draft PR into claude/release-v0; line doc PR line; done
2026-12-26 03:50 UTC: code pushed on claude/controller-release-default 4059f7ba7 (default cubic-restart, tests, mutated). Next: docs/defaults.md, docs/transport/design.md, docs/lines/transport.md; gate; draft PR into claude/release-v0
2026-12-26 03:44 UTC: claimed. Next: the brief.

## Result
