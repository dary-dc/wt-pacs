# LIST-JUMP-BEGIN-CAUSE-REVIEW: findings

Blind review of `claude/list-jump-begin` at `49b87d215` (draft PR 1031 into `claude/list-bounded`), against the brief and
plan of LIST-JUMP-BEGIN-CAUSE. The reviewer wrote none of the work. 2026-12-26.

## Checked

* **Page before its rows** (git log): §1's line `fbffc5a69` 20:37, §2's protocol `09773e50f` 20:43, the first rows
  `98719f238` 20:47; §3's protocol `8456fe2c0` 21:01, the repair's first rows `b709ce81c` 21:06. The protocol text is
  unedited after its push (word diff `09773e50f..HEAD` and `8456fe2c0..HEAD`: additions only, plus one source note
  "quinn 0.11.11 `poll_open`").
* **Rows recomputed** (`begin_line.py`, `jump_line.py --ratio LR/LR-before --visits`, and a script of the reviewer's
  over the raw rows): §2's table (n, jump 815/806, written 4, read 79, begun 235 (155–895) and 179 (88–276), the walk at
  the read 8/8 open and 7/8 bound + 1 open, released 0–1 and 51 ms, the bound's hold 9–197 ms) and §3's table (jump 806,
  269, 154, 146; begun 174 (130–456), 79 (78–86), 38 (26–62), 24 (22–25); sent once, read, queue, steps back 4.0, the
  ratios 0.334 (0.297–0.636) and 0.945 (0.743–1.485); head begun after the read 0–1 ms in 8/8 and 6/6, LR-before
  49–376 and 0–37; sent once to read 98–626 (159) and 144–673 (520); a full queue at the begin 8/8 and 2/8; r40's
  re-dials 4/6 and 3/6, first picture 7.4–13.6 s) all reproduce, except m1. 0 of 16 and 0 of 28 visits voided.
* **The test**, `a_want_arriving_while_the_bound_holds_is_begun_at_once`: passes 10 of 10; fails on each of three
  mutants: the `continue` restored after the select ("the new want's head waited for the bound"), the sleep arm's
  `continue` dropped (the bound gone: frames of the old want begun), the ask dropped in the select (the new want lost).
* **The code**: the repair is the select's sleep arm looping back and its ask arm falling through to `plan.next`; one
  frame a message over the bound; lab-levers only; no flag. No simpler form found. The stamps are lab-only debug lines.
* **Scope**: the diff from `336701659` touches the page, `list-small-jump.md` (corrected in place), the rig's README,
  `begin_line.py`, `run.mjs` (the page's write stamps, the server's debug target), the rows, `server.rs`, the line doc.
  Nothing outside the brief.
* **Arms at their best**: both release builds (LR-before the binary of `09773e50f`, the stamps alike; LR this tree's
  `target/release`), the same lab-levers load, interleaved by `lab/order.mjs`.
* **Gate**: not run whole here: `scripts/gate.sh --brief` stops at its prerequisites (no `wasm-pack` in this container,
  so the WASM client cannot be built; not installed, as the procedure says). Run instead on `49b87d215`: `cargo test`
  with and without `--features lab-levers` (234 and 194 passed, 0 failed), `scripts/comment_budget.sh` ok. CI did not
  run (the PR is into `claude/list-bounded`). `claude/list-jump-begin` merges into `claude/list-bounded` without conflict.

## Findings (none blocks)

* **M1, the action on A4's wait.** The page finds today's product (A4) holding the jumped ask in a fill frame's
  `open_uni` for up to 815 ms at r150, and gives it no repair because the list's bound removes it. The bound is a lab
  lever until LIST-UNDER-CUBIC decides; if that row ends "not in", today's reader keeps the wait with no row owning it.
  Suggested to the coordinator: LIST-UNDER-CUBIC's "not in" outcome appends a fix row for the fill's stream-credit wait.
* **m1.** §2's A4 "begun the ms that open returns: 76–815 ms after the read": the rows give 77–815.
* **m2.** `lab/want-message/README.md` gives §2's command but not §3's repair run (`ARMS=LR-before,LR`, `LINKS=r150`
  8 rounds and `r40` 6, `BEFORE_BIN` at `09773e50f`, `OUT=.../jump-begin-repair.jsonl`); the page's *Run* names it.
* **m3.** `list-small-jump.md`'s "common to the three arms, so not the list's" is dropped rather than corrected: LR's
  part of the begin is the lab bound's hold, which is the list's; the correction should say so in place.
* **m4.** PR 1031 carries `claude/list-small-jump`'s commits (not yet in `claude/list-bounded`): merge PR 1027 first, or
  know that 1031 brings it.

ready to merge: claude/list-jump-begin, 49b87d215
