# UNDER-PAGE-WHOLE-RESTART-UNHEARD-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/under-page-whole-restart-unheard` at `adeaf2ea9`, draft PR 956 into `claude/under-page-whole-fix-2`
(base `e94159f0c`, its tip). The reviewer wrote none of the work.

## What was rerun (this container: Linux, loopback, 2026-12-26)

* `cargo test -p series-server -p native-client` at `adeaf2ea9`: green (series-server 170 passed, native-client 17 passed).
* The mutants, redone from the tree (one run each, [`mutants-2026-12-26.txt`](mutants-2026-12-26.txt)): M1
  `unkeyed.patch` (both keys per process), M2 (reset key kept, CID key per process), M3 (CID key kept, reset key per
  process): the restart test fails each ("outlived the restart by 5.00 s"); the fix passes. As the page says.
* `scripts/gate.sh --brief --quick --no-browser`: stops at its prerequisites (`transport_wasm_bg.wasm` missing, no
  `wasm-pack` here; nothing installed): [`gate.log`](gate.log). CI's gate does not run on a PR into this branch.
  `scripts/comment_budget.sh` passes. Line docs: `docs/lines/release.md` is 12 676 bytes, over 12 288, unchanged by
  this branch (from its base).
* The page's protocol (`ab8209136`, 03:02:33) is in the run's commit (CI 51887692332 at `8975becde`, created 03:02:48):
  pushed no later than the run. After the run, `verdict.py` lost its `held` boolean (it failed every keyed round,
  disclosed) and the restart test changed 4 lines (test only); the protocol's text is unchanged.
* Each end recomputed from `rows.jsonl` (the server's end to the first `view ended`, and to `fillMs`): every cell of the
  page's table matches; the keyed rounds' fill whole 1.1 to 3.3 s after the end ("within 3.4 s" holds).

## B1 (blocker): the cause is shown in 3 of the 5 held rounds; the verdict claims more than the rows

The restarted server's log, split per process (every process is in `host/view.ended.out` then `host/view.out`, in
order; mapped to visits by `whole.sh`'s start rule and the rows' times). *Measured*, what reached each restarted server:

| round | arm | the view's session | the restarted server logged |
| --- | --- | --- | --- |
| 1 | unkeyed-restarted | timed out 30.0 s (close lost) | **nothing**: no packet in 30 s |
| 1 | killed | reset 145 ms | 1 reset, 2 ignored in the reset interval |
| 1 | unkeyed-killed | timed out 30.0 s | 1 invalid CID, then nothing |
| 1 | restarted | close heard 169 ms | nothing |
| 2 | unkeyed-restarted | timed out 30.2 s (close lost) | 12 invalid CID, 03:23:53.8 to 03:24:12.5, the gaps doubling (probes) |
| 2 | restarted | reset 369 ms (close lost) | 1 reset, 1 ignored |
| 2 | killed | reset 95 ms | 1 reset, 3 ignored |
| 2 | unkeyed-killed | timed out 29.9 s (the fill whole before the end) | **nothing** |
| 3 | unkeyed-restarted | close heard 8 ms | nothing |
| 3 | unkeyed-killed | timed out 30.0 s | 1 invalid CID, then nothing |
| 3 | killed | reset 47 ms | 1 reset, 3 ignored |
| 3 | restarted | close heard 33 ms | nothing |

The page gives "`dropping packet with invalid CID` 14 times" as one total (12 of them one round's probes). Per round,
the cause read (an old session's packet dropped by a new key) is shown in 3 of the 5 held rounds. In round 1
`unkeyed-restarted`, a lost close mid-fill (19 of 56 frames landed), **no packet reached the restarted server in 30 s**;
a keyed server would have had nothing to reset there either (*derived*). Where packets came, all but one round's came
as one burst 16 to 58 ms after the new process's `ready` line (a reset and the packets ignored after it within 2 ms), then nothing; only
round 2 `unkeyed-restarted` kept sending (probes, an ask in flight).

*Theory (RFC 9002 §6.2, quinn's loss recovery):* a client with no ack-eliciting data in flight sends only ACKs, after
packets it receives; once the server is gone it sends nothing until its next ask. So the reset reaches the reader only
if one of the client's last packets lands after the new process is up, or the client has an ask in flight. Here the
restart was immediate (`kill` then `serve_series` at once; the test's restart is the same), which is what lets that
one trailing packet reach the new server. A restart with a gap (a deploy, a crash restarted by a supervisor) is not run.

So the page's verdict, "the old session ends at the client's first packet to the restarted server ... whether the close
is lost or never sent. Option (2), a surer close, is not needed for this case", the line doc's "the old session reset at
once, not at 30 s", and the owner's paragraph ("reconnects within about half a second") claim past the rows: round 1
`unkeyed-restarted` is a lost close the fix would not have reached. The code fix is right and needed (M1 to M3 show
both keys are); what is not shown is that it removes the reader's 30 s at a restart that is not immediate, or with no
ask in flight. Fix row: UNDER-PAGE-WHOLE-RESTART-UNHEARD-FIX.

## Minors (for the gathering row)

* m1. The protocol says "Each arm's server is started fresh before its visit"; `whole.sh` starts one only when the
  binary changes, so r2 `killed`, r3 `unkeyed-restarted`, r3 `unkeyed-killed` and r3 `restarted` began on the previous
  visit's restarted server. Not reported on the page. Each visit still restarted its own server; no end is changed.
* m2. The committed `verdict.json` (recomputed at the tip, as the page says) still marks 5 keyed rounds `FAILED`, on
  `before.step` (the visit fault the page names). A reader who opens it finds `FAILED` where the page says the rounds
  passed; the page should say which check fails them.
* m3. The page's Results put the per-process log as a total; the table above is the form that shows the cause.

## Nothing outside the brief

The diff: the server's `endpoint_config_from` and the `ring` dependency (already in the lock, now a direct dependency),
the test and its helpers, the emulator workflow (push-triggered on this branch only, `contents: read`), `whole.sh`'s
`VISITS`, `unkeyed.patch`, `verdict.py`'s restart check, the evidence, one rule and one decision line in
`docs/transport/design.md`, the line doc. No simpler form found: both keys are needed (M2, M3), and they come from the
key the server already loads with no setting.

Not ready to merge: B1.
