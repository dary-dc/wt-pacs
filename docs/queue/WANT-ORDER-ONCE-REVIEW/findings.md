# WANT-ORDER-ONCE-REVIEW: findings

Blind review (session jPS33aWA; WANT-ORDER-ONCE was qJdYoTPF) of `claude/want-order-once` `ace786db8`, draft PR 640 into
`claude/release-v0`, against the row's brief and plan and `docs/queue-measure-2026-12-22.md` §Reviews. 2026-12-22.

**Verdict: no blocker. Ready to merge: `claude/want-order-once`, `ace786db8`.** Not merged (§Merges).

## Scope

Three files against the base `55da266aa`: `client/view/controller.js` (+13 −2), `client/view/controller.test.mjs` (+68),
`docs/lines/client.md`. All inside the brief. `claude/release-v0` (`524e57ed0`) has not touched `client/` since the base;
the merge is conflict-free (`git merge-tree`), and the controller and window tests pass on the merged tree.

## The code (read)

* `want()` now keeps `#fill`, its decoded part; `#have` and `#fillSize` read it through `#filling()`, which runs `want()`
  only before the first want. Every place the order can change (`show`, the exact slice failed, the lost frame's rewant,
  `view-worker.js`'s dial) goes through `want()`, so `#fill` is refreshed with it.
* The one input of the order that the parent's per-frame `want()` did move is `#heldGroups` (read by `wantOrder` after a
  one-step turn). Theory, from `wantOrder` and `decodedCount`: the decode part's set of groups is a fixed point after one
  recompute in both branches (`toward` 0: a held group only gains rank; `toward` ±1: the held groups come first, sorted), so
  the parent's repeated recomputes held the same set as the change's single one; only the order inside the decode part could
  differ, and `#have`/`#fillSize` use it as a set and a count. The scripted-session test pins this for one turn, g 1 and 4.
* The level series: the parent's `#have` counted the whole order under a keep part, the change the decoded part. Unreachable:
  `client/viewer/viewer.js:322` refuses a keep part under delivery level (read).
* `decodeFirst` is read outside the controller only right after `want()` (`view-worker.js:81`), so the parent's per-frame
  update of it in a level series changed nothing read.
* Simpler form looked for: none found. `#filling()`'s lazy first want keeps the parent's behaviour before any want.
  Comment budget ok.

## Claims rerun (measured, this container, Node 22.24)

* `client/view/controller.test.mjs` on `ace786db8`: 81/81. On the parent's `controller.js` with the new tests: 80/81, only
  "frames landing compute no want order" fails; the scripted-session test passes there (its golden values are the parent's).
* Mutants of the change, each killed: `#fill` kept from the first want (3 tests fail); `#fill` the whole order (keep-ahead
  test); `#have` checking `i` not its whole (2 level tests); `#filling()` recomputing every call (the sort test); `#fill`
  one short (4); `#have` counting the fill's length (4).
* Every client node test the gate lists passes but the three that need the built TS client (absent here).
* The run's figures, recomputed from `docs/queue/WANT-ORDER-ONCE/rows-*.jsonl` with `pairs.py` and `table.py` at `8a5abc31b`:
  every median and range of the page's table matches; least parent round 3 774 busy samples, most change round 1 648;
  −63.0 % cold, −63.4 % reopen. The page `be7122044` (16:40:24 UTC) is older than the run (16:51) and its rows (`30ad6aa0f`);
  its later edit only filled §Results. The claim stays inside the fixture the page names.

## Not run

`scripts/gate.sh --brief` stops at its prerequisites (WASM client unbuilt; `gate.log` here). No CI ran on the branch; the
merge's push to `claude/release-v0` runs it.

## Minors, no action

* n1: 32 `wantOrder` calls a visit against WASTE-CLIENT's floor of shows + 2 (33): one fewer, not traced. Below the floor,
  not above it; nothing hangs on it.
* n2: the turn equivalence above is theory plus one scripted turn; a second turn in a row is not in the test. The argument
  covers it.
