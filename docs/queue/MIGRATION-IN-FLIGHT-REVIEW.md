state: started
started: 2026-12-21 15:11 UTC
heartbeat: 2026-12-21 15:17 UTC
by: 1tyhJSUh
outputs: (none yet)

## Plan

Decided by the row: a blind review of `migration-mechanics.md` §5 (`claude/migration-mechanics` ced06ed09, PR 579) against
MIGRATION-IN-FLIGHT's brief and plan; findings here; nothing merged.
1. Re-fetch RFC 9000 §2.2, §9, §13.3 and RFC 9002 §5, §6, §9.4; compare every quote verbatim.
2. Re-read quinn-proto at the version `Cargo.lock` pins (crate source): loss detection, PTO, migration's path reset,
   retransmit queue; check every code claim by file and function.
3. Redo every derivation ((a)'s 2R+d, 6R+d, the band, the 1 024 ms PTO) from the stated inputs.
4. Re-read the client (`downloader.js`, `consumer.js`) and the server's sending code at the commit named; check (c), (d).
5. Classify: blocker (a wrong claim the design would rest on), major, minor, nit; labels (theory/derived/measured) checked.
Checked by: each finding cites source text or file:line at a tag. If a blocker: append -FIX and -FIX-REVIEW rows.

## Resume

2026-12-21 15:17 UTC: Findings pushed (docs/queue/MIGRATION-IN-FLIGHT-REVIEW/findings.md: B1, m1–m3, n1–n3); fix rows appended, not before 15:20 (the earlier line's '15:35' should read 15:16). Next: ledger.py done.
2026-12-21 15:16 UTC: 15:35 UTC: quotes (17) verbatim OK, quinn lines OK, derivations redone; B1 found (release-v0 ships one stream per frame, asks first: §5(c) 'nothing can overtake' false there). Next: write findings, append -FIX rows.
2026-12-21 15:12 UTC: 15:13 UTC: sources fetched (RFC 9000/9002, quinn-proto 0.11.18/0.11.19 crates, hashes match). Next: check quotes, code lines, derivations of migration-mechanics.md §5 at ced06ed09.
2026-12-21 15:11 UTC: claimed. Next: the brief.

## Result
