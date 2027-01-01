# When the page needs a frame again, and how often

2027-01-01, RESEND-HOW-OFTEN. Read on `claude/ordered-list-only` `27eebeff2a` (the client; `docs/WIRE.md` §The list).
Starts from `LIST-ONLY-MESSAGE/page.md` §1 and `LIST-NEVER-TWICE/page.md` §1 and §4. *Reading and arithmetic only:*
nothing built, nothing run, no browser, no phone, no lab host.
Labels: **read** (code at that commit), **sourced** (quoted, source and date opened), **derived** (arithmetic on what is
cited), **theory**, **not known**. No number here is measured.

*Question (the owner, 01-01):* what justifies `resend`, case by case, including how often each case occurs?

## 0 · What `resend` is, in the code (read)

`hadHere` holds every frame that landed on this connection (`arrived`, `downloader.js` l. 235) or failed on its way on it
(`failedOnItsWay`, l. 431–438); a new connection empties it (l. 416, l. 899). `sendList` names in `resend` every frame of
the list that is in `hadHere`, and takes it out (l. 419). The list holds only frames neither held nor kept on the device
(`listed`, l. 397–400: `!held(i) && !cache?.has(i) && !exactHeld(i)`). **So a frame is in `resend` exactly when this
connection brought it, the page no longer holds it, and the device keeps no copy of it.** A frame the view's memory
window let go is *not* by itself a case: if the coded copy (`cache.js`) still has it, it is read from there and never
listed (`fromCache`, l. 296–302; `serveKept`).

The two stores a frame can be in after it lands (read):
* **the view's decoded frames**, `VIEW_MEMORY` 256 MiB (`controller.js` l. 7), as whole frames (`memoryWindow`, l. 80);
  past it, the frame farthest from the reader goes (`store.js` l. 61);
* **the coded copy**, `cache.js`: a file a frame in OPFS; where OPFS refuses or is full, memory up to `MEMORY_BYTES`
  256 MiB (l. 5). "Nothing is evicted" (l. 13): `remember` refuses a frame that would pass 256 MiB (l. 31–35), so the
  memory copy holds the *first* 256 MiB of frames kept, in the order they were decoded, and nothing after. A frame is
  kept only once its decode did not fail (`keep`, `downloader.js` l. 645–650).

## 1 · The cases

Each path that lets go of a frame's bytes after it landed here, checked against the code. "Sees" is what the reader
sees if nothing is sent again: by `LIST-ONLY-MESSAGE` §1 (read there, unchanged here), a listed frame the server will
not write stays owed, and after `stallMs` 3 s with no byte the downloader re-dials (and with `fallback` may move to the
WebSocket), whose new connection has no bits and brings it: **at least 3 s on that frame and a re-dial**, not a missing
picture.

| # | case | path, read | in LIST-ONLY-MESSAGE / LIST-NEVER-TWICE | sees with nothing sent again |
| --- | --- | --- | --- | --- |
| C1 | **no coded copy past 256 MiB**: no OPFS, or OPFS full, and the frame was decoded after the memory copy filled; then the view let it go | `cache.js` l. 60 (`!onDisk` → `remember`), l. 31–35; view eviction `store.js` l. 61; listed and named, `downloader.js` l. 397, 419 | both, "the common case" | 3 s and a re-dial per return |
| C2 | **no coded copy at all**: `openCache` rejected (its hasher failed to load), so `cache` is null | `downloader.js` l. 734 (`.catch(() => null)`), l. 742 | **missed** (*added*) | the same, on every frame the view let go |
| C3 | **a decoder lost** (crash, unreadable message, undelivered frame, 10 s deadline) while it held frames | `replace` l. 575–590 → `again` l. 592 → `bytesAgain` l. 616: the cache if it has the frame, else `toWire` l. 622 → `named` → listed. The bytes went to the worker by transfer (`dispatch`, l. 201–202) and are kept only on `done`, so a held frame has no copy | both | 3 s and a re-dial |
| C3′ | the same at G > 1: the group's earlier frames, re-asked for the new decoder | `fromKeyframe` l. 602–612 → `bytesAgain` | both | as C3, only for those not in the coded copy (C1, C2) |
| C4 | **the exact decoder lost** | `replace` l. 581–584: `fail(i, reason, true)`; the controller asks it again after `RETRY_MS` 1 s while near (`controller.js` l. 9, l. 439, 470–475) → `askExact` l. 662–669: not in the cache (never `done`) → `named` → listed | both | 3 s and a re-dial |
| C5 | **a kept copy refused** (file gone, or wrong digest) *for a frame that landed on this connection* | `read` l. 304–318 → `uncached` → `toWire`; `cache.js` `read` l. 41–55 drops the file | both | 3 s and a re-dial. A frame kept on an earlier visit or connection is not in `hadHere` and is listed plainly |
| C6 | **a store write that fails other than full** (any error but `QuotaExceededError` / `NS_ERROR_FILE_NO_DEVICE_SPACE`) | `cache.js` `store`, l. 81–82: `onDisk` stays true, so the frame is neither on disk nor remembered, and `pending` drops it (l. 83–88) | **missed** (*added*) | 3 s and a re-dial, for that frame |
| C7 | **a frame failed on its way** (a stream cut, an envelope the page cannot read) *while no longer wanted*; wanted later | `failedOnItsWay` l. 431–438: into `hadHere`; `fail` only if wanted | LIST-NEVER-TWICE (the cut) | 3 s and a re-dial. *Wanted when it fails*, it is failed, and the view withholds it for the session (`controller.js` `refused`, l. 471–480): never asked again, so `resend` never names it |

**Struck (the code cannot reach them as cases of `resend`):**
* *a failed decode of a key, G 1 or exact frame*: withheld, never listed (LIST-ONLY-MESSAGE §1 row 1, confirmed).
* *a frame landing with no record* (`landed`, l. 272–276, drops it): a record goes while a frame is on its way only by
  `fail` (withheld) or a lost connection (the old epoch's frames are ignored, l. 426; `hadHere` emptied).
* *an exact frame landing unasked* (`exactLanded` l. 673): the ask goes only by `fail`, as above.
* *the WebSocket*: not a case of its own; the same `sendList` and `hadHere` (WIRE.md §The list).
* *the first ask of an exact frame*: not a frame had here (LIST-ONLY-MESSAGE §1, confirmed).

## 2 · How often

### (a) Which readers can meet each case

**C1, no OPFS, sourced:**
* *Firefox, private windows:* `modules/libpref/init/StaticPrefList.yaml` l. 5689–5691 (mozilla-firefox/firefox `main`,
  opened 2027-01-01): "`- name: dom.fs.privateBrowsing.enabled` / `type: RelaxedAtomicBool` / `value: false`". The entry
  carries no platform condition, so Firefox for Android's private tabs alike (read; not run).
* *Safari private windows, and every iOS browser's private tab:* WebKit `FileSystemStorageManager.cpp` (WebKit `main`,
  opened 2027-01-01) l. 83–84: "`if (path.isEmpty())` / `return makeUnexpected(FileSystemStorageError::Unknown);`"; that an
  ephemeral session has an empty path is `docs/client/evidence/cache-in-opfs.md` §5's reading of
  `NetworkStorageManager.cpp`, not reopened here. A `WKWebsiteDataStore.nonPersistent()` web view is an ephemeral
  session, so the same by that reading; **not run**.
* *Chromium Incognito:* OPFS works, in memory: `storage/browser/quota/quota_settings.cc` (chromium `main`, opened
  2027-01-01) l. 32–33 "`kIncognitoQuotaRatioLowerBound = 0.15`", "`kIncognitoQuotaRatioUpperBound = 0.2`", l. 37 "The
  incognito pool size is a fraction of the amount of system memory", l. 46 "`settings.per_storage_key_quota =
  settings.pool_size / 3`": 5–6.7 % of RAM an origin (derived: 205–273 MiB on 4 GiB, 410–546 MiB on 8 GiB); past it,
  C1's memory copy adds 256 MiB.
* *Android WebView, other in-app browsers:* **not known** (not traced).
* General, MDN "Storage quotas and eviction criteria" (opened 2027-01-01): "in private browsing mode … browsers may
  apply different quotas, and stored data is usually deleted when the private browsing mode ends."

**C1, OPFS full:** a write refused with `QuotaExceededError` turns the rest of the visit to memory (`cache.js` l. 81).
MDN, the same page: under storage pressure "The data from the least recently used origin is deleted", which "only
applies to origins that are not persistent"; that empties the store *between* visits (a fresh fill, not C1). How often
an origin is at its quota during a visit: **not known**.

**C2:** a browser in which the page runs but the hasher's WebAssembly does not load: **not known**; theory, rare, as
the decoders need WebAssembly too.

**C3, C4:** every browser. How often a decoder worker dies or hangs in the field: **not known**; seen in tests only
(`what-the-page-shows-on-failure.md`, as LIST-ONLY-MESSAGE cites).

**C5:** every reader with a store, and only for a file lost *during* the connection that brought it. MDN: Safari
"evicts data when cross-site tracking prevention is turned on. If an origin has no user interaction … in the last seven
days", which cannot fall inside a visit that is using the page; an LRU eviction takes the least recently used origin,
not the one in use (sourced, as above). What is left is a disk or file-system fault: theory, rare; **not known**.

**C6:** every reader with a store; a write error other than a full disk: **not known**; theory, rare.

**C7:** every reader; the server cuts a frame on purpose only by a refusal, and QUIC or TCP deliver every byte written
on a live connection, so by WIRE.md §The list "a framing fault of ours … not expected" (read).

**Share of readers in each:** no official or published measurement of private-window, in-app-browser or no-store
shares was found or is cited in the repository: **not known** for all of them.

### (b) Which series and gestures reach them (derived, the repository's fixtures)

The coded copy holds 268 435 456 B; the view window is ⌊256 MiB ÷ decoded frame⌋ frames. Sizes as the repository gives
them: `ct_lidc` 164 kB a frame (100), `dbt12_ea1141` 499 kB (29), `pt15_cptac` 31 kB (335)
(`docs/adr/disk-access.md`, "as ingest coded them"); `us_liver` 257 kB (70)
(`docs/transport/evidence/fill-cut-cost.md`); `dbts_b1` view 464 KB (`docs/client/evidence/ask-model.md`), exact
107 407 602 B for 50 (`docs/transport/evidence/stacks.md`).

| series | view window | series coded, view + exact | C1 reachable? |
| --- | --- | --- | --- |
| `pt15_cptac` 335 × 256² 16-bit | 2 048 ≥ 335 | 10.4 MB | **no**: the view holds the whole series |
| `ct_lidc` 100 × 512² | 512 ≥ 100 | 16.4 MB | **no**, the same |
| `usb_cine_long` 515 × 512² 8-bit | 1 024 ≥ 515 | not in the docs | **no**, the same |
| `dbts_b1` 50 × 2560×3328 10-bit | 15 | 23.2 + 107.4 = 130.6 MB (49 % of the copy) | **no**: every frame fits the copy, lossless on every slice included |
| `dbts_b_max` 53 × 3328×4096 | 9 | **not in the docs**; *estimate*, `dbts_b1`'s per-pixel sizes × 1.6: 39 + 182 = 221 MB (82 %) | **no** by the estimate, with little room |
| a CT of 2 000 frames of 512², 164 kB (the size `docs/ingest/design.md` uses for "2 000 instances") | 512 | 328 MB | **yes**: the copy keeps the first 1 636 decoded; 364 are not kept |

So **no series of the repository reaches C1 or C3′ beyond C3**; C1 needs a series whose coded frames pass 256 MiB *and*
whose decoded frames pass the view window, and a reader who returns, past the window, to a frame decoded after the copy
filled. Which frames those are follows the reader's path: the copy keeps frames in the order they were decoded.
Gestures: a scroll back over such a series (a second read of a thin-slice CT); a jump back to a slice read long ago.
C3: at most `perDecoder` 2 frames a decoder lost (`downloader.js` l. 28); C3′ up to G − 1 more, and only under C1 or C2.
C4: the exact frames on the exact decoder when it died. C5, C6, C7: one frame each event.

### (c) Frames a visit names in `resend` (derived, a range)

| case | per visit |
| --- | --- |
| C1 | **0** on every repository fixture, in every browser. On the 2 000-frame CT without a store: 0 if the reader never returns past the window; **up to 364 frames (59.7 MB) each pass back** over the frames not kept; a pass back over the kept ones, 0 |
| C2 | 0 in every browser known; where it happens, up to every frame the view let go and the reader returns to (`dbts_b1`: 35 of 50 on one pass back) |
| C3 | 0 without a decoder loss; ≤ 2 a loss (+ ≤ G − 1 under C1, C2) |
| C4 | 0 without a loss; the exact frames it held |
| C5, C6, C7 | 0; 1 an event |

## 3 · What removing a case would take (the client alone)

* **C3, C3′, C4:** keep a frame's coded bytes in its record until its decode ends (`dispatch` sends a copy, or the
  bytes come back with `done`, as `releaseWireBuffer` already has them at l. 705): a lost decoder is fed again from
  memory. Costs at most `perDecoder` frames a decoder held twice; C3′'s group frames come from the coded copy. Removable.
* **C6:** take any write error as a full store (`cache.js` l. 81: `remember` whatever the error), so the frame stays in
  memory. Removable, within the memory copy's 256 MiB.
* **C2:** open the copy without its hasher when the hasher fails (memory only, unchecked frames, as `remember` is).
  Removable.
* **C1:** not by the client alone without holding more than 256 MiB, or giving up frames the view holds; an eviction
  that keeps the frames nearest the reader (in place of "nothing is evicted") narrows it to series whose *window* of
  coded frames passes 256 MiB, but does not remove it. **Not removable.**
* **C5:** the device lost the copy. **Not removable.**
* **C7:** the bytes never came. **Not removable** at the page (it is a server fault).

**Left after that:** C1, C5, C7: C1 on series past 256 MiB coded without a store; C5 and C7 rare by theory.

## 4 · Without `resend`: a new connection instead

`LIST-NEVER-TWICE` §4 and §5 **B** (derived there, no loss, a slow start, not the server's BBR startup): about
**0.16 s** on r40, **0.87 s** on r150, **0.15 s** on c725q before the first frame, and what was on its way sent again,
up to W + S (W 4 MiB, WIRE.md). One re-dial covers a whole pass back (derived): the frames the new connection asks
landed on the old one, so none of them needs another until the new connection brings one and the page loses it again.

| case left | frequency, from 2 | cost without `resend` |
| --- | --- | --- |
| C1 | 0 on the fixtures; on a series past 256 MiB coded with no store, one re-dial each pass back | 0.15–0.87 s and ≤ W + S again, each pass back |
| C5, C7 | not known; rare by theory | the same, each event |

## 5 · Counting it in the field (proposal only)

The load report (`client/viewer/telemetry.js` `reportOf`, l. 162–189, sent only on the reader's yes,
`docs/adr/telemetry-in-production.md` §7) carries `view.cached`, `view.fromCache`, `view.linkFrames` (every frame that
landed, second copies included) and `frames.received`, and **no count of `resend`**, nor whether the copy is on disk.
`linkFrames` − distinct frames does not separate a resend from a second copy of a frame on its way. **The smallest count
that would:** two fields in `view`: `resent`, the frames named in `resend` over the visit (one counter beside
`arrivals` in the downloader), and `store`, `"disk" | "memory" | "none"` (`cache.onDisk()`, or `cache` null). With
them, C1 is `resent > 0` under `"memory"`, C5–C7 under `"disk"`, C2 under `"none"`.

## Table

| case | who | how often | source | removable by the client |
| --- | --- | --- | --- | --- |
| C1 no coded copy past 256 MiB | Firefox and Safari private, iOS private tabs, ephemeral web views (not run), a store full mid-visit | 0 on every fixture; ≤ 364 frames a pass back on a 2 000-frame CT; share of readers not known | pref l. 5689, WebKit l. 83, derived | no |
| C2 no copy at all | a browser whose hasher fails | not known; theory rare | read | yes |
| C3, C3′ decoder lost | everyone | not known; ≤ 2 frames a loss | read | yes |
| C4 exact decoder lost | everyone pressing lossless | not known | read | yes |
| C5 kept copy refused, same connection | readers with a store | not known; theory rare | MDN, read | no |
| C6 store write fails, not full | readers with a store | not known; theory rare | read | yes |
| C7 failed on its way, wanted later | everyone | a server fault; not expected | WIRE.md | no |

## Fixtures and limits

No run of any kind. Coded sizes are the repository's, as cited; `dbts_b_max`'s and `usb_cine_long`'s are not in the
docs (the first estimated, labelled); the 2 000-frame CT is a size, not a fixture of the repository. The browser
sources were read at their `main` branches on 2027-01-01, not at a released version; the WebKit ephemeral-path
reading is cache-in-opfs.md's. No published share of private windows, web views or full stores was found. Decoder-loss
rates are not known. §4's costs are LIST-NEVER-TWICE's arithmetic, not timed.

*Proposed corrections, not edited:* `LIST-NEVER-TWICE/page.md` §1 and `LIST-ONLY-MESSAGE/page.md` §1 call C1 "the
common case" at "156 frames of 1.64 MB"; by this reading the copy holds *coded* frames and no repository series passes
it, so it is common only for series whose coded frames pass 256 MiB.

## Proposed lines for `docs/WIRE.md` §The list (not edited)

* **Why `resend`** (replacing the bullet): "A frame is written once a connection, so the page names a frame this
  connection brought and the device no longer has, in any form: past the 256 MiB the page keeps in memory where it has
  no store (a private window; a series whose coded frames pass 256 MiB and whose decoded frames pass the view's
  window), or whose kept copy was refused. A frame the view let go but the device keeps is read there and never named.
  A lost decoder's frames, a failed write and a missing store are named today and could be kept by the page
  (`claude/work-ledger:docs/queue/RESEND-HOW-OFTEN/page.md` §3). A frame that fails on its way is a framing fault of
  ours: named the same way, not expected. How often any of these happens in the field is not known."

## For the owner

`resend` is used only when this connection already brought a frame, and the device has lost every copy of it. The page
keeps a coded copy of each frame on disk, or in 256 MiB of memory where it has no disk (private windows in Firefox and
Safari, and some in-app browsers). None of our test series is big enough to pass that: the largest, a breast
tomosynthesis volume with lossless slices, fills about half of it. So with today's data, `resend` is never sent except
when a decoder crashes, a file is lost mid-visit, or our own server sends a broken frame. It becomes routine only on a
series over 256 MiB compressed (for example a 2 000-slice CT), read without a disk, scrolled back over. Three of the
seven cases the page could remove itself. How many readers are in private windows or crash decoders is not known; two
small report fields would tell you.
