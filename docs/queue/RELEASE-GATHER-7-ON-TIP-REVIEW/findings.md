# RELEASE-GATHER-7-ON-TIP-REVIEW: findings (2026-12-25)

Blind review of `claude/release-gather-7` at `d6cd8154b` (merge `661fb8bd0` of `claude/release-v0` `851d5130c` into `ddef6b8b5`; fix `271730d14`; line doc). Merge base `2b7610d05`.

## What was checked

* **The resolutions against both parents, line by line.** `git merge-tree --write-tree ddef6b8b5 851d5130c` gives `0f4a892d8` with the same six conflicts the brief names; `git diff 0f4a892d8 661fb8bd0` touches only those six and `client/view/view-worker.test.mjs`, nothing else (measured, git).
  * `view-worker.js`: equals the release's file plus 798's `onEnded: (e) => emit("ended", e)`; `connectExact`, `exactClient` gone as 861 meant, no caller left in `client/` (`git grep`).
  * `downloader.test.mjs`: both sides' tests kept; the closing line is the union of both sides' claims less 805's removal of "the start's stamps on the first frame" (set compare of the three lines).
  * `view-worker.test.mjs`: 798's one-break claim restated on 861's one session (`exactOnView`).
  * `docs/transport/design.md`: 869's sentence and 843's scope both present. Line docs: the gather's removals of finished rows (its `9da6e2255`) kept, the release's #869 and #873 added.
* **Tests, this container** (Linux x86-64, Node 22.24.0, cargo 1.100.1; a cloud container, behaviour only): downloader, consumer, view-worker, view, controller, pair, dial-link green; `cargo test -p series-server --features lab-frame-cache exact_file` 5 of 5.
* **Mutants redone, each red:** `onEnded` dropped; emitted twice (view-worker 6/7). `keepExact` returns `url`; the first dial's `wsUrl: cfg.wsUrl` (861's). A decode's stamps carrying `mediaReads`; carrying `boot` (805's). The server's exact read never taken (`pipeline.rs:156` `filter(|_| false)`): 4 of 5 exact-file tests fail, as `271730d14` says.
* **Simpler form:** none; the resolutions are the smallest union.
* **Line docs** on the tip (which holds the release's tip): client 12 218, release 12 287, transport 12 135 bytes, within 12 288.

## CI

PR 854 run 51802703472 on `d6cd8154b`: lab, native, deploy, parts green; `gate (product)` red on `downloader.test.mjs` `bothDownRemembersNothing` ("decoder 1 answered nothing in 10000 ms"), so `gate-passed` red. The test is on both parents and the base; `271730d14`, the same code, was green (run 51800546157). BOTH-DOWN-FLAKE owns it.

*Measured here:* `downloader.test.mjs` 30 runs each, tip and release interleaved (seeded order, `downloader-loop.sh`, rows `downloader-loop.txt`): release 0 of 30 red, tip 1 of 30, a **different test** with the same cause: "the ask fails as lost after six re-dials (… decoder 1 answered nothing in 10000 ms (lost 2 times))". 1 of 30 against 0 of 30 does not tell the two apart. Added to BOTH-DOWN-FLAKE's brief.

## Minors (no fix row; for the closing gather of minors)

* m1 `docs/lines/release.md` says "On the release's `851d5130c` (#873) 12-25, CI green" at `d6cd8154b`, whose run is red (green was `271730d14`'s).
* m2 `docs/lines/release.md` #873's row: "in this branch …; #854 merges it": #873 is already in the release; #854 carries it.
* m3 `docs/client/evidence/breaks-by-cause.md` §7 asks about a pair's two sessions; since 861 there is one; a dated line saying so is owed.
* m4 (on the release before this merge) `docs/design/api-v0.md` and `docs/design/client.md` still name `connectExact` as today's call.

ready to merge: claude/release-gather-7, d6cd8154b (gate green owed on it: the failed `gate (product)` job re-run, or BOTH-DOWN-FLAKE's fix first)
