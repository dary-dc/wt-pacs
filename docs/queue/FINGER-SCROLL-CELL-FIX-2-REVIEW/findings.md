# FINGER-SCROLL-CELL-FIX-2-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/finger-scroll-cell-fix` `2ea0c3438` (draft PR 927 into `claude/release-v0`), the fix `79665ddc1`, the
merge `8c1575e95` and the line doc `2ea0c3438`, against FINGER-SCROLL-CELL-FIX-2's brief (B1, m1 to m4 of
`docs/queue/FINGER-SCROLL-CELL-FIX-REVIEW/findings.md`) and its Result. This session wrote none of it. Nothing was run on a
phone; the checks below are reads of the page and runs in a cloud container.

## Checked and holding

* **B1, the split counted against item 1.** §6.4 item 1 now reads "from slice 1, one stroke down, … and lift; rest 3 s; then
  one up. Rest 3 s." and item 2 rests 3 s after each of six stops. With "Rows are split into trials at gaps of 3 s or more"
  that is 2 strokes + 6 stops = 8 trials a block, what "a block whose count is not 8 (2 strokes, 6 stops)" expects
  (*derived* from the text). Nothing else in the split rule changed (`17e3376c7..79665ddc1`: one clause in item 1).
* **The merge.** `claude/release-v0` is at `2c2fc1849`, an ancestor of the tip; `git merge-tree` of the release and the tip
  is clean. The tip differs from the release in two files only: `docs/client/evidence/finger-scroll.md` and
  `docs/lines/client.md` (the date and "; cell §6", nothing else).
* **The line docs' size.** `docs/lines/client.md` is 12 283 bytes; the largest three are 12 262, 12 280, 12 283; every line
  doc within 12 288 (the gate's step 97 rule, read at the tip).
* **`PAGE_ARGS` against `dev-server.py`.** `python3 server/dev-server.py --help` at `2ea0c3438` lists `--series-dir` ("serve
  each series scripts/series-root.sh wrote here by its id, ?series=<id>"), `--cert`, `--key`, and no `--beacon`; the viewer
  reads `?series=` (`client/viewer/head.js:7`). `scripts/series-root.sh` exists and writes `<id>/metadata.json`,
  `<id>/dev-transport.json` naming the series server's URL, so "against the same series servers" still holds.
* **m3, the rating** reads as one rule with the ordered table: F applies first, and the rating can turn it into C only if 4
  meets both bars.
* **m4, the first stop:** the page says its band may be off and its room is at least 8 either way; true by construction
  (every target in 9..n−8). The draw, the seed and the table are unchanged: the script, copied out of the page at the tip and
  run twice (`python3 -I`), prints the same 12 lines both times, each found verbatim in the page.
* **Nothing outside §6 but the merge:** `79665ddc1` touches only lines 132–206 (§6 starts at 109). The two hunks above §6 in
  the release diff (lines 6 and 78) are the cell row's own, already reviewed.
* **CI on PR 927's head `2ea0c3438`:** parts and deploy green; gate (product) red at one step, `bash deploy/seccomp-uring.sh
  --check`, `curl: (22) The requested URL returned error: 503` (job log of run 51937245661), a fetch of an external file,
  not this docs-only diff; the release tip `2c2fc1849` is green on every check. The same step run here at `2ea0c3438`:
  "seccomp-uring.json: default profile + io_uring, current". The full gate was not run here; CI was not re-run.

## Minors (none blocks)

* **m1, the rest equals the split.** The split is at gaps of 3 s and the asked rest is 3 s; the gap between trials is the
  rest plus the lift and the next touch, so it is above 3 s when the rest is kept, but a hand that counts a short rest joins
  two trials. The page already catches it (the count not 8 is flagged and matched by hand against the sheet). A sentence such
  as "rest a full 3 s, counted" would make it rarer; not needed.
* **m2, wording.** "4 meets both bars" in the rating clause means on both series, as row C says; "on both series" could be
  added. Wording only.

## Verdict

ready to merge: claude/finger-scroll-cell-fix, 2ea0c3438. No blocker; no fix row. The CI gate's red is an external 503 at
the seccomp step, which passes here; a re-run of that job before the merge is advised.
