state: done
started: 2026-12-21 15:52 UTC
heartbeat: 2026-12-21 15:57 UTC
by: yvTMS2yQ
outputs: claude/migration-mechanics bfb3a29e2 (§5 a5638b470), PR 579

## Resume

2026-12-21 15:56 UTC: §5 rewritten on release f76188be3, pushed a5638b470. Next: gate --quick --no-browser, line doc docs/lines/codecs.md, PR 579 body, ledger.py done.
2026-12-21 15:54 UTC: Read: findings, release f76188be3 link.rs/stream-shape/downloader, quinn 0.11.18/.19 (pto_count, BbrConfig 240 000 B). Next: rewrite §5 (b)(c)(d), table, §Fixtures, plain words on claude/migration-mechanics; push; PR 579 body; line doc.
2026-12-21 15:52 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: MIGRATION-IN-FLIGHT-REVIEW's B1, m1-m3, n1-n3 closed in §5 of docs/transport/evidence/migration-mechanics.md on claude/migration-mechanics (a5638b470, line doc bfb3a29e2), PR 579's body updated; not merged. Theory only, nothing run.
B1: server and client re-read at claude/release-v0 f76188be3 (a uni stream a frame, asks above fills, earlier fills above later; link.rs :46, :203, :215). A later fill frame can overtake one caught by the move in the first round trip; an ask goes before a lost fill's retransmission at any time (asks first, not the move); the next fill on the run's last index can send an overtaken frame again, the second copy dropped. Verdict holds, re-derived: a move delays, at worst re-sends a frame, breaks nothing. This corrects MIGRATION-IN-FLIGHT's Result ("re-sends bytes under per-frame only"): on the release it is the only shape.
m1: PTO is 1 024·2^k ms, k = pto_count carried from the dead old path unless the first new-path packet ACKs something new (quinn 0.11.18 mod.rs :224, :1691, :1835, :1502-1503, :1561-1562). m2: holes below the client's highest packet lost at t0 + R/2. m3: BBR on the release; correction to the review: quinn's BbrConfig default initial window is 240 000 B (200 x 1200, bbr/mod.rs :534, :648), not 12 000 B; a whole 262 144 B frame is then 3R + d (147-186-333 ms mobile, 99-111-144 ms Wi-Fi; derived, RTT band from one phone, one carrier, one host, eight rounds). n1-n3 closed.
Gate not run: the container lacks the WASM build (gate prerequisites); docs-only change, CI's run is the check.
For the owner: when a phone switches networks mid-download, the pictures that were on their way are noticed missing and re-sent on the new network within roughly a tenth to a third of a second. Because our released server sends each picture on its own stream, a later picture can arrive before the interrupted one, and occasionally one picture is sent twice; the viewer files pictures by number and drops the duplicate, so nothing shows wrong, only late. Next: MIGRATION-IN-FLIGHT-FIX-REVIEW.
