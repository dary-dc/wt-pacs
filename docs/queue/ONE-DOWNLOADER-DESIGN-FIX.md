state: done
started: 2026-12-23 16:49 UTC
heartbeat: 2026-12-23 16:52 UTC
by: FHyVhWH1
outputs: claude/one-downloader-design, 70ed6d753, PR 761

## Resume

2026-12-23 16:52 UTC: Page fixed at 70ed6d753 (B1 cap, m1-m8); next: comment-free PR 761 body note, ledger done
2026-12-23 16:50 UTC: Claimed; reading B1, m1-m8 against code at d9e6158a4; next: edit docs/client/evidence/one-downloader-design.md on claude/one-downloader-design, push, update PR 761
2026-12-23 16:49 UTC: claimed. Next: the brief.

## Result

Done: `docs/client/evidence/one-downloader-design.md` corrected in place on `claude/one-downloader-design` at `70ed6d753` (PR 761, draft, body updated); nothing built or run.
B1 closed by (a): the planner caps an open `to` at `exactFrom − 1`, one line in its `Command::Fill` arm (theory); named in §2 (with why: uncapped, a `{}` on `dbts_b1` is 5.6× sent for each byte needed, derived), counted in §3's server row (minimal 9 → 10, net about −3; cured 30 → 31, net about +18; J1's cure still about 21), and made §5's step 1 (the server before ingest, so no store ever serves a `{}` into the exact frames). Its test is named for the trial: a `{}` fill on a one-bundle series ends at N−1, mutated by dropping the cap. (b) ruled out: redefining `{}` in WIRE costs the same planner line.
m1: the pause is +68 −4 by `git diff --numstat 524e57ed0 d9e6158a4 -- client server` (tests, dist, manifest out), read. m2: the controller's three `exactClient` uses and its fakes named as changed lines. m3: the shared cache's 256 MiB (about 120 presses, derived) and two budgets under one key named. m4: §4's column states it is the exact frame alone. m5: WIRE §The envelope's line added to step 4. m6: the window lever's 2 × 2.11 MB on one bundle in §Fixtures. m7: pooling ruled out on a sourced hard constraint (Chromium commit 4d17a2f9, 2021: "no pooling supported"; caniuse: Chrome 160-162 "Not supported"), quoted. m8: the transport line doc keeps "E trial owed" (12 284 B of 12 288).
Checked: `scripts/check_links.py` 3 unresolved, the same older three; every line doc within 12 288 B on the branch, which already contains `claude/one-connection-trial` (`d9e6158a4`), so the scratch merge is the branch itself. The full gate not run: docs only.
For the owner: the reviewer found that, once the lossless frames sit in the view's file, a request for "the whole series" would run on into them and send about five and a half times the bytes needed. The fix is one line in the server, done before anything else changes, so nothing a reader sees moves; the design still comes out about even in lines.
