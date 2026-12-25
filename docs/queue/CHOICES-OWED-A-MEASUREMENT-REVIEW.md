state: done
started: 2026-12-25 20:30 UTC
heartbeat: 2026-12-25 20:35 UTC
by: 6AC71Lp6
outputs: claude/work-ledger: findings 64f0eaa49, line 4c4f7aea2; fix row KEEP-ALIVE-IDLE-CELL-FIX; no PR

## Plan

Blind review of CHOICES-OWED-A-MEASUREMENT (by hYZTD38H; this session wrote none of it): its page (ledger 10df81e5a)
and the four rows it appended (5fbd57fe2). A reading, nothing ran, so the measurement checks reduce to: is every quoted
line at `claude/release-v0` 9c7399ff8 and in quinn-proto 0.11.19 really there; is each *derived* number recomputable;
does each recommendation stay inside its scope; is a theory answer given where only a run could decide; do the appended
rows meet §Rules of this file (decision first, protocol before the run, CI-machines rule, at most four run rows).
Steps: (1) re-grep each quoted code line; (2) recompute 12 000 / 240 000 / 0.16 from quinn's source; (3) item 17's
senders and `exactClient`; (4) item 9's image against PR 803; (5) the appended briefs against the rules. Output:
`docs/queue/CHOICES-OWED-A-MEASUREMENT-REVIEW/findings.md`; ends "no blocker" or fix rows with reviews.

## Resume

2026-12-25 20:30 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25, a blind review of CHOICES-OWED-A-MEASUREMENT (page `10df81e5a`, rows `5fbd57fe2`), read at `claude/release-v0` `9c7399ff8` and quinn-proto 0.11.19 from crates.io. Nothing was run.
Holding: every quoted line for items 8, 12, 13 and 31; item 9's ancestry (PR 803 is in `9c7399ff8` and not in B5); quinn's 12 000 / 240 000 B and the 0.16 derived from them; the idle defaults; the rules (one run row, each row with its review).
Blocker B1: §10 says a read past 30 s closes the session, and KEEP-ALIVE-IDLE-CELL (Android Chromium) is built on that. `docs/adr/transport-idle-sessions.md` measured Chromium pinging every 15 s, alive at 180 s without a server keep-alive (headless 141, loopback, a 60 s server timeout). The native client sends no ping (`client/native/src/transport.rs:67`) and redials. Fix row: KEEP-ALIVE-IDLE-CELL-FIX and its review, appended.
Minors for the closing row: m1, the wake arm applies but throws (`controller` is undeclared), not an assert failure; m2, `end_stream`'s removal misses both transports' methods, three clauses and four other files; m3, `docs/transport/design.md:55` still says 12 000; m4, the SELinux module reaches every container_t on the host.
`docs/queue/CHOICES-OWED-A-MEASUREMENT-REVIEW/findings.md`. No PR, nothing to merge.
Plain words: the reading is right except for one claim. Chrome keeps its own connection alive while a reader reads. Our native client does not, and it can get its own keep-alive with no server change. The phone test is being re-aimed at that client.
