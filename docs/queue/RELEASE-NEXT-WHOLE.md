state: done
started: 2026-12-27 00:20 UTC
heartbeat: 2026-12-27 02:12 UTC
by: PQJU2rj4
outputs: claude/release-next-whole cd94d98ec (rows e64156c69); docs/queue/RELEASE-NEXT-WHOLE/page.md; no PR

## Resume

2026-12-27 01:55 UTC: cellular 5 rounds pushed; wifi 3 of 5 rounds pushed, running detached (/tmp/rnw/all.sh). Next: summary.py per link, page.md, the fix row for the first picture under cubic-restart
2026-12-27 01:45 UTC: cellular 5 rounds pushed; wifi running detached (/tmp/rnw/all.sh). Next: summary.py per link, page.md
2026-12-27 01:26 UTC: cellular 0-2 and 16 of round 3 pushed (the first driver was stopped by a time limit); resumed detached: /tmp/rnw/all.sh (cellular 3-5 then wifi 0-5; run.mjs skips visits already in the rows). Next: summary.py per link and page.md
2026-12-27 01:15 UTC: cellular rounds 0-2 pushed; 3-4 running. Next: /tmp/rnw/drive.sh wifi 0 5, then summary.py and page.md
2026-12-27 00:55 UTC: cellular round 0 pushed; rounds 1-4 running (/tmp/rnw/drive.sh cellular 0 5, ~22 min a round). Next: /tmp/rnw/drive.sh wifi 0 5, then python3 lab/release-whole/summary.py per link and page.md
2026-12-27 00:47 UTC: edge round done (2 Gbit: 17/18 void, the host is bound below it); cellular rounds 0-5 running (/tmp/rnw/drive.sh cellular 0 5, rows pushed per round to lab/release-whole/rows/cellular.jsonl). Next: wifi 0 5, then summary.py and page.md
2026-12-27 00:34 UTC: harness lab/release-whole on claude/release-next-whole; protocol pushed at 91becd76a. Next: smoke the refused cell, then edge round, then cellular 5 rounds into lab/release-whole/rows/cellular.jsonl (arm trees /tmp/rnw)
2026-12-27 00:21 UTC: claimed; branch claude/release-next-whole from release-next edf816bd5 (local, not pushed yet). Next: check builds here (TS client, decoders, server) and the relay lab/scripts/link_impair.py; then the protocol
2026-12-27 00:20 UTC: claimed. Next: the brief.

## Result

Done. Measured: 3 arms, each with its own page and server, interleaved and seeded. v0 is `2c2fc1849`, g13 is gather 13 `f85ee6319` (which holds 972, 975 and 994), and next is `claude/release-next` `edf816bd5` (g13 plus PR 959). Six visits per arm, 5 rounds on cellular (103/19 Mbit/s, 46 ms) and then 5 on Wi-Fi (218 Mbit/s, 10 ms). The protocol was pushed first (`91becd76a`). The rows are on `claude/release-next-whole` `e64156c69`, harness `lab/release-whole/`; the page is `docs/queue/RELEASE-NEXT-WHOLE/page.md`; the summaries are recomputed by `summary.py`; the PR heads inside each arm are in `ancestry.txt`.
Gather 13 has no loss against v0. A server restart during the fill ends 1.6 s sooner on cellular (6.55 to 4.92 s) and 1.1 s sooner on Wi-Fi.
PR 959 has one loss, from its own list: the first picture of a fresh visit is 136 ms later on cellular, in 5 of 5 pairs (page medians 405 to 551 ms). *Derived:* that is the 12 000 B first flight. On Wi-Fi the gap is 13 ms. Its gains on cellular: steps shown in time during a 10 frames/s scroll go from 44 to 63 of 63, the restart improves another 0.5 s, and the first on-demand ask after 15 s idle is 199 to 155 ms.
Every frame was exact in every counted visit. Bytes sent per byte needed: 1.02 to 2.01, `next` 1.02 to 1.18 (*corrected 2026-12-27, RELAY-BYTES-BALANCE*: 1.02 to 1.18 was delivered bytes).
The same in all three arms: a reader refused by a full server gives up after 6 dials with "Opening handshake failed" and an uncaught page error, and does not recover within 30 s after the seat frees.
`docs/defaults.md`'s `redialMs, tries` row still says "5" without #979's new rule.
Appended: FIRST-PICTURE-UNDER-CUBIC-RESTART and its review (a larger first flight under cubic-restart, against bbr). It does not hold the merge.
Limits: one 4-core cloud container, headless Chromium with software WebGL, a userspace relay on the session only, and one synthetic 64-frame series of 0.97 MB a frame. The host is bound below 2 Gbit/s, and 9 of 90 Wi-Fi visits were void. The gate stops at its prerequisites here (no WASM client); the comment budget and the 12 288 B line-doc limit were checked by hand.
For the owner, in plain words: take gather 13 (yes). Take PR 959 too (yes): it makes restarts and fast scrolling on a phone better, and every frame stayed exact. The price is a first picture about a seventh of a second later on cellular. `--congestion bbr` takes that cost back without a new build, but it also takes back the gains. A queued row checks whether both can be kept.
