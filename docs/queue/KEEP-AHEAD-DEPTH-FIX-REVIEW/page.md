# The keep-ahead depth's fixes, reviewed blind

Reviewed 2026-12-22 by a session that wrote none of the work: `claude/keep-ahead-depth` `155ce6e33..aff8798f5` (PR 656,
draft, into `claude/release-v0`), against `docs/queue/KEEP-AHEAD-DEPTH-REVIEW/page.md`. Labels: (M) recomputed from the
rows here, (D) derived from the code, the rig or a cited document, (T) theory.

## 1 · The review's findings

| finding | where | closed? |
| --- | --- | --- |
| **B1** the one-way K culled on a wrong derivation | §3's table row, corrected in place, the cull quoted; run once in §9 | **closed** |
| **m1** the jump's fast-mode cost is the relay's queue, not K's | §6, §7.1, §8 reworded; the quote "it stands 27–294 ms of queue" is in `transport-conclusions.md` line 52 verbatim | **closed**, with n2 |
| **m2** fast-mode medians as medians, the split named | §7.1's table (584, 601, 682.5) and text (900 ms, none between 877 and 1 028) recompute (M, `prior.txt`) | **closed**, with n1 |
| **m3** the pooled Fisher with and without K2C | §7.1: 32 of 56, p 0.045; 29 of 48, p 0.027, as the review computed | **closed** |
| **n1** §4's amendment "pushed as round 1 began" | §4 reworded, the 9 s named | **closed** |

## 2 · The new arm's page before its rows

GitHub's activity log for the branch: `9a7fffc2a` (§9: decision, outcomes, predictions, the arm, cell JUMPMOVE) pushed
18:51:36 UTC; the smoke's rows run 18:58 to 19:02 (`one-way-smoke.jsonl`, not counted), pushed 19:02:35; the first counted
visit ends 19:02:28.95 (`one-way.jsonl` `t`), so began about 19:02:11. `git diff 9a7fffc2a aff8798f5` changes no line
of §9 above §9.1; §1 to §5 untouched. **Met.**

## 3 · The rows are what §9.1 says (M, `recompute.py`, its own reading)

128 visits, rounds 21 to 28, 14 void by self-timing (K2C 5, N 4, K2O 4, N2 1; JUMP 6, SCROLL 3, SIL17 3, JUMPMOVE 2),
none failed; step counts 49, 49, 1, 13 as the cells define. Every median, noise floor, slow-mode count, fast-mode
median, MB and the move's summed wait in §9.1's table recomputes exactly. The overflow lead recomputes: all 35 slow
jumps overflowed 4 707 to 31 146 datagrams; of 21 fast, 17 overflowed none, two 91 and 316, two (N2 JUMPMOVE, 724 and
748 ms) 12 849 and 17 495. §6 and §7.1: all 47 slow jumps overflowed 4 040 to 16 857 (none at zero); no fast jump over
730 (`prior.txt`). `summary.py`'s rule line agrees with mine: K2O fails on JUMP (+97 over 76), K2C passes.

## 4 · Is the arm below its best?

* **It is the arm §9 defines** (D, M): `one-way-arm.patch` applies on `55da266aa` + `stop-arm.patch` + `cap-arm.patch`.
  `one-way-model.mjs` replays `lab/view-dk/trace.mjs`'s paths (steps both ways, two far jumps) and checks every want
  against §9's words — opening want N's, keep only after two one-frame steps the same way, dropped on a turn or a jump:
  52 wants, 21 with the keep part, all match. Three mutants (keep after one step; a jump keeps the count; a turn keeps
  the count) each fail it. The tree's `presets.test.mjs` fails on the lab preset, by design (its model knows no
  `oneWay`; `keep-2s` on the stop and cap trees already fails one test there): lab only, not proposed.
* **It carries a stop it does not need on JUMP** (D, **m2**). On the still jump K2O's want is N's throughout; the one
  thing that differs is the capped stop, which §6 and §7.1 tie to the slow mode on the viewer (STOP-KEEP-REACH's subject).
  The page says so ("what differs from N is the capped stop"), and concludes "it loses to the slow mode, not to its
  keep": more exactly, to the stop it carries. KEEP-AHEAD-ONE-WAY-RERUN keeps "§9's arms unchanged", so it would carry the
  stop even if STOP-KEEP-REACH removes it. Action: a sentence added to that brief (§6 here).
* **Small counts.** 5 of 7 slow against N's 4 of 7 is one visit (Fisher one-sided p ≈ 0.5); the page says "by one slow
  jump" and keeps Z provisional with a re-run owed. Fair to the arm.

## 5 · Smaller

* **m1.** §9.1 does not give K2C's reading by the rule in this run: it **passes on all four cells by the letter**
  (JUMPMOVE +112 inside a 226 ms floor; JUMP −299), and the text's "on JUMPMOVE it goes to the slow mode 7 of 8 times"
  reads as a loss. Its JUMP pass rests on voids: all three of K2C's voided JUMP visits were slow (1 065, 1 143, 1 201 ms).
  With the voids kept (sensitivity only, the void rule is pre-registered): K2C JUMP +292, K2O +256, both fail; Z holds
  either way. The void rule is not independent of the mode here — 5 of the 8 voided jumps were slow, each overflowing —
  worth one sentence in §9.1. And JUMPMOVE's floor (226 ms) is wider than the rule's 50 ms: by median that cell cannot
  show a 50 ms cost at n = 7, a limit §9.1 should name.
* **n1.** §7.1 "against N's 584 to 601": 601 is N2's (N is 594 in §6, 584 in §7.1). Against N the K arms are 69 to 99 ms
  later (W 80, WS 90, K2S 80 and 98.5, WC 69, K2C 87), not 52 to 99.
* **n2.** "170 packets, 102 ms at 20 Mbit/s" (D) takes 1 500-byte packets without saying so; at the product's QUIC
  datagram sizes (about 1 200 to 1 350 bytes) it is 82 to 92 ms. `run.mjs` says "a 100 ms queue". No verdict moves.
* Comment budget ok on the branch; no `server/` or `client/` change; `design.md` unchanged (outcome unchanged), as §9
  requires; no row or campaign name in `docs/`; no private name or deployment host. `docs/lines/client.md` says "the
  fix's blind review is next": stale after this row; the next row on the branch updates it (this row pushes only the ledger).

## 6 · Verdict

**Ready to merge: `claude/keep-ahead-depth`, `aff8798f5`** (not merged; the coordinator merges at the owner's word). B1,
m1 to m3 and n1 closed; §9 pushed before its rows; every number recomputes; the arm is its definition. No blocker.
Action for m1, m2, n1, n2 here: one dated sentence added to KEEP-AHEAD-ONE-WAY-RERUN's brief — K2O and K2C run on the
stop STOP-KEEP-REACH leaves, and §7.1 and §9.1 are corrected in place for this page's m1, n1, n2 when §9.2 is written.

**In plain words, for the owner.** The fixes the first review asked for are all in, and the extra setting it asked to
try (download ahead only once the reader has moved two frames the same way) was tried fairly: it does what it says, the
test was written down before it ran, and every number can be recomputed. It lost by one slow far jump in seven, which is
luck-sized, and the only thing it does differently from today's setting on that jump is the "stop what is no longer
wanted" change being looked at separately; so it gets its second try once that and the slow jump are settled. Nothing in
the product changes; the default stays.
