state: done
started: 2026-12-25 20:45 UTC
heartbeat: 2026-12-25 20:56 UTC
by: 6YKp47rr
outputs: claude/work-ledger, docs/queue/NATIVE-TRANSPORT-ARMS-REVIEW/findings.md at 9417b4b52; reviewed claude/native-transport-arms 106bdd98c, PR 900

## Plan

Decided: a blind review of `claude/native-transport-arms` (PR 900) at its tip, not merged.
1. Protocol before rows: the protocol commits (2834f9e0b, c373b0d79) against the first counted run's commit and time.
2. Rows are what the page says: the committed raw rows read against §11's counts, forms, arms.
3. Recompute: §11's ratios and outcome from the rows with the branch's own summary tool, and one by hand.
4. Each control arm at its best (the brief): HTTP/3, HTTP/2, WebSocket, raw QUIC clients and server ends read in `lab/native-arms`
   and `lab/htj2k-transports` for window sizes, controller, Nagle, frame sizes, buffering, connection reuse; name any setting lacking.
5. Claims inside the fixtures (Linux runners, relay, Chrome 158); code: mutants as said, nothing outside the brief changed.
Checked by: findings in `docs/queue/NATIVE-TRANSPORT-ARMS-REVIEW/findings.md`; blockers append a fix row and its review.

## Resume

2026-12-25 20:53 UTC: Summary recomputed byte-identical; found: mutants fired on one arm each and cubic never read (artifact 17862943664); next: comment budget, findings, fix rows
2026-12-25 20:48 UTC: Protocol commits precede counted run (c373b0d79 18:22:59 < run 18:23:03); recomputing summary.py into scratch; next: arm code in lab/native-arms, findings
2026-12-25 20:45 UTC: claimed. Next: the brief.

## Result

done: blind review of claude/native-transport-arms 106bdd98c (PR 900), not merged; two blockers, NATIVE-TRANSPORT-ARMS-FIX and its review appended; docs/queue/NATIVE-TRANSPORT-ARMS-REVIEW/findings.md.
Held: the protocol was pushed before the counted run (c373b0d79 at 18:22:59, run 51828616413 created 18:23:03); summary.md, aa/ and aa-wt/ recomputed byte-identical; §11's J times and "half to seven eighths" recomputed from the rows; the counted rows show bbr on 638 of 640 TCP visits (the 2 VOID), bbr banners on all QUIC visits, every frame exact, check 4 on 479 of 480 jumps. The verdict, C on every lossy form, stands.
Arms at their best (the brief's check): none is a straw man. NH2's windows equal Chromium 158's own HTTP/2 windows (read: 6 MB and 15 MB). nginx is set for priorities, the kernel's bbr, notsent_lowat 16384. NH3 runs on the server's own bbr. NWS is the product's fallback. The only gap is NH2 not running on the server's controller, and the page already names it.
B1: PR 900's deploy job fails (run 51838903357): lab/native-arms is a workspace member, but deploy/Containerfile does not copy it. CI's gate did run on PR 900, and is green.
B2: §11 says each mutant fired on each arm. In fact the run passes on the first visit that fires: ask-after-fill was shown on NQS only and digest on NQ only. cubic never showed check 1 reading a non-bbr controller (both visits timed out and nothing was read).
m1 to m4: run order in some table cells, two misplaced citations, Chromium's HTTP/2 windows now read, a row name in the line doc.
Fixtures: Linux GitHub runners, 20 Mbit/s relay, Rust libraries, Chrome 158, one series; nothing about a phone or a network change.
Line doc not edited: the reviewed branch is not this row's own; m4 goes to the fix row.
For the owner: the race's answer stands. Our QUIC ties HTTP/3 on the fill, and HTTP/3 and HTTP/2 jump in about half its time. The standard clients were set up fairly. Two things block the merge. The branch breaks the server image's build, which is a two-line fix. And the page claims every self-test was shown working on every client, when the run checked only one client each. That needs one short rerun, but no rerun of the race itself.
