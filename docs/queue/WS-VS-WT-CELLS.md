state: done
started: 2026-12-02 12:48 UTC
heartbeat: 2026-12-02 14:22 UTC
by: t4aLqgjT
outputs: docs/queue/WS-VS-WT-CELLS/ on claude/work-ledger: predictions.md (written first), cells.mjs, summary.py,
  rows.jsonl (81 visits), summary.txt; rows-abandoned.jsonl and rows-overlapped.jsonl (void starts, kept); docs/lines/client.md §Open 6. No PR.
## Resume
Done. Nothing owed. No review row: the brief asks for rows and a verdict, no product change.
## Result
* **Verdict (measured, aa_rule.py, W = `?client=ws` against T = WebTransport, T2 the A/A, 11 rounds a profile):
  CLEAN (90 Mbit/s, 2 ms): fill W/T 1.046 tie, scroll step median and p90 tie, first picture not conclusive (W/T
  0.98-1.01, smallest detectable 8 %). LOSS (20 Mbit/s, 40 ms, GE 1 %): first picture from connect tie (777 vs
  830 ms, W/T 0.977), fill not conclusive (W/T 1.196 but T2/T 1.112; per-round W/T 0.52-1.68), scroll not conclusive.**
* Predictions: 1, 2 (CLEAN ties) held; 3 missed: WebTransport was not ~40 ms ahead to the first picture on LOSS
  (W 52 ms faster, inside the band); 4, 5 (LOSS ties) unresolved at this n, no direction. Nothing contradicts the sources (6).
* Seen in the relay's tally (measured, medians a visit): on CLEAN QUIC overflowed the 300-packet queue ~810
  times a fill, TCP ~16; LOSS lost ~170 packets down on both. TCP sent 2.6-3.3x QUIC's packets up (ACKs).
* Fixtures and limits: `dbts_b1-q8-g8` (23.2 MB, 50 frames) beside exact `dbts_b1` (107.4 MB), worker view, default
  fill; no ultrasound, no other set. Tree `claude/eval-release` 13ddf0ffe. One 4-vCPU cloud container: relay on
  core 3, Chromium (headless, SwiftShader, software decode) and both servers on 0-2. Userspace packet-layer relay
  (`link_impair.py --tun`, ceiling 100 Mbit/s): nothing claimed above 90 Mbit/s, the sources' ~500 Mbit/s regime is
  not reached. No phone, no Firefox or Safari, no real link, no BBR arm. 11 VOID visits re-run in place; two earlier
  starts void (one beside a stray process) and kept aside. Claimed at 12:48, 19 min after PR 464 merged (rule: 20).
* No owner decision.

*For the owner:* we sent the same DBT study to a browser twice per round, once over today's QUIC
(WebTransport) and once over the new TCP switch (`?client=ws`), through a simulated link that drops and delays real
packets for both alike. On a clean fast link the two were the same: same fill time, same scrolling. On a lossy
mid-speed link the first picture arrived equally fast on both (TCP was not the round trip slower the theory
predicted), and the full download varied too much from run to run to name a winner. So on this machine the TCP
carrier costs nothing, and it gains nothing either; whether TCP wins on a fast real link or a phone is next week's
real-link question, not something this cloud box can answer.
