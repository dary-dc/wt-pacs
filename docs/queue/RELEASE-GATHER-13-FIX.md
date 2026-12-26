state: done
started: 2026-12-26 16:52 UTC
heartbeat: 2026-12-26 17:19 UTC
by: G85fvM9n
outputs: claude/release-gather-13 f85ee6319, PR 999

## Resume

2026-12-26 17:14 UTC: f85ee6319; PR 999 body updated. Waiting on CI run 51978981599 (gate). Next: read it, ledger.py done
2026-12-26 17:03 UTC: f85ee6319 pushed (fix, m1, line doc). gate stops at prerequisites (no WASM); by hand: budget, line-doc sizes, 30 client tests pass. Next: PR 999 body, CI run on f85ee6319, done
2026-12-26 16:58 UTC: 044fcf6d7: test fix 0a0dd740c, m1 closed; mutant fails 3 checks; load (ledger 4f19cbad0): af62f4ee5 38/48 B1, new 0/48. Next: line doc, gate --brief, PR 999 body, CI
2026-12-26 16:54 UTC: 0a0dd740c: test fix (option 1, redialMs 100 in the refused world); fails 3/3 alone before, passes 3/3 after. Next: mutant, 48+48 interleaved under load (16 parallel), gate, PR 999 body
2026-12-26 16:52 UTC: claimed. Next: the brief.

## Result

Done. B1 and m1 closed on `claude/release-gather-13` at `f85ee6319`, PR 999 updated (draft into `claude/release-v0`); not merged.
Fix (plan option 1, the test only, `0a0dd740c`): the refused world of "a refused re-dial reads once and dials the new pair" waits 100 ms between dials instead of 1 ms, so the transport file read lands before the next dial; the claim is unchanged. It removes the check's dependence on the machine's speed and touches no product line: 979's `if (wait > 0)` sleep guard stays (option 2 not needed).
Measured (one 4-core cloud container, Node 22; 16 whole suites at once, 3 rounds, tree order seeded, interleaved; rows `docs/queue/RELEASE-GATHER-13-FIX/load.tsv`): old tip `af62f4ee5` fails it 38 of 48, the new tree 0 of 48 with no failure of any check. Run alone here the old tip failed it 3 of 3, the new 0 of 3.
Also seen in the old tree's 48 only, once each: "a dial refused at once is followed 150 ms after its start", "a stale host unreached again is remembered anew", "a probe that reaches" (timing checks under 4x overload of the cores); none in the new 48, and no line they test changed here: no fix row, the fix review's rerun of the same load is where a second sighting earns one.
Mutant (the read before each re-dial kept) fails 3 checks, this one included.
m1 (`044fcf6d7`): `resume`'s comment again says "nothing that arrived is asked twice", still one line.
`scripts/gate.sh` stops at its prerequisites here (no WASM build; log `docs/queue/RELEASE-GATHER-13-FIX/gate.log`); by hand the comment budget, line-doc sizes and the 30 client tests pass. CI run 51978981599 on `f85ee6319`: gate product, lab, native, deploy, parts, gate-passed all success.
Next: RELEASE-GATHER-13-FIX-REVIEW.
For the owner: one test of the reconnect change passed or failed depending on how busy the machine was. The test now gives the page the short pause it needs before redialling; the product itself is unchanged. On a deliberately overloaded machine the old version failed most runs and the new one none, and CI is green.
