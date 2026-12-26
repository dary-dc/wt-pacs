# UNDER-PAGE-WHOLE-FIX-3-REVIEW: findings (2026-12-26)

Blind (this session wrote none of the work). Reviewed: `claude/under-page-whole-fix-3` `797112c8f` (draft PR 981) against
its fork point `313cd92b1` on `claude/under-page-whole-dial-aside`; the code measured, `9049a1025`, is the tip's in `lab/`.
Brief: as §Reviews; rerun the mutants; check every dial of `serve` reaches the loop's head again after its first asks fail.

## What was checked

* **The protocol before the run.** `9049a1025` (the code and the protocol) committed 09:54:18 UTC, the workflow
  `1ef30245d` 09:54:24, CI 51931034432 created 09:54:29 at `1ef30245d`. The protocol's text is unchanged at the tip; only
  the results were added under it. Met.
* **The numbers recomputed** (*measured*): the run's artifact (`under-page-whole-fix-3-android`) downloaded; its
  `rows.jsonl` is byte-identical to the committed one, and `verdict.py` over it gives a `verdict.json` equal to the
  committed one: `whole`, `on-demand`, `exact-down` 3 of 3; `change` 2 of 3 (round 2 `change.inFill` false); `ended`
  failed 3 of 3 (`serverEnd`; rounds 2 and 3 also `before.step`, as at `bacb00c37` round 2 and `88fe143dc` rounds 2–3);
  `opaque`, `drop`, `unwired`, `dial-awaited` killed; `dead-ask` survived. As the page's table says.
* **Every dial of `serve` back at the loop's head after its first asks fail** (*theory*, from the code at `797112c8f`,
  `whole.rs` 319–365). Two dials, each a `select!` branch whose `opened` block is the dial (`dialled??`) and its first
  writes (`fill` or `ask_all`), with one `Err` arm:
  - the view: `vs` stays `None`, `view_dial` was taken, `view_wait` becomes 1 s; at the head `owed()` (a fill: a frame
    missing, nothing landed since) or `pending` (on demand: the asks are not removed on failure) is still true, so
    `dial_aside(…, 1 s)` starts at once. A network change aborts that wait and sets it to zero. Met.
  - the exact series: `es` stays `None`, `exact_pending` is drained into `failed`; at the head nothing is pending, so no
    dial until the page asks a lossless frame again, which dials with no wait. It reaches the head; it dials again only
    on the next ask, as a failed dial does — the brief's option (1). Met.
  No `?` leaves the loop from either branch; the `JoinError` of an aborted dial is never polled (the abort takes the
  handle). The second `match` of each branch is gone; `dial_aside`'s pause moved before the dial (`wait`).
* **Nothing outside the brief.** The diff is `serve` and `dial_aside` in `whole.rs`, one context line of
  `dial-awaited.patch`, one new workflow, the evidence's new section and m1's corrections, a design line, the line doc.
  Option (1), the simplest, is the form built; no flag.
* **Builds** (this container): `cargo check` in `lab/app-painter` stops at its build script's prerequisite (no `libdecode.so`, built by `ingest/tools.sh`; nothing installed here), so it is built only by the CI run below, which compiled it for Android; `scripts/comment_budget.sh` ok. CI's gate
  did not run (the PR is not into `claude/release-v0`).
* **A trial merge** onto `claude/under-page-whole-dial-aside` `4c51f7292` (its tip, after the fork): `whole.rs` and both
  patches merge clean (the merged `whole.rs` is this branch's; both patches `git apply --check`); `docs/lines/native.md`,
  `docs/native/design.md` and `docs/native/evidence/under-page-whole.md` conflict (docs only, for whoever merges).
* **The code-level test** the brief asked for if stageable: not written, agreeing with the row's reason (*theory*):
  `connect` ends at the handshake and a local `open_bi`, and the first `write_all` lands in quinn's send buffer unless
  the peer's close has already arrived, so "closed before its first write" is a race on any server, not a state a test
  can set without a seam in `serve`.

RERUN

## Finding (not a blocker of this change; its fix row appended)

**F1. A server that accepts and then closes is still dialled in a spin, view and exact series both** (*theory*, from the
code; not run). The new comment (`whole.rs` 321) and the evidence's *Decision* say the 1 s wait keeps "a server that
accepts and closes" from being dialled in a loop. It does so only when the close arrives before the first write. By the
row's own reading the common case is the other: the first writes are buffered and succeed, so the `Ok` arm sets
`vs = Some(s)` and `view_wait = 0`; the close then arrives as the session's end (`None` or `Some(Err)` from `next()`),
`vs` goes `None`, and the head dials again with no wait while frames are owed — at handshake rate, for as long as the
fill is owed. The exact series the same: `es = None` with `exact_pending` not empty dials again at once. Such a server is
the product's own: `server/src/transport/server.rs` 348–353 and 393–399 accept the connection and close it with a refusal
when the series is not found (or, under `--root`, a raw session names none). Pre-existing (`313cd92b1` and `88fe143dc`
redial an ended session at once the same way); outside B1, so not this row's blocker. A reader pays it as handshakes
(battery, the server's CPU) and a status that never settles; the fix rows below.

## Minors (for the gathering row)

* m1. `(vs, view_wait) = match … Err(e) => (None, (note(…), Duration::from_secs(1)).1)`: the tuple-index trick hides
  a side effect in an expression; a block (`{ note(…); (None, Duration::from_secs(1)) }`) says it plainly. The file's
  older `(vs = None, note(…)).1` arms are the same style.
* m2. The rerun of this review ran this branch's tip, so `exact-down` is the older visit (DIAL-ASIDE-FIX-2 made it land
  a view frame during the exact dial at `e250c7723`); on the merged tree `dial-awaited` meets the stronger check.
