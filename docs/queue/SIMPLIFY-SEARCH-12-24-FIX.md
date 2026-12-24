state: done
started: 2026-12-24 04:45 UTC
heartbeat: 2026-12-24 04:50 UTC
by: k63tVawX
outputs: claude/simplify-search-1224 90f00f177 (page 413fb5533), PR 794

## Resume

2026-12-24 04:49 UTC: page fixed at 413fb5533 (B1, m1-m6); next: line doc, size check on the tree merged onto claude/release-gather-5, PR 794 body, done
2026-12-24 04:45 UTC: claimed. Next: the brief.

## Result

Done. `docs/proposals/next-simplifications.md` on `claude/simplify-search-1224` `413fb5533` (page) and `90f00f177` (line doc); draft PR 794 updated. Docs only: nothing was built or run. Fixtures: one commit, the code read at `a4172890d`. Every new citation was re-read there with `git show` and `git grep`.
B1: item 3 is rewritten whole as option (a), no pair route. The `exact` service, the `pair` profile, the `EXACT_*` variables and nginx's exact locations go. A pair is served by the one `--root` server under `EVERY_SERIES` (read: `README.md:393-407`, template 98-106).
(a) is not ruled out. No lab measurement needs a pair on two servers: the lab host's only use is `exact.mjs`, a behaviour check, and its `.env` already sets `EVERY_SERIES=1` (`lab-host.md:318`). The local two-server routes stay (demo-pair, dev-server's `--exact-*`).
Every reader B1 lists is named with its change. Also named: `compose.host.yml`'s `exact` block (the review missed it), `--remove-orphans` on lab `deploy.sh`'s `up` (derived, not run), and the stale words in `ceiling.sh`, `h3.py` and `lab-host.md`.
The single-series branch is left out as its own table row. The count is about 125 lines (derived from the ranges), up from about 80.
m1 to m6 are corrected in place: D1 was already fixed by `8a28be141`; `boot` rides only the first frame; item 1's readers; item 4's mapping, home crate and test helper; item 5's test and its dual-stack flag; the missing path is dropped.
`check_links.py`: 3 unresolved, the parent's count. Line doc: 12 285 bytes on the tree merged onto `claude/release-gather-5`, with every line doc within 12 288.
Cross-cut: PR 795 (REPORTS-IN-SERVER-BUILD-FIX) also changes the `exact` service. Whichever lands second drops or rebases that block.
For the owner: the review was right that the plan to drop the second server was only half drawn. The rewrite drops the second server completely. A pair is served the way several series already are, by one server. Nothing the lab measures needs two servers. The rewrite also lists every file and document that changes. Nothing needs your decision here; its blind review is next.
