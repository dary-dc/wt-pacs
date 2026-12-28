# PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-2-REVIEW: findings

Reviewed 2026-12-28 by a session that wrote none of the work: PR 1082, `claude/page-redials-on-a-full-memory` at
`f8992b741` (code `6c092c731`, page `712a8eba3`, line doc `ac23bba08`..`f8992b741`), against its brief, its plan and
the queue file's §Reviews.

## What was checked and held

* **Scope.** 7 files from `dfb9f72c3`: `app-session.ts` (the `held` count), `frame-session.ts` (two comments only),
  `fake-app.ts` (clauses only, the fake app's model unchanged), the bundle and its manifest, the evidence page, the line
  doc. Nothing outside the brief. The carrier is unchanged since `dfb9f72c3` (its 20 tests not rerun here).
* **Bundle.** `client/transport/ts/build.sh` here: `dist/session.js` byte-identical to `manifest.sha256` (`0037ba6f…`).
* **Contract** (Node 22, the WASM prerequisite skipped in a scratch copy of `run.mjs`, as the row did):
  `transport-app-shared` 81/81, `transport-app-journal` 85/85.
* **The new clauses fail on `dfb9f72c3`'s page** (`app-session.ts` and `frame-session.ts` taken back, both links):
  "a full after an unwanted frame given back … sets no hold" (quiet 0 ms) and "one of two held places given back
  keeps the page's hold" (quiet 150 ms); the others pass.
* **Mutants redone**, each on both links: `full` taken whatever the count → both `full` clauses fail (quiet 0 ms);
  every give-back telling `givenBack` → only the one-of-two clause fails (quiet 150 ms). As the row says.
* **The page's corrected sentence** is corrected in place and dated, as CLAUDE.md §Docs asks. Type-check, comment
  budget ok; `docs/lines/app.md` 12 285 bytes.
* Not run: the gate as a whole (no `wasm-pack` in this container; nothing installed), the browser steps, the emulator.
  CI's run not read.

## B1 (blocker, *derived*; shown by a clause variant on both links, not on the emulator): a re-dial loses the count

`held` is counted per dial (`portLink`), but the places are the app's, shared by every dial of one gift (`lib.rs`
`Places`, one per app; the comment above `giveBack`: "frames read after a re-dial still go back"). The product gives
every frame back through the **newest** session: `downloader.js`'s `giveBack` and its decoders' `onmessage` call
`placer?.releaseWireBuffer`, and `adopt` sets `placer = next` on each dial. So after a re-dial while a decoder still
holds a frame of the ended session:

* the carrier's writer, short behind that frame (the page's, told whole), tells `full` on the **new** dial's port;
  its `held` is 0, so the `full` is dropped and the new session's silence is watched as if nothing were held: a slow
  decode after a re-dial re-dials again, the defect this line exists to remove;
* that frame's give-back then runs `--held` on the new link: from 0 to −1, so the count stays one short for the
  session's life, and a `full` while the new session holds exactly one place of its own is dropped too; or, from 1
  to 0, it ends the hold while the new session still holds its own place.

At `dfb9f72c3` every `full` set the hold and any give-back ended it, so both cases held there.

Shown with `redial-variant.patch` (this folder; `heldApp.redialHeld`: frame 1 held, the session closed, a second dial
on the same gift, `full`, frame 1 given back through the second session as the downloader does, frame 2 held, `full`):
on `f8992b741` both variant clauses fail on both links (no hold: quiet 19.8 s, the new session having heard no byte, then 171 ms);
with `dfb9f72c3`'s page both pass. The existing re-dial clause gives the old frame back through the old session
(`back(s, old)`), which is not the product's path, so it did not see this.

Simplest fix where the defect is (a suggestion): count the places per gift, where the page's journal reader already
lives (`journals`, keyed by the gift), not per dial: a place delivered by any session of the gift and not yet given back
counts; `full` on a dial sets that session's hold while the gift's count is above zero; the give-back that brings it to
zero ends the current session's hold. An ended session's frames told after its end (`placed`'s `ended` path) are not
delivered and stay uncounted. Removes: a second notion of "held" per dial. The variant's two clauses, made real, fail
without it.

## m1 (minor)

`docs/lines/app.md`'s 12-28 entry dropped "draft" before PR 1082; it still is one.

## Verdict

Not ready to merge: B1 goes to PAGE-REDIALS-ON-A-FULL-MEMORY-FIX-3 and its review (appended to the queue file). The
carrier, the rerun and FIX-2's three clauses stand as written.
