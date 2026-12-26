# IPHONE-MEMORY-DOORS-FIX-REVIEW: findings

*Blind review, 2026-12-26, of `claude/iphone-memory-doors` 5e21bf46f..07dbe8d9d (PR 954, draft, into
`claude/app-docs-gather`) against `docs/queue/IPHONE-MEMORY-DOORS-REVIEW/findings.md` and §Reviews of
`docs/queue-measure-2026-12-22.md`. The reviewer wrote none of the work.*

## Each finding, as checked

* **B1 closed.** The amendment (P6, step 5's `rtc-send`, step 6's `page` mutant on the channel's byte 1000, the yardstick,
  the launch rows, which job counts) is `c3d3f6823`, pushed 03:13:15 UTC (the branch's activity); run 51888871640 at
  `6445cf61d` was pushed 03:13:42 and created 03:13:44, the amendment its parent. `9a362e913` (after the run began) only
  replaced the amendment's "03:30 UTC" with "03:13 UTC (`c3d3f6823`)". Recomputed from the rows: `rtc-send` exact 5 of 5
  on 26.2 (343–418 ms before the hold's end) and 5 of 5 on 26.5 (207, 333, 333, 389, 381 ms); the `page` mutant's channel
  "neither at 1000", the `native` mutant's exact; `native` spoils `fetch` and the file read. P6 holds as written.
* **M2 closed.** `doors.js`: `copyArm` times 16 copies as one interval; nothing else in `runArm` changes. Recomputed (ms a
  MiB, medians of five): copy 0.312 / 0.438; loop16 1.375 / 1.500; builtins 2.812 / 3.437; import 2.688 / 4.250; latin1
  1.875 / 1.813; ratios 4.4, 9.0, 8.6, 6.0 and 3.4, 7.9, 9.7, 4.1, as the table; extremes 1.375 / 0.687 = 2.0×; the
  copy's rounds 1 to 11 ms for 16 MiB. P3's restatement holds.
* **B2 and m2 closed as the brief allows.** `memory-doors-27` of 51856917321 committed, `cmp`-identical to artifact
  17878079060 (Xcode 27.3, one `timeout` row, `RUNTIMES=iOS-27-0 iOS-27-2-`). The six jobs' times read from the API: 65,
  65, 6.6, 56, 55 and 85 min; the last's annotation "exceeded the maximum execution time of 1h20m0s", its step still
  `in_progress`, no log (404) and no artifact. The account says so, the cause unknown and owed with P1, not put on the
  runner. The launch rows (`Doors.swift`: `reached` at the delegate's init and the scene's connect, row and stdout) work:
  `doors: delegate`, `doors: scene` in both 26 runtimes' stdout and two `launch` rows each. Dropping `removeItem(rowsFile)`
  from `start` is needed for them and changes nothing else: `run.sh` already removes the file before each launch.
* **M1 closed.** Re-fetched at `WebKit-7626.1.17.10.8`: `addBuffer:name:contentWorld:` at `WKUserContentController.h:152`
  with `WK_API_AVAILABLE(macos(27.0), ios(27.0), visionos(27.0))`; `_addDataSpan:` at `WKUserContentControllerInternal.h:48`;
  `WKUserContentControllerPrivate.h` names no buffer or span; `buffers` at `WebKitNamespace.idl:34`. Rows: `"buffers":"object"`
  on every 26.5 page row. Verdict unchanged, rightly.
* **m1 closed.** P2 "holds by source (*derived*)".
* **Rows the artifact's.** All ten files of `runs/51888871640-6445cf61d-ios26/` `cmp`-identical to artifact 17889486806.
* **Nothing else changed.** The diff: the page, the two runs' files, `docs/lines/app.md` (one line), `Doors.swift` (+16 −2),
  `doors.js` (+12 −2). The verdict's other doors untouched.
* **Checks.** Scratch merge onto `claude/app-docs-gather` (`ad3f373fd`, no conflict): comment budget ok, every line doc
  within 12 288 bytes (app.md 6 444); `scripts/gate.sh --quick --no-browser --parts lab` OK in 180 s (log beside this file).
  Not run: product and native parts, browser steps; CI's gate does not run on a PR into this base. No simulator here, so
  the mutants were read from the rows, not rerun.

## Minors (for the gathering row; none blocks)

* m1. The workflow's runtime pick reads `iOS-27-2-` on the Xcode 27.3 image (`runtimes.txt` of 51856917321; the list has
  `iOS-27-2-iPhone19-4`); the page names it but the workflow is unchanged, so the next `xcode-27` run on that image asks
  for a runtime that does not exist. The lab's harness only.
* m2. The 26.5 file-panel miss in 51888871640 is reported; P4 rests on the two runs before.

## Verdict

No blocker. Ready to merge: `claude/iphone-memory-doors`, `07dbe8d9d` (PR 954, into `claude/app-docs-gather`).
