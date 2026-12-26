# APP-PIECES-OF-WORK-REVIEW: findings (2026-12-26)

Blind review of PR 1005, `claude/app-pieces-of-work` 4c7e3ec9c on `claude/app-docs-gather` 863b412e6:
`docs/app/evidence/pieces-of-work.md` and the corrected table in `features-native-routes.md`. Read only; nothing run.
Read against: `client/` at `claude/release-v0` `2c2fc1849` (the brief's tip); B's trial at `d42b8d2a0`
(`lab/app-painter/src/whole.rs`, `lab/viewer-shell/whole/view.js`, `docs/native/evidence/under-page-whole.md`);
`client/native/src` at both. The page read the client at 863b412e6, which is not an ancestor of the release's tip and
differs from it in 51 files of `client/` (`git diff --stat 863b412e6 2c2fc1849 -- client/`).

Not ready to merge: three blockers, one fix row and its review appended (APP-PIECES-OF-WORK-FIX, -FIX-REVIEW).

## Blockers

**B1. §0 misses channels of today's page** (*read*, at 2c2fc1849). The drawing puts the downloader under the view
worker and lists only view worker ↔ downloader traffic. In the code:
* the **page's main thread starts and dials the downloader**: `view/view.js` `View.dial` creates the worker, posts
  `link {port}` (a `MessageChannel`, one end transferred), then `start {config, want: firstWant}` and
  `dial {url, certHash}` (`transport/consumer.js` `startAndDial`), and terminates it if the join fails; the view worker
  receives the other port in the `connect` call (`View.join`). Page ↔ downloader is a channel of its own, and the
  page owns the dial (`docs/client/evidence/frame-store-owner.md` §3, cited at the code).
* **sleep and wake**: `watchPage` (`consumer.js`) turns `pageshow`, `freeze`, `resume` and `visibilitychange` into
  `trigger` to the view worker, which sends `check` to the downloader. §0's *Restart, sleep, kill* omits it; it is the
  path A's relay and B's `set_active` stand in for.
* page → view worker also carries `start` (the `OffscreenCanvas` transferred), `close`, and calls answered by `reply`
  (`connect`, `exactOnView`, `repaint`, `ledger`, `telemetry`, `strip`, `cine`, `check`); back: `renderer`, `waiting`,
  `ended` besides the four listed.
* view worker ↔ downloader also carries `exact`, `check`, `telemetry`, `undelivered`, `close` one way and `frame`,
  `carrier`, `closed`, `telemetry`, `pixel-port` the other; each decoder's pixels reach the view worker over its own
  port (`pixel-port`, `downloader.js` l. 902), which the drawing's long arrow shows but no message names. Decoders also
  send `init-failed`.
* A: "`app-session.ts`, already in `client/transport/ts`" holds at 863b412e6 only; at the release's tip the file, the
  `app` option of `View.dial` and `contract/fake-app.ts` are absent. In A the page's link session is **new** to the
  release, not kept.

**B2. B's cine is placed in the Rust; the trial runs it on the page's main thread** (*read*, d42b8d2a0). §B's table
has "controller (position, want, cine) replaced by `whole.rs`". `lab/viewer-shell/whole/view.js` `play(fps)` is a
`setInterval` on the page that posts one `show` a period across the bridge ("Cine on the page's clock, one show a
period"; `under-page-whole.md` l. 90: "cine ≥ 10 shows, each painted"). So in B the cine leaves the view worker's own
timer for the page's main thread, and the page → app channel carries one `show` per cine frame; neither is in the page's
pieces or its channel rates.

**B3. B's store, cache, plan and sessions are not those the trial used** (*read*, d42b8d2a0). The table says the frame
store is replaced by `client/native` `Store` (byte budget), the cache by `cache.rs`, the downloader by `view.rs`
`sessions`, the plan by `client/native`'s plan, and §Memory names `Store::new(budget)` as where the memory signal is
obeyed. `whole.rs` imports only `decode::Decoder`, `paint`, `transport` (`dial_bounded`, `Session`) and `verify`; its
frames are `Held { view: Vec<Option<Vec<u8>>> }`, a slot for every slice with no budget; it fills `0..n-1` in order
(`s.fill(0, n - 1)`) or asks each slice when shown; one `Decoder`, not threads; no cache. `view.rs` has no `sessions`
at d42b8d2a0 (it does at 2c2fc1849). In B these pieces are **new to join** to the app's view, not replaced, and the
memory section's place to obey the signal does not exist in the trial. The *Size: large* verdict may stand; its reason
and the table must say this.

## Minors

* **m1.** §B's page → app list omits `telemetry` (sent, answered with an error) and app → page omits `away`
  (`whole.rs` l. 223), which the messenger does not hear (`HEARD`).
* **m2.** Fixtures name the client at `863b412e6`; the brief's tip is `claude/release-v0`. State both where they differ.

## Checked and standing

* PR 997's minors m1 to m5 closed at 9ae207fe1 (each line read against its finding).
* The `features-native-routes.md` correction says what B's count includes and excludes; it matches `client/native`'s
  3 295 lines at 2c2fc1849 (*counted*, `wc -l`).
* §0's state owners hold at 2c2fc1849; the paint module is in the view worker (the painter on its own thread is in `lab/`).
* B's messages, counts and bytes quoted from `under-page-whole.md` match its §Results table.
* A scratch merge into `claude/app-docs-gather` is clean (40ddc1d1b, not pushed); `docs/lines/app.md` is 12 288 bytes,
  at the gate's limit, not over. Gate not run (docs only); CI did not run.
