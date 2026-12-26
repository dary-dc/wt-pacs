# COPIES-SOCKET-TO-SCREEN-FIX-REVIEW: findings on PR 931 (`claude/copies-socket-to-screen` 14e7adf2e)

Blind review, §Reviews of `docs/queue-measure-2026-12-22.md`, 2026-12-26. The reviewer wrote none of the work. It checks
the fix of `docs/queue/COPIES-SOCKET-TO-SCREEN-REVIEW/findings.md` (B1, m1–m6), on the page at b68f3234c → 14e7adf2e.

## Checked, and holding

* **Nothing else changed.** `git diff b68f3234c 14e7adf2e`: the page, `docs/app/README.md` one line, `docs/lines/app.md`,
  `bench.js` one import (m6). No row file, arm, threshold or prediction moved; §The decision reads as at `8a67d1a43`.
* **B1 recomputed from the rows** (my own script over `run-51851180616-922998be9/rows.jsonl`, 280 frames, 5 rounds):
  each arm's ms a frame as the median of the 5 round medians, with their range. They match the page's table to the
  digit: decode 10.553 (10.547–10.695); `slice-coded` 0.478 (0.473–0.492), 4.5 %; `D` 0.105 (0.100–0.155), 1.0 %;
  `copy-out` 1.505 (1.465–1.557), 14.3 %; `copy-kept` 0.275 (0.270–0.382), 2.6 %; the paired median over the 280 frames
  of `copy-out` − `copy-kept` 1.205, 11.4 %; `hash-copies` 0.145 (0.140–0.175), 1.4 %; `hash` 1.957, 18.6 %; `upload`
  0.323 (0.315–0.477), 3.1 %. `read.py` on the rows: 280 of 280 exact; `read_test.py` OK.
* **The rule as pre-registered.** The second clause ("or it is on the wait for a frame painted at once") is applied, not
  rewritten; the "on the wait" definition is stated and dated as added after the review, with no new run.
* **Rows on the wait, read at `aa62b4f8d`:** `downloader.js:230` (`copies.set(index, rec.bytes.slice())`) is before the
  post at `:231-234`; `decoder.js:65-69` checks (`:33` the hash), posts the picture (`:67`), then hands the wire buffer
  back (`:69`), received at `downloader.js:858`; `htj2k.js:71-72` the fresh buffer and its copy; `controller.js:187`
  the store's `put` for each exact frame not already kept. So rows 6, 9, 12, 13 are on the wait as said, and the cache's
  copy can be taken at `:858` before the buffer returns to the ring (the queued row's to do).
* **Actions.** Row 12's buffer to the reuse question (`claude/frame-buffer-reuse` exists; the owner's "never a constant"
  ruling quoted at `queue-measure-2026-12-22.md`, FRAME-BUFFER-REUSE-THEORY); row 6 queued as CACHE-COPY-OFF-WAIT and its
  review (both briefs in the queue file); row 13's copies not queued with a labelled reason, as the fix brief allows.
* **Minors as worded.** m1: re-read upstream at `62fac131de7e`: the `Overview.md` sentence is verbatim, and `byob.md`
  limits it to `shared` memories, as the row says. m2 labelled *theory*; m3 points to the reuse question, the ring out;
  m4 7 and 10 copies agree with §1's count line (0 or 3 in the link, then 7); m5 scoped to what was timed; m6 one import.
* **CI and the gate.** The bench's workflow ran green on 14e7adf2e (run 51930697310, push); its figures are not used.
  `scripts/gate.sh --quick --brief` stops at prerequisites (`client/transport/wasm/pkg` missing, `wasm-pack` not in this
  container), log beside this file. By hand on 14e7adf2e, which contains `claude/app-docs-gather` (the merge is the tip):
  comment budget ok; line docs within 12 288 B (`app.md` 6 451); links 3 unresolved, the same pre-existing 3; no personal
  path; lab absent ok. CI's gate did not run (the PR is into `claude/app-docs-gather`).

## Blockers

None.

## Minors (wording; for the row that gathers minors, no fix row)

* **n1** `docs/app/README.md` and the Verdict set two measures side by side: the frame buffer's "12 %" is the first
  clause's (a coded GiB), the cache's "4.5 %" the second's (ms a frame; 4.7 % a GiB). One measure per sentence: 11.4 % and
  4.5 % a frame, or 12 % and 4.7 % a GiB. The plain words' "about an eighth" is the GiB figure (a frame's is a ninth).
* **n2** Row 13's copies, "inside the plain copy's own spread across rounds (`copy-kept` 0.270–0.382)": that is another
  arm's spread; the copies' own range (0.140–0.175) is clearly above zero. The reason that stands is the build cost
  (labelled *theory*); say the noise clause as "a gain smaller than one round's spread of a plain copy", or drop it.
* **n3** m1's row says "not re-read here": it is now re-read, verbatim; the hedge can go.
* **n4** Pre-existing, outside the fix: the page's opening quotes `link-share-or-pass.md`'s "Android's shared memory 1 + D",
  while §1 row 4 and the plain words count 0 in the link on shared memory. Say which count is meant.

ready to merge: claude/copies-socket-to-screen, 14e7adf2e
