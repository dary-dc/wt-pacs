state: done
started: 2026-12-23 07:37 UTC
heartbeat: 2026-12-23 08:02 UTC
by: Zv1tRNoc
outputs: claude/app-trial-react-native, 1b0dc4e8e, PR 720; findings 45dd8066f

## Resume

2026-12-23 07:52 UTC: findings pushed (695526949), no blocker; waiting on tip run 51277170714 (gh api repos/dary-dc/wt-pacs/actions/runs/51277170714/jobs), then ledger.py done
2026-12-23 07:42 UTC: findings pushed (695526949): B1 closed, rerun recomputed, no blocker, ready to merge c53d696d6; m1 clock bound, m2 gate owed. Next: read tip run 51277170714 (in progress), then ledger.py done
2026-12-23 07:41 UTC: 08:00 rerun 51272740727 read: committed rows = artifacts (cmp), sums.txt holds, 18 .samples hash to frames 0/28/38's digests, 18 .rgba = paintReference, 0 bytes differ (one-bit mutant caught); tools in docs/queue/APP-TRIAL-REACT-NATIVE-FIX-REVIEW/. Next: page claims vs rows, findings.md, done
2026-12-23 07:38 UTC: 07:45 B1 checked on scratch merge fce9e3153 (release-v0 d38be878b + c53d696d6): lab_lock_follows_root() [] (26 with e6a551666's lab lock put back); budget, line docs, personal paths ok, links 3 as base. Next: lab lock builds --locked, android.rs diff, run 51272740727 artifacts recomputed, page diff
2026-12-23 07:37 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: `claude/app-trial-react-native`, `1b0dc4e8e` (fixes reviewed through `c53d696d6`; `1b0dc4e8e` adds only the native line's status). PR 720, not merged. Findings: `docs/queue/APP-TRIAL-REACT-NATIVE-FIX-REVIEW/findings.md`.
B1 closed: on a scratch merge onto `claude/release-v0` `d38be878b`, `lab_lock_follows_root()` prints `[]` (26 with the old lab lock put back). Every lab-lock entry that changed is now at a root version, and the root lock is untouched. CI's Android job built the new `android.rs`. A host-side build was not possible here: there is no decoder payload, which is a docker build.
Repeated run 51272740727 at `612e43a35`, *measured*: the committed rows match the artifacts byte for byte, and `sums.txt` holds. All 18 kept `.samples` hash to the ingest's XXH3 digests of frames 0, 28 and 38. All 18 `.rgba` equal `paintReference`, with 0 of 3 686 400 bytes different (a one-bit mutant was caught). Each frame paints as one image on Android and iOS. The page's timings and line counts recompute. Run 51277170714 at the tip is green too, with the same 36 SHA-256.
M1, m1–m4 and n1–n3 are done as the findings asked. Nothing else changed.
Minors (wording only, no fix row):
- m1: the page's "origins under 0.25 s" bound is not shown by the rows. The 2-change "asks after the session" claim has a 344 ms margin that rests on it.
- m2: `gate.sh --quick` stops at its prerequisites here (the WASM transport is missing) and `cargo audit` is not installed. CI's gate on `claude/release-v0` owes both.
Fixtures: `dbts_a1` (56 HTJ2K frames), one emulator image and one simulator on CI runners, Wi-Fi changes on Android only. These are behaviour checks, not times.
For the owner: the dependency mismatch that would have failed the release gate is gone. I checked every image the app painted in the second run against our reference myself, and all are exact. The branch can be merged when you give the word.
