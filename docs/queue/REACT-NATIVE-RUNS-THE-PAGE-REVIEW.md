state: done
started: 2026-12-26 17:54 UTC
heartbeat: 2026-12-26 18:04 UTC
by: GoAzUxg5
outputs: claude/work-ledger c53c728b5 (findings, fix rows); PR 1011 reviewed, not merged

## Plan

Decided: a blind review of PR 1011 (`claude/react-native-runs-the-page` 00fd1fae9, `docs/app/evidence/react-native-runs-the-page.md`) by §Reviews and its brief; nothing merged.
1. Every row of §1 checked at `client/` 2c2fc1849: the line count recomputed by the page's rule, each browser call it names found (or not) by grep, any browser call it misses named.
2. Every React Native claim (S1, S2, S4, S6) opened in react-native 0.89.1's npm package and Hermes' tree.
3. Every library named as the answer (worklets, Nitro, Polygen, react-native-webassembly, expo-gl, react-native-webgpu, Skia, React Strict DOM) opened at its latest npm release: version, date, and what it says of Android and iOS.
4. §7's two drawings followed step by step against the code (`client/` workers and ports; `client/native` threads).
5. Sums and §The answer recomputed. Findings to `docs/queue/REACT-NATIVE-RUNS-THE-PAGE-REVIEW/findings.md` (B blocker, m minor); blockers append a fix row and its review; otherwise "ready to merge: branch, commit".

## Resume

2026-12-26 18:03 UTC: findings pushed (c53c728b5): B1 worker runtime globals, B2 downloader counted not drawn, m1-m7; fix row and review appended; next: done
2026-12-26 17:59 UTC: §1 counts recomputed (all match); found: the worker runtime lacks performance.timeOrigin/URL/structuredClone (worklets 0.15 WorkletRuntimeDecorator.cpp), RN 0.89.1 ships Hermes V1 tag hermes-v260318099.0.9 (has withResolvers, no TextEncoder); next: libraries (webgpu, expo-gl, skia, polygen, nitro), §7 drawing, findings.md
2026-12-26 17:54 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 1011 (`claude/react-native-runs-the-page` 00fd1fae9). Not ready to merge: two blockers, fix rows appended (REACT-NATIVE-RUNS-THE-PAGE-FIX and its review). Findings: `docs/queue/REACT-NATIVE-RUNS-THE-PAGE-REVIEW/findings.md`.
Holds (*read*): every §1 line count and the sums (884/2 086/1 568/736) at 2c2fc1849; each browser call named; all library versions and dates are the latest releases; worklets copies ArrayBuffers between runtimes; Nitro and react-native-webgpu hand the pointer with no copy; expo-gl copies; the web-view drawing matches the code step by step.
B1: §1 calls the planner unchanged against React Native's setup, but §2, §7 and §9 run it on a worklets worker runtime. That runtime's `performance` has only `now` (WorkletRuntimeDecorator.cpp) and it has no `structuredClone`, so `clock.js`'s `now()` gives NaN there and `consumer.js:205` fails. The earlier trial the page cites needed stand-ins for this.
B2: §7's drawing keeps the plan of asks in Rust, yet 1 344 of the 2 086 "changed" lines (the downloader, the cache, the frame sessions) belong only to the other form.
Minors m1–m7: React Native 0.89.1 ships Hermes V1 (tag hermes-v260318099.0.9), which has classes and `Promise.withResolvers` but no `TextEncoder`. The page read the legacy engine. Also: Skia has RGBA_F32; webgpu's frame wait blocks the runtime; paint.rs refuses 8-bit signed; presets.js uses localStorage; Polygen's exceptions row; two counts.
Fixtures: the documents and npm packages named, fetched 2026-12-26; nothing built or run; Maven's Hermes archive not reached (429). Gate not run: nothing pushed to a code branch. CI did not run for this row.
Note: REACT-NATIVE-RUNS-THE-PAGE-TRIAL needs only this review done, so it may start before the fix. Its brief tells it to correct the page where the build disagrees, which covers B1.
For the owner, in plain words: the page's main answer stands. React Native can run our frame-planning code, but not the browser parts, so it means a new app that shares a core with the web viewer. Two things in it are wrong, though. First, the helper thread it puts our planner on lacks two small browser features our code uses (a clock origin and a copy function), so a few lines must supply them before the code runs "unchanged". Second, its count of shared code includes the download logic, while its own diagram moves that logic into Rust. The fix row corrects both before the trial relies on them.
