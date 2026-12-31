state: done
started: 2026-12-31 01:10 UTC
heartbeat: 2026-12-31 01:30 UTC
by: 7h7aP9si
outputs: claude/migration-what-decides-it, 92784a59c9, PR 1105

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

Done: draft PR 1105 (claude/migration-what-decides-it, PR 1104 merged in) into claude/release-v0, at 92784a59c9. Page: docs/transport/evidence/migration-by-the-system.md; cases: lab/migration/README.md §The second table.
Predictions pushed before any run (7e35c6c3bf). Six new cases 30 of 30 pass; the first table's 25 of 25 again; one mutant per case, 18 of 18 runs fail.
Measured: a writing client moves 6-12 ms after a route returns; over the 3 s idle limit it times out 1.0 s before the return; same address back: survives, no move; route change with wifi up: moves, longest wait 13-17 ms.
Receive-only: 26, 26, 13 of 40 moved at 10/50/100 ms spacing (predicted 20, 20, 10), 40 of 40 at full speed; the rest timed out. The miss is in the page, its cause untested.
gap-reader: the keep-alive fires into the gap and its probes double (qlog: +33, +66, +131, +260, +517 ms); move 22-382 ms after the return.
TCP: nothing sent over lte (IpOutNoRoutes 698-711, 0 packets): the brief's "sent again from the old address" missed; Linux route.c/ip_output.c quoted.
qlog: packet numbers go on across a move and restart at a reconnect; RFC 9000 §2, §2.2, §12.3 quoted; the brief's RFC 9002 §6.2 citation for flow-control resends corrected to RFC 9000 §13.3.
Not run: moves-ipv6 (this container's kernel has no IPv6). Gate --quick --no-browser stopped at prerequisites (WASM client unbuilt); comment budget, links, personal paths ok; CI on the PR is the gate's run. iproute2 and tcpdump were installed with apt for the run.
Fixture: one cloud container, Linux 6.18, 4 cores, veth, no loss or delay, debug build, up to 80 processes at once; behaviour only, no phone or radio.
For the owner: a reading client needs a keep-alive. Its length is the longest a reader waits after a network change (1.5 s here). Without one, a reader moves only if it happens to owe an acknowledgement at the cut.
