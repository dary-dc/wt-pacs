state: done
started: 2026-12-31 20:15 UTC
heartbeat: 2026-12-31 20:27 UTC
by: 7KvSR2eG
outputs: claude/work-ledger, ba62dbe75f, findings.md; no PR

## Resume

2026-12-31 20:26 UTC: raw rows pushed to docs/queue/MIGRATION-FIRST-PACKETS-LOST-REVIEW/ (rerun, watcher, mutants). Next: findings.md, the fix row and its review appended to docs/queue-migration-2026-12-30.md, ledger done
2026-12-31 20:19 UTC: rerun of the five cases done (lost-keep-alive 1 of 5 FAIL: given_up false); quinn 0.11.19 and RFC quotes checked. Next: lost-keep-alive RUNS=10 x2 for its rate, a 1 ms address watcher (scratch) to tell a sampling miss, then own mutants, findings
2026-12-31 20:16 UTC: claimed; built lab/migration at c3d531cf2e (iproute2 by apt). Next: cd lab/migration && ./run.sh lost-writes lost-padded lost-keep-alive lost-owed-ack writes-slowly, then read §8 against the rows, mutants, findings into docs/queue/MIGRATION-FIRST-PACKETS-LOST-REVIEW/ on the ledger
2026-12-31 20:15 UTC: claimed. Next: the brief.

## Result

Blind review of §8 and its five cases on `claude/migration-what-decides-it` at `c3d531cf2e` (PR 1105); fixture: another cloud container, Linux 6.18, veth, debug build, quinn-proto 0.11.19, behaviour only.
Rerun (*measured*): 24 of 25 pass; `lost-keep-alive` 1 failure in 70 runs (given_up false, wait 3,105 ms); the page's numbers recompute exactly from its rows.
The first flight was dropped, and only it (2 packets, 2,582 bytes = 2 × 1,263 payload; the client's packets counted arriving). Quinn sentences found at 0.11.19; RFC 9000 §8's quote verbatim; §8 decides nothing.
B1: `lost-owed-ack` passes with no run counted: the review's M4 (the drop on what the server receives) gives 5 of 5 `stayed`, exit 0.
B2: "given up" is sampled at the 10 ms send tick and asserted; the plan's count from quinn's own log was not built; the failure's cause is not told by the rows.
m1–m8: the timer is 3 × max(new, previous PTO); 0.11.14 at other lines; the 861 bar in IP bytes, 842 in payload; "owed acknowledgement" inferred; `lost-keep-alive`'s spread wider in 25 more runs (waits 3.11–6.05 s), moving the options table's derived figures about a second; the window of the bytes; the predictions' origin; a 3 s idle limit hides only some keep-alive runs.
Own mutants: 3/3, 3/3, 1/3, 0/5 (M4 survives), 1/3 (the run the drop covered). Cut: the README's results table, a copy of §8's.
MIGRATION-FIRST-PACKETS-LOST-FIX and its review appended. Findings and raw rows: `docs/queue/MIGRATION-FIRST-PACKETS-LOST-REVIEW/`.
For the owner: the simulation holds up when rerun: a client that keeps sending gets its connection back after quinn gives the first move up at about 3 s, one with nothing to send loses it. Two things in the test are loose: the case for the silent client would pass even if no run tested anything, and "given up" is read by sampling, which got one run in 70 wrong or saw something rarer. A fix row makes both checks exact; nothing about the client is decided.
