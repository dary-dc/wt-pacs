# RESEND-HOW-OFTEN-REVIEW: findings

2027-01-01, blind review of `docs/queue/RESEND-HOW-OFTEN/page.md` (by `L46GAAyC`; this session wrote none of it). Read at
`claude/ordered-list-only` `27eebeff2a`, the commit the page names. *Reading only:* nothing built or run, no browser.

**Verdict: fix rows.** One blocker (a case the page misses, and two claims it makes that the code contradicts), four minors.
Every other case is reached by this reading, every quote holds at its source and line, every derived number recomputes.

## Blocker

**B1. A failed exact frame pressed again is named in `resend`; the page strikes it twice.** Read:
* the exact decoder's `failed` drops the frame's kept copy and fails it by name, not lost (`downloader.js` l. 717–722:
  `cache?.drop(e.data.index)`, `fail(e.data.index, e.data.reason)`); a frame whose check reads false comes back `done` with
  `exact: false` and is never kept (`keep`, l. 646); a server refusal on its way while wanted fails it the same way and adds
  it to `hadHere` first (`failedOnItsWay`, l. 431–437);
* the controller marks the slice failed (`#fetchExact`, `controller.js` l. 433, l. 445–446), and a press asks a failed
  slice again: `showExact` returns early only for a slice asked and **not** failed (l. 402 "A failed one is asked again",
  l. 406);
* `askExact` finds no copy (l. 664), names it (l. 668) and `listed` keeps it (`exactHeld` is false once named, l. 659);
  the frame landed on this connection (`arrived`, l. 235), so `sendList` names it in `resend` (l. 419).

So the page's struck item "a failed decode of a key, G 1 or exact frame: withheld, never listed" is wrong for the exact
frame, and C7's "*Wanted when it fails*, it is failed … never asked again, so `resend` never names it" is wrong for an exact
frame. Without `resend` the reader's second press waits on a frame the server will not write: at least `stallMs` 3 s and
a re-dial, as the page's other cases. With it, the same bytes are written and decoded again, most likely failing again (a
digest mismatch is already decoded twice on two routes, `decoder.js` l. 29–42). Who: everyone pressing lossless on a
frame that failed its check or its decode, or that the server refused; how often: not known, a fault of ours or of the
data. Removable by the client alone (for example, a failed exact slice asked again only on a new connection, or its
coded bytes kept with the failure). The page's table, §3 "left after that", §4, the proposed `docs/WIRE.md` lines and the
owner's lines ("seven cases", "three … the page could remove") change with it.

## Minors

* **m1. C3's "≤ 2 frames a decoder lost"** counts only `perDecoder` outstanding frames. `replace` re-asks every record
  whose `decoder` is the lost one (l. 588), and a record stays until the page's `ack` (l. 61, l. 974), so frames decoded
  and not yet acknowledged are asked again too. They come from the kept copy (kept on `done`, l. 704) except under C1,
  C2 or C6, where they join the count: "≤ `perDecoder` a loss, plus those done and not yet acknowledged under C1, C2, C6".
* **m2. C4's citation:** the exact frame lost with its decoder is asked again through `#wait` (`controller.js` l. 439,
  l. 456–461, `setTimeout(… #askExactAhead, retryMs)`), not `refused` l. 470–475, which is the view frames' path. The
  substance holds.
* **m3. §2(b)'s "no series of the repository reaches C1"** rests on `dbts_b1` and an estimate for `dbts_b_max`; the
  other two largest volumes, `dbts_a_max` 84 × 1215×2761 and `dbts_c_max` 82 × 1833×2971 (`docs/FIXTURES.md` l. 509,
  511), both 12-bit, are not in the table. By pixels `dbts_b_max` is the largest (722 Mpx against 282 and 447, derived),
  but their coded sizes at 12 bits are not in the docs: the claim should say so. The view-window column also leaves out
  the store's two-group floor at G > 1 (`controller.js` l. 154, `max(budget, 2g)`; 16 frames for `dbts_b_max` at G 8,
  `docs/adr/stream-shape.md` l. 331); C1 turns on the coded total, so no verdict moves.
* **m4. C5's "what is left is a disk fault"** misses two in-visit ways a kept file goes: another tab opening the same
  series under another identity empties its directory (`cache.js` `seriesDir` l. 108–109), and the reader clearing the
  site's data. Both rare by theory; "not known" stands.

## Checked and holding

* **Cases reached** (own reading, lines as cited): `hadHere` l. 235, 412–419, 431–437, 899; `listed` l. 397–400;
  `fromCache` l. 296–301; C1 `cache.js` l. 5, 13, 31–35, 60, 81–82 and `store.js` l. 61; C2 l. 734, 742; C3/C3′
  l. 575–589, 592–599, 602–611, 616–619, 622–629, 190–203; C4 l. 581–584, 662–669; C5 l. 304–317, `cache.js` l. 40–54;
  C6 `cache.js` l. 80–88 (a write error other than full leaves `onDisk` true, so neither disk nor memory); C7 l. 431–437.
  Struck: `landed` l. 272–276, `exactLanded` l. 672–674, the WebSocket, a first exact ask — hold. A frame whose view check
  reads false is withheld for the session (`controller.js` l. 176, `#failedCheck`) and never asked again: holds for view
  frames. `cfg.cache` is always set by the viewer (`viewer.js` l. 341, `dial-link.js` `cacheOf`), so C2 is only the
  hasher failing.
* **Quotes opened 2027-01-01 at their sources' `main`:** Firefox `StaticPrefList.yaml` l. 5689–5691 (no `#if` around it);
  WebKit `FileSystemStorageManager.cpp` l. 83–84; Chromium `quota_settings.cc` l. 32–33, 37, 46; MDN "Storage quotas and
  eviction criteria" (the `mdn/content` source): the private-browsing, LRU, "not persistent" and Safari seven-day
  sentences, word for word.
* **Recomputed (derived):** view windows 2 048, 512, 1 024, 15, 9; `dbts_b1` 23.2 + 107.4 = 130.6 MB, 48.7 % of
  268 435 456 B; `dbts_b_max` estimate ×1.6 px ×53/50 frames = 39 + 182 = 221 MB, 82 %; 2 000 × 164 kB = 328 MB, the copy
  keeps ⌊268 435 456 / 164 000⌋ = 1 636, 364 not kept, 59.7 MB; `dbts_b1` 35 of 50 past the window; Incognito 5–6.7 % of
  RAM, 205–273 MiB on 4 GiB, 410–546 MiB on 8 GiB; §4's 0.16 / 0.87 / 0.15 s and W + S as `LIST-NEVER-TWICE` §4 gives them;
  the load report's fields (`telemetry.js` l. 162–189) carry no count of `resend`.
* The proposed correction of `LIST-ONLY-MESSAGE` §1 and `LIST-NEVER-TWICE` §1 ("156 frames of 1.64 MB", "the common
  case") holds by this reading: the memory copy keeps coded frames, and no series the page sized passes 256 MiB coded.

*Fixtures and limits:* the repository's sizes as the page cites them; no run of any kind; browser sources at `main` on
2027-01-01, not a released version.
