# WORKER-PORT-WAIT-IOS-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/worker-port-wait-ios` at `253304e95` (draft PR 952 into
`claude/viewer-scroll-hold-fix`), page `docs/app/evidence/worker-port-wait-ios.md`, 2026-12-26.

## Checked

* **Pushed before the counted run.** The amended protocol is `ed81b47bd`, committed 01:22:01 UTC; run 51876902973 is the
  push of that commit (head_sha `ed81b47bd`, created 01:22:05). Between the setup commit `8e30b9d04` and it the rule's floor
  moved 0.5 ms a message to 0.1 ms a turn, which makes "beyond" easier to pass, not harder; the verdict's form is unchanged.
* **The rows are what the page says.** 27 visits, 3 rounds × 3 runtimes × 3 joins, 10 blocks of 50 turns each kind and
  phase, no miss; join orders and phase orders follow the seeds in `port-wait.sh`. `port_wait_read.py` on `rows.jsonl`
  reproduces `read.txt` byte for byte, and the page's table matches it.
* **Recomputed independently** from `rows.jsonl`: port longer than page in 36 of 36 round pairs; nested least in all 12
  cells (35 of 36 rounds); the five port rounds of about twice their median or more; ranges 0.30–0.83 ms (ask) and
  0.63–1.27 ms (frame); scroll lengthening 0.28–0.58 ms (port ask) and 0.05–0.12 ms (page ask); phases 1.10–6.98 s.
* **Theory quotes** re-read on `safari-7624.2.5.10-branch` (the iOS 26.5 runtime's branch by the page's derivation):
  `TakeAllMessagesForPort`, the in-process `m_inProcessPortMessages.find(remoteTarget)`, `std::exchange(iterator->value, { })`,
  `callOnMainThread([message = WTF::move(message), remoteTarget]…` present; `MessagePortDirectDelivery.h` 404 there, 200 at
  `e3a486c029c5`. The client's per-frame port messages (`decoder.js:67`, `consumer.js` `cached`/`ack`/`ask`/`want`) are where the page says.
* **Arms at their best.** The three joins differ only in the path; each frame turn allocates and transfers the same 1.2 MB
  buffer; replies are small in every arm. No arm is handicapped.
* **The job** follows §Rules *CI machines*: own workflow, push to its branch only, `contents: read`, no secret, actions
  pinned by commit, raw rows committed.
* **Mutants of the reader** (8): median→mean of blocks, warm counted, floor dropped, per-block division dropped, short-block
  miss dropped: killed. Port's own range dropped from the noise, mean of rounds, `>`→`>=`: survive (m1).
* **Gate.** `scripts/gate.sh --quick --no-browser` stops at its prerequisites here (no WASM build in this container), as
  the worker's did; CI's gate did not run (the PR is not into `claude/release-v0`; the last commit is docs-only). The lab
  test passes, `scripts/comment_budget.sh` passes, `docs/lines/app.md` is 7 429 bytes (≤ 12 288); the base is an ancestor,
  so the merged tree is the branch.

## Findings

No blocker.

* **M1 (the verdict's size; text only).** The size the verdict and *For the owner* give ("under 1.3 ms a frame turn",
  "about half a millisecond to a millisecond") is the median of rounds. The rows hold slow episodes in the port arm only:
  2 of its 9 visits (26.5 round 1: scrolled ask 4.88, scrolled frame 9.93, idle frame 9.08 ms a turn; 26.4 round 2: idle
  ask 4.50, scrolled frame 9.34), 4.4–6.8 ms a turn over the page's join in the same round; 0 of the 18 page and nested
  visits has one. These episodes are what made the registered noise wide enough to read frames as "no difference" (with
  the page's range alone, all six frame cells pass: m1's mutant). The page should state them as measured, say that the
  rule counts them as noise, and that one run cannot tell a port tail from runner hiccups (*derived*: if two slow visits
  landed at random among 27, both on port visits has chance (9/27)(8/26) ≈ 0.10). The verdict by the registered rule and
  the decision do not change; it is wording of a reported fact, so it goes to the row that gathers minors.
* **m1.** `port_wait_read_test.py` does not cover the port's own range in the noise: the mutant
  `noise = max(FLOOR_MS, page range)` survives and flips this run's verdict (6 of 6 frame cells beyond). Also surviving:
  mean of rounds for median, `>=` for `>`. One test with an asymmetric port spread kills the first two.
* **m2.** `quantile` in `lab/viewer-shell/port_wait_read.py` is never called.
* **m3.** "A frame turn's 2.3–3.6 ms … is mostly the transfer of 1.2 MB": `sender.js` allocates a fresh 1.2 MB
  `ArrayBuffer` inside every timed frame turn, so that figure is allocation plus transfer, not separated; label it so.
* **m4.** P1–P3 are not scored one by one. From the table: P1 (idle, beyond noise both kinds) missed in 4 of 6 idle cells
  (ask 26.4; frame 26.4 and 26.5, and ask passes only on 26.2 and 26.5); P2 held at the medians in all 6 runtime-kind
  pairs; P3 held in 12 of 12 cells (35 of 36 rounds).

Ready to merge: `claude/worker-port-wait-ios`, `253304e95` (not merged by this row, as its line says).
