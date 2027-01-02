state: started
started: 2027-01-02 11:53 UTC
heartbeat: 2027-01-02 15:41 UTC
by: t1e2urAi
outputs: claude/list-under-cubic-again ae044ce05f, PR 1115 (draft)

## Plan

Decided by the brief: arms today and lists only at W 2, 4, 6 MiB, all under `cubic-restart` (the Cubic the first trial ran), links c725 and c55, interleaved.
1. Emulator check, before any row: `tc netem` in this container. Checked 11:58 UTC: `CAP_NET_ADMIN` held, `iproute2` installed for the check, but the kernel has no netem (`tc qdisc add dev lo root netem` answers "Specified qdisc kind is unknown"; tbf, htb, pfifo are there). So the relay (`lab/scripts/link_impair.py`) with its lateness rule, said so on the page.
2. Theory first, on the page: what is ahead of a wanted frame under Cubic at each W and today (the relay queue, cwnd, quinn's window), as sign and size per cell.
3. Protocol and predictions on the page, pushed before any counted row: the trial's rig (`against-today.mjs`) with arms TC, LC2, LC4, LC6; cells FLICK, JUMPS, BURST, OPEN-SCROLL, RETURN, SMALL (the ones that wait on the wire; memory paints left out, said why); the trial's rule and VOID rule.
4. Pilot 2 rounds uncounted, then counted rounds to n or the cut; rows pushed as they land.
5. Read, verdict with scope, owner paragraph; the rule "a new figure reaches the old choices" (grep docs/app, docs/native, docs/client); fix rows if a defect is found.
Checked by: the page's predictions against every cell; the reader script's test mutated if one is added.

## Resume

2027-01-02 15:41 UTC: 15:41 UTC: 6 rounds whole (240 visits, VOID 6), page results and verdict pushed; next: ledger page copy, line doc, size check, done.
2027-01-02 15:24 UTC: 15:24 UTC: counted rounds running, 218 of 240 visits pushed, VOID 5.
2027-01-02 14:54 UTC: 14:54 UTC: counted rounds running, 171 of 240 visits pushed, VOID 3.
2027-01-02 14:24 UTC: 14:24 UTC: counted rounds running, 124 of 240 visits pushed, VOID 2.
2027-01-02 13:54 UTC: 13:54 UTC: counted rounds running, 76 of 240 visits pushed, VOID 1.
2027-01-02 13:25 UTC: 13:25 UTC: counted rounds running, 30 of 240 visits pushed, VOID 0.
2027-01-02 13:05 UTC: 13:06 UTC: pilot read pushed at 6d8a557a68 (6 rounds asked, VOID 2/40 and 1/40); counted rounds 0-5 running into rows/under-cubic.jsonl (log /tmp/claude-0/run.log), about 27 min a round. Resume if cut: the rounds not whole in the rows, FIRST=<next> RUNS=<left>, same env as the pilot (TODAY=/home/user/today FX=/home/user/fx LINKS=c725,c55 ARMS=T,L2,L4,L6 CONGESTION=cubic-restart GESTURES=FLICK,JUMPS,BURST,RETURN bash lab/want-message/against-today.sh); builds: cargo build --release -p series-server (--features lab-levers here; default at 8f4e57e668), fixtures by series.mjs. Then read, verdict, page results.
2027-01-02 12:45 UTC: 12:45 UTC: pilot round 100 whole (40 visits, 0 VOID), round 101 running; rows pushed. Next: pilot read, counted rounds FIRST=0.
2027-01-02 12:24 UTC: 12:24 UTC: pinned pilot running, 0 VOID in its first 16 visits; rows pushed. Next: pilot read, counted rounds FIRST=0.
2027-01-02 12:14 UTC: 12:22 UTC: first pilot ran with node and Chromium on the relay's core (5 of 19 VOID), kept apart as rows/under-cubic-pilot-unpinned.jsonl; script now pins node to 0-2; pilot rerun from round 100 into rows/under-cubic-pilot.jsonl (log /tmp/claude-0/pilot.log). Next: pilot read, then counted rounds FIRST=0, OUT=rows/under-cubic.jsonl, same env, UNTIL 23:30 UTC.
2027-01-02 12:03 UTC: 12:04 UTC (the 12:20 above was a slip: it was 12:00): protocol, theory and predictions pushed at 478049f902 before any counted row; draft PR 1115 into claude/ordered-list-only-trial; pilot rounds 100-101 running (log /tmp/claude-0/pilot.log, rows lab/want-message/rows/under-cubic-pilot.jsonl). Next: the pilot's read (against_today.py --visits), then counted rounds FIRST=0 by against-today.sh, same env, OUT=rows/under-cubic.jsonl, UNTIL 2027-01-02 23:30 UTC.
2027-01-02 12:01 UTC: 12:20 UTC: rig at 3c1220027f (CONGESTION, L4); builds T 8f4e57e668 at /home/user/today, L lab-levers here; fixtures /home/user/fx (series.mjs); pilot rounds 100-101 running into lab/want-message/rows/under-cubic-pilot.jsonl (log /tmp/claude-0/pilot.log). Next: the page's theory and predictions pushed before any counted row; then the pilot's read and counted rounds 0.. by against-today.sh with ARMS=T,L2,L4,L6 CONGESTION=cubic-restart LINKS=c725,c55 GESTURES=FLICK,JUMPS,BURST,RETURN.
2027-01-02 11:53 UTC: claimed. Next: the brief.

## Result
