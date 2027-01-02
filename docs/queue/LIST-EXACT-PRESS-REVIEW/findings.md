# LIST-EXACT-PRESS-REVIEW: findings (2027-01-02)

Blind review of LIST-EXACT-PRESS (draft PR 1122, `claude/list-exact-press` at `15b5d0e30f`, into
`claude/ordered-list-only-trial`), by `queue-measure-2026-12-22.md` §Reviews. The reviewer wrote none of the work.
The rig was not run again (about two hours). Each check below was redone from the committed rows with scripts of the
reviewer's own (`recompute.py`, `nrule.py` in this folder). It does not use `against_today.py`.

**Verdict: holds.** No blocker, no fix row. m1 to m5 are minors, to be gathered by the row that collects them.

## Checks redone

1. **Page before rows (held).** The protocol and all four predictions were pushed at `27f35b581b` (13:15 UTC) and the
   pilot's n at `0e8880767c` (13:37). The first counted row is at `7b57904031` (13:48). Between `0e8880767c` and the
   tip, §1 to §3 are unchanged: the diff adds only §4, §5 and the plain words.
2. **The pilot's n rule (held, recomputed).** The pilot has 36 visits over rounds 100 and 101, with one VOID (c55 L6 PRESS).
   The largest n is 7, from c55 PRESS-FILL L6 − L2 (s = 125 ms, δ = 100 ms), as the page says. The pairs that lack a second
   round because of the VOID (c55 PRESS, L6 − T and L6 − L2) fall to the floor of 6.
3. **The rows are what the page says (held).** `rows/exact-press.jsonl` has 126 visits: rounds 0 to 6, the arms
   T, L6 and L2, the links r40, c725 and c55, the cells PRESS and PRESS-FILL. The flags match §1:
   `bbr-bound --initial-window-bytes 240000`, plus `--send-window-bytes` 6291456 or 2097152. There are 2 VOID, both
   at c725, one L6 PRESS and one L2 PRESS-FILL. Every kept press has a `pressMs` and ends on *✓ Lossless*: 124 of 124.
   The branch's `server/` and `client/` are unchanged since `27eebeff2a` (read), so the arms are the trial's.
   *Limit:* the rows do not record each tree's build commit, so T at `8f4e57e668` is taken as the page states it.
4. **The numbers recompute (held).** The medians match §4's table to the ms; the only difference is a 6-visit median
   that the page rounds (c725 PRESS L6, 311.5 ms). The paired differences and their 95 % t-intervals match too: the
   median is printed and the interval is built around the mean, as `against_today.py` does. The following also recompute
   from `landed`: the view frames ahead (r40: T 1, L2 1, L6 2), the exact frame's last byte (r40 fill: 998, 1090 and
   1171 ms), the rest figures within 4 ms, and the decode gap (106 to 115 ms at r40; 148 to 201 ms at c725 and c55).
   So do the theory figures: m + F ÷ R is 885, 190 and 219 ms; the bound in prediction 2 is 0.24 s and 0.05 s; the bound
   in prediction 3 is 0.33 s.
5. **The claims stay inside the fixtures (held).** The page names its limits: one series, frame 0, simulated links, one
   container, `bbr-bound` only, no phone. W 4 MiB, the branch's own value, was not run, and the page says so. I found no
   arm run below its best otherwise. The pinning to cores 0 to 2 applies to every arm alike.
6. **Code (read, and mutated where it can be done without the browser).** `judged()` for the press cells and
   `ahead_of_exact()` were mutated three ways. (a) The wait was read from `firstPicture`: the r40 fill medians
   become 1301 to 1310 ms and the losses vanish. (b) Frames that landed before the press were counted as ahead: L6
   then shows 5 frames ahead. (c) One press was made to fail its check: it counts 15 s and its interval widens to
   [−2819, +6846]. Each mutant shows in the output. None of these is an automated test; see m4. The unmutated reader
   reproduces the committed `exact-press.txt` byte for byte. The rig's label check in `press()` was read: it waits for
   `/^✓ Lossless/` and fails on `/failed/`, matching `screen.js`'s two labels. It was not mutated, because that needs the
   browser rig.
7. **The merge and the gate.** A scratch merge onto `claude/ordered-list-only-trial` is clean. `comment_budget.sh` is
   ok, every line doc is under 12 288 bytes, and the syntax of the `.mjs`, `.sh` and `.py` files checks. `gate.sh --quick
   --no-browser` stops at its prerequisites because this container has no WASM build (missing
   `transport_wasm_bg.wasm`); nothing was installed. CI does not run on this base.

## Minors

* **m1. The cause in §5 and in the plain words does not match the rows (derived).** The page says lists "let those
  finish first". That is not what the rows show. At r40, during the fill, the view frame already under way at the press
  lands *after* the exact frame in every arm: the first view frame after the exact one lands +112 ms later in T,
  +23 ms in L2 and +26 ms in L6 (medians of 7). With lists, the exact frame does not wait for that frame to finish.
  More of it goes out first: about 0.09 s more (about 0.22 MB at 20 Mbit/s, **derived**) than today, where the exact
  frame's stream outranks it. So L2 − T is +102 ms even though T and L2 have the same number of *whole* frames ahead.
  Proposed wording: "with lists, more of the frame the server had already written goes out first". Label it
  **derived**, since the server's send buffer at the press was not logged.
* **m2. A failed press is not reported by `against_today.py`.** A press with `pressError` counts 15 s, but it is not
  counted in "VOID or failed visits", although §1 says a *Lossless check failed* is reported. No counted row has one (3.),
  so nothing here changes. Why no fix row: it is a lab reader, no result rests on it, and the fix is one line for the
  next row that uses the press cells.
* **m3. An old figure is not reached.** `lists-only-against-today.md` still says the press is **not measured**
  (lines 50–53, 255 and 272) and gives no pointer to `lists-only-exact-press.md` (§Rules of this file, *A new figure
  reaches the old choices*). The fix is one pointer in each place.
* **m4. Mutants not recorded.** The plan's "each new check mutated" has no record in the row's commits or its status
  file. This review ran the three mutants in 6.; the rig's label check is still unmutated.
* **m5. Where the r40 W finding goes.** Prediction 3 was refuted at r40 during the fill (L6 − L2 +56 ms [+7, +211]).
  LIST-W-ARMS is already started and its cells do not include a press. LIST-DECISION-PAGE names the exact press among
  its cases, so the finding reaches the owner there. No new row.

## For the owner, in plain words

The lossless-press test was done correctly. Its plan was written down before the test ran. Its numbers come out the
same when recomputed from the raw records. Its claims stay within what it tested: one test series and simulated links,
not phones. Its conclusion holds. Once a picture has finished loading, the list version delivers the lossless picture
as fast as today's version does. If the press comes while the first pictures are still loading on a slow 20 Mbit/s
link, the wait is 0.1 to 0.18 s longer.

One explanation in it is not quite right. It says the list lets the pictures already on their way finish first. In
fact the lossless picture still overtakes them, but more of the picture already in progress gets out ahead of it. That
is a wording fix, and no number changes.
