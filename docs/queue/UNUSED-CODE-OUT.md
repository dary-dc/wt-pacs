state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 16:50 UTC
by: H4emFuCQ
outputs: claude/unused-code-out 4d87ce1ff, PR 639

## Plan

Decided (the owner, 12-22, §The removals brief): COMPLEXITY-SUMMARY item 12, as recommended there. Pieces, each a commit:
1. receiver: `update` kind and whole-series revisions above 1 refused by name; the older-revision refusal kept.
2. receiver: the empty `Downstream` hook out.
3. carrier: DELETE cancel and the one-shot POST refused; sender: the `transport` key out.
4. study DB: WAL and `busy_timeout` out (rollback journal, one writer).
5. `tools/check-fastpath` out (the server's banner already says `read_fast_path=`).
6. plain metadata: zstd only, sender and receiver.
7. server: a `?digest=` refused at once, no reopen.
8. server: one store a series (`SeriesTree` map) replaced by an open per session, the inode check kept.
Each first: grep that nothing outside the piece and its tests reaches it (lab/ included); anything the Rust ingest needs stays, named.
Checked by: each piece's tests updated or removed (named), the refusals tested and mutated, absence grep shown, `scripts/gate.sh` green, CI's gate read.
A piece that turns out reached is left and named in the Result.

## Resume

2026-12-22 16:46 UTC: 17:45: all pieces on claude/unused-code-out 56346fb4c, crate tests green. Running scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/UNUSED-CODE-OUT/gate.log; next: line doc, draft PR into claude/release-v0, CI read, done.
2026-12-22 16:38 UTC: 17:10: claude/unused-code-out 29c1c1716 pushed: digest refused at once. One store a series LEFT: disk-access.md §7 decides 'one index per series, never per session' with a pinning test, and read-ahead state is shared per open file. Receiver and carrier+sender pieces in flight; then docs, gate, draft PR.
2026-12-22 16:34 UTC: 16:55: plan pushed; branch claude/unused-code-out from release-v0 55da266aa (local). check-fastpath is reached by lab scripts (dockerread.py, workstation_run.sh, server_ab.sh): left, named. Next: receiver, carrier+sender, server pieces in parallel worktrees, then docs, gate, PR.
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

Done: `claude/unused-code-out` 4d87ce1ff, draft PR 639 into `claude/release-v0`; ingest, carrier, server +312 / −675 lines.
Taken out, each first grepped for a caller across the repository, lab/ included:
- receiver: `kind update`, a `series` past revision 1 and plain metadata refused by name; the `Downstream` hook, WAL and `busy_timeout` gone.
- carrier: DELETE gone; the one-shot POST refused.
- sender: the `transport` and `metadata` settings gone.
- server: `?digest=` refused before any open.
Kept and named:
- `check-fastpath`: three lab scripts run it.
- One store a series: disk-access.md §7 decides one index per series and a test pins it; the shared open file carries the read-ahead state.
- `Seen::Stored{latest:false}` and `audit.changes`.
- The Rust ingest needs none of the removed pieces.
Fixtures: tests on one 4-core cloud container, nothing timed. Tests: each removed or rewritten test is named in its commit. Six new refusal tests, each failed under a mutation. Crate suites are green.
Gate: `scripts/gate.sh` stops at its prerequisites here (no WASM build). The reachable steps were run by hand and are green: `docs/queue/UNUSED-CODE-OUT/gate.log`. check_links reports the base's three missing links, none of them new.
CI: gate.yml does not run on a PR into `claude/release-v0`, so CI's gate runs only after the merge.
For the owner, in plain words: code that nothing sent to or called is gone, and what it would have received is now refused with a clear reason. The live viewer's server behaves the same, except that a link carrying a digest is turned away without touching the disk. Two pieces turned out to be in use and stayed.
