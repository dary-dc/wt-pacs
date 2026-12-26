# PAGE-WHOLE-RETURN-READY-REVIEW: findings (2026-12-26)

Blind review of PAGE-WHOLE-RETURN-READY on `claude/page-whole-android` at `0a1630271` (PR 966): its commits `72707b992`
(pre-registration), `5633d9d82` (the dial and its test, `[return]`), `0a1630271` (results, withdrawal). `da39348bd` and
`ae6f62956` are another row's `[ios]` commits, not reviewed. No blocker.

## Held, each rerun or recomputed here

* **Page before the run.** `72707b992` (08:50:40) was pushed with `5633d9d82`; run 51924264368 was created at
  08:51:14 on `5633d9d82`, whose tree holds the page. No other run counted; the 09:34 run on `0a1630271` is a full-visits
  run of the withdrawn tree, not quoted.
* **Protocol as written.** The seeded order recomputed (`random.Random(20261228 + round)`): round 1 fix:0 fix:2 parent:0
  parent:2; round 2 fix:0 parent:2 parent:0 fix:2; round 3 parent:2 fix:0 parent:0 fix:2, the order of the rows. The
  parent is the `sed` deletion of the one line, as the page says.
* **The table recomputed** from `lab/page-whole/rows/return-dial-51924264368/app.jsonl` (12 rows, all painted): fix 2 s
  304/303/252, parent 2 s 151/251/252, fix 0 s 1806/1456/2061, parent 0 s 2037/1375/1558 ms. Relay log: fix 2 s ask
  1.285, 1.543, 1.257 s after its session opened; parent 2 s 6, 3, 3 ms; fix 0 s two sessions each sent frame 27 (the
  page's 28 / 56) 3 of 3; parent 0 s one session 3 of 3.
* **D0.** In front `procState=TOP`, `effective=NONE`; at home `procState=LAST,cap=-------T`, `effective=APP_BACKGROUND`,
  12 of 12; `use_different_delays_for_background_chain: false` on this image, so the 5 s delay applies.
* **Sources verbatim** at `android-16.0.0_r1` (fetched from android.googlesource.com): `enableFirewallChainUL(FIREWALL_CHAIN_BACKGROUND, true);`
  (NetworkPolicyManagerService.java l. 1114, in the service's init, no condition around it), the delay's comment and
  `TimeUnit.SECONDS.toMillis(5)` (l. 558–566), the 2 s and 20 s delays (l. 579, 594), `BACKGROUND_THRESHOLD_STATE`
  (NetworkPolicyManager.java l. 195) and the allowed test (l. 859). `LAST` is `PROCESS_STATE_LAST_ACTIVITY`'s name
  (ActivityManager.java l. 6074).
* **Code.** `client/` at `0a1630271` equals `2f5a990f4`'s (empty diff); the only other changes are lab (`run.sh`'s
  `policy` and `RETURN_GAP`, the workflow's return step) and docs. At `5633d9d82`, `downloader.test.mjs` passes and the
  mutant (the line deleted) fails it alone: "FAIL a return with the session closed re-dials before any ask (1 dials)".
* **Loser re-checked for its build.** The fix's double send at 0 s is its implementation (`check` dials while the ask's
  own dial is in flight); a correct form could at best equal the parent's single dial there. At 2 s the fix had one
  session and no race, so its loss there is not its build. The withdrawal stands.
* **Correction in place** follows the model (struck text, dated correction); README item 5 and the line doc say the
  same. The merge onto `claude/page-kept-whole` is clean; every line doc under 12 288 bytes (`app.md` 8 639).

## Minors (for the gathering row)

* **m1.** The rows split the 0 s wait further than "not split here" says (*derived* from the relay log): the ask to the
  server's frame took 365–996 ms at 0 s against 78–245 ms at 2 s, all on fresh connections, so part of the 1.4–2.1 s
  is on the relay's QUIC leg while the app comes back, not only in the renderer.
* **m2.** At 2 s the session dialled ahead was slower on its first frame (server leg 211–245 ms) than the parent's fresh
  one (78–215 ms), 3 of 3; three rounds, unexplained; the page says "gains nothing", which holds.

## Not run

`scripts/gate.sh --quick` stops at its prerequisites (no `transport_wasm_bg.wasm`; `wasm-pack` absent, nothing
installed): `gate.log`. Comment budget green; `run.sh` parses. CI ran no gate (PR 966 is not into `claude/release-v0`).

ready to merge: claude/page-whole-android, 0a1630271
