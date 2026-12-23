state: done
started: 2026-12-23 00:13 UTC
heartbeat: 2026-12-23 00:17 UTC
by: RauMxXUx
outputs: claude/first-dial-closed-wait c851b1b1d, PR 692 (reviewed, not merged); findings docs/queue/FIRST-DIAL-CLOSED-WAIT-FIX-REVIEW/findings.md

## Resume

2026-12-23 00:16 UTC: rig TS: clause passes 3/3 on c851b1b1d, mutant (line dropped == 2078a05de product) FAIL 3/3 (2 dials); whole 758/758 tip x2, 757/758 mutant; next: scope check, tsc/comment budget, gate --brief, findings, done
2026-12-23 00:13 UTC: claimed; reading PR 692 diff (c851b1b1d vs 2078a05de); next: vendor, TS build, dispatch rig on tip and on mutant
2026-12-23 00:13 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/first-dial-closed-wait`, `c851b1b1d` (draft PR 692 into `claude/release-v0`, over #686).
Scope: one product line (`if (closed) throw e;` after the sleep in `firstDial`, `client/transport/downloader.js`), the clause
`aCloseDuringTheFirstDialsWaitEndsThem` in `client/contract/dispatch-rig.ts`, and the line doc; nothing else changed.
Mutant redone (measured; cloud container, headless Chromium, the dispatch rig over TS, its fake transport; behaviour only, no time):
tip passes the clause 3 of 3 and the rig whole 758/758 twice; the line dropped (product byte-identical to `2078a05de`) FAILs it
"(2 dials)" 3 of 3 and the rig whole 757/758, the clause the only FAIL. No simpler form found (the older `closed ||` stays needed).
Also passed: the four `tsc` projects, `comment_budget.sh`, `downloader.test.mjs`. Not run: the rig over WASM and the gate whole
(no wasm-pack nor wasm32 target here; the gate stops at its prerequisites): `docs/queue/FIRST-DIAL-CLOSED-WAIT-FIX-REVIEW/`
`findings.md` and `gate.log`. The PR's line doc still says "review next"; the merge updates it, not this row (not its branch).
For the owner, plainly: the one-line fix that stops a closed viewer from making one last pointless connection attempt was
checked by someone who did not write it. Its test catches the old behaviour every time and passes with the fix; nothing else
was touched. It is ready for the coordinator to merge into the release at your word. Nothing else for you to decide.
