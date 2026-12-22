state: done
started: 2026-12-22 23:40 UTC
heartbeat: 2026-12-22 23:49 UTC
by: ijZw9iqW
outputs: claude/gate-lab-aside 884933186, PR 676 updated; page docs/queue/GATE-LAB-ASIDE/page.md

## Resume

2026-12-22 23:43 UTC: B2+m1-m3 pushed b2a2d6637. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/GATE-LAB-ASIDE-FIX/gate.log, page section on the ledger, line doc, PR 676 body, done.
2026-12-22 23:41 UTC: B1 pushed 63a540e0b (5 test lines failed on 3e1ccc0fc, pass after, 5 mutants caught). Next: B2 gate.yml cancel-in-progress for pull_request only, m1-m3, page, gate.
2026-12-22 23:40 UTC: claimed. Next: the brief.

## Result

Done: `claude/gate-lab-aside` 884933186 (PR 676 updated); page section in `docs/queue/GATE-LAB-ASIDE/page.md`.
B1 (63a540e0b): the native part also matches client/contract/, fixtures/, lab/fixtures/window_grey16/, lab/scripts/gen_frame_pnm.py, lab/av1/requirements.txt. Measured: the 5 new test cases fail on 3e1ccc0fc, pass after; 5 of 5 mutants caught.
B2 (b2a2d6637): `cancel-in-progress: ${{ github.event_name == 'pull_request' }}` (an expression is allowed, GitHub's syntax quoted). Alone it misses a case: GitHub replaces a pending run by default, so the middle of three quick pushes would still be skipped, and `queue: max` cannot combine with cancel-in-progress: true. So the concurrency group also carries the commit for a push: each push run runs alone, never cancelled or replaced. Derived from the quoted rules; not run in CI (the workflow does not fire on this branch).
Cost, measured from the run list: 94 of 276 push runs (34%, 2026-10-14..12-22) were cancelled; derived, at most ~1300 extra runner-minutes over ten weeks (+43%), an upper bound.
m1 README wording fixed; m2 the setup each extra job pays (165 s) named; m3 a branch's last run no longer says it is whole, named.
Fixture: 4-core cloud container; --parts lab,native green in 276 s (5 skips by name); the product part stops at its prerequisites (no WASM client); gate-parts_test, comment budget and links (same 3 old unresolved as 3e1ccc0fc) run by hand.
For the owner: both holes are closed. Native tests now run when their test data changes, and no push's run is skipped by a later push. The price is that every push to a release branch now finishes its gate run instead of being cut short: up to about four tenths more runner time, by last ten weeks' pushes.
