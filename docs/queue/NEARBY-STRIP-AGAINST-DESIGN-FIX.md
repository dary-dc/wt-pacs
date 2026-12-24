state: done
started: 2026-12-24 03:20 UTC
heartbeat: 2026-12-24 03:32 UTC
by: idKJxD2Q
outputs: claude/nearby-strip-design, abd422761, PR 799

## Resume

2026-12-24 03:31 UTC: 55652f121 pushed: B1, M1, m1 done, four tests pass, mutants in nearby-window.md §2. Next: line doc docs/lines/client.md, the gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/NEARBY-STRIP-AGAINST-DESIGN-FIX/gate.log), line-doc size on a scratch merge onto claude/release-v0, PR 799 body, ledger.py done.
2026-12-24 03:20 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: B1, M1 and m1 closed on `claude/nearby-strip-design` `abd422761` (PR 799, draft, body corrected); no change to what the window holds.
B1: `window.test.mjs` holds the promise written first (`30a0ae86c`'s `promised`, 3:1 at every group length, no `least` branch); the downward split at g 8 is an expected list named design, its count asserted (1 153 places, all reading down, first W 4 at 47↓; *derived*). Raw rows re-recorded against it: `held` and `strip` identical at all 9 588 places.
`nearby-window.md` §1 and §2 corrected in place (*Corrected 2026-12-24* notes); `design.md`'s Decided line: 3:1 reading up, not reading down in groups (7 to 14 of 15 ahead), the measured tie scoped to the window counted in groups (m2).
M1: the g 4 scripted-session reference re-derived from a variant of the fixed controller whose `#filling()` calls `want()` on every frame landed: it gives the recorded wants and progress at g 1 and g 4 exactly and fails *frames landing compute no want order*, as it must. The comment says so.
m1: `windowOf` rounds only for `toward < 0`; same 9 588 places.
Mutants of the changed assertions (promise test alone): rounding reading up too (count fails; count set to 2 857, reading-down-only fails), no rounding (count fails), 2 ahead per behind (g 1 fault list fails); round-up-too also fails the g 4 session.
Checked: the four test files pass; comment budget ok; links: the release's same 3 unresolved; line docs within 12 288 bytes on a scratch merge onto `claude/release-v0`.
Not run: the full gate stops at its WASM client prerequisite (no wasm32 target in this container; not installed), log in `docs/queue/NEARBY-STRIP-AGAINST-DESIGN-FIX/gate.log`; no CI runs on this branch.
Fixtures: node 22 on a cloud container, the stand-in transport and decoders; nothing in a browser or on a phone.
In plain words, for the owner: the test now checks the window against the rule as first written, and names the one place it differs, reading downward through grouped frames, as a choice for you rather than calling it a match. Nothing the viewer holds changed. Owner decision: keep the downward split (fewer decodes) or ask for 3:1 there too.
