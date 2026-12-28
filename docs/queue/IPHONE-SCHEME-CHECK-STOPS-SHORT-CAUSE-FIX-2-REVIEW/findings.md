# IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX-2-REVIEW: findings

Blind (this session, F2WV1D9p, wrote none of x5iwTYyT, bEzXuQmE, yVmajEii, x4W5ztLX, HDvDuPwy). Read: draft PR 1084,
`claude/iphone-scheme-check-stall` at FIX-2's `46fc6ec148` against its parent `09b9163989` (two commits, `b3658d6848`,
`46fc6ec148`). The branch's tip holds two later commits, `8e1d6933d4` and `0ff7ceecea`, by SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES
(running, bEQFwp1B): not reviewed here. *Derived* means computed by this session's own script from the committed rows of run
52200230052 (`runs/52200230052-524dc72cf-ios27/host/{relay.log,path.jsonl,server.out,cpu.log}`), not by the fix row's.

## What holds

* **Nothing else changed.** `09b9163989..46fc6ec148` touches the page, `runs/52195231955-01ec13a03-ios27/` (82 files) and
  `docs/lines/app.md` (one line); no file in `client/`, `server/`, `lab/`, `.github/`, `scripts/`.
* **m1.** Artifact 18011947406 (`scheme-check-stall-ios27`, run 52195231955, head `01ec13a037`, not expired) fetched by
  `gh api`: its 82 files and the committed folder's 82 have the same sha256, file for file. The page links the folder.
* **Visit 9, recomputed.** Relay session 9 opened 415.142 (times 1798421xxx s); frames 0 to 6 to the page by 415.780,
  frame 7 at 416.348, then nothing until "the page closed" at 419.403: **3.055 s**. Asks 6, 7, 8, 9 at 416.130/.131, 17 at
  416.350, 15 at 416.473. One `ask written` in 414 to 420.5: frame 6 at 416.644, **0.514 s** after its ask. Heads: frame 8
  at 416.349, frame 6 again at 417.115 (0.766 s apart), no "from the server" for either before the close. Path session 8
  (start 415.146, 7 samples): 11.28 to 12.14 MB from t 1.52 to 4.62 s, **0.277 MB/s**; cwnd 0.310 to 0.398 MB; RTT
  94.2, 67.3, 45.8, 249.6 ms; cwnd/RTT 4.2, 4.6, 6.8, 1.2 MB/s; 0 lost, 0 congestion events; gaps 0.253, 0.463, 0.421,
  1.134, 0.587, 1.377 s (median 0.525); 9.46 MB by t 0.63; whole span 2.63 MB/s. `cpu.log` samples at 413 (179.4 %), 414
  (194.6 %), then 441. Relay sessions 10 and 11 opened with "opening ask none"; 48 asks in session 10, median 0.039 s, max
  0.80 s. Every figure on the page matches (its "RTT 45 to 249 ms" truncates 45.8 and 249.6).
* **Sample gaps.** 25 path sessions over 2 MB (26 in all; session 10 carried 1.09 MB): median gap 0.259 to 0.525 s, 0.259 to
  0.3365 without session 8; whole-span rates 1.52 to 3.80 MB/s. The page's corrected range holds.
* **The outcome against the table.** W needs over 1 s; S needs `ask written` within 0.5 s; 0.514 s falls between them.
  "S at its edge", with n = 1 and "not a verdict", says that. The stamp's place holds: `link.rs` `send_frame` logs
  `ask written` before `media.send`, so before the bytes.
* **The duplicate reading** is labelled *theory, not shown by the rows*, and says what the rows do and do not show.
* **m2.** Every ratio on the page names its denominator: `schemeBytes` (counts a frame passed twice twice) for the
  52192452484 ratios, the series' 67.81 MB for the 52200230052 range, with the `schemeBytes` reading beside it.
* **Checks.** `scripts/check_links.py`: 3 unresolved, the base's three. Comment budget ok. `docs/lines/app.md` 12 285
  bytes on the branch.

## Minor

* **m1. "over all 1 260 asks ... up to 4.4 s" is a 5 s window's count, not all asks, and its maximum is wrong.** The
  relay logs 1 263 `request_frame` from the page. The fix row's script (status file §Check) matches each to the first
  `ask written` of that frame *within 5 s*: 1 260 matched, median 0.293 s, 445 over 0.5 s, max 4.42 s (reproduced). The
  3 outside: frame 7 asked 416.130 in visit 9's own session, never written before its close; frames 5 and 6 asked at
  859.954 and 861.144 in relay session 20 (open 857.072 to 901.028), written **5.71 s and 5.17 s** later. So the most
  is at least 5.71 s, not 4.4 s. Without a window (first write at or after the ask) the median is 0.294 s, 448 over 0.5 s.
  No outcome, verdict or decision moves: the point the sentence makes (W's 0.1 s premise does not hold, the 0.51 s is
  not this session's alone) stands and is stronger. To correct in place: "1 260 of the 1 263 asks had an `ask written`
  within 5 s: a median 0.29 s, 445 over 0.5 s, up to 4.4 s; of the other three, two came 5.2 and 5.7 s after the ask
  (relay session 20), and visit 9's ask for frame 7 got none before its session closed". The sentence is unchanged at
  the tip `0ff7ceecea`, in the section SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES is editing now: a dated note on its brief
  and on its review's names it, so it is corrected there in place, with no round of its own.

## For the merge (before this row, not FIX-2's)

PR 1084 merged in a scratch tree onto `claude/release-v0` (`8f4e57e668`) conflicts in `lab/viewer-shell/serve.sh`, and
the merged `docs/lines/app.md` (14 825 bytes) and `docs/lines/native.md` (15 261) are over 12 288. The same merge at
FIX-2's parent `09b9163989` conflicts on the same file, with app.md 14 826: the branch is 519 commits behind the
release. FIX-2 shrinks app.md by 1 byte. Whoever merges PR 1084 resolves both.

## Verdict

No blocker. **Ready to merge: `claude/iphone-scheme-check-stall`, `46fc6ec148`** (FIX-2's work; the two commits above it
are SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES's and wait on its own review). m1 goes to that row by a note.
