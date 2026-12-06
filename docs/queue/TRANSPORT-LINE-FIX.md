state: done
started: 2026-12-06 06:17 UTC
heartbeat: 2026-12-06 06:45 UTC
by: 18efDeBG
outputs: claude/transport-line at 8f1f8af9c (one commit on fd0c9a912, docs only); no PR (the row names none); not merged (the branch joins RELEASE-1207); gate log TRANSPORT-LINE-FIX/gate-quick.log
## Resume
Done 2026-12-06 06:45 UTC. Nothing left; TRANSPORT-LINE-FIX-REVIEW is due (a session that wrote neither the line nor this fix).

## Result

**B1 closed.** `docs/lines/transport.md` verified against `claude/release-2026-12-07` `972b5fe3b` too (PR 494, open, draft, *Release
2026-12-07*): `claude/lossless-back` is its ancestor (merge `7184f3a3e`), PRs 491 and 492 merged into it (`fec723045`, `ccb0683c5`) and
still open themselves; `claude/exact-levers` is not in it. Changed: the header's *Last verified* names that branch; T8 says the fix (a
dial deadline that doubles up to 120 s) is gathered in PR 494, not on `main`, and labels its parts **source** (Chromium's throttle) and
**measured** (without the fix, back 7 s after a 300 s outage, not within 200 s after a 60 s one; headless Chromium 141, loopback) where
it read **theory**; T10 says both PRs are gathered in PR 494; §PRs: "merged into `claude/release-2026-12-07` (PR 494, waiting for the
owner's merge); their own PRs still open"; §Decided's dead-session line adds that in PR 494 `dialMs` doubles to 120 s.
**B2 closed.** The two paths at `transport.md:90` have their `claude/transport-arms:` prefix again; `scripts/check_links.py` 0
unresolved (was 2). `docs/queue/TRANSPORT-LINE.md`'s "0 unresolved" corrected in place, dated.
**Minors.** M2 done: T2 now carries its scope, −28 to −33 % on the unshaped link but +12 to +25 % on a 250 KB ask behind a 10-packet
queue (`transport-conclusions.md` §3 *A 32-packet initial window* and its summary table). M3 done: `codecs.md`'s *Last verified* adds
2026-12-06 for the move only, "the rest not re-checked". M1 not done: whether §Open moves to `docs/transport/design.md` is a structural
choice the review leaves to the coordinator, and the brief asked for it on the line.
**Checks.** `scripts/gate.sh --quick` green on `8f1f8af9c` (exit 0; the log here; ten steps SKIPPED, each named in the log with what it needs:
the ingest's native build, Mesa and a GL display, the fetched clips, nginx, and --quick's decoder rebuild and absence checks).
Fixtures and limits: a docs fix; nothing measured; every number cited is its source's, with that source's fixtures.

**For the owner, in plain words.** The transport page said three improvements were in no release yet; they were already gathered into
the release of 12-07, which waits for your merge. It now says so in each place, and it says which numbers on the outage come from
Chromium's source and which were timed. Two file references that lost their branch name in the move have it back, so the link check
in the gate passes again. The initial-window line also now says its gain holds on a clean link and turns into a loss behind a very
short router queue. Moving the open questions off the line page onto the design page is left to the coordinator.
