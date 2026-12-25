# WANTED-LIST-IN-PRODUCT-REVIEW: findings (2026-12-25, blind)

Reviewed: WANTED-LIST-IN-PRODUCT's Result (`docs/queue/WANTED-LIST-IN-PRODUCT.md`, ledger `c3ee855c6`). It built nothing
(no `claude/wanted-list` branch on origin, no open PR naming it: checked), so the review is of its reading of the trial and
of the change it names. Sources: `claude/list-unheld-trial` `a209e6339` (`docs/design/evidence/list-without-a-hold.md`
§2–§4, `lab/want-message/rows/unheld.jsonl`), the status files of LIST-UNHELD-TRIAL, -REVIEW, -FIX, -FIX-REVIEW, and
`claude/ask-depth-by-link` `8176300a3` (`docs/client/evidence/ask-depth-by-link.md`).

## Held

* **The conditional fired rightly.** The trial's verdict is outcome (3) of its pre-registered §2 ("I refuted on x, a lost
  frame, a stall or messages: the list as built does not replace today's messages"), reviewed (LIST-UNHELD-TRIAL-REVIEW:
  "Verdict stands") and kept by the fix (a209e6339, §4 corrected in place). So "build nothing" is the brief's rule applied.
* **Every number quoted recomputes** from `unheld.jsonl` (an independent script, medians of the non-VOID visits;
  measured): r150 JUMP I 3 561.5 ms, A\* 1 878.5, A 3 542; r40 JUMP A\* 902, A 1 728; messages up on RETURN I 27, A 20 on
  both links (938 B against 740 B); A\*'s slowest step at r40 1 452.5 (RETURN) and 1 512 (SCROLL) against A's 990 and 852.5.
* **Scope** is the trial's, stated as measured there, not here; no time given as a phone's.
* **Not waited for** is said: LIST-UNHELD-TRIAL-FIX-REVIEW was started (heartbeat 05:11), not done, at this review.

## B1 (blocker on the Result's named change): ASK-DEPTH-BY-LINK does not give the depth the trial measured

The Result: "Smallest change to today's messages it supports: the depth of asks set by the link (arm A\*, … a jump 0.90
against 1.73 s at r40, 1.88 against 3.54 s at r150) … That change is already ASK-DEPTH-BY-LINK (PR 839) … nothing new is
appended."

The trial's A\* is `askDepth` = D_min, "1 at r40, 2 at r150 on 2.15 MB" (§2's arm table). PR 839 clamps the same formula
to [4, 16]: "Within [4, 16]: 4 is the old constant, the floor …" and "a stale short trip gives a shallower depth, never
below 4" (`docs/client/evidence/ask-depth-by-link.md`, lines 17–20, at `8176300a3`); its rerun 2 read "big r150 depth 4 at
every reading" (ASK-DEPTH-BY-LINK-FIX's Result). So on 2.15 MB frames PR 839 is arm A, not A\* (derived from the code's
clamp and the rows' depths): the halved jump the Result credits to it is not what it builds, and no row in the queue builds
a depth under 4. By the file's rule (a problem found gets its action the same day), the change the trial supports is
unowned.

Fix row appended: **ASK-DEPTH-BELOW-FOUR** and its review: the depth allowed under 4 once timed, with a floor chosen by a
pre-registered measurement (floor 4 = PR 839, 2, 1 = the formula unclamped; r40 and r150; 2.15 MB frames; JUMP, RETURN,
SCROLL), since the trial measured both sides of the floor: depth 1 at r40 lost the slowest step (1.45–1.51 against
0.85–0.99 s), depth 2 at r150 halved the jump. Theory, not measured: a floor of 2 keeps r40's slowest step and r150's
jump. It also corrects WANTED-LIST-IN-PRODUCT's Result line in place.

## Minors

* **m1, the lost-frame attack, applied to the reading.** The trial's cells hold no reconnect and no carrier change, and
  its I lacks §6's re-send for a frame skipped as open (§2, *Not at its best*); "no frame owed failed to land" (§3) covers
  the 128 visits only. Nothing is built, so no reader pays; a later list trial owes a reconnect cell. No row.
* **m2, the messages ground is small in bytes.** RETURN's refutation is 198 B up a visit (938 against 740 B), a count by
  the pre-registered bar (as LIST-UNHELD-TRIAL-REVIEW m2). The Result leads the owner's paragraph with the jump, which is
  right; the verdict holds on r150 JUMP alone against A\* (1.90 ×). No row.
* **m3, "today's messages" on r150's jump.** I ties A, the product's depth 4, on r150 JUMP (3 562 against 3 542 ms); it
  loses only to A\*, a depth the product does not have (B1). The Result says "at the smaller depth", which is accurate; the
  owner's paragraph ("the image you want waits behind the images the server had already begun") is true against A\* only.
  Folded into ASK-DEPTH-BELOW-FOUR's correction.

No code to rerun, no mutant to redo, no gate (nothing written outside the ledger). CI did not run.
