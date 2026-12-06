state: done
started: 2026-12-06 07:11 UTC
heartbeat: 2026-12-06 07:12 UTC
by: 2E8v3hhQ
outputs: findings here; nothing pushed to claude/transport-line (read at 8f1f8af9c against fd0c9a912); no merge (the branch joins RELEASE-1207); no fix rows (no blocker)
## Resume
Done 2026-12-06 07:12 UTC. Nothing left. The branch is ready for RELEASE-1207's gathering; M1 (whether §Open moves to docs/transport/design.md) stays the coordinator's.

## Result

**No blocker; B1 and B2 closed.** Read: the one commit `8f1f8af9c` on `fd0c9a912` (`docs/lines/transport.md`, `docs/lines/codecs.md`'s header only).
**B1.** Checked against `origin/main` `ab2cc0fb0` and `claude/release-2026-12-07` `972b5fe3b` (both unmoved since the fix): `claude/lossless-back`,
`claude/open-dial-first` (PR 491 head `b48ad085a`) and `claude/list-preload` (PR 492 head `95ae66867`) are ancestors of the release and not of
`main`; `claude/exact-levers` is in neither; PRs 491, 492, 494 open, drafts, unmerged (GitHub API, 07:15 UTC). T8, T10, §PRs, §Decided and the header
now say exactly that. T8's doubling to 120 s, the 5-minute hold and "back 7 s after a 300 s outage, not within 200 s after a 60 s one" match
`claude/release-2026-12-07:docs/ARCHITECTURE.md` §Re-dial and re-issue verbatim and `LOSSLESS-BACK-REVIEW.md`'s table (7.1, 7.3 s; "not back in 200 s, twice").
**B2.** `python3 scripts/check_links.py` on `8f1f8af9c`, this container: "checked 393 files, 4388 links, 4922 backticked paths …; 0 unresolved", exit 0.
**Nothing else changed in meaning**: the diff is the five T8/T10/§PRs/§Decided/header edits, the two restored prefixes, T2's scope and codecs.md's date.
**M1 (minor, citation).** T2's "+12 to +25 % on a 250 KB ask behind a 10-packet queue" is true but comes from the IWDEEP re-measure
(`docs/transport/link-conditions.md` §Re-measured: "+12 to +25 %, a tie at 103/92"; 18 and 103 Mbit/s), reached from
`transport-conclusions.md`'s summary table (§What the repository has measured), not from §3, whose own 10-packet cells are −2.4 % and +11.8 %.
Better: cite link-conditions.md and add "a tie at 103/92". Not a blocker: the number and its sign are right and the cited table points to it.
**N1 (nit).** T8's "headless Chromium 141": LOSSLESS-BACK-REVIEW names "headless Chromium (Playwright's)", no version. **N2 (pre-existing)**: codecs.md's header keeps
the row name SIMPLIFY-BUILD-ONE (on `main` already; CLAUDE.md §Names).
Fixtures and limits: a reading; only the link check run (not the gate: the fix's `--quick` log has ten steps skipped, each named); sources as of 2026-12-06 07:15 UTC.

**For the owner, in plain words.** The transport page's two real faults are fixed. It now says correctly that the outage fix and the two
faster-opening changes sit in the 12-07 release waiting for your merge, not on `main` and not "for later", and its file references resolve, so the
gate's link check passes. One small thing could be sharper: the line that says a bigger first burst costs 12-25 % behind a very short router queue
quotes a later measurement than the section it points at; the number is right, only the pointer is indirect. Nothing for you to decide here.
