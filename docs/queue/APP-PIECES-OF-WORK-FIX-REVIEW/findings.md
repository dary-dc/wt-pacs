# APP-PIECES-OF-WORK-FIX-REVIEW: findings (2026-12-26)

Blind review of the fix on PR 1005: `claude/app-pieces-of-work` `a3ecdc8fc` and `0daf67277` over `4c7e3ec9c`
(`docs/app/evidence/pieces-of-work.md`, one line of `docs/lines/app.md`). Read only; nothing run but the gate's two repo
steps on a scratch merge. Read against: `client/` at `claude/release-v0` `2c2fc1849` (its tip at this review); B's
trial at `d42b8d2a0` (`lab/app-painter/src/whole.rs`, `lab/viewer-shell/whole/view.js`,
`docs/native/evidence/under-page-whole.md`). Plan: written here at the end, not pushed before the work (a lapse of
the procedure's step 6): each finding's claim against the code at its commit, then the diff for anything else moved.

**Ready to merge: `claude/app-pieces-of-work`, `0daf67277`.** No blocker; M1 is two words, best made before the merge.

## B1 to B3, m1, m2: closed (*read*)

* **B1.** Page → downloader: `View.dial` creates the worker, posts `link {port: port1}`, `startAndDial` posts
  `start {config}` (`want` rides in the config) and `dial {url, certHash}`; `#link` terminates it if the join fails;
  `close()` posts `close` to each downloader and terminates them after `CLOSE_DEADLINE_MS` (`view.js`, `consumer.js`).
  Wake: `watchPage` (`pageshow`, `freeze`, `resume`, visible) → `trigger` → `controller.client?.check()` → `check`
  → the downloader's `watch()`. Every name in the drawing and the rarer-messages line is in `view.js`,
  `view-worker.js` (`INTENTS`, `CALLS`, `reply`, `renderer`, `ended`), `controller.js` (`waiting`), `consumer.js`
  and `downloader.js` (`exact`, `undelivered`, `carrier`, `closed`, `pixel-port` l. 902, `init` with its port l. 874,
  `init-failed` l. 893). A: `app-session.ts`, `View.dial`'s `app` option and `contract/fake-app.ts` are at `863b412e6`
  and absent at `2c2fc1849`, as now written.
* **B2.** `whole/view.js` `play(fps)`: `setInterval` posting `show` at `1000 / fps`; `play`/`pause` never posted.
  The 20 `show` 440 bytes, 20 `shown` 4 180 bytes and iOS 16–18 match `under-page-whole.md` l. 140, 149.
* **B3.** `whole.rs` imports `decode::Decoder`, `paint`, `transport` (`dial_bounded`, `Session`), `verify` only;
  `Held` a slot a slice, no budget; `s.fill(0, n as u32 - 1)` l. 340, or `Ask::View` when shown on demand; one
  `Decoder` a series (a second for the exact series) on a current-thread runtime; no cache; `view.rs` names `sessions`
  at `2c2fc1849`, not at `d42b8d2a0`. §Memory and the *Size* reason now say so.
* **m1.** `telemetry` answered with the error (l. 119); `away` (l. 223) not in `HEARD`. **m2.** both commits named.
* Nothing else moved: the diff touches only §0, A's session row, §B's drawing, table, owners, channels, position,
  memory, kept-in-step and size, the fixtures, the plain-words paragraph and the line doc's one line; the standing-cost
  table is unchanged and still holds (the cine on the page is already "JS + a message"). No row name in `docs/`.
* Scratch merge onto `claude/app-docs-gather` `863b412e6` clean; line docs within 12 288 bytes (`docs/lines/app.md`
  12 277).

## Minors

* **M1. One more unresolved path in the link check** (`scripts/check_links.py`, a gate step). The new cine row
  (l. 161) names `lab/viewer-shell/whole/view.js`, which is not on this branch, without its commit; l. 159 had the same
  from `a7657b40d`. The step is red already on `claude/app-docs-gather` (4 unresolved) and goes to 6 on the merge.
  Fix: "at `d42b8d2a0`" beside each.
* **m1.** §B's app → page lists `withheld` (drawing l. 149, the channel's line l. 190); `whole.rs` at `d42b8d2a0`
  never sends it (its events: `shown`, `progress`, `failed`, `away`, and the replies); the messenger only hears it.
  Carried from before the fix, not in its findings.
* **m2.** The fixtures' "(3 295 lines at `2c2fc1849` as well)" reads as if `863b412e6` had 3 295 too: `client/native/src`
  `*.rs` is 3 330 there and 3 295 at `2c2fc1849` (*counted*, `wc -l`); "about 3 300" holds at both.
* **m3.** The five channels omit the downloader → page messages the lab's `watch` hears (`#link`, lab only); the
  downloader's `toConsumer` also falls back to the page before `link` (never in practice, `link` is posted first).

Gate not run in full (docs only); its two repo steps run on the scratch merge as above; CI did not run.
