state: done
started: 2026-12-26 13:58 UTC
heartbeat: 2026-12-26 14:20 UTC
by: DMHx5SS1
outputs: claude/server-restart-reset, 89ff64769, PR 991

## Resume

2026-12-26 14:01 UTC: 89ff64769 head of PR 991 (fix ccffb8d1e + line doc). Local gate stops at prerequisites (no built WASM client here; not built, per step 6). Next: read CI on 89ff64769 by gh api, then done.
2026-12-26 13:59 UTC: ccffb8d1e pushed on claude/server-restart-reset (PR 991): B1 lock line, B2 quote as fenced code, m1 6-10 ms. Next: gate --quick locally, read CI on ccffb8d1e by gh api, line doc, done.
2026-12-26 13:58 UTC: claimed. Next: the brief.

## Result

Done: B1, B2 and m1 of SERVER-RESTART-RESET-ON-RELEASE-REVIEW closed on `claude/server-restart-reset`, PR 991, head `89ff64769`.
B1: `lab/Cargo.lock` gains the one line `"ring",` under `series-server` (from `cd lab && cargo metadata`); `cargo metadata --locked` accepts it.
B2: the `from_key` quote at `docs/transport/evidence/server-restart.md:18` is now a fenced `rust` block, verbatim from quinn-proto 0.11.19's
`src/cid_generator.rs` lines 113-114 (the source wraps after "set of", so the block keeps that break); `scripts/check_links.py` no longer reads it.
m1: "up 5-10 ms" now says 6-10 ms; recomputed from `rows.jsonl`'s `upMs` (6 to 10 over the 12 visits, measured).
Line doc: `docs/lines/transport.md` #991's entry notes the fix (`89ff64769`). No code, no run, no new setting.
Checked: CI on `89ff64769`, read by `gh api`: gate (product), gate (lab), gate (native), deploy, parts, gate-passed all success.
Local `scripts/gate.sh --quick` stops at its prerequisites (no built WASM client in this container; not built, per the procedure's step 6).
For the owner: the PR's two red checks came from bookkeeping, not from the fix itself. A lock file was missing one line,
and a link checker read a quoted code comment as a link. Both are fixed and every check passes now. The review row is next.
