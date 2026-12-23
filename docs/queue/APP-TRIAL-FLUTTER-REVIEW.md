state: done
started: 2026-12-23 11:31 UTC
heartbeat: 2026-12-23 11:39 UTC
by: 1Yc5BaD9
outputs: no branch of its own; findings docs/queue/APP-TRIAL-FLUTTER-REVIEW/findings.md; ready to merge: claude/app-trial-flutter 52a8e62e1 (PR 738)

## Plan

Decided: whether PR 738 (`claude/app-trial-flutter` at `52a8e62e1`) is ready to merge, read blind against APP-TRIAL-FLUTTER's brief and plan (§Reviews).
Checks, simplest first: (1) the protocol `844e3ce8c` precedes counted run 51316723093 and its text is unchanged after, beyond Results; (2) the committed rows byte-equal the run's artifacts; (3) the digests and the paint recomputed from the run's bytes with the product's decoder and `client/paint/reference.js` where the artifacts carry them; (4) `verdict.mjs` mutated (each pass condition broken once, the verdict must fail); (5) nothing in `client/`, `server/`, an existing workflow or `Cargo.lock` changed, the new workflow obeys §CI machines; (6) on the branch merged onto `claude/release-v0` in a scratch tree: the dependency drift check (`lab_lock_follows_root`), comment budget, line-doc size, links, absence checks; (7) the page's counts (lines, copies, threads) against the code; claims inside the fixtures; any arm below its best; the simpler form looked for.
Rules out "ready to merge": a check that fails and is not a wording. Blockers append a fix row and its review; minors gathered.
Output: `docs/queue/APP-TRIAL-FLUTTER-REVIEW/findings.md` with any scripts beside it; no branch of its own.

## Resume

2026-12-23 11:35 UTC: 12:10 UTC: verdict.mjs reruns to the committed rows; mutants.sh 8 of 11 killed (screen, missing, errors not in pass); Flutter SHA-256s and the FlutterDartProject.mm quote hold; merged tree (release-v0 d38be878b + 52a8e62e1): drift 0, comment budget, line docs, links (3 pre-existing), personal paths ok. Next: gate --quick on /tmp/wt-merged (running), then findings.md.
2026-12-23 11:32 UTC: 11:55 UTC: protocol 844e3ce8c before run 51316723093, unchanged above Results; 13 rows byte-equal to artifacts, sums hold; all 18 kept paints recomputed with the product's WASM decoder (digest, samples, display rule, paint 0 bytes differ) by docs/queue/APP-TRIAL-FLUTTER-REVIEW/recompute.mjs. Next: verdict.mjs run and mutated, code read, merged-tree checks.
2026-12-23 11:31 UTC: claimed. Next: the brief.

## Result

PR 738, `claude/app-trial-flutter` at `52a8e62e1`, read blind; not merged. Findings: `docs/queue/APP-TRIAL-FLUTTER-REVIEW/findings.md`.
Held: protocol `844e3ce8c` before counted run 51316723093 (`c7d9e17a8`), its text unchanged after; the 13 committed rows byte-identical to the artifacts, every `sums.txt` hash matches; `verdict.mjs` rerun gives the committed verdicts.
Recomputed (measured, `recompute.mjs`): the product's WASM decoder on the run's `dbts_a1.sbnd` gives frames 0, 28, 38 their digests and each kept `.samples`; each display follows `controller.js`'s rule; each kept paint equals `client/paint/reference.js`, 0 bytes differ, 18 of 18 (Android 4 visits, iOS 2). The page's times, threads and line counts match the rows and `wc -l`; Flutter's SHA-256s and the `FlutterDartProject.mm` quote hold at 3.50.4.
Merged onto `claude/release-v0` in a scratch tree: lab lock drift empty, the gate's lab test step green, comment budget, line-doc size, links (no new), personal paths ok. Nothing in `client/`, `server/`, `ingest/` or an existing workflow changed; the new workflow obeys §CI machines.
Mutants: 8 of 11 killed; the three survivors are m1.
No blocker, no major. m1 `pass` omits the screen, `missing` and `errors` (all clean in this run); m2 "served by the new session" is not in the rows (the old session lives 2 s more, the server allows migration); m3 the abort's comment says "until the new session is up" over a fixed 2 s; m4 the line doc holds results; n1 `design.md` Open 1 still says no candidate built. No fix row: wording and the lab's own verdict, nothing a reader pays for; m1 and m3 inherited from the React Native trial.
Not run: `scripts/gate.sh` (stops at the missing WASM transport build: no wasm32 target or wasm-pack here), `cargo audit` (absent); no CI gate run exists on the branch. No line doc changed (no branch of this row's own).
ready to merge: claude/app-trial-flutter, 52a8e62e1
In plain words: the Flutter trial's results are real. I decoded the images again with our own browser decoder and redrew them with our reference: every kept picture matched the app's, pixel for pixel, on both systems. The branch does not break the release's checks that this container can run. Four small things should be fixed later: the app's pass/fail script ignores the screenshot check, one sentence claims more than the rows show about which connection delivered the images after the Wi-Fi switch, one code comment describes the switch wrongly, and the line doc holds results.
