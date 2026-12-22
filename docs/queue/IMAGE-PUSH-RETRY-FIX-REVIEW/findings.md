# IMAGE-PUSH-RETRY-FIX-REVIEW: findings (2026-12-22, blind)

Reviewed: `claude/image-push-retry` at `2e57ee97a` (draft PR 644 into `claude/release-v0`), one commit past the reviewed
`5a67c7180`, against IMAGE-PUSH-RETRY-FIX's brief (m1 of `docs/queue/IMAGE-PUSH-RETRY-REVIEW/findings.md`).

## Verdict

**ready to merge: claude/image-push-retry, 2e57ee97a.** m1 closed; nothing else changed; no blocker.

## Checks

* **Nothing else changed.** `git diff 5a67c7180 2e57ee97a`: `deploy/README.md` (the one paragraph of §Dev and prod
  images, counts only) and `docs/lines/release.md` (the PR's line: reviewed ready at `5a67c7180`, counts corrected
  after). No code, test, workflow or script touched; the code reviewed at `5a67c7180` is byte-identical.
* **m1's counts recomputed (measured, Actions API, read 2026-12-22 22:10 UTC).** `image.yml` runs created
  2026-12-16 02:00 to 12-22 18:00 UTC: 53, the first at 02:55:16 on 12-16, the last at 17:19:23 on 12-22; none created
  12-15 12:00 to 12-16 02:55. Conclusions: 45 success, 8 failure. Each failed run's failing job, its failing step a
  push (4 "Push prod", 4 the dev push loop), has `unknown blob` in its log (8 of 8). Runs with more than one attempt:
  49796100354 (attempt 1 failed at "Push prod", `unknown blob`; attempt 2 success) and 49898471930 (attempt 1 failed at
  the compose build, no `unknown blob`; attempt 2 failed at the amd64 "Push prod", `unknown blob`; attempt 3 success).
  Each matches the README's new sentence and PR 644's body.
* **`scripts/comment_budget.sh`** on `2e57ee97a`: ok.
* **Not run here:** the full gate and docker (no `wasm-pack`, no daemon; the change is docs only).

## Findings

* **n1 (nit, nothing to do).** "8 ended failed" counts runs by their final conclusion, so the two runs retried by hand
  (now `success`) are outside it: the refusal hit 10 runs' attempts, not 8. The sentence says "ended" and names the two
  retries next, so it reads true as written.

The output branch was not touched by this review, so it stays at the reviewed commit.
