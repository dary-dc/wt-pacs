state: done
started: 2026-12-02 15:47 UTC
heartbeat: 2026-12-02 16:33 UTC
by: TtSQqQ4R
outputs: claude/window-v0-swap aed10ccf6 (eval-release merged in after PR 471; CI green on d67b49310), draft PR 472 into claude/eval-release (the merge of claude/window-v0-timed; ask-model.md §12.15; lines/client); PR 450 body §Window v0; WINDOW-V0-SWAP-REVIEW appended

## Resume

Done. Next: WINDOW-V0-SWAP-REVIEW (a session that is not TtSQqQ4R) reviews PR 472 and merges it by the rule;
RELEASE-ASKS-FIRST is due now (the swap refused).

## Result

* **Refused by §12.6's rule, read as written on §12.14's rows** (measured by WINDOW-V0-TIMED, not re-timed): rule 1
  fails (J1, a far jump while the keep part runs, x3.51 LTE, x4.59 LOSS, A/A x0.93-1.00); rule 2 holds (J3 x0.73 LTE,
  x0.57 LOSS); rule 3 holds (PR 468's gate and mutants).
* Keep-ahead stays merged behind `?window=v0`, off (PR 468, `5d0d454cc`); nothing removed (fill mode, `?fill=0`,
  asks-during-fill stay). RELEASE-ASKS-FIRST becomes due.
* The timing ran on `dd17e31d8`, before PR 468's fix; the fix acts only where the cache refuses a frame or a decode
  fails, which no kept visit hit, so the verdict stands (derived).
* PR 472 (draft): the timed rows and §12.14 merged onto the release, §12.15, lines/client; one link named beside its
  commit for the link check. Gate `--quick` green on `d67b49310`, 667 s (skips listed in the PR). PR 450's body notes it.
* PR opened with `gh api` REST: the GitHub MCP tool named by the routine is retired in this session.
* Fixtures/limits: `dbts_b1-q8-g8` (107 MB exact) and `dbts_c1-q8-g8-cut` only, no ultrasound; one 4-vCPU container,
  SwiftShader, software decode, headless Chromium, decode-bound on CLEAN; userspace relay, LTE without blackout. No
  phone, Firefox or real link.
* No owner decision.

*For the owner:* the "download ahead" switch was judged by the pass mark written before it was timed: nothing may get
slower, something must get faster. A jump to a frame it had already fetched got faster, but a far jump while it was
still downloading got 1.5 to 5.5 s slower on the simulated mobile and lossy links, because frames already sent ahead
arrive before the one you asked for. So it stays an off-by-default switch for the later link work, when the jump can be given a
faster lane, and the release's viewer keeps today's behaviour.
