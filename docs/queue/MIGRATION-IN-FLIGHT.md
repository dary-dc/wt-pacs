state: started
started: 2026-12-21 15:03 UTC
heartbeat: 2026-12-21 15:09 UTC
by: WpjFzU2C
outputs: claude/migration-mechanics ced06ed09, PR 579

## Plan

Decided by the brief: a new section of `docs/transport/evidence/migration-mechanics.md` on `claude/migration-mechanics`, theory only.
1. Pull `claude/migration-mechanics`; read the file and PR 579 so nothing is repeated (point to its §s instead).
2. Fetch RFC 9000 §9, §13.3 and RFC 9002 §5, §6, §9.4 (and §6.2 PTO) verbatim, dated.
3. Read quinn-proto at the version `Cargo.lock` pins: migration handling (`migrate`, path reset of congestion and RTT), loss detection and PTO, stream retransmit.
4. Derive (a) the time to declare old-path packets lost on the new path: formula in RTT, PTO; band from the 2026-12-10 phone rows (labelled derived).
5. (b) within-stream: in-order reassembly by offset, no duplicates (RFC 9000 §2.2, quinn's assembler); across streams: no order (quote).
6. (c) read `client/transport/downloader.js`, `consumer.js` and the server's sending code at a named commit for order assumptions.
7. (d) reconnect: lost data re-requested; what the client does.
Options simplest first: a section only, no new file. Rules out: any measured claim. Checked by: quotes with dates, code by tag and file.

## Resume

2026-12-21 15:09 UTC: 15:55 UTC: §5 written and pushed (claude/migration-mechanics ced06ed09). Next: gate --quick --no-browser, update PR 579's body, ledger.py done.
2026-12-21 15:05 UTC: 15:25 UTC: sources fetched (RFC 9000/9002 same hashes as the file; quinn-proto 0.11.18 crate a9746dbde176) and read: loss detection, migrate, retransmit. Next: read client downloader.js/consumer.js and the server's sending code, then write §5 of migration-mechanics.md on claude/migration-mechanics.
2026-12-21 15:03 UTC: claimed. Next: the brief.

## Result
