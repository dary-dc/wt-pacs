# RETURN-SEEN-WAIT-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote none of the work: PR 663, `claude/return-seen-wait` at `7183d705a`, against
its brief and plan (`docs/queue-measure-2026-12-22.md` §RETURN-SEEN-WAIT) and §Reviews.

## Verdict

**No blocker in the work.** The page came before its rows, the rows are what the page says, every number recomputes, the
test holds and its mutants fail. The page's own verdict, *not proposed by the rule*, is right. So the branch is **not
ready to merge as a product change**: its code change failed its own pre-registered rule, and merging it would put
into `claude/release-v0` a change its evidence does not propose. Three corrections to the page (m1 to m3), and the run
the page names as what decides it, are appended as **RETURN-SEEN-WAIT-FIX** and its review.

## 1 · The page before the rows (checked)

Push times from GitHub's activity log for `claude/return-seen-wait`, against the `t` stamps of the rows:

| commit | pushed (UTC) | what | first row it precedes |
| --- | --- | --- | --- |
| `0f3f0baf4` | 18:52:35 | page §1 to §3, rig, `stamps.patch` | smoke 19:10:24, diagnosis 19:11:28 |
| `c68934fb1` | 19:22:17 | §4 diagnosis, §5 pre-registered | fix smoke 19:22:32, counted 19:26:54 |
| `278ec340b` | 19:21:59 | the change and its test | (F's tree, before §5) |

The rig (`run.mjs`) differs from `claude/keep-ahead-depth:lab/keep-ahead-depth/run.mjs` only in its arms (D, DW, F),
its port map, the stamps call and `lastStepAt`: link, relay, series, pinning and the five cells unchanged (diffed).

## 2 · The diagnosis from the logs (recomputed, *derived* from the raw stamps)

`split.py rows/diag.jsonl` reproduces `rows/diag-split.txt` byte for byte. From the raw stamps, for each stamped
visit, the decode time of frames from 16 on that overlaps the return's window (`lastStepAt` to `lastStepAt` + wait):

| round | D wait | D: frames 31+ decoding in the window (ms overlap) | DW wait | DW overlap |
| --- | --- | --- | --- | --- |
| 1 | 601 | 32 (139) | 499 | none |
| 2 | 559 | 31 (122), 32 (232), 33 (75): **429** | 471 | none |
| 3 | 993 | 31 to 35: **915** | 443 | none |
| 4 | 777 | 31 to 34: **828** | 515 | none |
| 5 | 509 | 32 (79) | 456 | none |
| 6 | 909 | 31 to 35: **899** | 549 | none |

The cause holds: no DW visit has an old-run frame decoding during the return; the three slow D visits have 830 to 915
ms of it; the waits order with the overlap (Spearman over D's six, *derived*: 0.94). H1 refuted (frame 0 dispatched 13
to 54 ms after the step), H3/H4 refuted (cache read 9 to 37 ms; no frame 0 to 3 on the wire), frames 0 to 3 at 218 to
377 ms in the slow three and 104 to 191 in DW: as the page says.

* **m1** — §4: "In the other three it decoded one frame or none in that time (waits 509 to 601)" is false for round 2:
  frames 31, 32 and 33 decoded during 429 ms of its 559 ms return. Correct in place: in round 2 three frames
  overlapped the return's first ~430 ms at a 559 ms wait; rounds 1 and 5 one frame each. The finding stands; the
  sentence overstates how clean the split is.
* **m2** — §4: "the paint 28 to 94 ms": the split's paint column runs 30 to 94.

## 3 · The summary recomputed (*derived*)

`summary.py rows/fix.jsonl` reproduces `rows/fix-summary.txt` byte for byte; an independent recompute from the raw
rows gives the same medians (SCROLL 2920.5 / 2955.5 / 2959; SIL17 1663 / 1657.5 / 1648; SIL30 1990.5 / 2138.5 / 2329;
JUMP 553.5 / 1070.5 / 547.5; RETURN 554.5 / 510 (7) / 476), the same void (round 8, N2 RETURN, relay self-timing max
16 ms), and Fisher's two-sided p for SIL30's mode count N 2 of 8 against F 4 of 8: 0.608. Every round holds all
fifteen units in `lab/order.mjs`'s rotating order (interleaved, checked). The rule's floor of 30 ms is the page's
pre-registered addition to the brief's "its N2 gap"; under the brief's bare gap the verdict is the same (SCROLL +38
against 35).

* **m3** — §6: "what sends the silence to step 15 is the same in all three arms" is not measured: no stamps were taken
  on SIL30. The change's own predicted risk (§5: a waiting group keeps its decoder from a keyframe of the want,
  `holdsAGroup`) would show exactly there. Label it *theory* or drop it until a stamped SIL30 visit says which.

SCROLL's raw waits also lean the same way as SIL30's (over 3.3 s: F 3 of 8, N 1, N2 2): not a finding on 8, a reason
the confirmation counts modes on SCROLL too.

## 4 · The test mutated (rerun here)

`node client/transport/downloader.test.mjs` on `7183d705a`: passes. On the parent's `downloader.js`
(`claude/release-v0` `524e57ed0`): fails, "frame 9 waits while 0 to 3 decode". Mutants, each with the rest of the
fix in place:

| mutant | fails |
| --- | --- |
| M1 `pump` ignores `waitsForWant` (the author's) | "frame 9 waits while 0 to 3 decode" |
| M2 no `decoded` mark (the author's) | "frame 9 is dispatched once they are decoded" |
| M3 asks wait too (the author's) | "frame 9, asked, does not wait" |
| M4 the `!decodeOrder.includes(index)` clause dropped (this review's) | other tests: "two frames on one decoder add none", "a freed decoder takes the ask…" |
| M5 the `pump()` added to `promote` dropped (this review's) | "frame 9, asked, does not wait" |

## 5 · The code (read)

Three hunks, all inside the brief: `waitsForWant` and its use in `pump`, a `decoded` mark on `done`, `promote` now
pumps (the comment it removes stated an invariant the change makes false: removing it is right). No simpler form found:
the condition needs both "the want has an undecoded frame on a decoder" and "this frame is outside the want", and
`decoded` is needed because a record stays `decoding` until its `ack`. Liveness (*theory*): every way the condition
clears is followed by a `pump` (`done` → `onDone`; a decoder replaced → its replacement's `ready`), except a want
replaced by one owing nothing, where the wait ends at the next decode's `done`; no frame is stranded. `design.md`'s
added paragraph says *open* and points at the page: right.

## 6 · Gate (this container)

`scripts/gate.sh --quick --brief` stops at its prerequisites: `client/transport/wasm/pkg/transport_wasm_bg.wasm` is not
built and `wasm-pack` is not installed here (not installed by this row, procedure step 6). Run by hand: the comment
budget ok; `cache`, `consumer`, `downloader` unit tests pass; `check_links.py` has the same three unresolved links on
`claude/release-v0` `524e57ed0` as on the branch (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`): not this
change. No CI check ran on the PR's head. Log: `gate.log` here.

## 7 · Fixtures and limits

Everything above reads the author's rows: one series (`dbts_b1-q8-g8`), one 20 Mbit/s 40 ms relay link, one 4-core
cloud container with the browsers on three cores and AV1 decoded in software, headless Chromium; no phone. This
review ran no visit.

## For the owner, plainly

The work is honest and checks out: the page was published before the measurements, the numbers recompute, and the
test catches the bug it claims to. Going back to a frame you just saw is slow because the viewer keeps decoding frames
you scrolled away from on the same processor; the small change makes those wait, and it removed the slow returns. But
one other case (a three-second network silence) looked worse, most likely by chance, and by the rule the author set
before running, the change is not proposed yet. So it should not be merged now. The next row fixes two small
misstatements on the page and runs the deciding test: twice the rounds, counting how often each case is slow rather
than comparing middles.
