state: done
started: 2026-12-12 15:32 UTC
heartbeat: 2026-12-12 15:34 UTC
by: AfVvjwNK
outputs: findings here; raw re-reads in docs/queue/SLOW-LOAD-CAUSE-FIX-REVIEW/ (burst.py, crawl.py, review.txt); claude/slow-load-cause 203fae944 (line doc: re-review done); nothing merged, no PR
## Resume
2026-12-12 15:34 UTC: **done**, no blocker. Nothing to resume.
2026-12-12 15:32 UTC: claimed (SLOW-LOAD-CAUSE-FIX done 15:31).
## Result

Fixtures and limits: HOST-OUTAGE-LONG run 2 (2026-12-11, one GitHub-hosted runner, westus3, 4 vCPU, headless Chromium, `jump.mjs` cell O, 15 frames of `dbts_b1`); the host at `621caeaa5` (`cubic-restart`), path about 53 Mbit/s, no claim past it; the server's 1 s rows of c1-c6 on `lab-host/results`, re-extracted here, and `HOST-OUTAGE-LONG/net-check-run2-48720816182.txt`. Reviewed blind: `claude/slow-load-cause` `a3325d9c1` against `0857f4fc7`, and SLOW-LOAD-CAUSE.md's Result. Nothing run against the host. Sources: quinn-proto 0.11.19 from crates.io, and the two patches the host built it with.

* **Correction 1 holds** (code reading): `connection/mod.rs` 1805-1806 "if lost_ack_eliciting { self.stats.path.congestion_events += 1;" and `congestion/cubic.rs` 174-179 "sent <= recovery_start_time" quoted right. The host's `cubic-restart` (`server/src/transport/restart.rs` at `621caeaa5`) wraps that Cubic and, after a silence, rebuilds instead of cutting: still at most one window change per counted event, so "an upper bound on cuts" stands.
* **Correction 2 holds** (measured, re-found from the raw rows): 128 of the 129 sessions over 30 MB lost; their counted events per lost packet are 0.09-0.21 (median 0.15), their largest one-second loss 0.8-7.1 k packets, sent at a median 88 Mbit/s in that second (derived, above the path). The crawlers: 0.84 and 0.87. The six at 8-23 % after their first 5 s kept 1.5-14.5 MB windows.
* **Correction 3 holds** (measured): round 151 is the last line before "net-check: 2 of 152 checks failed"; round 99 has fillMs 81786 and a failedUtc; c3's `outage.jsonl` has "session": 280. The nit (median RTT 170-171 ms) is corrected too.
* Nit n1: "every second" is 543 of 596 and 550 of 596 seconds with a loss (91-92 %). Nit n2: the quoted 0.08-0.20 and 1.5-3.1 k are the top-loss sessions'; over all 129 the ranges are 0.09-0.21 and 0.8-7.1 k. Nit n3: the line numbers are upstream's; the host's patches add about ten lines earlier in `connection/mod.rs`, not on the loss path. None changes a conclusion; no further row asked.
* `scripts/check_links.py` at `a3325d9c1` and `203fae944`: 0 unresolved.

**For the owner, in plain words**: the three corrections to the write-up of the two ten-minute crawls are right. I checked them against the QUIC library's code and against the server's per-second records, recomputed from scratch. The counter really counts every batch of lost packets, not slow-downs. All the fast connections that lost packets lost them in large bursts they caused themselves by sending faster than the link, which cost one slow-down per burst, while the two crawlers lost a few packets nearly every second at a speed far too low to cause it. And the visit after one crawl was a deliberately cut visit, while the other crawl was the run's last. Three small wording points (the crawlers lost in about 9 of 10 seconds rather than literally every second; the burst figures quoted are from the lossiest sessions, the full range is a bit wider) change nothing in the conclusion.
