state: done
started: 2026-12-26 18:26 UTC
heartbeat: 2026-12-26 18:35 UTC
by: PtmFB69E
outputs: findings docs/queue/RELEASE-GATHER-13-FIX-REVIEW/findings.md; ready to merge claude/release-gather-13 f85ee6319 (PR 999)

## Plan

Decided: a blind review of RELEASE-GATHER-13-FIX (`claude/release-gather-13` `af62f4ee5..f85ee6319`, PR 999); no merge (the row's output).
1. Scope: `git diff af62f4ee5 f85ee6319` touches only the test's refused world, resume's comment (m1) and the line doc; nothing else of PR 999.
2. The claim: the refused world's check reads the same before and after; the `survival` override changes nothing but `redialMs` (default `stallMs` read).
3. The load rerun: the fix's `load.sh` as written (16 suites at once, 3 rounds, seeded order), old `af62f4ee5` against new `f85ee6319`, 48 each, interleaved; B1's check expected to fail on old, 0 on new.
4. The mutant redone: the read kept before each re-dial (and option 2's guard) on the new tree; the check must fail.
5. Simpler form: is a smaller test change (refusal after the read) simpler than a 100 ms wait; is the wait's cost in suite time noted.
6. `scripts/gate.sh --brief` on the tip (a step the container cannot run named); CI's run on f85ee6319 read by number.
Ends "ready to merge: branch, commit" or the fix rows.

## Resume

2026-12-26 18:32 UTC: 2026-12-26 18:50 UTC: load rows pushed (16 at once: old B1 1/48, new 0/48; 32 at once: old 21/96, new 0/96). Next: mutant on new tree, gate --brief, CI read, findings
2026-12-26 18:32 UTC: 2026-12-26 18:50 UTC: load rows pushed (16 at once: old B1 1/48, new 0/48; 32 at once: old 21/96, new 0/96). Next: mutant on new tree, gate --brief, CI read, findings
2026-12-26 18:27 UTC: 2026-12-26 18:40 UTC: plan pushed; scope read (3 files, the test's refused world gets redialMs 100, m1 comment, line doc). Running RELEASE-GATHER-13-FIX/load.sh as written on af62f4ee5 vs f85ee6319 in scratch worktrees. Next: mutant, gate, CI read, findings
2026-12-26 18:26 UTC: claimed. Next: the brief.

## Result

Done, blind, no blocker. Ready to merge: `claude/release-gather-13`, `f85ee6319` (PR 999, draft into `claude/release-v0`); not merged, as the row says.
Scope (read): `af62f4ee5..f85ee6319` touches only the test's refused world (`redialMs: 100`, one comment), resume's doc comment (m1) and one line-doc clause; the check's claim is unchanged; nothing else of PR 999 moved.
Load rerun (measured, one 4-core cloud container, Node 22, trees interleaved, seed 13; rows `docs/queue/RELEASE-GATHER-13-FIX-REVIEW/load16.tsv`, `load32.tsv`): the fix's `load.sh` as written, 16 suites at once: old 1/48 fail the check, new 0/48; the same at 32 at once: old 21/96, new 0/96. B1 closed within these fixtures.
Past saturation (32 at once, 8 suites per core) wall-clock checks (a 40 ms wire time, a probe that reaches) failed in both trees, old 2/96, new 5/96, none at the written load; no line they test changed; no fix row: seen only past where the container saturates, and CI runs one suite.
Mutants redone: the read kept before each re-dial fails 3 checks; the read after a failure removed fails 2; option 2's guard removal passes (not needed).
Gate: `scripts/gate.sh --brief` stops at its WASM prerequisite here (nothing installed); by hand: comment budget, settings, line docs (also merged onto `claude/release-v0` `2c2fc1849`), the suite 0 fails; check_links' 3 unresolved are the same on the old tree. CI run 51978981599 on `f85ee6319`: gate success, every check green.
m1: the written load told the trees apart only weakly here; such reruns should give load as suites per core and confirm the old tree fails first. Findings: `docs/queue/RELEASE-GATHER-13-FIX-REVIEW/findings.md`. Line doc not touched: this review owns no branch.
For the owner, in plain words: one test of the downloader failed now and then on a busy machine because it gave a background file read too little time; the fix gives it 100 ms and changes nothing the reader's app does. On a deliberately overloaded machine the old test failed 21 times in 96 and the fixed one never did. The joined release PR 999 is ready to merge.
