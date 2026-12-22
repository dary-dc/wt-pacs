# Review of PR 651 (`claude/window-follows-cwnd` at `ef631c40a`): the send window that follows cwnd, not adopted

Blind: this session wrote none of the work. Read against the brief, the page's own §1–§4 and the queue file's §Reviews.

## Checked

* **Pre-registered before the rows (measured from git).** Page at `8e63ccd9e` (16:34:43 UTC); the first counted row
  16:41:23 (`window-fast.jsonl`), committed at `e415cae94` 16:43. Amendment 1 (`f41755f9e`, 17:08) before the first
  5M-loss row (17:12:07); it changes only the visit limit. The rows' `commit` field is the rig's revision at run time
  (fast `8e63ccd9e`, 20M `e415cae94`, 100M-deep `5a92bc115`, 5M-loss `f41755f9e`); the rig files are the same at
  `8e63ccd9e`, `e415cae94` and `5a92bc115`.
* **The rows are what the page says.** 24 visits a form, 6 a series an arm; the arms alternate D W W D by round on every
  form and series; each form's `relay` field is §2's; no visit failed or missed a frame (`unique` 50, `failed` 0).
* **Recomputed with a script of this review's own** (not `window_summary.py`): every median and range of the table,
  the asks before the fill, cwnd, loss, MTU, and the percentages (+58 %, +13 %, −7 %, −12 %, 3–9 MB) agree to the
  rounding shown. `window_summary.py` reproduces the same.
* **The verdict follows §1's rule**: three cells fail (20M exact far ask, W median 3.16 s above D's slowest 2.87 s;
  5M-loss view fill 28.8 s above 25.7 s; 100M-deep view memory 12.45 against 11.8–12.3), so not adopted.
* **The lever is what the page says**: `server/src/transport/link.rs` sets `set_send_window(cwnd + ahead)` once
  before each frame, `ahead` two of the series' largest frames, no upper bound; the loser's re-check names exactly this.
* **Nothing outside the brief**: no file under `server/` or `client/`; `docs/transport/design.md` one T3 clause;
  `docs/lines/transport.md` one line; the rest under `lab/transport-waste/` and the page.
* **Gate pieces run here**: comment budget ok; `check_links.py` 3 unresolved, the same 3 as `claude/release-v0`;
  no personal path. Not run here: the full gate (no `wasm-pack`) and the absence checks (stopped: lab-only diff).
  **No CI run on `ef631c40a`**: the branch is not `claude/release-*`, so `gate.yml` did not fire; the diff touches no
  code the gate builds.
* **Not rerun**: no counted visit was repeated (the verdict keeps the default; a rerun could not move what changes).

## Minor findings (no blocker; no fix row: none moves a cell or the verdict)

* **m1 · memory's unit.** `hwm_rise_kb` is `/proc` kB, i.e. KiB; the page and summary divide by 1000 and write MB,
  2.4 % under true MB (18 680 KiB is 19.1 MB, 18.2 MiB). The same for both arms, so the comparison stands.
* **m2 · 100M-deep's rate.** §Results says fills ran at 78–92 Mbit/s "so the Python relay does not bind below §2's 80";
  one D exact round ran at 77.8. The medians are 84–91, so the form stands under §2 read by medians; the sentence
  should say so.
* **m3 · plain words.** "parks 11 to 18 MB of not-yet-delivered frames" gives the whole peak-RSS rise to the send
  window; W's 3.0–5.3 MB on fast view shows a floor that is not the window. Unlabelled theory in the owner's paragraph.

ready to merge: `claude/window-follows-cwnd`, `ef631c40a` (into `claude/release-v0` at the coordinator's word, §Merges).
