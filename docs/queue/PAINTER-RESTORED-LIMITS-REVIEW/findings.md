# PAINTER-RESTORED-LIMITS-REVIEW: findings (2026-12-24)

Reviewed: `claude/painter-restored-limits` 0b9e372e2 (PR 800, into `claude/release-v0`), against `claude/painter-start-lost` 7145610c8 and the brief's plan (1). Blind: this session wrote neither the row nor PAINTER-START-LOST.

## Checked (behaviour, Node 22.24 stubs, no GPU)

* The diff is plan (1) as written: the limits line and its comment move from `start` into `prepare()`, which `start` (after its lost-context check) and the `webglcontextrestored` listener both run; nothing added. Only `paint-worker.js`, its test and `docs/lines/client.md` change.
* `node client/paint/paint-worker.test.mjs` on 0b9e372e2: "paint-worker: 3 passed".
* Mutants, each restored after:
  * M0, the brief's (base `paint-worker.js`, limits read in `start`): fails, "a 2 × 2 frame is over this GPU's largest texture, 0 pixels a side" (M1's message).
  * M1, no `prepare()` in the restore listener: fails.
  * M2, `lost` not cleared at the restore: fails.
  * M3, no limits read in `prepare()` (`largest = largest`): fails.
  * M4, `Math.min(` turned into `Math.max(0,`: survives (minor m1).
* Simpler form: none seen; the restore listener already runs `prepare()`, so reading there is the one-place form (plan (2) not needed).
* Merged `--no-ff` onto `claude/release-v0` 8d8f81d40 in a scratch tree (61a80ea81): no conflict; it carries #797 (7145610c8, its review's verdict "ready to merge"). There: the paint and view tests green (paint-worker 3, voi 15/15, view 17/17, view worker 4/4, controller 82/82, clock 3/3, presets 5 pass, depth-cut, window); `scripts/comment_budget.sh` ok; every line doc within 12 288 bytes. The gate stops at its prerequisites in this container (`client/transport/wasm/pkg` absent, nothing installed): `gate.log`. CI's gate: 0b9e372e2 pushed to `claude/release-painter-restored-limits`, run 51499376936 (§Merges): every job green (parts, deploy, gate product, lab, native), 04:03 UTC.

ready to merge: claude/painter-restored-limits, 0b9e372e2
* Author and committer `dary-dc` on both commits; no trailer.

## Minors (no fix row)

* m1. No test bounds the side by the smaller of the texture and viewport limits (M4 survives); pre-existing, outside this brief.
* m2. `docs/lines/client.md` drops "review owed" from #797 while PAINTER-START-LOST-REVIEW was still `started` (its verdict was already "ready to merge"). Wording only.

## Not checked

Whether a real browser (Safari included) restores a context lost before its first paint: no GPU or browser here.
