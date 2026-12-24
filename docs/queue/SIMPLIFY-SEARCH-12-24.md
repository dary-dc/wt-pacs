state: done
started: 2026-12-24 02:19 UTC
heartbeat: 2026-12-24 02:31 UTC
by: ctmAY5JT
outputs: claude/simplify-search-1224 f065a7d01, draft PR 794 into claude/release-gather-5; fix row CINE-LOG-ON-ASK appended

## Resume

2026-12-24 02:29 UTC: page pushed at 9ce6c36a4 (docs/proposals/next-simplifications.md); next: append CINE-LOG-ON-ASK fix row + review to the queue file, line doc release.md, line-doc size check, draft PR, done
2026-12-24 02:20 UTC: branch claude/simplify-search-1224 at release-gather-5 a4172890d; next: inventory server/common/carrier, client, ingest/deploy/tools from code, then read PR 677 census and PR 688 names, write docs/proposals/simplify-2026-12-24.md
2026-12-24 02:19 UTC: claimed. Next: the brief.

## Result

One page, nothing built: `docs/proposals/next-simplifications.md` on `claude/simplify-search-1224` `f065a7d01`, draft PR 794 into `claude/release-gather-5`. Read from the code at `a4172890d` by three separate readings (server and common; client; ingest, deploy and tools); census PR 677 and names PR 688 read afterwards (§4: little overlap; the census's D2 is a defect this read missed). Nothing run; sizes derived from wc -l and the read.
Ranked by run-time parts first: (1) per-frame lab stamps (`stats()` per frame, ~25 boot stamp sites) out of the product; (2) the cine's per-paint log, unbounded, only on the lab's ask — derived ~6–11 MB an hour at 30 fps, not measured — fix row CINE-LOG-ON-ASK and its review appended; (3) one server for a pair: compose `exact` service and `pair` profile to a lab overlay (dissolves census D1); (4) the carrier and the receiver disagree on the status file's place and words (`committed|refused retry|final` at `<root>/status/` against `stored|refused|quarantined` at `<incoming>/status/`) — read, a test that would fail today designed; (5) TLS files read once, one bind fallback, the unread banner line out. Everything else found is cited to its decision or work: WASM client and `--raw-quic` decided keep; congestion controllers wait on the phone run; startOnNeed/readMin/shared pixels the owner's open trade-offs; deploy-from-zero holds the stale deploy files; the list's dav1d warm-up kept on purpose (PR 649).
Line doc release.md 12 279 bytes, checked on the tree merged onto `claude/release-v0`.
For the owner, in plain words: I read the product from scratch and wrote down what each part is for, then looked for leftovers, doubles, unused settings and records nobody reads. Most of what turned up already has your decision or a piece of work on it. Five things are new and small: the viewer notes a few numbers per frame only the lab reads; during a cine it keeps a growing list of every frame painted (a few MB an hour, worked out, not measured; a fix is queued today); the deployment can still start a second server the first already replaces; the upload service and the receiver write and read the upload's receipt in different files with different words, so they would not understand each other — your pending choice of the receipt's file and words settles it; the server reads its certificate twice. None changes what a reader sees.
Owner decision (already listed, metadata line item 3): the receipt's file and words; the page recommends the carrier's three words (`committed`, `refused retry`, `refused final`) at `<root>/status/`.
