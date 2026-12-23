state: done
started: 2026-12-23 15:50 UTC
heartbeat: 2026-12-23 15:55 UTC
by: MZBLB9sX
outputs: no branch; reviewed claude/native-load-baseline 3f569f04e (PR 755); ledger 48c94050c findings

## Resume

2026-12-23 15:51 UTC: claimed 15:52; reading PR 755 (claude/native-load-baseline 3f569f04e) page docs/server/evidence/load-by-transport.md. Next: verify claims vs sources, findings to docs/queue/NATIVE-LOAD-BASELINE-REVIEW/findings.md on ledger
2026-12-23 15:50 UTC: claimed. Next: the brief.

## Result

Blind review of PR 755 (`claude/native-load-baseline` `3f569f04e`, `docs/server/evidence/load-by-transport.md`). **No blocker. Ready to merge: claude/native-load-baseline, 3f569f04e.** Not merged here, as the brief says.
* Pre-registered: yes. The page has no rows, and its protocol at `16bb20e46` differs from the tip only by one dropped row name.
* Sources checked: the same server code for `wt-pacs/1` (`server.rs:292–298`). quinn-proto 0.11.19 and quinn 0.11.11 from crates.io: an ACK every second packet, changed only by the peer's ACK_FREQUENCY; the client advertises `min_ack_delay`; the 30 s idle default; the `wait_idle` text.
* Every figure recomputed from its page; all match except m1. Each arm is at its best.
* Docs rules: no row name; line doc 10 715 B; no new unresolved link; comment budget ok. No CI ran (docs only).
* Minors, in `docs/queue/NATIVE-LOAD-BASELINE-REVIEW/findings.md`. m1: §2's session-cost RSS range is 5.24–12.04 MB, not 5.24–10.49. m2: transport-waste's loopback WebSocket rows had no lowat. m3: the kernel link's "police" form is unspecified. m4: the pilot does not check the clients at N = 64. m5: no `design.md` Open entry. m6: if P6 holds, the run appends a fix row for the WebSocket's dead reader. n1, n2: wording.
* m3, m4 and m6 are for NATIVE-LOAD-RUN's pre-count amendment.
* Fixtures: a reading of docs and source only; nothing measured.
*For the owner, in plain words:* the plan to measure each connection type's load on the server is sound, and it is written down before any test runs. Its numbers match the pages it cites, apart from one memory range that should read up to 12 MB. Before counting, the test run still has to fix two details: exactly how the policed link is built, and a check that the test machine can carry 64 browser readers. No owner decision needed.
