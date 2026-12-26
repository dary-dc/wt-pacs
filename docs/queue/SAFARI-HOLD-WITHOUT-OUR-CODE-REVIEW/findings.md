# SAFARI-HOLD-WITHOUT-OUR-CODE-REVIEW: findings

Blind review, 2026-12-26 21:36–22:20 UTC, of `claude/safari-hold-whose-fault` at `25768098a` (PR 1015, into
`claude/safari-bitmap-handoff` `4836f5ec9`), against the row's brief and the queue file's §Reviews. The reviewer wrote
none of the work.

## What holds

* **Pre-registered before each counted run** (GitHub's branch activity and the runs' `created_at`, read by `gh api`):
  §1–§3 at `4b00dfce7` pushed 18:22:22, run 51989198761 created 18:22:32; §5 at `528c05043` pushed 18:38:59, run
  51991200542 18:39:03; the §5.2 amendments at `6c0c39068` (19:04:08) and `370a8c4c2` (19:16:35) before runs
  51994213325 (19:04:10) and 51995717425 (19:16:37). The amendments followed a look at one iOS round; they are
  disclosed in §5.2 and none loosens the macOS verdict.
* **No line of ours in the pages, headers included.** `smallest.html` and `smallest-worker.js` (45 lines) and
  three.js r188's example (`three.sh`'s sparse clone at `ef8cc6431`) use nothing of `client/`. Each page's server
  log (`rows/run-1/*/page-smallest.log`, `page-three.log`) shows only the page's own files fetched (and
  `/favicon.ico`, 404). `headers.txt`: Python's `SimpleHTTP` with no COOP, COEP, CORP or cache header on either page;
  only the control, from the product's dev server, carries COOP/COEP/CORP, as §15's did.
* **The positive control held in the same runs, interleaved**: `transferred` at orders 1, 4, 5 of each image's seeded
  order of 15, held 3 of 3 on both images, between the rounds of (a) and (b).
* **Each verdict recomputed from the committed rows** (`summary.py` on `rows/run-1/macos-15`, `macos-26`,
  `run-2/macos-26-stp`, `macos-15-intel-safari`; `ios_summary.py` on `run-2`–`run-4`): every macOS verdict and every
  iOS 18.5 verdict is the page's. The delay bands of §4's table (12.1–14.6 s, 13.0–15.0 s) and Chrome's 0 of 12 are
  the rows'. The stack's call (`scheduleCommitToPlaceholderCanvas` → `surfaceBufferToImageBuffer` →
  `flushDrawingContext`) is on a worker thread in 9 or more of the 11 held rounds of (a) and (b) in `stacks-summary.txt`
  (m6).
* **The readers' tests pass** (9 and 10 claims). Mutants redone by the reviewer: 11; 5 caught (the 2-of-3 rule, the
  late threshold moved to 15 s, `shown` not required, the void rule, iOS `prompt` without `shown`); 6 survive (m4).
* **The conclusion "not ours" stays inside the machines**: §4, §5 and §7 say virtual machines, a virtual GPU and
  simulators; no real Mac or iPhone is claimed.
* Nothing outside the brief changed: the lab folder, its workflow, the evidence page, one line of
  `docs/client/design.md`, one of `docs/lines/client.md`. Merged in a scratch tree onto `claude/safari-bitmap-handoff`
  `4836f5ec9` without conflict (`5cf18d0da`, not pushed): line docs within 12 288 bytes, the comment budget ok.
  `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container (the WASM client not built), as
  it did for the author; no CI check ran on `25768098a`.

## B1 (blocks §6 and §5.1's reading, not the verdict "not ours")

Every Safari 27.2 round on both images, the control's included, logs the web content process refused an IOSurface
("IOSurface creation failed. IOSurface open failed: e00002e2 (likely sandbox violation)"); no Safari Technology
Preview round logs it. Counted in the committed `stacks/*-log.txt` (each the round's last 400 matching lines):
`macos-15` 3–19 a round, `macos-26` 16–400 a round, STP on `macos-26` 0 in all 9. The page does not say it, and:

* §5.1 derives "a fix already made in WebKit after Safari 27.2's branch" from STP not holding; the rows give a
  named rival it does not weigh: on these machines Safari 27.2's web content process is refused IOSurfaces and STP's
  is not, so the hold may need a condition of the virtual machine.
* §6's report, "ready to file", leaves out a line WebKit would ask for first, and its "not reproduced in STP" reads as
  a fix without this caveat.
* `where-safari-holds-the-asks.md` §14 (2) says the refusal "appears on `macos-26` only"; these rows show it on
  `macos-15` too. That page is to be corrected in place.
* On `macos-26` the three.js rounds' kept logs are 400 lines of that refusal alone: their "held" rests on the counts
  `rounds.py` took from the uncut log (`rounds.jsonl`, `flushFailed` 2, `unresponsive` 2), the uncut log is kept
  nowhere, and §4's "the same, 2 or 3 times a round, 6 of 6" cannot be read from the rows for those three.

## Minors (none blocks)

* m1. §4's header gives Safari 27.2 as 20625.2.8.18.4 "on both"; `macos-26`'s `where.txt` reads 21625.2.8.18.4
  (§6 has it right).
* m2. §5.3 "16 in run 51995717425": its rows hold 15 rounds read (18.5: 6, 18.6: 6, 26.2: 1, 26.5: 2); 19 in all stands.
* m3. iOS 18.6's three.js "does not hold, 3 of 3" and iOS 26.5's three.js round are not recomputable from the committed
  rows (only each round's last shot kept; the reader then voids them); the verdict is the runner's `summary.txt`.
  The artifacts of run 51995717425 still hold the shots.
* m4. Six of the reviewer's mutants survive both test files: the log read on `unresponsive` alone, or on
  `flushFailed` alone (the test sets both); the late threshold moved by 1 s; iOS `shown` true for any colour on the
  last shot; `LIT_SHARE` 0.05 → 0.5; an iOS missing reply not late. §3 claims "the log's two names" and "each
  threshold" caught. No verdict moves under any of them on these rows (both counts are above 0 in every held round;
  every iOS last shot is step 7's).
* m5. STP's control answered late by a growing amount (steps 2–7 from 40 to 327 ms, 147 to 878 ms and 134 to 714 ms
  in its three rounds): within §3's 2 s, not held, worth one clause in §5.1.
* m6. The three.js rounds 14 on both images sample two web content processes with that stack, one of them the pid
  sampled in round 13 (`macos-15` 14414): a round's sample can hold an earlier round's process still alive. Counted
  by round it is 9 or 10 of 11, as a lingering process is counted for its own round or the sampled one; one clause in
  §4 saying which were counted.

## Fix rows appended

SAFARI-HOLD-WITHOUT-OUR-CODE-FIX and SAFARI-HOLD-WITHOUT-OUR-CODE-FIX-REVIEW, not before 12-27 00:00 (the file's
Pace line). PR 1015's verdict "the fault is not ours" is not in question; the fix is §5.1, §6, the earlier page's
§14 (2), the minors, and the tests.
