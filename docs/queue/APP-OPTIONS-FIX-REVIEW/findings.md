# APP-OPTIONS-FIX-REVIEW: findings

Blind review of APP-OPTIONS-FIX: `claude/app-options` from `b819f90fe` to `4edf54562` (draft PR 707), read against
`docs/queue/APP-OPTIONS-REVIEW/findings.md`, the row's brief, `CLAUDE.md` and the queue's standing rules, 2026-12-23.
This session wrote none of the work. Nothing was built or run. Not merged (the row says so).

**Verdict: no blocker. Ready to merge: `claude/app-options`, `4edf54562`.** Six minors follow. By §Rules of this file,
one row gathers them, and none gets a fix row of its own.

## Closed as the findings ask (checked)

* **B1**: §1 row 1 and README choice 1 now give the 1.6–2.7 s as a lab page's worst case and a stand-in, and say the
  shipped viewer's wait is not measured.
* **B2**:
  * 4.1 f is added, with its §5 column and its place in trial 1.
  * The TWA is carried in §2.2 as 4.1 f's Android host. Trial 1 says why it is not run.
  * O51 was re-fetched: the interface is `Exposed=(Window,Worker), SecureContext`, with `RuntimeEnabled` only on members.
  * O52, O52b and O52c were re-fetched: `WebTransportEnabled` has `WebKit: WebKit::defaultWebTransportEnabled()`. That
    returns `true` under `HAVE(WEBTRANSPORT_WITHOUT_SOFT_LINKING)` (iOS min ≥ 270000). Under `HAVE(WEBTRANSPORT)`
    (≥ 260000) it is true only if the Network functions load.
  * So the fix's correction of the finding's "iOS ≥ 26" holds.
* **B3**:
  * O53 matched verbatim, and the guide's text has no "preview" or "experimental".
  * `client/native` was recounted at `67bb35c3d`: `src/` up to each `mod tests` is **2 348** lines, as the page says.
  * Every §5 column now has its "judged for" and its trial. Trial 7 is winit on the emulator and the simulator across
    the change.
* **B4**:
  * The recount was recomputed: 661 (controller 661 with store) + 1 424 (963 + 267 + 194) + 399 (119 + 280) = 2 484.
  * Every line reference was read at its line: downloader `:26`, `:329`, `:389`, `:643`, `:762`, `:822`, `:834`,
    `:915`–`916`; controller `:505`; view `:5`, `:25`; view-worker `:55`.
  * Trial 2 now says where the bytes go, and falls back to the byte path in Rust.
  * O57's two quotes match: one is under "Excluded From Support", the other under "In Progress".
* **M1**: O60's "Send the response if possible now" matches (it sends only when the MIME type is known), followed by
  `ReadMore`. The held tail is now what trial 1 tests.
* **M2**: O61 re-fetched. The three files hold no `MigrateSessions` or `migrate_sessions`. The page now leans to
  "moves" as theory.
* **M3**: one basis is stated, and the columns are counted where a source exists (see m2).
* **M4**: O55 matches (quinn-0.11.12, "Allows the endpoint’s address to be updated live, affecting all active
  connections"). `migration-arms-emulated.md` and `migrating-client.md` ("quinn untested on iOS") are cited.
* **M5**: O56 matches, and the page has a `getReader` example.
* **M6**: three sources match:
  * O59's "Response streaming ❌", with WebSocket and AbortSignal listed;
  * O58's constructor, at `jsi.h:1556`;
  * O28's "for WASM, using wasm-bindgen".
* **M7**: O64 is "Last Updated: October 16, 2026" and has 2.5.2, 4.2 ("repackaged website") and 4.7.2. They are
  carried into §5's stores row.
* **Other quotes re-fetched**:
  * O26c matches verbatim.
  * O54 is winit 0.30.13, with an `android` and an `ios` module.
  * O62's two `cargo makepad` lines match.
  * O63 is read from npm today: react-native 0.89.1; nitro 0.37.2 with peer `react-native: *` and 1.0.0 only as
    nightly; worklets 0.14.3 latest and 0.15.0 next; webgpu 0.30.0.
* **Nothing else changed**:
  * The diff touches only `docs/app/README.md`, the evidence page and `docs/lines/app.md`.
  * Each retraction is marked *was* in place (§7), as `CLAUDE.md` §Docs asks.
* **Gate steps on the merged tree**:
  * The branch is a fast-forward of `claude/app-frameworks` (`67bb35c3d`).
  * Line docs are within 12 288 bytes (`app.md` is 1 172).
  * `check_links.py` finds 3 unresolved, the same 3 as the target's.
  * `comment_budget.sh` passes.
  * The full gate was not run (docs only).

## Minor

* **m1. A seam is unnamed in the planner's "as it is".** `controller.js:2` imports `now` from `clock.js`. That is
  `performance.timeOrigin + performance.now()`, and `clock.js` is in the "replaced" row. `controller.js:519` is a
  third dynamic `import()`: `wasm-glue.js`'s `sha256Hex`, on `crypto.subtle`, in the lab-only `ledger()`.
  * The fix: name both seams in §3's planner row, and add `performance.timeOrigin` to the globals taken as theory.
  * Trial 2's "clock.js replaced" then needs `now` as a stand-in.
  * The counts do not move. The trial row already started will meet both seams at once.
* **m2. Some columns are not counted on the stated basis.** The §5 copies row gives 4.1 e and f as "as the browser's,
  not counted", and 4.1 d as "none past the native part".
  * No page in the repository counts the browser's own path, so "not counted" is honest.
  * Still, M3's "every column, or none" holds for only eight of eleven columns. A theory count of Chromium's data pipe
    into the page would close it.
* **m3.** §5's "quinn 0.11.19" is quinn-proto's version (`migration-arms-emulated.md:87`). O55's docs are quinn 0.11.12.
* **m4.** O63 leaves out react-native-webgpu's third peer, `react-native-reanimated >=4.2.1`, and worklets 0.14.3's peer
  range, `react-native 0.87 - 0.89`.
* **m5.** §7 quotes the ledger's word "queued" back into `docs/`. Drop the quote.
* **m6.** README's 4.1 f row names its trial "no-socket trial", but §6 calls trial 1 "The page kept". Rows b–e share
  the old label.
