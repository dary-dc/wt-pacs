state: blocked
started: 2026-12-11 12:11 UTC
heartbeat: 2026-12-11 12:12 UTC
by: 8rghZA4S
outputs: claude/h2-arm-build bb6e6270b (docs/lines/transport.md, one line); nothing run against the host, HOST-LOCK never taken, no PR

## Resume

2026-12-11 12:12 UTC: blocked. The helper on the host lacks route-bbr (below). To resume, once the coordinator has reinstalled the helper from claude/h2-arm-build aa24a713a and said so in HOST-LOCK.md: set this file's state back to started (or delete it so a worker claims the row afresh) and run the protocol of docs/transport/delivery-prior-art.md §8.1.1 on claude/h2-arm-build, with H2-ARM-BUILD-REVIEW's M1 (one h2_read.py call per job group, clean-40 and far-40 in one job) and M2 (clean-40's K2 stall reported as the slow-start baseline).
2026-12-11 12:11 UTC: claimed (docs/queue/due.py listed it; needs met: H2-ARM-BUILD-REVIEW done, no blocker; PROFILES-OF-INTEREST-FIX-REVIEW done with none; RANKED-ADOPT-REVIEW merged into claude/release-v0 at 6bb646a06; profiles installed at 29d5356dd per HOST-LOCK.md, free since 12:09). Next: read H2-ARM-DESIGN's protocol (docs/transport/delivery-prior-art.md §8.1 on claude/h2-arm-design and its fix), H2-ARM-BUILD and its review, the host job; take HOST-LOCK; setup checks first.

## Result

**Blocked: the root helper installed on the lab host cannot set H's BBR route, so the job would stop at its first block.**

1. The installed helper is `lab/host/egress-profile` at `claude/profiles-of-interest` `29d5356dd` (HOST-LOCK.md, PROFILES-INSTALL, 12-11 12:09). At that commit its verbs are `apply`, `clear` and `show`; anything else prints the usage and exits 2 (`egress-profile` lines 73-77 there, read 12-11). `route-bbr` and `route-clear` were added on `claude/h2-arm-build` (`6b337fbee`, `460a6252c`), which is not an ancestor of `29d5356dd` (`git merge-base --is-ancestor`, checked).
2. `lab/host/h2.py` calls `route-clear` at the start and before every block, and `route-bbr` for each bbr block, with `check=True` (lines 159-161, 209 on `claude/h2-arm-build`). So the first block's switch fails and the job ends. A cubic-only run is not allowed, because the protocol must be run as written.
3. H2-ARM-BUILD's status file and §8.1.1 *Built* both say "the coordinator reinstalls the helper from this branch's reviewed commit". The install of 12-11 12:09 took the profiles' commit instead. The other needs are met: H2-ARM-BUILD-REVIEW done (no blocker), PROFILES-OF-INTEREST-FIX-REVIEW done (none), RANKED-ADOPT-REVIEW merged into `claude/release-v0` at `6bb646a06`.
4. Fixtures: none. Nothing was timed and nothing ran against the host. The finding is read from the two commits.

**Owed (the coordinator's, a local session with SSH to the host):** install `lab/host/egress-profile` from `claude/h2-arm-build` `aa24a713a` as `docs/design/lab-host.md` §10 says. That commit also carries the profiles of `29d5356dd`, merged at `91a910c7a`. Smoke `route-bbr` and `route-clear` once, note it in HOST-LOCK.md, then re-queue this row. The row's latest is 12-11 22:00, and the core's two runs need about 2 h 10 min of host time.

**For the owner, in plain prose.** The HTTP/2-against-HTTP/3 race was ready to run, but it did not start. Part of the run switches the lab machine's TCP sending method to BBR, only for the test machine's address. A small root-owned tool on the lab machine does that switch. This morning a newer copy of that tool was installed, but it came from a branch that does not have the BBR switch yet. The run would fail at its first step, so nothing was sent to the host and there are no numbers. The fix is to reinstall the tool from the HTTP/2 branch, which also has this morning's network conditions, and then run the row again. That takes a few minutes over SSH. Nothing here needs your decision.
