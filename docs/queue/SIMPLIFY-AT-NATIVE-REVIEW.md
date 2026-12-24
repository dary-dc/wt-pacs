state: done
started: 2026-12-24 22:07 UTC
heartbeat: 2026-12-24 22:11 UTC
by: sm3X3Vis
outputs: claude/work-ledger 0c472a1b1 (findings; SIMPLIFY-AT-NATIVE-FIX and its review appended); PR 823 reviewed at 08b7191b8, not merged

## Plan

Decided: whether `docs/app/decision.md` §7 at `08b7191b8` (`claude/native-transport-decision`, by ZxnAFULj) answers its brief, and whether SIMPLIFY-NOW's brief follows from it. A doc, no code: nothing built.
1. Every piece the brief names is in §7, each with lines on each side, its users, its condition, the way back.
2. Each count and each "no client uses it" recounted from the code at `a241c0f99` (grep), each mismatch a finding.
3. The found facts rechecked: raw QUIC names no series and `--root` refuses it; `fill:A-B` readers and writers; the relay's `frame:N`.
4. The opening ask: one definition, no two ways of saying one thing; the simpler form looked for.
5. `git diff 1210eabca 08b7191b8`: nothing outside the brief; the line doc's size on the merge into `claude/app-options`.
Ends "ready to merge: branch, commit" (not merged) or fix rows; findings in `docs/queue/SIMPLIFY-AT-NATIVE-REVIEW/findings.md`.

## Resume

2026-12-24 22:09 UTC: 22:25 UTC: claims recounted at a241c0f99; found B1 (recycle shared with networkChange "recycle"), M1-M3 (lab users unnamed). Next: diff 1210eabca..08b7191b8, line-doc size on merge into claude/app-options, findings.md, fix rows.
2026-12-24 22:07 UTC: claimed. Next: the brief.

## Result

Reviewed `docs/app/decision.md` §7 on `claude/native-transport-decision` at `08b7191b8` (PR 823), blind; every claim re-read by `git grep` at `a241c0f99`; a doc, nothing built or run. Not merged.
Holds (read): every piece the brief names is listed; a raw QUIC session names no series and is refused under `--root`; the two `fill:A-B` readers have drifted (the relay's `frame:N`); no client sends `end_stream`; no product page sets `recycleAtBytes`; nothing passes `--opening-ask false`; the one-definition ask has no simpler form; nothing outside §7 changed; the line doc is 3 587 bytes on a merge into `claude/app-options`.
B1 (blocker): `recycle()`/`startRecycle()`, listed as going now, are also the `cfg.networkChange` `"recycle"` arm (`downloader.js:708`, `lab/session-survival/page.js`), which §7 keeps until Owed item 4. SIMPLIFY-NOW's step 2 as written breaks it or drops it unsaid.
M1: `--stall-after-bytes` is used by `recycle_cells.sh` (its `reactive` cell too), not by the contract suite. M2: the lab passes `--opening-ask` bare (`lab/page-open/run.mjs`, `first_ask_cells.sh`). M3: `end_stream`'s receivers and asserting clauses unnamed. m1: "written in three" names two.
Not ready to merge: SIMPLIFY-AT-NATIVE-FIX and its review appended; SIMPLIFY-NOW now needs the fix review. Findings: `docs/queue/SIMPLIFY-AT-NATIVE-REVIEW/findings.md`. Line doc not touched (the branch is not this row's).
For the owner: the list of what native removes is right in substance, but one item marked "remove now", the page's early session swap, is also used by one of the two lab answers to a network change. Before anything is removed it must say whether that answer goes too. Three other items have lab users the list did not name. A short fix to the list comes first; your yes to the removals waits on it.
