# docs/lines/{release,codecs}.md: the map of entries the release added since `71550b59b`

`claude/release-v0` `e77ad7165` merged into `claude/line-docs-release` at `d9b6adf58` (PR 539), in
`LINE-DOCS-RELEASE/map.md`'s manner: one line per entry the release added to the two files since `71550b59b`, "kept"
(where, and in what form), or "done at <commit or PR>" (left to git, `git show e77ad7165:docs/lines/<file>.md`). PR
states by `gh api` 2026-12-16 about 17:05 UTC.

## docs/lines/release.md

* l.3's "Last verified" line, IDLE-WORKER-FIX (12-16): done at PR 546 (merged `9eaecd509`); its open half (a page that
  dials only from the list keeps its downloader) kept in §V0's *Open, and whose*.
* l.3, DEMO-LICENCES, -FIX, -FIX-2 (12-16): done at PR 542 (merged `80c6114db`); kept as §V0's 12-16 table row (the
  credit, [`docs/studies.md`](../../studies.md)).
* l.3, DEPLOY-CMD (12-16): done at PR 556 (merged `1e0d613e0`); `deploy/deploy.sh <commit>` kept in §V0's 12-16 row,
  "shown only with stubs" as "stubs only". Its detail (the five checks, rollback, `host-setup.sh`'s steps) is in
  `deploy/README.md` and `docs/queue/DEPLOY-CMD.md`.
* l.3, USAGE-MERGES (12-16): PR 553 done (merged `5ae88bcec`); its open part (PRs 539, 550, 540 wait on this row and
  USAGE-MERGES-2) is the queue's, not the line's.
* §V0 table, the front door's 256 and 16 (was 1024 and 64): kept verbatim (auto-merged).
* §V0 table, the `linux/arm64` images, the joined tag after the ARM64 tests (ARM-IMAGE, DEPLOY-CMD-FIX): kept, merged
  into the 12-16 row with DEPLOY-CMD and the credit; its run numbers replaced by the PRs (555, 557), the runs in their
  status files.
* §V0 *Open, and whose*, IDLE-WORKER-FIX's clause: kept, shortened to "the early dial's closed, PR 546".
* §V0 "Data usage presets, no element": kept, shortened (the names' history, "was window", "was read-ahead", left to PR
  547 and [`client.md`](../../lines/client.md)).
* §V0 "Admission at a quarter and a CPU limit" and SERVER-LIMITS-FIX: kept, shortened; "under review" corrected to
  merged (PRs 545, 549). The Chromium 141 cause left to [`admission`](../../transport/evidence/admission.md) §2026-12-16.
* §V0 "The gate without a docker daemon" (GATE-NO-DAEMON): done at PR 553 (merged `5ae88bcec`); removed, its record
  `docs/queue/GATE-NO-DAEMON.md`.
* §In flight, "Ranked streams under `bbr`, not re-measured" (PR 539's own, not the release's): removed as the second
  copy of §V0's "Not re-measured under `bbr`" sentence, for the 12 288-byte bound.

## docs/lines/codecs.md

* §In flight, "Element playback, shelved" (the release's form, 12-15): kept in place of PR 539's "shelved from the
  release" entry, which named `lab/element/paths/README.md` (removed by PR 536) and PR 536 as owed; PR 536 now named
  merged (`3dc0bc3c3`), PR 526 still an open draft (`gh api`).
* The release's other §In flight entries (hardware table, noise, one optimal-quality rule, HTJ2K A1's older form, the
  transport, the audits, the noise rule at ingest, the 8-bit cut's older form): unchanged on the release since
  `71550b59b`, so they stay as `LINE-DOCS-RELEASE/map.md` placed them.
