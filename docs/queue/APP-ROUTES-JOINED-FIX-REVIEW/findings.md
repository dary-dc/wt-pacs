# APP-ROUTES-JOINED-FIX-REVIEW: findings

Blind review of `claude/app-routes-joined` at `adf75e17c` (PR 1064, into `claude/app-docs-gather`), 2026-12-27, by a
session that wrote none of it. The fix is `941335e82..adf75e17c`: two commits, `docs/app/README.md` (`a6fc7e4e6`) and
`docs/lines/app.md` (`adf75e17c`), nothing else. Text only; nothing was run but the link and line-doc size steps.
Line numbers are the README's at `adf75e17c`. *FT* is `docs/app/evidence/features-by-theory.md` on the same branch.

## What was checked

* **B1.** Every cell and viability word before §Results that the fix changed was opened at the *FT* key it cites
  ([w4] [w5] [w6] [w6b] [w11] [w12] [w18] [w19] [w21] [w21b] [w21c] [w22] [w23] [w24] [w25] [p3] [p4] [p5] [p6]
  [p17] [p19] [p20] [p21] [t2] [t10] [t12], *FT* §Sources l. 179–274, its tables l. 30–117). Each word matches
  *FT*'s: e.g. the links table's iPhone loopback is *FT* l. 112's "n.d. … *th* possible from a page on the app's own
  scheme"; all Rust on iOS is *FT* l. 38's "on **iOS not documented**" and [t12]'s "tech-preview"; Compose, React
  Native, Flutter and MAUI on Android are *FT* l. 77's "if … [t2]". No changed cell before §Results has a trial as its
  source, with one label exception (m2). **Closed, but for N1.**
* **B2.** l. 76–79 and the new §Results row: the 32 MiB came from `wt_server.py`, aioquic 1.2.0 (`probe.md` l. 16, 82);
  ours carried on iOS 26.5 only (`features-by-route.md` l. 339–342). **Closed.**
* **B3.** The shells table (plain, Capacitor, React Native) and the plain words now say the Android paint fails the
  viewer's check in every arm: `shell-capacitor.md` l. 227–229 ("worst |Δ| is 1 on Android in every arm, the plain
  shell's included, and the viewer's own check fails"), `shell-react-native.md` l. 283 ("96 of 96 … `worst` 1"). The
  plain words name which no-page ways ran and which were read. **Closed, but for N2.**
* **B4.** `claude/rust-app-flick` `rust-app.md` l. 258 (swipes "over 200, 800 or 3 000 ms"), l. 377–381 (15 of 15 in
  `plain`, `plain-three`, `open-three`; `undone` 12, `aside` 14). `claude/rust-app-drag-fix`'s `lab/rust-app/ui/app.slint`
  has Slint's `Slider` and only the `probe` `TouchArea`; the flick branch adds the `TouchArea` over the slider (l. 73–74);
  neither branch is an ancestor of the other (`git merge-base --is-ancestor`, both ways). So "superseded for the slider"
  and "not merged together" hold. **Closed** (m3).
* **B5.** `grep -n lines` shows only l. 50–51's corrections quoting the old text, l. 62, 64 and 361's "never how many
  lines"; both cells now cite `pieces-of-work.md` §A, whose l. 15 and 33 say the shell passes the network's news.
  **Closed.**
* **Nothing else changed.** Every hunk maps to B1–B5 or to m1, m3, m4, m8, m9, m12, m13, m14, m26, or the named parts
  of m10 and m23. One removal is not among them: N1.
* **Gate steps, on a scratch merge onto `claude/app-docs-gather` (`b5c30e5c4`).** Line docs within 12 288 bytes
  (`app.md` 12 275). `scripts/check_links.py`: 3 unresolved, all on the target already (it has 4). The rest of the gate
  not run; CI did not run on it.

## Blockers

**N1. A reviewed trial dropped, not moved.** The fix took React Native's no-web-view trial out of the C table's React
Native cells and did not put it in §Results. At `941335e82` l. 174 read: "with no web view it ran the page's planner
and consumer unchanged on a worker runtime, a frame lent from Rust's memory with no copy and painted equal to the decoded
one (*measured*, emulator and simulator, behaviour only, [`react-native-runs-the-page.md`] §11); never the page's
workers, WebAssembly, WebGL or screens (*derived*, there)". At `adf75e17c` the cells end "(trials: §Results)", and
§Results' C row cites `react-native-app.md` only. The README no longer links `react-native-runs-the-page.md` at all
(the only link of `941335e82` missing at `adf75e17c`). It is a reviewed page in APP-ROUTES-JOINED's needs
(REACT-NATIVE-RUNS-THE-PAGE-TRIAL-REVIEW), and the answer to whether a toolkit runs our page itself.
**Fix:** a §Results row with the old cell's text as it stood (its claim, fixtures, §11), unchanged.

**N2. The plain words call possible what the table calls not known.** l. 351–353: "The ways with no web page are
possible by their documents, most of them on a condition". The C table says **not known** for MAUI on the iPhone
(l. 189), all Rust on the iPhone (l. 190) and Valdi on both (l. 192), and the iPhone is the first platform (§Rules,
mobile first). **Fix:** say which are possible on a condition and that these four cells are not known.

## Minors (to the gathering row unless the fix touches the line)

* **m1.** l. 145: the read-across "only Tauri adds a link, its commands" sits against the same table's adds column
  (Capacitor's "JSON bridge injected into every page", MAUI's JSON messages, Flutter's platform channels) and against
  §Results' Capacitor row, "Capacitor's JSON bridge as a link". New with the fix (the named part of m10).
* **m2.** l. 82–83: "(*read*: ours refuses an origin not allowed, *FR* §7)". `features-by-route.md` l. 341–342 is a run
  ("with no list, ours refuses `probe://app` ('origin not allowed')"): *measured*, and a trial as a cell's clause.
* **m3.** §Results' all-Rust row leaves out the `open` visit (gesture, left open, with the fix): "not read", the app
  left the screen (`rust-app.md` l. 382). "Every arm with the fix" is then three visits of four.
* **m4.** §Results' links row: "the scheme streamed piece by piece (simulator)" names no page (as before the fix).
* **m5.** The shells table's "trial (§Results)" column still holds measured results before §Results, which the page's
  own rule at l. 16–19 makes "only a pointer". B3 asked for those words there; the gathering row may leave a pointer.

Ready to merge: no. Fix rows APP-ROUTES-JOINED-FIX-2 and its review appended.
