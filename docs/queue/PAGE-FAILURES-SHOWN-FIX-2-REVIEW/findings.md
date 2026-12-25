# PAGE-FAILURES-SHOWN-FIX-2-REVIEW: findings

Blind review of PR 903, `claude/page-failures-shown-fix` 24f4441d7 (the reviewer wrote none of it), against
PAGE-FAILURES-SHOWN-FIX-2's brief. `claude/release-v0` is at f238db911, the release side of the head's merge.

**B1 closed (read).** 93d1a4300 names `b32070028` beside `docs/what-the-tests-reach.md` and `d6a5fda56` beside
`lab/coverage/browser-coverage.cjs`; `git cat-file -e` finds each file at its commit. CI's gate on the head, run
51846252558 (pull_request): `gate (product)`, `gate (lab)`, `deploy`, `parts`, `gate-passed` all success. The product
log reads `checked 577 files, 5638 links, 7080 backticked paths (450 named beside their commit or removal); 0
unresolved`, `GATE OK in 778 s, parts product`, its one skip the allowed viewer cross-codec arm; no `SKIPPED: the
cache's tests` line, so the six fixed worlds ran there.

**M1 closed (measured).** 5ecead08a adds `answerAll(d)` (answer what a decoder holds until nothing is held) and calls
it at the end of the six worlds on their new decoder; no clock changed. Redone: 20 pairs, head 24f4441d7 and head with
5ecead08a reverted, interleaved in a seeded order (`RANDOM=903`) under 8 busy loops on the 4 cores
(`runs.sh`, raw rows `downloader-loaded-interleaved.csv`). Head: 20 of 20 pass, 13.6–14.4 s. Reverted: 20 of 20 fail,
each with 3 lines `decoder 1 answered nothing in 10000 ms (lost 2 times)`, 13.6–14.3 s. Fixtures: one 4-core cloud
container, node 22.24.0, the fetched xxh3 present (the cache's worlds run); times are this container's, between arms
only. The simpler form looked for: one helper and six calls is the least that removes the owed frames; a teardown hook
would hide which world owes.

**m1 closed (measured).** The new controller test passes on the head; with `#progress`'s
`|| this.store.withheld.has(this.#whole(i))` removed, it alone fails (`FAIL a level series' refused whole ends the fill
as failed`, 84/85).

**Nothing else changed (read).** The four commits after 44df77d45 touch the evidence page, the two test files and the
client line doc only. The release merge's one conflict, `docs/lines/client.md`, keeps both sides' entries (the PR's
line shortened, "2 owed" dropped); the file is 12 288 bytes and CI's line-doc step passed.

**Minor (doc wording, no fix row).** m2: the evidence says the test before the fix passes under 8 loops on 4 cores and
the fix shows only on one core; here it fails 20 of 20 under that load. Host-dependent, so the sentence holds for the
fixer's container only and wants that scope.

Ready to merge: `claude/page-failures-shown-fix`, 24f4441d7.
