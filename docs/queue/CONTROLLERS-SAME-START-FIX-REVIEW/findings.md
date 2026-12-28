# CONTROLLERS-SAME-START-FIX-REVIEW: findings (2026-12-28, blind)

Reviewed: `claude/controllers-same-start` `9e5fdd45a7` (draft PR 1081 into `claude/release-v0`, three commits over the reviewed
`b030766a5b`) and the page's ledger commit `c4b418846e`, against `CONTROLLERS-SAME-START-REVIEW/findings.md`. This session wrote
none of the work. Tool written here: `no_verdict.py` beside this file (the parent review's `recompute.py` with a pair floor).
Every figure is **measured** from the row files at `9e5fdd45a7` unless labelled.

## What was checked, and what held

1. **CI on the tip** (run 52188799048): `gate (product)`, `gate (lab)`, `parts`, `gate-passed` green; `check_links.py` there:
   0 unresolved. **`deploy` red** (item 6).
2. **B1: held.** The README names `claude/work-ledger:docs/queue/CONTROLLERS-SAME-START/`; its rig and series paths now come from
   two variables, and CI's "no personal path" check passes.
3. **m1: held.** `summary.py` at the tip reproduces the committed summary byte for byte. `no_verdict.py`, written apart, gives
   the same cells and arms with no verdict: `w4d` opening (B, C, C12), fill (all four), fast scroll steps and stop (all four;
   B, BB, C), `wifi` fast scroll steps and stop (all four). That is **6 cells**. The fix's result says "10 such cells", but 10
   is the count of summary lines that carry the mark: each cell appears in both the link-by-cell list and the grid. Losses are
   unchanged at BB 8, B 11, C 24, C12 28, and the pick is BB then B. **Mutant redone** (`PAIRS_FOR_A_VERDICT = 0` in a copy of
   `summary.py`): 0 marks, B 13 lost (6 mobile-like), the others unchanged. `no_verdict.py --floor 0` gives the same.
4. **m2–m4 on the page: held.** Voids by arm B 10, C 7, C12 6, BB 2 (B: `w4d` 6, `wifi` 3, `w3d` 1); 20:04:11 and 20:04:38Z;
   the losses on the opening read are the rule's: `w4d` BB<B 5/5 and BB<C12 5/5, `wifi` B<C12 4/5 and BB<C12 4/5. The
   sensitivity line is quoted from the parent review. The grid's rows are the summary's.
5. **m5: held.** `docs/client/design.html`'s server box names `bbr` as the default (`Congestion::default()` and the test at
   `server/src/transport/tuning.rs:177`) and the two arms. T1 in `docs/lines/transport.md` owes `bbr-bound` against `bbr`.
   The line doc is 12 240 bytes on a scratch merge onto `claude/release-v0` (`570cf7468e`; the branch already contains
   the tip). The comment budget is ok.
6. **Nothing outside the findings changed.** The branch diff touches the five files that B1, m1 and m5 name; the ledger diff
   touches only the page.

## The deploy job (not this change; no rerun asked)

`deploy` fails at `client/viewer/telemetry-check.mjs:90`, "each step's picture painted, its wait in ms". The scroll's step to
frame 2 at 375 ms has a null wait. The next step came 253 ms later, and the check wants each wait under 250 ms
(*derived*: a timing check on a shared runner). The branch changes none of the deploy image's inputs: its whole diff
over `b030766a5b` is `docs/` and `lab/controllers-same-start/`. The same job passed on `b030766a5b` (run 52186614758).
Among the 28 recent gate runs read, the only other red `deploy` failed on a different check (run 52167028461). Whether the
check flakes is *not shown*: nothing was rerun. This is not a blocker for this branch. Owed to the client line: the
check's timing.

## Minor

* **n1.** The fix row's result says "10 such cells"; there are 6 cells (10 summary lines). This is in the status file only;
  nothing on the branch or page says 10.

## Not checked

The run itself was not repeated, as the parent review held (no rerun owed). Locally `check_links.py` shows 3 unresolved paths,
on `claude/release-v0`'s tip as well, while CI shows 0: a container difference, not chased. The gate was not run here
(the WASM prerequisite is missing); CI's gate on the tip stands for the merged tree.

## Verdict

ready to merge: `claude/controllers-same-start`, `9e5fdd45a7`.

Fixtures and limits as the row's: one 4-core cloud container, a userspace relay at or under 35 Mbit/s, headless Chromium, one
16-frame synthetic series; no phone.

## For the owner, in plain words

The fixes do what the first review asked. The link checker now finds every path. The table says "no verdict" in the six places
where too few visits were left to judge, and turning that rule off brings back the old mistake. The two stale pages are
corrected. The result stands: `bbr-bound` first and `bbr` second go to the phone. One automatic check failed, the deploy
check's timing on a shared machine. This branch touches nothing that check runs, and the same check passed on the commit
before. The branch is ready to merge.
