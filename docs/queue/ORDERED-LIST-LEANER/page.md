# The list without `again`

2026-12-30, ORDERED-LIST-LEANER, on `claude/ordered-list` from `092d4aa5bd` (PR 1101). Spec: `LIST-DESIGN/page.md` draft 4, §3 and §4.
*Question, one:* can the list do without `again`, a lost frame being asked by `request_frame` as today? Labels: **read** (in code), **derived**, **theory**, **measured** (a test run here).

## 1 · Every case where the page needs bytes it already received in this connection (read)

What the page lists is `serveWant`'s `wire`: the want's frames not in hand (`held`) and not in the cache (`cache.has`, which counts a write still pending and the memory fallback) (`downloader.js` `serveWant`). So a received frame comes back into the list only when it is neither in hand nor kept. The cases:

| case | where, read | today's build (`again`) | without `again` |
| --- | --- | --- | --- |
| a decode that failed | worker `failed` → `uncached` or `fail`; a failed frame is never kept (`keep` takes `exact` true or `"unchecked"`) | next move lists it, `again` names it, written once more | next move asks it by name, `request_frame`, written once more |
| a dead or hung decoder | `replace` → `again` → `bytesAgain`: the cache, else `toWire` → `ask` = `request_frame` | already `request_frame`; but if the reader moves before it lands, the new list names it and `again` too, so the server writes it a second time (read; one frame, rare) | `request_frame` only; the list leaves out a frame under an ask, and the server's bit skips it: once |
| a kept copy refused (gone, wrong digest) | `read` → `toWire` = `request_frame` | `request_frame` (with the same double as above on a move) | `request_frame` |
| a kept keyframe whose decode failed (keep-ahead only) | `uncached` → `toWire` | `request_frame` | `request_frame` |
| no store, or a full one | `openCache` failing gives no cache; OPFS refused keeps 256 MiB in memory and nothing past it (`cache.js` `remember`); a disk write failing other than full keeps nothing | a frame let go and wanted back is listed with `again` | asked by name, in the list's order among themselves, ahead of the list's other frames (see the cost below) |
| a frame that lands outside the window | `sendList` keeps the record of a frame dropped from the list, and `takesAny` takes it: `landed` → decoded → `keep` | kept, so coming back reads it from the cache | unchanged |
| a stream cut short | `pumpFramedStream` → `failWaiter` → the list's `onError` → `fail`; the frame never landed, so neither `again` nor an ask names it, and the server's bit skips it | **never comes** while the connection lives | the same. By reading no stream is cut short in a live connection: the server writes each frame whole and is stopped only by a page that has read it to its end (`reader.cancel` after the end); a cut short comes with the connection's end, and a new connection's server has written nothing |
| the last frames of a group | `wholeGroups` lists from the keyframe, or from where a decoder takes on; a group left half-way keeps its records, so its written frames land and decode (`holdsAGroup` keeps the decoder on it) | kept | unchanged; a frame of the group that fails to decode is the first row |

**A frame finished after the reader left it is kept, not dropped** (read): its record stays (`sendList`), it lands, decodes and goes to the cache. It is dropped only when it lands with no record, which by reading happens only after `fail` ran for it; then `landedHere` holds it, and coming back asks it by name.

**What `request_frame` costs where `again` did not (read, theory):** an ask's stream ranks in the ask band, above every list frame (`link.rs` `rank`), and the server serves asks in hand before the list. So where a frame has no kept copy, a frame named this way is sent before the list's unwritten frames, even those the list puts first. Only the no-store and full-store rows reach it often; there, coming back to a place seen, every frame is named and the order holds; only a window mixing seen and unseen frames sends the seen ones first. How often a page has no store is **not known**: OPFS is refused in some private modes (theory), and 256 MiB is about 156 frames of 1.64 MB (derived).

**Verdict of step 1:** no case needs a list to resend. Every bytes-lost case is served by `request_frame`, which the server always answers, as today. `again` also opens a double the list alone does not have (the second row). Step 2 goes ahead.
