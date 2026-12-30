# LIST-FINISH-OR-CANCEL-FIX-REVIEW: findings

Blind (this session wrote none of the work). Reviewed `claude/list-finish-or-cancel` `a3f56f996a..b309ed7152` (PR 1099,
draft into `claude/list-losses-traced`) against `docs/queue/LIST-FINISH-OR-CANCEL-REVIEW/findings.md` and the fix row's
plan, and the ledger page `docs/queue/LIST-FINISH-OR-CANCEL/page.md` at the ledger's tip. 2026-12-30. Nothing run; every
number below recomputed from `lab/want-message/model/finish-500k.txt` and `finish-rows.txt` at `b309ed7152` (model rows,
not a reader's time).

## Scope of the change

One file, `docs/design/evidence/list-finish-or-cancel.md` (+66 −29). The ledger page is that file at `b309ed7152` plus
its one header line, byte for byte. No model, row or code changed; nothing rerun, as the fix's plan decided.

## B1 — closed

§5 now states both readings of §3's "no other cell" with the reason (the gain clause names "a link and frame size").
Per size: pause passes at 0.5 MB, named with its case. Recomputed from `finish-500k.txt`:

* FLICK r40 536 → 315 (−221 ms) and JUMPS r40 413 → 291 (−122 ms); r150 JUMPS 450 → 392 (−58) and FLICK 446 → 411 (−35).
* No 0.5 MB cell is slower than S under pause or cancel: all 21 checked.
* Cancel's bytes a byte are over S's on 13 of the 21 cells, at most 1.225 (r150 NORMAL).
* Most held: S 0.40–1.09 MB, pause 0.47–6.00 MB, FLICK 4.40 and 4.68 MB, BURST 6.00 and 5.65 MB. FLICK and BURST are 4.0–7.1
  times S's 0.85–1.09 MB.

Across sizes neither passes, and the page now says so with the 2 MB losses. The pause gated on frame size is labelled
derived at one size and not tried where sizes mix, with what deciding it needs: a mixed-size fixture, predictions first.
The verdict keeps finish and gives the page's reasons, labelled as its judgment and the owner's to overrule. The fix plan
allowed that outcome. "Under a fifth" is gone from the owner's prose. The Result and the proposed §8 item 1 follow.

## m1–m5 — closed

* m1: `client/transport/ts/frame-session.ts` 191 is `pumpFramedStream`, checked.
* m2: SMALL at most 32 ms (r150 S 264 → 232; r40 162 → 136, 26), checked in `finish-rows.txt`.
* m3: the 10 MB line, +493 and +589 ms, is cited as the reviewer's run, not pre-registered. The memory multiple is now "×4–8
  S's 2.5–2.8 MB": 12–20 MB gives ×4.3–8.0.
* m4: both of the reviewer's arms are cited as theirs, not pre-registered and not rerun, with the numbers as the review
  gives them. `review-arms.patch` exists on `claude/work-ledger`.
* m5: 840 MB/s is labelled the 2026-09 workstation's saturation at ~64 reads in flight and 2.6 ms a floor, matching
  `disk-access.md` (lines 100 and 2056).

## Minors (wording; no fix row, per §Rules of the measure file: one row gathers such minors at the end)

* **n1.** "Pause 1.000 on every cell" (§4) and "it sends 1.000 bytes a byte" (§5, the Result) are false on TURN-CLOCK, where
  pause sends 1.179 (r40, r150) and 1.185 (c725), the same as S's own. It should say "S's own on every cell". The verdict
  does not change: pause never sends more than S.
* **n2.** "×4–7 the memory" (§5, the §8 line, "four to seven times" in the owner's prose) is the FLICK and BURST cells. The
  jump that pays (JUMPS r40) holds 1.77 MB against S's 0.85, ×2.1. The two cells that pass are ×5.2 (FLICK) and ×2.1
  (JUMPS).

## Verdict

**Holds.** B1 and m1–m5 are closed by the findings' words, each added number recomputed, nothing else changed. n1 and n2 are
wording minors and do not block. Not merged, as the row says.
