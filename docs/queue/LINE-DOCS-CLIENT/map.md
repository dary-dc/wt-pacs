# docs/lines/client.md: the map of removed entries

From `claude/release-v0` `600b96832` (111 963 bytes) to `claude/line-docs-client` `532016359` (14 124 bytes; PR 530). One line
per removed entry: "done at <commit or PR>" (the commit is the merge that brought the branch toward `claude/release-v0`;
every branch named is an ancestor of `600b96832`, checked with `git merge-base --is-ancestor`) or "moved to <place>".
Where an entry held an open item, the item is named and where it now stands. Line numbers are the old file's.

Every review row named "owed" or "next" in the old entries has `state: done` in its status file on this branch as of
2026-12-16 about 01:30 UTC (checked: OUTAGE-WITHHELD-FIX-REVIEW, GROUP-HOLD-LOSS-REVIEW, MANIFEST-PRELOAD-REVIEW,
LOSSLESS-BACK-M2-REVIEW, FULL-SCREEN-CHECK-FIX-REVIEW, EXACT-FAILED-BLOCKED-REVIEW, LOSSLESS-STAYS-REVIEW,
LOSSLESS-LOST-FIX-REVIEW, OPEN-DIAL-FIRST-FIX-2-REVIEW, VISIT-REPORT-REVIEW, VISIT-REPORT-FIX-REVIEW,
LIST-ONE-ROW-FIX-REVIEW, MEMORY-CHURN-CLOUD-FIX-REVIEW, CLIENT-DOCS-TRUE-FIX-REVIEW, V0-SIMPLIFY-CLIENT-REVIEW,
RELEASE-1207-FIX-REVIEW, VIEWER-FLOW-REVIEW, WINDOW-STRIP-FIX-REVIEW, CACHE-BUILD-MINIMAL-REVIEW, LIST-PRELOAD-REVIEW,
FULL-SCREEN-REVIEW, DECODE-OVERLAP-MEASURE, REPORT-VERDICT-REVIEW, ENGINES-PAGE, PHONE-READ-CODE-CHECK).

## Header and One view

* l.3–5, the "Last verified" history (2026-11-14 to 2026-12-11): moved to git, `600b96832` lines 3–5; the new line names this map.
* l.20–28, One view's review narrative (SIMPLIFY-BUILD-VIEW-REVIEW, -FIX, its timing and -FIX-REVIEW): done at PR 466 (`fa513fc8f`); kept as a pointer to PR 466 §Review, §Fix, §Re-review.

## In flight

* l.32 What arrives is kept, shelved (KEEP-ARRIVALS-SHELVE): done at `a5284f2b1` (merged) and reverted by the next commit; record in `docs/client/evidence/cache-plan.md` §11.1.
* l.39 The typed configuration (API-V0-GATHER): done at `13e9682b3`. Open: `claude/api-v0-candidates` and the two probes, moved to §Waits for the owner, *The two APIs*.
* l.43 viewer.js in data-flow order (VIEWER-FLOW): done at `a8156e2ae`. Open: the timed open, moved to §Owed runs, *Cloud cells owed*.
* l.46 Two lab switches removed (V0-SIMPLIFY-CLIENT): done at `d91713ad9` (its review done).
* l.52 The client's two APIs, from the owner's reading: done at `6ad3aea17` (D1), `95db04ec4` (refusals), `c2841c1c7` (pointers), `d91713ad9`, `13e9682b3` (D3). The owner's rule (no structural change without a strong reason, the overlap kept) moved to §Goal; the candidates and probes to §Waits for the owner.
* l.66 A view frame lost in an outage (OUTAGE-WITHHELD-FIX): done at `59911d707`.
* l.70 A decoder holds its group (GROUP-HOLD-LOSS): done at `0943835e3`.
* l.76 The release of 2026-12-07 (RELEASE-1207): done at `7184f3a3e` (`claude/release-2026-12-07` in `claude/release-v0`); its fix reviewed. Open: PR 494 into `main`, moved to §PRs.
* l.83 A frame checked `false` is blocked (EXACT-FAILED-BLOCKED): done at `0de006ffe`.
* l.89 The decoder manifest preloaded (MANIFEST-PRELOAD): done at `f37263748`.
* l.95 The client's documents say what the code does (CLIENT-DOCS-TRUE, -FIX): done at `c12c08f75`. Its "left" item, `client/view/view.js` line 31's comment listing `cache`: closed (that line is blank at `600b96832`).
* l.108 The phone's screen corrected by hand (LIST-PHONE): done at `9b244cbef`. Open: an iPhone, a tablet, Firefox on a phone, moved to §Owed runs, *A hand on a phone and a tablet*.
* l.132 A slice asked lossless comes back (LOSSLESS-BACK, -M2): done at `7184f3a3e`. Open: the together probe on `dbts_b1`, moved to §Owed runs, *Cloud cells owed*.
* l.142 The phone check's flakes (FULL-SCREEN-CHECK-FIX): done at `2bc06cddd`.
* l.148 Full screen (FULL-SCREEN): done at `824a85ccf`. Open: a hand on a phone and an iPad, moved to §Owed runs.
* l.154 The dial before the metadata (OPEN-DIAL-FIRST, -FIX, -FIX-2): done at `ccb0683c5`; LIST-PRELOAD done.
* l.162 The two APIs for V0, options (API-V0-OPTIONS, -REVIEW): done at `claude/api-v0` (an ancestor of `600b96832`). Open: the page's owner decisions not yet taken, and `recycleAtBytes` until an Apple device is checked, moved to §Waits for the owner and §Owed runs; PR 496 moved to §PRs.
* l.164 A finger scrolls the slices (FINGER-SCROLL, -FIX): done at `82eccd728`, `0897c8556`. Open: a phone, moved to §Owed runs.
* l.171 A slice asked lossless stays lossless (LOSSLESS-STAYS): done at `78120eb8e` (its review done). Open: `losslessTwice` on `claude/device-round-3`, moved to §In flight, *Known*.
* l.177 A lost exact frame of a lossless slice (LOSSLESS-LOST, -FIX): done at `11dd5125b`. Open: a browser with the exact server stopped, moved to §Owed runs.
* l.184 The window strip (WINDOW-STRIP, -THIN, -REVIEW, -FIX): done at `cb858cd69`. Open: a real phone, moved to §Owed runs; PR 481 still open, moved to §PRs.
* l.222 Memory within a load (MEMORY-CHURN-CLOUD, -FIX): done at `61c91bbf7`. Open: Firefox cell and phone cell M2 (Experiment 3's rule), moved to §Owed runs.
* l.231 The scroll's backlog (SCROLL-BACKLOG, -FIX): done at PR 478 (`0d3f342f4`). Open: the phone's G-scroll cell, moved to §Owed runs, *The next phone round*.
* l.244 The list, one row a study (LIST-ONE-ROW, -FIX): done at `5f69bbca5`. Open: N1, moved to §In flight, *Known*.
* l.257 Several series of one host (SEVERAL-SERIES, -FIX, -SETS): done at PR 476 (`759e4a11a`), PR 479 (`d2385e9c5`). Open: `?series=0` and the image not run, moved to §In flight, *Known*, and §Owed runs.
* l.284 The closed settings removed (SIMPLIFY-BUILD-SETTINGS, -FIX): done at PR 461 (`45c89097a`).
* l.299 Three deliveries from the URL (FIT-SWITCH, -FIX, -FIX-2): done at PR 474 (`2a0d571bb`). Open: the deploy image's level series, a phone, a real link, moved to §Owed runs.
* l.315 The live metrics panel (DEMO-METRICS, -FIX, -FIX-2): done at PR 470 (`ef92cca4e`). Open: m1, moved to §In flight, *Known*.
* l.345 One clock helper (SIMPLIFY-BUILD-ONE, -FIX): done at PR 462 (`6fa0ed316`).
* l.360 Window v0, not swapped in (WINDOW-V0-SWAP): done at PR 472 (`d5def12b7`). RELEASE-ASKS-FIRST, the row it made due, is the server's: its status file reads `blocked` with a result.
* l.365 Window v0, timed (WINDOW-V0-TIMED): done at `010e8e5a9`.
* l.370 Window v0, built (WINDOW-V0-BUILD): done at PR 468 (`5d0d454cc`).
* l.383 Window v0, designed (WINDOW-V0-DESIGN, -FIX): done at `a26345434`.
* l.395 The system, one screen per flow (SYSTEM-FLOW, -FIX): done at PR 451 (`aeca4273f`). Open: three minors, moved to §In flight, *Known*.
* l.410 A lost exact ask asked once more (RELEASE-PORT-378): done at PR 463 (`ff9e732dc`). Open: a browser run, moved to §Owed runs.
* l.414 A group probed once (RELEASE-FIX-LAYOUT): done at PR 454 (`fdb4ac398`). Open: a browser run, moved to §Owed runs.
* l.418 A frame over the GPU's texture refused (RELEASE-TEXTURE): done at PR 456 (`4192a21c4`). Open: a GPU and a phone, moved to §Owed runs.
* l.424 The view's label is neutral: done at PR 457 (`d7949b148`).
* l.429 A refused frame is withheld (FAILED-FRAME-WITHHELD, -FIX, -FIX-2, RELEASE-FIX-438): done at PR 452 (`bab469b82`). Open: `again()`'s re-dial, moved to §In flight, *Known*; PR 438 still open, moved to §PRs.
* l.449 The in-tab refetches (WINDOW-REFETCH-DIAGNOSIS, -DECODING): done at PR 453 (`f43578878`), PR 471 (`0d50cafd5`). Open: the review's nits, moved to §In flight, *Known*.
* l.467 The next AV1 unit while the last is read back (DECODE-OVERLAP): done at PR 447 (`e6dc61aee`); DECODE-OVERLAP-MEASURE done.
* l.472 The exact frame without a request (EXACT-UNASKED, -FIX): done at PR 440 (`1cd85d668`). Open: the owner's yes and r-m1, moved to §Waits for the owner.
* l.483 Whole groups in the memory window (WINDOW-WHOLE-GROUPS, -FIX, -FIX-2, -MEASURE-3): done at PR 446 (`da65e4530`).
* l.501 The view's memory bound (VIEW-MEMORY-BOUND, -FIX, -FIX-2): done at PR 435 (`96b61668f`). Open: three minors, moved to §In flight, *Known*.
* l.514 The dial before the pair (DIAL-BEFORE-PAIR, -MEASURE): done at PR 448 (`8e735e8d4`); its m1 (the manifest) closed by MANIFEST-PRELOAD (`f37263748`).
* l.524 The unified branch: done (`claude/unified-client` an ancestor of `600b96832`). Open: #367 and #250, moved to §PRs.
* l.527 The documentation round (#384): done at `250d48b33`. Open: the next fold and round 1's leftovers, moved to §In flight, *Known*, by pointer to `600b96832` lines 531–537; #384 moved to §PRs.
* l.538 The cache survey: done (`cache-options.md`). Open: a phone's cold read and write of a 17 MB frame, moved to §Owed runs; #385 moved to §PRs.
* l.542 Hardware decode, re-read (HW-DECODE-DEEP, -REVIEW): done at `d1d32f543` (PR 387, still an open draft; moved to the new §PRs row of open drafts whose branch is in the release). Open: `prefer-software`'s missing reason, moved to §In flight, *Known*.
* l.548 The cache plan (§7–§10): done (its record in `cache-plan.md`); the cache built since (CACHE-BUILD-MINIMAL). Open: §10.4's run, moved to §Owed runs.
* l.557 Which results hold in which engine (ENGINE-MATRIX to ENGINES-PATH-FIX): done at PR 410; ENGINES-PAGE done. Moved to §Pointers (`docs/decode/engines.md`).
* l.574 `client/README.md` *Frames*, corrected (CLIENT-README-CACHE-FIX): done; superseded by the cache built at `claude/cache-design-1130`.
* l.577 The cache for the evaluation release (CACHE-DESIGN-1130 to CACHE-BUILD-MINIMAL): done at `claude/cache-design-1130` (an ancestor of `600b96832`); its review done. Open: the DBT cells, gain cells, Firefox, a phone, moved to §Owed runs.
* l.596 Two failures from the phone run: done (`docs/client/evidence/lossless-after-a-failed-ask.md`, `hidden-page-decode.md`, last touched at `1c56dd9ce`). The run commit's PRs 376 and 378 stay in §Waits for the owner, *The device round*.
* l.599 The memory a navigation leaves (MEMORY-LEAK-TRACE, -FIX, -FIX-2): done at PR 434; PHONE-READ-CODE-CHECK done. Open: the phone's unexplained growth, moved to §Owed runs, *The next phone round*.
* l.611 D0's hardware-decode probe: done at `68a41678b` (`claude/hw-probe`). Its finding moved to `docs/devices.md` §5; PR 393 moved to §PRs; the phone run moved to §Owed runs, *Local*.
* l.615 The owner's decisions of 2026-11-14 to 16: done (in `docs/client/design.md` §Decided and §Open). *Corrected 2026-12-16 (LINE-DOCS-CLIENT-REVIEW):* the entry's rows, PRs 389, 394, 395, 397 and 400, are open drafts whose branches are not in `600b96832`: not done; kept in §PRs on `claude/line-docs-client-review` `abab67a3d`.
* l.618 Series that are not stacks (NON-CINE-OPTIONS to -FIX-REVIEW): done at PR 431. Open: the owner's calls §8, moved to §Waits for the owner.
* l.631 The device model: PR 414 open (moved to §PRs). Open: the round's read, moved to §Owed runs, *The next phone round*.
* l.637 The frame's fault model: done at PR 429. Open: the owner's calls §9, moved to §Waits for the owner.
* l.647 What a view asks for, a model (ASK-MODEL, -FIX): done at PR 430 (`b5cdcb6ec`). Open: §7's protocol on the owner's yes, moved to §Waits for the owner.
* l.660 The visit report (VISIT-REPORT, -FIX, REPORT-FIRST-PICTURE, -FIX): done at `9d418e8a1`, `e2c1ad92e`. Open: delivery by page end, a phone, moved to §Owed runs; the safety report not built, moved to §In flight, *Known*; PR 483 and PR 370 moved to §PRs.
* l.673 The reports' options (the plan, the advocates, REPORT-RUN, the verdict review): done (`report-plan.md`). Open: D5 retimed, cells L, C, Y, R, D6, Firefox, WebKitGTK, moved to §Owed runs.
* l.706 The demo check's worker-view flake: done at PR 419.

## PRs (old table)

* #426: merged (closed, `merged: true`), removed.
* #439: merged, removed.
* #429: merged, removed.
* #425: merged, removed.
* #298, #285: closed unmerged, removed.
* #289, #299, #302: closed unmerged, named beside #303, which stays.
* #250: closed unmerged, named beside #367, which stays.

## Owed runs (old)

* l.739 The two on-demand mutants: "traced and closed" in the entry itself; done at #418.
* l.747 Stale client code: done (STALE-CODE, PR 437 §STALE-CODE-REVIEW). Open: `--revalidate` for the device round, moved to §Owed runs, *Local*; the owner's choice stays in §Waits for the owner.

## Devices (old l.778–873)

* l.780 Folded here 2026-11-24, and l.782 the kit is kept: moved to §Goal.
* l.784 Last verified 2026-11-15: moved to git.
* l.791 Devices: goal: moved to §Goal.
* l.796 Devices: who does what: moved to `docs/devices.md` §5, verbatim.
* l.805 The next round's path (PHONE-NEXT-PROTOCOL-FIX, RUNNER-AUTO, PHONE-LEVERS, PHONE-DRY-RUN): PHONE-NEXT-PROTOCOL-FIX, RUNNER-AUTO and PHONE-LEVERS have `state: done`; RUNNER-AUTO-FIX-REVIEW's open blocker and PHONE-LEVERS's wait moved to §In flight and §Waits for the owner; PHONE-DRY-RUN moved to §Owed runs, *Local*.
* l.818 PHONE-PROBE-RUN: moved to §Owed runs, *Local*.
* l.819 MOBILE-DECODE-OPTIONS: `state: done`.
* l.824 Landed since 2026-11-14 (PRs 387, 392, 393, `claude/depth8`): done (*corrected 2026-12-16, LINE-DOCS-CLIENT-REVIEW:* `claude/depth8`, PR 389, is read into its docs but not in `600b96832`; kept in §PRs); the probe review's finding moved to `docs/devices.md` §5.
* l.833 Devices: rules for a device run: moved to `docs/devices.md` §3, verbatim.
* l.843 Cell 3's guard: moved to §Waits for the owner, *The device round*.
* l.845 The run commit's merges: moved to §Waits for the owner.
* l.847 `lab/phone/`: moved to §Waits for the owner.
* l.849 A dedicated row for 10-bit hardware routes: done at `61a0dfc3d` (PR 392, still an open draft; its own correction of 2026-11-17).
* l.854 The one-press runner's third fix round: superseded; RUNNER-AUTO-FIX-REVIEW's state moved to §Waits for the owner.
* l.856 The 220-level checked hardware view: moved to §Waits for the owner.
* l.858 The 11-11 run's reading: moved to §Waits for the owner.
* l.861 Answered 2026-11-15, the native client paused: moved to §Goal.
* l.866 Devices: pointers: moved to §Pointers.
