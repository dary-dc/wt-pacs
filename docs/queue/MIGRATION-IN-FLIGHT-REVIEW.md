state: done
started: 2026-12-21 15:11 UTC
heartbeat: 2026-12-21 15:17 UTC
by: 1tyhJSUh
outputs: findings docs/queue/MIGRATION-IN-FLIGHT-REVIEW/findings.md on claude/work-ledger; fix rows appended; PR 579 not merged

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

Done 2026-12-21 15:20 UTC: blind review of `migration-mechanics.md` §5 at `ced06ed09` (PR 579); findings in `docs/queue/MIGRATION-IN-FLIGHT-REVIEW/findings.md`; not merged.
Held: all 17 RFC 9000/9002 quotes verbatim in the sections named (texts re-fetched, same sha256 prefixes); every quinn-proto 0.11.18 line named (crate `a9746dbde176`; 0.11.19's diff touches none of them); every derivation redone (1 024 ms PTO, n = 5, the table's cells); the client at `ea5173268` as described.
**B1 (blocker)**: §5(c) reads the server at `ea5173268` (`--stream-mode shared`, one stream) and says `claude/release-v0` differs only in the client's generation check. False for the server: the release ships one uni stream a frame, asks ranked above fills, `--stream-mode` removed (`link.rs` :46, `docs/adr/stream-shape.md` "Adopted 2026-12-11"). So on the release a later frame can overtake one begun on the old path, an ask goes before a lost fill's retransmit, and the "per-frame only" re-send applies; the plain-words "none can overtake" is wrong there. The verdict "a move delays, breaks nothing" likely survives but must be re-derived on the release.
Minor: m1 PTO backoff (`pto_count`, per connection) can carry over from the dead path; m2 holes below the client's highest-received packet are declared lost at t₀+R/2; m3 the controller unnamed (release default `Bbr`). Nits n1–n3.
Appended: MIGRATION-IN-FLIGHT-FIX and -FIX-REVIEW; MIGRATING-CLIENT-DESIGN now needs the FIX-REVIEW instead of this row.
Fixtures: a reading only, nothing run; client and server at `ea5173268` and `claude/release-v0` `0318beb2d`; Chromium's receiver not read.
For the owner: the section's standards and library reading is right — lost bytes are resent over the new network within a few round trips, and a picture is never doubled or scrambled. But it describes the server's old one-stream shape; the release sends each picture on its own stream with requested pictures first, so after a move pictures can arrive out of order. The client files them by number, so this most likely only costs time, but the section must be redone on the release's server before the client design relies on it.
