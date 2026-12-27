state: done
started: 2026-12-27 05:00 UTC
heartbeat: 2026-12-27 05:41 UTC
by: vTVDjdWe
outputs: claude/react-native-runs-the-page e92dc2966, PR 1011

## Resume

2026-12-27 05:26 UTC: 3a2478996 pushed; CI 52060426233 android+ios in their rounds; next: its rows into the page's run folder, §11's dated rerun section
2026-12-27 05:17 UTC: 3a2478996 pushed; line doc edited locally (uncommitted, 12284 B); waiting on CI 52060426233; next: rows to docs/app/evidence/react-native-runs-the-page/run-52060426233-fdc289a94/, verdict.mjs on them, §11 dated rerun section
2026-12-27 05:07 UTC: 3a24789964 pushed: page and README corrected (B2, m1-m6); CI 52060426233 on fdc289a94 running; next: when it ends, copy its rows to docs/app/evidence/react-native-runs-the-page/run-52060426233-fdc289a94/, verdicts, a dated rerun section in §11, line doc, merge check onto claude/app-docs-gather
2026-12-27 05:04 UTC: fdc289a94 pushed (B1 C1 tables + rewrite mutant, B3 received before/hold); CI run of react-native-page.yml on it in flight; next: the page's §1, The answer, §10, §11, Fixtures (m1-m6) and docs/app/README.md row, then read CI rows into docs/app/evidence/react-native-runs-the-page/run-<id>-<sha>/
2026-12-27 05:00 UTC: claimed. Next: the brief.

## Result

Done on `claude/react-native-runs-the-page` (PR 1011, draft into `claude/app-docs-gather`): `fdc289a94` (the app), `3a2478996` and `e92dc2966` (the page).
B1: `unchanged.sh` reads `SWAPPED` (metro.config.js, a non-enumerable export so Metro's validation does not warn) and `REWRITES` (transformer.js) by `require`. It names every swapped and rewritten `client/` file, and it holds only when none of the seven files the page says run unchanged is swapped or rewritten and each is in the bundle. The new mutant (MUTATE=rewrite, a rewrite added for controller.js) fails it, and so does the old one, both here (Node 22) and in CI. §11 lists `wasm-glue.js` as replaced by a stand-in, and metro.config.js's comment now says two modules are swapped.
B2: §1's consumer.js row now reads unchanged, and view-worker.js reads two lab-only lines rewritten. Form B is 951 unchanged and 415 changed (it was 738 and 628), with §8 and The answer to match. docs/app/README.md's React Native row is now *measured*: emulator and simulator, behaviour only.
B3: Android's C2 bytes are the uid's untagged netstats rows, read before the launch and again at the hold, retried until listed and written `unread` when never listed. Before the first launch since install, the uid's missing history is taken as 0.
m1 to m6 fixed in place.
Run 52060426233 at `fdc289a94`: two launches per system, every check held and every mutant failed. C2 held in both Android launches: 70.76 MB and 70.74 MB for the 67.8 MB series. Each hold was listed at its first reading, so the retry was not exercised. Rows are in the page's run folder, and recomputing the verdicts from them gives the committed verdicts byte for byte.
Merge onto `claude/app-docs-gather`: clean, every line doc within 12 288 bytes, comment budget ok.
Not run: `scripts/gate.sh --quick`. It stops at a prerequisite: `client/transport/wasm/pkg` is not built, and building it needs a wasm32 target this container lacks, which the procedure forbids installing. CI's gate on the PR decides it.
In plain words: the review found that two of the trial's checks were weaker than they looked. Both were tightened and the trial was run again on both systems, with the same outcome: React Native ran our planner and frame-receiving code unchanged, with no web view.
