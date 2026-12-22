# WASTE-TRANSPORT-ROUNDING-REVIEW: findings

Blind (this session wrote none of the work), 2026-12-22, of `claude/waste-transport` at `5fde34b7a` (fix `2a81b3626`,
line doc `5fde34b7a`) against its parent `811171d78`, PR 631. No run: the brief decides nothing and measures nothing.

## What was checked

* **The diff.** Two files: `docs/transport/evidence/transport-waste.md` (lines 221, 222, 260, 261) and
  `docs/lines/transport.md` (one clause). Each number change carries a dated *corrected 2026-12-22* note where the text
  was. Nothing else moved; `git diff --check` clean.
* **m1 recomputed** (*derived*, from `lab/transport-waste/rows/memory.jsonl` at `5fde34b7a`, 36 rows, 6 a series and
  arm, peak RSS rise `hwm_rise_kb` in KiB): L-on exact `[16200, 16308, 16456, 16648, 16648, 18512]`, median 16 552 KiB =
  16.164 MiB = 16.949 MB, so 16.9. Right at both places it was quoted (222, 261).
* **m2 recomputed**: WT exact `[16328, 16388, 16388, 16664, 16688, 16748]`, 15.945–16.355 MiB, so 15.9–16.4. Right.
* **Every other number on the two corrected lines rechecked** from the same rows, all right: view WT 11.3 (11.1–12.0),
  L-on 11.2 (11.1–11.8), L-cwnd 3.7 (3.6–5.7) MiB; exact L-on 16.2 (15.8–18.1), L-cwnd 12.0 (11.8–12.2) MiB; in MB
  11.8, 11.7, 3.9 and 16.9, 16.9, 12.5; L-cwnd under L-on 26.0 % exact, 66.9 % view. Table line 187's relay "16.9
  (11.8) MB" agrees (WT 16.92, 11.81 MB).
* **Other quotes the brief might have missed**: `git grep` for 17.0 and 16.0 over `docs/transport/` and the line doc
  finds none of these medians or this range elsewhere.

Fixtures and limits: the rows are the branch's own (a fresh server a visit, through the relay at 20 Mbit/s and 40 ms,
6 visits an arm and series); this review recomputes their arithmetic and claims nothing about the measurement itself.

## Gate

`scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container
(`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; not built here, the worker changes no tool). CI runs no gate
on this branch (`gate.yml` fires on pushes to `claude/release-*`, `main` and others, not `claude/waste-transport`). The
repo steps a docs change touches were run on their own at `5fde34b7a` (`gate.log` here): comment budget passes; links: 3
unresolved, the same 3 at the parent, none in a changed file; no personal path; **line docs: fail**, below.

## Findings

* **B1 · `docs/lines/transport.md` over the gate's 12 288 bytes (the branch's, made worse by this fix).** 12 643 bytes
  at `5fde34b7a`; `claude/release-v0` has 12 279. The branch crossed it at `3574a5314` (12 306) and every later commit
  added to it (12 440, 12 494, 12 578, and +65 here). `scripts/gate.sh`'s step "every line doc in docs/lines/ is at most
  12 288 bytes" fails on the branch and would on its merge; `docs/lines/README.md`: "Finished entries leave the file, and
  git keeps them." Blocks the merge, not the correction. Fix row appended: WASTE-TRANSPORT-LINE-DOC-TRIM and its review.

## Verdict

m1 and m2 are corrected right, at every place they were quoted, and nothing else moved. Not ready to merge until B1
is closed: the gate's line-doc step is red on `claude/waste-transport`.
