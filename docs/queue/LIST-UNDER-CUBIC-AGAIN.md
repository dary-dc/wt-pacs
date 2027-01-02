state: started
started: 2027-01-02 11:53 UTC
heartbeat: 2027-01-02 11:53 UTC
by: t1e2urAi
outputs: (none yet)

## Plan

Decided by the brief: arms today and lists only at W 2, 4, 6 MiB, all under `cubic-restart` (the Cubic the first trial ran), links c725 and c55, interleaved.
1. Emulator check, before any row: `tc netem` in this container. Checked 11:58 UTC: `CAP_NET_ADMIN` held, `iproute2` installed for the check, but the kernel has no netem (`tc qdisc add dev lo root netem` answers "Specified qdisc kind is unknown"; tbf, htb, pfifo are there). So the relay (`lab/scripts/link_impair.py`) with its lateness rule, said so on the page.
2. Theory first, on the page: what is ahead of a wanted frame under Cubic at each W and today (the relay queue, cwnd, quinn's window), as sign and size per cell.
3. Protocol and predictions on the page, pushed before any counted row: the trial's rig (`against-today.mjs`) with arms TC, LC2, LC4, LC6; cells FLICK, JUMPS, BURST, OPEN-SCROLL, RETURN, SMALL (the ones that wait on the wire; memory paints left out, said why); the trial's rule and VOID rule.
4. Pilot 2 rounds uncounted, then counted rounds to n or the cut; rows pushed as they land.
5. Read, verdict with scope, owner paragraph; the rule "a new figure reaches the old choices" (grep docs/app, docs/native, docs/client); fix rows if a defect is found.
Checked by: the page's predictions against every cell; the reader script's test mutated if one is added.

## Resume

2027-01-02 11:53 UTC: claimed. Next: the brief.

## Result
