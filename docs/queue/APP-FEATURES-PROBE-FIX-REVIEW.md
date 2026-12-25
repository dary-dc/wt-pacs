state: done
started: 2026-12-25 02:38 UTC
heartbeat: 2026-12-25 02:41 UTC
by: b6Arc5H7
outputs: claude/app-features-by-route, 1caa9b8f4, PR 838 (not merged); findings on claude/work-ledger

## Plan

Decided: whether APP-FEATURES-PROBE-FIX (b581286e1, 0849b70b5 on `claude/app-features-by-route`) closes B1 and m1 to m3 of
`APP-FEATURES-PROBE-REVIEW/findings.md`, with nothing else changed. (1) `wt_server.py` from `8886a7380` to the tip, per
commit: only the log lines of the patch form in 1ac5d469f; other changes are APP-FEATURES-PROBE-2's, reviewed there.
(2) Each corrected sentence of `probe.md` and `features-by-route.md` §7 against the committed logs of runs 51702958574 and
51706396155 (counts of ALPN, Finished, close, request). (3) The mutant redone at the tip: desktop Chrome, right hash and a
wrong hash, the close and no Finished. (4) m1 to m3 read in place. Findings in `docs/queue/APP-FEATURES-PROBE-FIX-REVIEW/`;
not merged (the row's word).

## Resume

2026-12-25 02:41 UTC: findings pushed (no blocker, mutant redone); next: line doc docs/lines/app.md on claude/app-features-by-route, then done
2026-12-25 02:38 UTC: claimed. Next: the brief.

## Result

No blocker; not merged (the row's word). APP-FEATURES-PROBE-FIX closes B1 and m1 to m3 of APP-FEATURES-PROBE-REVIEW, and changes no code of its own.
`wt_server.py` from 8886a7380 to the tip: 1ac5d469f changes only the log lines (the review's patch form); 40623f45b is APP-FEATURES-PROBE-2's, reviewed there.
Each corrected sentence read against the committed logs (read): 51690580765's iOS log holds 18 "handshake done" (the ALPN line) and nothing else; runs 51702958574 and 51706396155 hold, per connection, ALPN, the client's Finished, a request stream reset with no byte sent (0x10c), a 0x100 close: 18 of 18 each, 0 requests.
The mutant was redone at 5e8e1f534 (measured, desktop Chrome 159 headless, aioquic 1.2.0, loopback, one round). With the right hash: Finished, the CONNECT, 32 MiB exact. With a wrong hash: no Finished, and a 0x12e "certificate unknown" close.
m1 to m3 are closed as worded. n1 is wording; n2, outside the brief: two aioquic tracebacks in each run's sessions log, after the data, so no verdict moves. Gate not run by this review (no code changed); CI did not run.
Findings: docs/queue/APP-FEATURES-PROBE-FIX-REVIEW/findings.md, with runs/.
For the owner: the correction is right. In all 18 tries the iPhone accepted the test certificate, finished the handshake, then cancelled and hung up. The wrong-fingerprint check shows the new log line tells that apart from a refused certificate. Still open, with its own row: whether an iPhone takes our server by its fingerprint alone.
