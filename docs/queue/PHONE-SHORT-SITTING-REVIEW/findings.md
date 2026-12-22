# PHONE-SHORT-SITTING-REVIEW: findings

Blind review, 2026-12-22, by a session that wrote none of the work, under `docs/queue-measure-2026-12-22.md` §Reviews.
Reviewed: the page `docs/queue/PHONE-SHORT-SITTING/page.md` (ledger `2a07b316e`) and `claude/phone-short-sitting`
`524e57ed0` (draft PR 627 into `claude/release-gather-studies` `55da266aa`, its merge base). **No blocker.**

## What was checked

* **The brief, line by line.** Sittings of 60–120 min, each with its own start, end, host hold and restore; ordered by
  what they decide, sitting 1 the checks and the product's viewer (*nearby* against *on demand*, Wi-Fi lost and back);
  one table of sitting, minutes, GB, decision; every cell with theory, what is already shown off the phone, and the
  outcome that changes a decision; no cell dropped whole; native cut by `native-migration.md` §5.3's own rule; the
  HTTPS origin (G1) built and tried off the phone. Held.
* **Arithmetic, recomputed (derived).** Minutes 90+105+95+100+105+60 = 555 ≈ 9.3 h; GB 0.6+0.3+2.4+1.8+5.0+0.3 = 10.4;
  one rerun of all but sitting 5 = 5.4, total 15.8 ≈ 16 of 25 GB; native 48 × 16–33 MB + 24 × 34 MB = 1.58–2.40 GB, 72 ×
  56 s = 67 min (192 × 56 s = 179 min, §5.3's "about three hours"); sitting 1 20 × 23.2 MB = 0.46 GB (`23.2 MB` and 50
  frames: `docs/devices.md`, `docs/transport/link-profiles.md`); sitting 4 0.8+0.9+0.1 = 1.8; half of 1.23 MB at
  30 Mbit/s = 0.16 s; 12 s off at 937 ms = 13 steps; the walk 49 × 0.937 s ends ≈ 26 s after the return. All as the page has them.
* **The native cut.** §5.3's decision rule and its refutation clauses read: every clause but C0's (I7) and the passive
  move (I8) names D1 and E-os only; the fill rule is "Wi-Fi lost, mobile up"; *binding to mobile early* is pace rounds,
  mobile up against down. So `pace-1, fill-1, pace-0 × D1, E-os × 12` keeps every applied rule at its own count; what is
  lost (I7, I8, E-os − E-err on the phone) is said, and the verdict marked provisional. Held.
* **The viewer's prediction (theory, checked against the code).** `client/view/controller.js`: `nearby`'s fill is the
  memory window's `decode` count, and a window of w holds ⌊(w+1)/3⌋ behind (`AHEAD_PER_BEHIND`): for w = 27 at frame 9,
  9 behind and 17 ahead, as the page derives. The driver waits for that fill before the walk (`fillMs`).
* **Sources, verbatim.** `DEFAULT_LINGER_DELAY_MS = 30_000;` (line 492) and `ConnectivitySettingsManager.MOBILE_DATA_ALWAYS_ON, true /* defaultValue */`
  (line 2301) found in `ConnectivityService.java` at the pinned `2519a787…`, fetched from android.googlesource.com.
  "1.6 to 2.7 seconds" (`native-migration.md` §For the owner) and "5.4–5.5 s" (§5 rows, line 301) found. The sitting 5
  correction holds: `deploy/README.md` `FIRST=dbts_b1-q8-g8`, the run sheet's line 312 `--series dbts_b1`.
* **Code, rerun.** `lab/phone/viewer_cells_test.py` 44 OK; `server/dev-server.test.py` 18 OK; `lab/switch-client/phone_test.py`
  all ok; `scripts/comment_budget.sh` ok on all three files. Nothing changed outside the brief (`README.md`, the line doc
  and two READMEs describe the new flags). The simpler form: `ssl.SSLContext` + `wrap_socket` is the least TLS can be;
  `--conditions`/`--arms` reuse `schedule()`. None simpler found.
* **Mutants, redone (13).** 12 killed: the schedule ignoring the subset (conditions; arms), the subset check removed,
  the handshake back on the accept loop, `--cert` without `--key` accepted, Wi-Fi not left enabled, an unpainted step
  not ending the frames held, the S-alone refusal removed, the preset dropped from the URL, the on-demand arm waiting
  for a fill, the switch window starting at Wi-Fi's return, the switches not recorded. **One survived: m1.**
* **Gate.** `scripts/gate.sh --quick --no-browser` stops at the WASM prerequisite in this container
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; log `gate.log` here), as it did for the row; no CI run on
  `524e57ed0` (the gate runs on `claude/release-*` pushes only). Not run: the full gate, the browser steps, anything on a phone.

## Minor (none blocks)

* **m1.** `phone.py main()` passing `args.conditions` and `args.arms` to `schedule()` is untested: the mutant
  `plan = schedule(args.seed, args.rounds)` passes every test. Sitting 3's cut (72 cycles, not 192) rests on that line;
  if it broke, the run would take about 3 h and up to 6.5 GB. The start row logs `plan`, so it would be seen, but one
  `a_whole_run` with `--conditions pace-1 --arms D1` asserting the plan's length closes it.
* **m2.** Cell S places each switch at its `adb shell svc wifi` command's *return*, on the host's clock, added to the
  step's start on the page's clock. Neither is the phone losing Wi-Fi (`phone_net.py`'s `ip monitor` row, not aligned
  to the steps). The page names the DevTools round trip, not the command's own time. A wait asked inside that gap is
  counted under "longest wait before the switch", which the rows report beside the rule, so it is visible; logging the
  command's start too would bound it.
* **m3.** The measure named "S: frames held at Wi-Fi off" counts the steps after Wi-Fi off that painted within 100 ms
  before the first that did not; with no wait it is every remaining step (about 41), not the frames held. The page's
  prediction ("at least 13") reads it correctly, but the name says another quantity than `report.view.decodedAhead`,
  which the refutation clause reads (`CLAUDE.md` §Names).

## Note

* **n1** (before this change). `lab/switch-client/phone_test.py` is not in `scripts/gate.sh`, on this branch or its base.

ready to merge: claude/phone-short-sitting, 524e57ed0
