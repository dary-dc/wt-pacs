state: done
started: 2026-12-22 22:02 UTC
heartbeat: 2026-12-22 22:03 UTC
by: eKz5M5Vf
outputs: claude/image-push-retry 2e57ee97a, PR 644

## Resume

2026-12-22 22:03 UTC: m1 pushed at 2e57ee97a on claude/image-push-retry; next: PR 644 body check, done
2026-12-22 22:02 UTC: claimed. Next: the brief.

## Result

Done: m1 corrected in place on `claude/image-push-retry` at `2e57ee97a` (`deploy/README.md` §Dev and prod images; `docs/lines/release.md`), and PR 644's body to match. Nothing else changed; the code reviewed ready to merge at `5a67c7180` is untouched.

Counts recomputed (measured, Actions API, `image.yml` runs created 2026-12-16 02:55 to 12-22 17:19 UTC, read 2026-12-22 22:05 UTC): 53 runs, 45 success, 8 failure. Each failed run's failing job log holds `unknown blob` (8 of 8). Tried again by hand: 49796100354 (attempt 1 `unknown blob` at its prod push, attempt 2 passed) and 49898471930 (attempt 1 failed at the build, no `unknown blob`; attempt 2 `unknown blob` at a prod push; attempt 3 passed), each at its commit.

Checked: `scripts/comment_budget.sh` ok. Not run: the full gate (docs-only change; no `wasm-pack` or docker here).

For the owner, plainly: the README said 40 runs and one retry by hand; the true figures are 53 runs and two retries, both of which then worked. The conclusion is unchanged: the registry sometimes refuses a push and accepts it later, so retrying is the right fix.
