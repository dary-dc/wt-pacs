state: done
started: 2026-12-27 00:42 UTC
heartbeat: 2026-12-27 00:49 UTC
by: 9veWHf45
outputs: claude/work-ledger f1030d6be (findings, fix rows); reviewed claude/shell-react-native 748d85404, PR 1006

## Plan

Blind review of REACT-NATIVE-SHELL-TRIAL (`claude/shell-react-native` at 748d85404, PR 1006) by §Reviews; the fix's commits after it are REACT-NATIVE-SHELL-TRIAL-FIX-REVIEW's.
1. Theory before the run: protocol 3ef0df47c's push time (its CI or the ledger) against the first counted run 51987803708's start.
2. Rows: the committed rows byte-equal to the runs' artifacts where they still download; the verdicts recomputed from the raw rows (every app hash equal to the server's, read-back equal to decode, counts 12/8).
3. QUIC client in the app's process on both systems: the socket-owner rows read (uid/pid against the app's), and whether the planned mutant (relay not started natively) was run.
4. Code: `lab/shells/react-native` against the plain shells, the simpler form looked for, nothing outside the brief changed; the "own question" claims against the library's source.
5. Claims inside fixtures (emulator/simulator, behaviour only; sizes as measured).
End: "ready to merge: branch, commit" or fix rows; findings in docs/queue/REACT-NATIVE-SHELL-TRIAL-REVIEW/findings.md.

## Resume

2026-12-27 00:47 UTC: 01:10 UTC: checked protocol before run, 17 row files byte-equal to artifacts, counts recomputed (scratch recount.py); found: Android read-backs worst |Δ| 1 in every visit both arms (check.mjs:557 calls that a failure) while the page/Result say equal; tip run 52020024786 iOS red (launch race); next: code read, findings, fix rows, done
2026-12-27 00:42 UTC: claimed. Next: the brief.

## Result

Fix rows, not ready to merge: REACT-NATIVE-SHELL-TRIAL-FIX-2 and ANDROID-PAINT-ONE-LEVEL-CAUSE, each with its review, appended (ledger f1030d6be). Blind; findings `docs/queue/REACT-NATIVE-SHELL-TRIAL-REVIEW/findings.md`, recount script beside them. Reviewed `claude/shell-react-native` at 748d85404, PR 1006.
Holding: protocol 3ef0df47c pushed with 646328f10 before the first counted run 51987803708 (18:11:18 UTC); the 17 row files byte-equal to the three runs' artifacts; recomputed (*measured*, API 36 emulator, iOS 18.6 simulator, GitHub runners, `dbts_a1`, 56 frames, behaviour only): fill and cine 56/56 exact in every visit (Android 12 per arm, iOS 8), read-back hashes equal between arms.
QUIC client in the app's process: Android one UDP socket among the app pid's fds, 12/12, none after stop; iOS one socket held by `Shell`/`PageWhole`, 8/8, the relay's log pid equal to the socket owner's in every React Native visit; no relay built for the host. The library's two quoted sentences re-fetched verbatim.
B1: every Android read-back (96, both arms) is one level off the CPU reference (`worst` 1), which the viewer's own check (`client/viewer/check.mjs` 557) calls a failure; the page and Result report the paint as equal. Fails in both arms, so the viability verdict stands and the claim does not. The plain shell's counted rows and `client-cost-emulated`'s browser arm show the same, unreported; iOS 0 of 64.
m1: the plan's socket-owner mutant was not run nor said dropped (the evidence above stands in). m2: the tip's run 52020024786 (15e792c82) is red, the iOS job unable to launch the plain app just installed; read as a simulator race, not confirmed; FIX-2 re-runs it.
Gate not run (a review, no code). Line doc not edited: not this row's branch.
In plain words: the React Native trial's results are honest where it matters most. The raw data matches what CI produced, the counts come out the same, and our connection really does live inside the app on both phones. One claim is wrong, though. On the Android emulator the picture on screen is one grey level away from what the decoder produced, and that happens in the plain app too. The write-up said the two were equal. React Native is still viable. Two small rows correct the sentence and look for why Android's paint is off by one level.
