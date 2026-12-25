# REPORT-ASKS-AGAIN-REVIEW: findings (2026-12-25)

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read: PR 798 on
`claude/visit-records-switches` at `59ecae3d8`, the row's three commits: `560854414` (`claude/release-v0` merged in), `7b2d5e46a`
(new words, new key, receiver's schema, ADR decision), `59ecae3d8` (line doc). Against REPORT-ASKS-AGAIN's brief, items (1) to (4).

**Verdict: no blocker. Ready to merge: `claude/visit-records-switches`, `59ecae3d8`.**

## The brief, item by item

1. **The words.** `client/viewer/index.html` shows the question that the worker's Result quotes, word for word. It names "when the
   connection broke or changed and whether it was Wi-Fi, mobile or another kind". The worker added "or another kind" to the brief's
   wording, and the code supports it: `linkTypeOf` records nine Network Information types, `other` among them. The ADR §8 quotes the
   same words.
2. **The new key.** `telemetry.js` `choice` reads `wt-pacs.telemetry-breaks` first. A *keep* under either earlier key
   (`wt-pacs.telemetry-steps`, `wt-pacs.telemetry`) reads as false. Anything else, an earlier *send* included, reads as null.
   `viewer.js` `askOnce` shows the question on null, and `visit.sending` starts false, so nothing is sent before an answer
   (read from the code). `choose` writes only the new key, so a new answer outranks an earlier no. `check.mjs`,
   `viewer_cells.py` and its test moved to the new key, and no other old-key writer is left (`git grep`).
3. **The receiver.** `server/src/transport/reports.rs` `wanted` keeps schema 1 to 6 from a visit that is not automated. Its test
   keeps `6` from a team visit and refuses `7` and `6` from an automated visit.
4. **The ADR.** The open line in the table became the dated decision in §7 (the owner, 2026-12-24). `breaks-by-cause.md` says
   the same. No stale "not asked again" is left in `docs/`.

## Claims rerun (measured, this cloud container, 2026-12-25)

* `node --test client/viewer/telemetry.test.mjs`: 19 pass, 0 fail.
* Mutants of `choice`, each killed: the old key kept (1 fail); the steps' key dropped from the earlier keys (1); an earlier yes
  honoured (2); no answer read as no (3); an earlier no ranked above a new answer (1). These are the worker's four mutants plus a fifth.
* `cargo test reports`: 11 pass. Mutants of `wanted`, each killed: the bound at 5, the bound at 7, the check for automated visits
  removed (1 fail each).
* The merge `560854414`, read with `git show --remerge-diff`, had 11 conflicted files. The resolutions keep #795's side, with
  three exceptions that are 798's own: `breaksOf`/`linkTypeOf` in the import, `SCHEMA = 6`, and the receiver's bound at 6.
  `offered` and the nginx and dev-host receivers are gone, as #795 removed them. No change was found that belongs to neither side.
* CI: no run exists at `59ecae3d8` (REST, `head_sha`). Run 51704977780 on PR 854 (`claude/release-gather-7`, `7a6c9b467`,
  which contains `59ecae3d8`) succeeded on every job: parts, deploy, gate (lab), gate (product), gate (native), gate-passed.
  That run gates the combined tree, not this branch alone. The whole local gate was not run here: its decoder and browser
  steps need tools this container lacks, and installing them is not allowed.

## Minors (none blocks)

* **m1. Merging onto today's `claude/release-v0` (`2b7610d05`, 24 commits past the merge) conflicts in two files.** The first
  is `client/transport/downloader.test.mjs`, where only the summary line conflicts: join both lists. The second is
  `docs/lines/client.md`. In the scratch merge, with release-v0's side of the conflicting rows kept, the line doc comes to
  **12 305 bytes**, 17 bytes over the gate's limit of 12 288. The automatic merge also takes 798's earlier trim, which drops
  release-v0's "12-22: the reviewed fixes" line. Whoever merges must trim the line doc and choose between the two texts on
  purpose. PR 854 already carries 798, and its gate is green.
* **m2. A test fails now and then, and it fails on `claude/release-v0` as well.** Measured in this container on 2026-12-25. In
  `client/transport/downloader.test.mjs`, the case *sessions dying before a frame still spend the budget* failed 2 of 20 times on
  `59ecae3d8`, 1 of 27 times on the scratch merge, and **2 of 30 times on `claude/release-v0` `2b7610d05`**, which does not
  contain 798. Its message: `FAIL the ask fails as lost after six re-dials (4 dials, decoder 1 answered nothing in 10000 ms (lost
  2 times))` (also with 6 dials). The test gives the failure 50 × 10 ms to arrive, so it depends on timing. Because the failure
  is on release-v0 without this row's commits, it is not 798's. It costs a gate rerun, not a reader, the server or the network,
  so this review appends no fix row. The case is named for whoever next owns the downloader's tests.
* **m3. An older stale line in the ADR.** ADR §8 still says a host "answers `GET /visit-report` with 204". The same text is on
  `claude/release-v0`, and the row did not touch it. It is noted here and outside this row's brief.

Simpler form looked for: `choice` is one expression over a list of earlier keys, and nothing simpler gives all three cases.
Nothing outside the brief changed in `7b2d5e46a` or `59ecae3d8`.

Fixtures and limits: Node's unit tests with an in-memory `localStorage`, and cargo's unit tests. No browser, phone or server
was run. CI's gate covers only the combined tree of PR 854.
