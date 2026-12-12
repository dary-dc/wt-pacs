state: done
started: 2026-12-12 15:33 UTC
heartbeat: 2026-12-12 15:31 UTC
by: dqiSyBbo
outputs: claude/slow-load-cause a3325d9c1 (docs/transport/transport-conclusions.md §9 item 13, docs/lines/transport.md); docs/queue/SLOW-LOAD-CAUSE.md's Result corrected on claude/work-ledger; no code, no PR (the row's branch has none yet; nothing asked one)
## Resume
2026-12-12 15:31 UTC: **done**. Nothing to resume; SLOW-LOAD-CAUSE-FIX-REVIEW is next.
2026-12-12 15:33 UTC: claimed (SLOW-LOAD-CAUSE-REVIEW done 15:00).
## Result

Fixtures and limits: as SLOW-LOAD-CAUSE-REVIEW's (HOST-OUTAGE-LONG run 2, 2026-12-11, one GitHub-hosted runner, westus3, 4 vCPU, headless Chromium, `jump.mjs` cell O, 15 frames of `dbts_b1`; the host at `621caeaa5`, `cubic-restart`, path about 53 Mbit/s, the host's ceiling not exceeded by any claim here; the server's 1 s rows only). Docs only; nothing run against the host, no rows re-read beyond the review's `review.txt`. Sources: quinn-proto 0.11.19 from crates.io, read here.

* **Finding 1** (code reading, quoted): quinn-proto 0.11.19 `connection/mod.rs` 1805-1806, "if lost_ack_eliciting { self.stats.path.congestion_events += 1;" (also 1603 on ECN-CE), and `congestion/cubic.rs` 174-179, `on_congestion_event` returns while "sent <= recovery_start_time". Corrected in place: the counter is an upper bound on cuts, not the number of cuts nor a loss-event rate; the 5.8 % line and the flow-control exclusion's "cut 923 and 946 times" carry the correction, the exclusion resting on the 7 kB window.
* **Finding 2** (measured, the review's `review.txt`): bursts, 0.08-0.20 counted events per lost packet and 1.5-3.1 k packets lost in one second, in the sessions that kept 1.5-14.5 MB windows at 8-23 % loss after their first 5 s; the crawlers 0.84 and 0.87, every second, at 0.3 Mbit/s; √(1.5/p) holds for spread loss only (theory).
* **Finding 3** (measured): session 334 had no visit after it (round 151 was run 2's last); the visit after 279 was c3's 60 s cut visit, session 280, fill 81.8 s. The nit (RTT median 170-171 ms, not "at its floor") corrected in SLOW-LOAD-CAUSE.md too.
* Old text kept beside each dated correction (the model `docs/adr/disk-access.md` §2). `scripts/check_links.py`: 0 unresolved.

**For the owner, in plain words**: the write-up of the two ten-minute crawls now says three things right. A counter it read as "times the connection slowed down" in fact counts every batch of lost packets, so it only caps the number of slow-downs. Other connections in the same test lost even more packets and stayed fast because they lost them in short bursts of their own making, each burst costing a single slow-down; the two slow ones lost packets one by one, every second, at a speed far too low to be their own doing, and the textbook formula applies to exactly that kind of loss. And of the "normal" neighbouring visits, one was a deliberately cut visit and the other did not exist. The conclusion itself is unchanged.
