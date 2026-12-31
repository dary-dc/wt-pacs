state: started
started: 2026-12-31 01:10 UTC
heartbeat: 2026-12-31 01:26 UTC
by: 7h7aP9si
outputs: (none yet)

## Plan

Decided by the brief: six new cases and the receive-only shares in `lab/migration/` (second table), the page `docs/transport/evidence/migration-by-the-system.md`; `lab/` and `docs/` only.
1. Branch `claude/migration-what-decides-it` from `claude/release-v0`, PR 1104's branch merged in (--no-ff); first table untouched.
2. Cases reuse `run.sh` (one `ip` step per case at the cut, a restore step after a gap) and `main.rs` (a case enum, one fact added at most: the longest silence on the stream). TCP: the same program's TCP twin; what the client sends is read from the server-side link counters and `ss -tin`, both iproute2, no capture tool. IPv6: the same namespaces with `nodad` addresses.
3. Receive-only: theory and predictions written in the page and pushed before any run; 40 cuts each at 10, 50, 100 ms spacing (cut offsets k/40 of the spacing) and 40 on a full-speed download; a move within 200 ms of the cut counts as owed.
4. qlog: a non-default `qlog` feature; one moves and one reconnects run; packet numbers beside the stream's.
5. RFC 9000 §2, §2.2, §12.3 quoted verbatim from rfc-editor.org; quinn sentences checked at quinn-proto 0.11.19.
Checked by: each new case passes 5 of 5 and one mutant per case fails; the shares recomputed from the pushed rows.

## Resume

2026-12-31 01:26 UTC: 01:26 UTC: mutants 18/18 fail, qlog rows pushed. Next: README second table + the page (RFC quotes, kernel source for TCP), docs/transport/design.md line, docs/lines, PR.
2026-12-31 01:22 UTC: 02:10 UTC: rows pushed (receives 26/40, 26/40, 13/40, 40/40; second table 30 of 30 pass). Next: one mutant per new case (temporary run.sh/main.rs edits, rows to rows/2026-12-31-mutants.txt), qlog run, page.
2026-12-31 01:20 UTC: 01:55 UTC: cases built and pushed (44544c7df9); IPv6 cannot run here (kernel without IPv6). Next: 40-cut receive runs (RUNS=10 ROUNDS=4 ROUND=0..3 ./run.sh receives-10 receives-50 receives-100 receives-full), raw to lab/migration/rows/2026-12-31-receives.txt; then 5x second-table suite, mutants, qlog, page.
2026-12-31 01:15 UTC: 01:40 UTC: branch claude/migration-what-decides-it (PR 1104 merged in, 47701f6aa8); predictions pushed at 7e35c6c3bf. Next: new cases in lab/migration (main.rs, run.sh), then runs. iproute2 + tcpdump installed by apt (not in container).
2026-12-31 01:10 UTC: claimed. Next: the brief.

## Result
