# CACHE-WRITE-NO-COPY-FIX-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`), 2026-12-22 21:40 UTC, by a session that wrote none of the
work. Read: `claude/cache-write-no-copy` and `claude/release-cache-write-no-copy`, both at `1d66170e1` (PR 638, draft,
into `claude/release-v0`); the fix's parent `196204a61`; the first review's findings.

* **B1 closed.** `docs/lines/client.md` is 12 287 bytes on `1d66170e1` (`wc -c`; 12 527 on `196204a61`), within the
  gate's 12 288.
* **CI's gate green on the tip.** Run 51168093022 (push, `claude/release-cache-write-no-copy`, head `1d66170e1`): job
  `gate` success, every step past the line-doc check ran, including `scripts/gate.sh` and "No skip but those the runner
  cannot open"; the one skipped step is the AV1 data fetch behind a cache hit. Job `deploy` success.
* **Nothing else changed.** `git diff 196204a61 1d66170e1` touches `docs/lines/client.md` only. Against the parent
  `55da266aa` (an ancestor of `claude/release-v0`): `cache.js`, `cache.test.mjs`, `docs/lines/client.md`, as the first
  review read them. `git merge-tree` against `claude/release-v0` at `524e57ed0`: no conflict.
* **Rerun here (behaviour):** `node client/transport/cache.test.mjs` on `1d66170e1`: ok. Mutants redone: the parent's
  `store` fails "the caller's bytes are written as they are, not copied"; the digest's write dropped fails 6 tests.
  The local `scripts/gate.sh` was not run: this container lacks the transport WASM build (as the fix row found); CI's
  run is the gate.

## Minor (no fix row)

* **m1.** The new in-flight line drops the pointer to the measurement
  (`claude/work-ledger:docs/queue/CACHE-WRITE-NO-COPY/page.md`); PR 638's body still carries it. A line doc holds
  pointers (CLAUDE.md §Docs), so the coordinator may restore it when the file has room; not a blocker.

## Verdict

No blocker. Ready to merge: `claude/cache-write-no-copy`, `1d66170e1` (into `claude/release-v0`, by the coordinator at
the owner's word, §Merges of `queue-network-change-2026-12-20.md`). The trade the measurement reports (the JavaScript
copy gone, about 12 % more downloader CPU on the test container) stays the owner's decision.
