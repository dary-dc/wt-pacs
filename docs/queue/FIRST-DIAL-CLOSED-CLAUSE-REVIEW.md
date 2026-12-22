state: done
started: 2026-12-22 23:46 UTC
heartbeat: 2026-12-22 23:53 UTC
by: vg2d77HT
outputs: docs/queue/FIRST-DIAL-CLOSED-CLAUSE-REVIEW/findings.md; ready to merge: claude/first-dial-closed-clause, 2078a05de (PR 686); FIRST-DIAL-CLOSED-WAIT-FIX appended

## Plan

Decided: a blind review of `claude/first-dial-closed-clause` 2078a05de (PR 686) against FIRST-DIAL-CLOSED-CLAUSE's brief,
its plan and §Reviews; nothing merged (§Merges). Steps, simplest first: (1) the diff over b8436ca0f: only the dispatch
rig and the line doc change, no product file; (2) the clause rerun on the tip over TS (dispatch rig whole); (3) the mutant
redone: `closed ||` dropped in `firstDial`, the clause must fail and nothing else; (4) two more mutants the clause should
kill or say why not (the `close` sent but ignored by the downloader; the linked-port flag ignored); (5) the departure
(hung dial, linked port) checked against the rig's code; (6) the simpler form looked for. Blockers append a fix row and
its review; else "ready to merge: branch, commit". Gate where the container runs it, else named.

## Resume

2026-12-22 23:51 UTC: mutant 'closed = true' dropped: clause FAILs (2 dials) beside 'close during a re-dial'; probe (scratch, unpushed): close during the redialMs wait still dials once more, 2 dials in 3/3 runs; next: probe against a closed check after the sleep, clause repeated, findings
2026-12-22 23:49 UTC: tip: dispatch over TS 757/757 (WASM pkg unbuildable here: no wasm-pack); mutant closed|| dropped: 756/757, the clause alone FAILs (3 dials); next: mutant 'closed = true' dropped, then a vacuity check
2026-12-22 23:47 UTC: diff read at 2078a05de: dispatch-rig.ts + line doc only; next: client/transport/ts/build.sh, run_browser.sh dispatch on tip, then mutants
2026-12-22 23:46 UTC: claimed. Next: the brief.

## Result

Done. Blind review of `claude/first-dial-closed-clause` 2078a05de (PR 686) over b8436ca0f: no blocker; ready to merge: `claude/first-dial-closed-clause`, `2078a05de`. Not merged (§Merges).
Only the dispatch rig and the line doc changed. Measured (cloud container, headless Chromium, the rig's fake transport; behaviour, no time): tip dispatch over TS 757/757; mutant `closed ||` dropped 756/757, the clause the only FAIL (3 dials); mutant `closed = true` dropped, the clause FAILs (2 dials) beside one other; the clause alone 3/3 more. Type-check clean, comment budget ok, `check_links.py` the base's same 4.
Not run: the WASM rigs and the gate whole (`wasm-pack` absent here, so `run_browser.sh` stops at its pkg check; the TS rig run as it runs it); CI shows no run on 2078a05de.
The departure (a hung dial, a linked port) holds in the code. m1 (product, measured): `firstDial` tests `closed` only when a dial fails, so a close during its wait still sends one more dial (2 dials, 3 of 3); `if (closed) throw e;` after the sleep ends it. FIRST-DIAL-CLOSED-WAIT-FIX and its review appended. `docs/queue/FIRST-DIAL-CLOSED-CLAUSE-REVIEW/findings.md`.
Plain words: the new test does what it says: it fails when the stop is removed and passes with it, and nothing in the product changed. Reading it showed a smaller leftover gap: if the viewer is closed in the short pause between two connection attempts, the downloader still makes one more attempt before stopping; the reader sees nothing, the server pays one handshake. A one-line fix with its own test is queued.
