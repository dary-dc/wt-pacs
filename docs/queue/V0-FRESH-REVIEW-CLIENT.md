state: started
started: 2026-12-07 23:14 UTC
heartbeat: 2026-12-07 23:16 UTC
by: promo-V0-FRESH-REVIEW-CLIENT
outputs: this file (claude/work-ledger): findings on what `claude/release-v0` `77ee2a51e` adds over `main` `ab2cc0fb0` (the merge base) in `client/`. Read-only: nothing built, no branch, no PR, no FIX row.
## Resume
Reading in progress; see §Read and §Not read.

## Findings

No blocker so far.

### N1 (nit): a level series' whole that fails its check is never marked NOT EXACT on the slice

* `client/view/controller.js:150`, `:423-430` and `:214` at `77ee2a51e`. `#failedCheck(k, f)` records the store **entry** `k`
  in `#failedChecks` and withholds `k`; the paint loop asks `#failedChecks.has(i)` with the **slice** `i`. Under
  `?delivery=level` a whole is entry `n + i` (`#whole`, `:264-266`; the digests are laid out the same way,
  `client/viewer/viewer.js` `startOf`: `[...Array(n).fill(null), ...m.digests.frames]`), so only the wholes can fail a
  check, and their entry never equals a slice.
* Failure scenario: a resolution-preview series whose whole for slice 7 reads `exact: false`. The entry `n + 7` is
  withheld; the slice keeps painting its level picture labelled `resolution preview · level L` (`screen.js` `markOf`),
  and no picture ever carries the `NOT EXACT` mark the design gives a failed check. The status line does get the
  `failed` event (`not exact: …, not shown`), so the failure is reported, only not at the picture. Nothing wrong is
  painted: the level picture is what it says it is.
* Verified by trace (the three lines above), not by a test. The fix is one of `% this.#n` at `:426` or at `:214`,
  the coordinator's call.

## Read, and found sound

* `client/viewer/dial-link.js` (new) with `head.js`, `viewer.js` and `list.js`: the dialling link.
  * Nothing is painted from the link's untrusted fields: `checkDial` runs inside `delivered()` (`viewer.js:89`), before
    the `View` exists (`:146`); a refusal terminates the early downloader (`:76`).
  * A hand-made `?delivery=exact` (or `level`) carrying the dial fields does **not** dial the AV1 view under the
    exact series' metadata: `head.js` sets `dialling` only for `delivery` view, so for the others
    `viewerTransport` is the transport file, `lab.transport.wt_url` is defined, and `viewer.js:54` never calls
    `dialOf`. (Checked because it was the first candidate for a lossy picture under an "exact" page.)
  * The id's hex has no zero padding (`b.toString(16)`), safe because `head.js:8` admits only `[\w-]+`, every byte
    ≥ 0x2D.
  * `checkDial`'s `lossy` comparison: the ingest's writer (`ingest/from-parser/same.py:67`) writes exactly
    `q, g, depth[, bitsStored]`, the fields `dialFields` carries, so a list link is not refused by an extra key.
  * The dial goes only to the page's own host (`location.hostname`), unpinned, so the server's origin check
    sees the page's own origin; the cache key is per URL, so a crafted port cannot write into the served
    transport's key.
* `client/transport/downloader.js`: the dial timeout doubling to `MAX_DIAL_MS`, reset at `adopt`; sound.
* `client/decode/av1-frame.js` `copyRows`: equal to `place()` under its guard (fresh zeroed `out` of exactly
  `w·h·components` elements, so `out & mask` is 0; unsplit, so no shift; no offset, unsigned, same element size).
* `client/decode/av1-webcodecs.js` `borrow`: a buffer is lent to one picture at a time (`kept = null` on loan),
  given back only in `av1.js`'s `finally` after the copy out; a lost release only costs an allocation.
* `client/view/controller.js`: the lost exact ask now waits and is asked again while near (`#wait`), one
  unpressed ask at a time (`#askedAhead`); a lost view frame owed again behind one `#rewant` timer.
* `client/view/view.js`: `View.dial` / `#join` split; a downloader that does not start fails the series once.

## Not read

(filled at the end)
