state: done
started: 2026-12-24 01:41 UTC
heartbeat: 2026-12-24 02:22 UTC
by: ipNtu8QV
outputs: claude/main-by-pr-checks 43ffb8118, PR 793; claude/release-main-by-pr-checks 2c51990a5

## Resume

2026-12-24 02:19 UTC: Runs 1 and 2 as predicted (§9 at 43ffb8118); draft PR 793 into claude/main-by-pr; PR 784 item 4 names gate-passed. Next: run 3 51488012578 on 2c51990a5 read, scratch merge line-doc check, then ledger done.
2026-12-24 02:03 UTC: Run 1 51484885518 (8b2e2e402): every leg and gate-passed success. Run 2 51487864040 (3c5473047, native exit 1) running; reverted at 2c51990a5 (tree = 8b2e2e402), run 3 on it. Next: read runs 2 and 3, §9 results, draft PR, PR 784 item 4. (The line before named the revert wrongly.)
2026-12-24 02:03 UTC: Run 1 51484885518 (8b2e2e402): every leg and gate-passed success. Run 2 51487864040 (3c5473047, native exit 1) running; reverted at 3c5473047, run 3 on it. Next: read runs 2 and 3, §9 results, draft PR, PR 784 item 4.
2026-12-24 01:52 UTC: Run 1 (51484885518) in progress: parts, deploy, gate (native) success; lab, product running. Local gate stops at prerequisites (no transport WASM build in the container), log committed. Next: run 1's end, then the native exit-1 push.
2026-12-24 01:42 UTC: 8b2e2e402 gate-passed built, §9 protocol pushed; pushed to claude/release-main-by-pr-checks (run 1, all legs). Next: read run 1 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/release-main-by-pr-checks), then push a native-leg exit 1, read run 2, revert, draft PR into claude/main-by-pr, edit PR 784 item 4.
2026-12-24 01:41 UTC: claimed. Next: the brief.

## Result

Done. M1 fixed as the brief's simplest plan: one job `gate-passed` in `gate.yml` (`needs: [parts, gate]`, `if: always()`,
exit 1 unless both results are `success`); nothing else in the workflow changed. Draft PR 793 into `claude/main-by-pr`
(`claude/main-by-pr-checks` 43ffb8118); evidence `docs/deploy/evidence/main-by-pr.md` §4 and §9 (protocol pushed at
8b2e2e402 before the runs); line doc 12 286 bytes on the merged tree.
Measured on `claude/release-main-by-pr-checks` (GitHub ubuntu-24.04 runners): run 51484885518 (8b2e2e402) every leg and
`gate-passed` success; run 51487864040 (3c5473047, `native` failed on purpose) `gate (native)` failure, other legs
success, `gate-passed` failure ("parts: success, gate: failure"); reverted at 2c51990a5 (tree = 8b2e2e402), run
51488012578 all success. Both as predicted.
Limits: only three-leg runs; a run with fewer legs and the "Pending" of a never-made required check are read (GitHub's
docs), not shown. The container's gate stops at a missing transport WASM build (log in this row's folder); CI is the gate.
PR 784's item 4 now names `gate-passed` in place of `gate (product)`, `gate (lab)`.
In plain words: the gate now ends in one check that passes only if every part that ran passed; it was shown passing
when all parts passed and failing when one was broken on purpose.
Owner: on the ruleset click, require `gate-passed` (PR 784 item 4), after PR 793 is reviewed and merged.
