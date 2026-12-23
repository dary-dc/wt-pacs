# EXACT-ONE-DOWNLOADER-TRIAL-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`; this session wrote none of the trial), 2026-12-23, of
`claude/one-downloader-trial` at `2f051f131` (draft PR 771 into `claude/one-connection-trial`), page
`docs/client/evidence/exact-frames-as-further-indexes.md`, rows `lab/one-bundle/rows/count-1223.jsonl`. Not merged (the
row's brief). Labels: **read**, **derived**, **measured** (rerun here), as the page uses them.

## Verdict

**One blocker (B1), so not ready**: E's loss on J1 is unexplained by E's own rows, and the loser was not re-checked once for
losing to its implementation (CLAUDE.md §Measurement). Fix row appended: EXACT-ONE-DOWNLOADER-J1-TRACE and its review.
Everything else checked holds; minors m1-m3 below.

## What was checked and holds

* **Pre-registered** (read, git): page `9fa61714c` 17:39:13, pilot rows `16778d9b1` 17:44, pilot findings `b7e59c657`
  17:48:27 (commit times); the first counted row's `t` is 17:48:38.804Z. The push time is not in git; the trial's status
  file says pushed before the count. Close (11 s) but in order.
* **The rows are what the page says** (measured): 936 rows, REL/PR/E, X and XJ, `prev` recorded (Williams order); rounds
  DEEP18 24, LTE 36, LOSS 48, CLEAN 48; void REL 10, PR 6, E 6; no error. Each form's stop matches the rule (DEEP18 at 24:
  press width 131 under 278, J1 85 under 166; LTE at 36: 64 under 122, 97 under 104).
* **Recomputed** by an independent script (round-paired median Δ, percentile bootstrap, another seed, not `rule.py`):
  DEEP18 press −126 [−202, −96], J1 +772 [+713, +805], first picture −3 [−13, +2]; LTE press −93 [−118, −54], J1 +255
  [+200, +297]; LOSS press −31 [−78, +385], J1 +423 [+314, +537]; CLEAN press −16 [−34, −7], J1 +97 [+57, +139]; margins as
  the page. Bytes as sent for each byte needed (X, fill done, over REL CLEAN's 9 669 305 B): DEEP18 1.00/1.08/1.00, LOSS
  1.53/1.09/1.05, LTE 1.05 each, CLEAN 1.00 each (REL/PR/E); PR's bytes sent twice on DEEP18 4.18-4.64 MB. All match the page.
* **Tests and mutants** (rerun): `cargo test --features lab-levers` green; `downloader.test.mjs`, `consumer.test.mjs` green.
  Mutants killed: the fill cap removed; the keep removed; `take_exact_priority` at `i32::MAX` (over the view's band); the
  ask write awaited in the loop; `askExact` bypassed; the digests not offset; the `exact` message honoured without the key
  (`consumer.test.mjs`'s key check). One survives: m1.
* **After the count** `8a40b0340` only gates the `exact` message on `oneDownloader` and names the decoders' init fields; the
  run had the key on, so what was counted is unchanged (read).
* **The release's defaults unchanged** (read): every new path is under `--exact-from` (`lab-levers`) or `oneDownloader`;
  the one change on the release's path is a `debug!(frame, "ask read")` line in `server.rs`.
* **Inside the fixtures**: the page's scope (one container, headless Chromium, software decode, the link relay, `dbts_b1`)
  is stated in the verdict and the result. The relay is one shared queue each way for every UDP pair (read:
  `link_impair.py` `radio = {s: links(s)}`, one `Link` per side), so PR's two connections get no second link.

## B1: E's J1 loss is not explained by E's own rows, and the loser was not re-checked for its build

*Read and derived from the trial's rows.* At E's exact ask on DEEP18 XJ, the server's `askCwnd` is 378 580 B (median of
23) with `rtt` 167 ms; J1's asks (48, 49) are read 101 ms after the exact ask (median) and written to quinn within 3 ms
(max). Under quinn's priorities the view band ranks above the exact band (`take_ask_priority` over
`take_exact_priority`, tested), so at most one window, 0.38 MB, of the exact frame's bytes can be ahead of J1's on the
path: **≈ 0.17 s at 18 Mbit/s** (derived), against the measured **+0.77 s** over PR (0.82 of the whole exact frame's
939 ms, the page's own arithmetic). The theory the page set out (J1 ties PR) and these readings agree with each other;
the measurement disagrees with both, and the page says where J1 waits is **not traced**. One plausible build cause among
others, untested: a priority not taking effect on a stream's already-queued bytes, the jump's frames queued in the client
behind the fill frames E keeps going during the press (PR pauses its fill), or the exact decoder's CPU.

CLAUDE.md §Measurement: "re-check each loser once for losing to its implementation". The verdict "two downloaders stay"
rests on J1 alone (E holds or wins every other ruled reading), so if the wait is the build's, the verdict is the build's.
The *For the owner* paragraph also gives the cause ("because on one connection the jump still waited for most of the
lossless frame") that Results call not traced.

**Fix row** appended: EXACT-ONE-DOWNLOADER-J1-TRACE: trace where J1 waits under E (DEEP18 XJ, a few uncounted visits:
the client's last-byte and decode-start stamps of 48, 49 and the exact entry; the server's bytes sent per stream over
time); if it is the build's, fixed under the lab key with a mutated test and E rerun against PR on DEEP18 and LTE XJ by
U:§5's rule; if it is the connection's, the trace written into the page and the verdict kept, the owner's paragraph
saying the traced cause. PR-STOP-ON-LEAVE-TRIAL does not wait on it.

## Minors (no fix row of their own: §Rules of this file, line docs and wording)

* **m1**: the call site that sends an exact ask to its band is untested: `take_ask_priority` put in place of
  `take_exact_priority` in `Media::send` (`link.rs`) leaves the whole server suite green. The page's row "ranked as a
  view ask, or under the fill: fails" holds for the function only. A test through `Media::send` (or the band chosen in a
  pure function the test calls) closes it; folds into the fix row if it touches `link.rs`.
* **m2**: PR 771 conflicts with `claude/one-connection-trial` on `docs/lines/transport.md`, and the merged line doc is
  12 478 B, over the 12 288 B step (scratch merge `git merge-tree`, 2026-12-23 19:55 UTC). For the row that gathers minors.
* **m3**: the pilot's findings and the first counted row are 11 s apart by commit time; the push time cannot be read from
  git. A worker's beat records it; nothing to change, noted for whoever re-checks pre-registration.

## For the owner

The trial was run as set out in advance: the numbers recompute from its rows, the code under test is the code counted,
and the tests catch the mistakes they claim to. The one thing that does not hold up is the reason the single-connection
design lost. It lost on one reading only: a jump made right after pressing *Lossless* came later than with today's pause.
But the trial's own server readings say the jump's images were sent with priority over the lossless image and at most a
fifth of a second of the lossless image could have been ahead of them, while the jump came three quarters of a second
later. Nobody traced where the rest of that wait comes from, and the rules ask that a losing design be checked once for
losing to how it was built before it is set aside. So before the verdict "two downloaders stay" is taken as final, one
short row traces that wait; if it is a fixable flaw in the trial build, the jump is measured again.
