# APP-PAGE-AFTER-THE-NIGHT-REVIEW: findings

Blind review of `claude/app-order-again` `fecec160c..7716ec4d5` (PR 944, into `claude/app-docs-gather`), 2026-12-26.
The reviewer wrote none of the work. Docs only: `docs/app/README.md`, `docs/app/evidence/page-kept-whole.md`, `docs/lines/app.md`.

## Checked

* **The table's cells** (README §What our transport brings), each read in the page the Sources paragraph names, at the
  branch tips fetched 12-26 ~12:20 UTC: `reconnect-move-by-case` e7ea56ac5 (§9), `native-gain-android.md` at 7716ec4d5,
  `native-change-on-apple` 4c498a1b2, `native-transport-arms` 04fd9e7f4, `ring-fewer-notices` 483587898 (`asked-frame-steps.md`,
  `ring-fewer-notices.md` §Results 2026-12-25), `rust-client-drain` 5e5813c64, `links-phone-kit` dcec09706
  (`link-total-cost.md` and its `dry-run-51923069213-f2edd63f3/table.md`), `link-total-cost`, `page-whole-android`,
  `page-whole-iphone`, `page-whole-background` b8c21e354 (`page-kept-whole.md` §8), `websocket-fallback.md` and
  `page-kept-whole.md` §5 at 7716ec4d5. Found with the same label and fixture: Wi-Fi lost (+0.08, +0.09, not decided,
  15 pairs; the page arm is PR 921's branch's patch), Wi-Fi silent (12 of 14, 5 of 13, +7.96, 10–12 s), both down
  (+0.14, +0.19), port (none waited), the kept-dead session (0.7–2.8 s, 3 of 16), the lossy link ("at least as good",
  Chrome 158), the fast sender (4.4×, 1.44 against 1.11, 256 KiB, 1.16–1.21×), the lone frame (21.4/21.7, 47.0/48.7;
  43.6/14.3), processor (0.96, 1.02, 0.94, 1.00; scheme 1.07, 1.03), memory (286/234, 358/306; dry run 289.45/225.2,
  341.55/299.2), UDP (2529/1268 medians of 3; 4 148 ms Chromium 159; iPhone 2593/2175 medians of 3), away and back
  (600 s, 12 of 12, 12/8/9 lines, TN2277, 467–691 against 100–410; the 5 s is `page-whole-android.md`'s AOSP
  `android-16.0.0_r1` quote), code (368, 54, 142; 370, 39, 88), stores (99 USD a year, 25 USD once).
* APP-ORDER-AGAIN-REVIEW m1–m7: each closed where it sat (2.4 % linked and labelled; +18 to +35; the drag's page is
  `rust-app-drag-fix`'s; Lockdown closed for A, open for B; the controls' review "left one blocker"; "the first
  outcome"; the ring's port 0.60 and 0.87 quoted, provisional).
* PAGE-KEPT-WHOLE-FIX-REVIEW n1–n4: closed in `page-kept-whole.md` (four lines change or go, ≤ 2 counted; the full
  `lab/viewer-shell/android/carrier/src/lib.rs`; `Channels.kt` 108; the immediate relaunch, *theory*, and the check).
* The night's results are in with their label and fixture; the sentences they contradict are rewritten in place (the
  main-thread line, the control arms' blockers, the plain words). B and C are named with their work where the iPhone
  refutes A (choice 6), the choice left open; no verdict on building.
* Nothing outside the brief: three files changed. Scratch merge onto `origin/claude/app-docs-gather` clean (837eb9233);
  every line doc within 12 288 bytes (`app.md` 9 699); `check_links.py` 4 unresolved against the base's 3, the fourth
  (`page-through-our-proxy.md:130`) already at fecec160c, not this diff; no code, so no comment budget. Gate on the
  scratch merge `--quick --no-browser --parts lab`: OK (`gate.log`); product and native parts not run here; CI did not run.

## Minors (none blocks; for the gathering row, APP-STUDIES-GATHER)

* **M1. A cell's number not in its page.** Away and back, Android: "the server's session ends after 60 s either way".
  `page-kept-whole.md` §8 (b8c21e354): "The QUIC session to the server is gone after 30 s of silence, as it is for the
  page in a browser" (quinn's 30 s idle, `TransportTuning` sets none). Write 30 s of silence. The "=" holds.
* **M2. A cell's label not its page's.** Wi-Fi back, Android: "= within 0.1 s". §9's page − reconnect is "within 0.1 s
  (13)" on demand but "not decided (8), +0.04" in a fill. Write both; the same in §What our transport still gains ("a tie
  at Wi-Fi's return"). The "=" holds by §9's own rule (not decided, median within ±0.1 s).
* **M3. A cell the row's own correction contradicts.** A frame asked alone, iPhone: "every way into the page waits for
  its main thread". The link table two sections down has the data channel reaching our worker past it (simulators,
  the app's peer not built), and the Result names "every iPhone link waits" as corrected. Write "every way tried from
  the app".
* m1. Wi-Fi lost, iPhone: "WebKit handles no path event (*read*)" is not in `native-change-on-apple.md`, the source the
  paragraph names; it is `ways-into-an-app.md` (O65, O66). Add it to the Sources.
* m2. "Both defects have fixes in flight" (silent Wi-Fi) is now older than its reviews: PR 979 (the page) and PR 976
  (the switch client) were reviewed ready to merge at 11:55 and 12:05; §What is not in yet the same.
* m3. The links in the Sources name branches, not commits; the cells above match at the tips read here.

ready to merge: claude/app-order-again, 7716ec4d5
