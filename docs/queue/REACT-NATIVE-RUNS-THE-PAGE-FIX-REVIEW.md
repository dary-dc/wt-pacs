state: done
started: 2026-12-26 18:18 UTC
heartbeat: 2026-12-26 18:22 UTC
by: EarREVPU
outputs: docs/queue/REACT-NATIVE-RUNS-THE-PAGE-FIX-REVIEW/findings.md; reviewed claude/react-native-runs-the-page 001db8eed, PR 1011: ready to merge

## Resume

2026-12-26 18:18 UTC: claimed; reviewing PR 1011 at 001db8eed against REACT-NATIVE-RUNS-THE-PAGE-REVIEW/findings.md: diff 00fd1fae9..001db8eed, sources fetched, sums recomputed at 2c2fc1849
2026-12-26 18:18 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 1011 (`claude/react-native-runs-the-page` 001db8eed, the fix of 00fd1fae9). **ready to merge: claude/react-native-runs-the-page, 001db8eed.** No blocker; not merged (brief). Findings: `docs/queue/REACT-NATIVE-RUNS-THE-PAGE-FIX-REVIEW/findings.md`.
B1 holds at its source: worklets 0.15.0 gives a worker runtime `performance` with `now` only, the networking globals and timers, no `structuredClone`, `timeOrigin` or `URL` (*read*). Newly read, which confirms it: React Native's setup does not run there (`ScriptLoader.h`: "prevent running the App and React Native entry-points when evaluating the bundle"). The stand-in list covers every global the unchanged files use there (grep).
B2 holds: a count and a drawing for each form. Sums recomputed and exact: A 767/2 006/1 568/933, B 738/628/1 568/2 340, both 5 274. The fix's own move (197 lines dropped) holds by their imports. m1–m7 each match their source (Hermes at tag hermes-v260318099.0.9, Skia RGBA_F32, the webgpu frame wait, R8I, presets storage, -fexceptions, 23 listeners, HTML/CSS lines).
Nothing else of the page changed (word diff). Scratch merge onto claude/app-docs-gather: clean; line docs within 12 288 bytes (app.md 12 257).
Minors n1–n5 for the minors-gathering row: Promise.withResolvers can be read as present (no Hermes flag; the setup does not run); form B's 738 includes voi.js, 682 with the Rust painter; --bind is at inside.sh:44; the frame-buffer row's reason; §Corrections leaves out m5 and m7.
Fixtures: client at 2c2fc1849; npm react-native 0.89.1, react-native-worklets 0.15.0, react-native-webgpu 0.30.0, @shopify/react-native-skia 2.14.0; Hermes files at the tag. Limits: sources read only, nothing built or run, no phone, emulator or simulator. Gate not run: this row pushes to no code branch; CI did not run for this row. `docs/lines/app.md` not touched (not this row's branch); its "owed: its fix's review" is now met.
In plain words: the corrections are right. The helper thread React Native would run our planner on really lacks a clock origin and a copy function, so a couple of setup lines are needed, and the page now says so. It also now gives how much of our code is kept for each of the two ways the downloads could be planned, and both totals add up. Nothing is wrong enough to fix again. The page can be merged, and the trial can rely on it.
