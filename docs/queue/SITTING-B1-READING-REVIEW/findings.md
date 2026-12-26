# SITTING-B1-READING-REVIEW: findings

2026-12-26, blind (this session wrote none of the reading), nothing run on a phone, no product change. Reviewed:
`docs/queue/SITTING-B1-READING/page.md`, `read.py`, `notice.py` at ledger `3ac5a8530`. *Fixtures and limits* are the
reading's: one phone (Android 16), Chrome Beta 161, one series of 464 kB frames, home Wi-Fi to LTE, one place, one
evening; 24 valid cell-O opens (14 *nearby*, 10 *on demand*), 28 Wi-Fi losses; polls about 125 ms apart. Neither
definition was pre-registered, and the review does not change that.

**Verdict: no blocker.** Every figure the page gives was recomputed from the committed rows; four wording minors (below),
none moves a conclusion. Nothing to merge (the reading is a ledger page); SILENT-SESSION-AT-A-MOVE may go on.

## 1. Rerun and recompute

* `read.py` and `notice.py` rerun against the driver at `0863c6284` (`lab/phone` with `lab/devices`): output identical
  to the committed `read.txt` and `notice.txt` (`diff` empty).
* An independent reader, `recompute.py` beside this file (output `recompute.txt`): it shares only the driver's `void`
  (the valid set) and reimplements the loss, the page clock, the rises and the breaks. *Measured*, all matching the page:
  first rise −20 ms (−75 to 23) *nearby*, −29 (−58 to 3) on demand; next rise 1538 (852–3650) and 1549 (1005–2770) read,
  1552 (863–3662) and 1560 (1016–2782) as the sitting gave them; poll before 1412 / 1423; `closed` 81 (−21 to 142) in 13
  of 14, `silent` at 2941; `offline`, `online`, `type cellular` as tabled; next rise less `type cellular` 1278
  (586–3374); the second rise 248 ms (124–502) after the next; first rise before `online` 24 of 24, no later than the
  old session's end 22 of 24; no rise between the first and 200 ms in any open.
* `D_os` from B2's rows: own line 0.018 s (0.011–0.049), 28 of 28 after a "to 52" line; "to 52" to own line 0.130 s
  (0.100–0.212); from "to 52" 0.152 s (0.118–0.227), 3 of 28 over 0.197 s; address gone to own line 0.164 s
  (0.088–0.232), to `onAvailable` 0.187 s (0.108–0.251). All as the page.
* *Source*: AOSP Connectivity at `2519a78731526d2eb20ae8812acdcab6ef7a09b6` fetched again; both files' sha256 begin
  `2cca74235bee` and `e0c36c970cb5` as cited; every quoted line found verbatim (INetd.aidl l. 804–807,
  ConnectivityService.java l. 2081–2087, 11377, 11730–11732).
* *Source*, `client/transport/downloader.js` at `f238db911`: `arrived()` alone raises `arrivals.bytes` (l. 277–283),
  which the viewer's telemetry gives as `view.bytes` (`client/viewer/telemetry.js` l. 161); `lost()` records the old
  session's end before `resume()` dials (l. 666–667, 730–745); `resumedAt` is not in the report. As the page says.
* `resume()` returns without dialling when nothing is owed (l. 737): every valid open has a frame surely owed (the
  driver's `void`), so in all 24 the next rise is the re-asked frame, not the next step's ask (*derived*).

## 2. Advocates

**For the first rise (56 ms).** It was the definition's letter before the sitting, and it is what a reader would call
"nothing was lost": the frame in flight at the loss still arrived. Against it, from the rows: measured from the loss's
middle, the poll that read it returned at −11 ms (−61 to 26) *nearby* and −14 (−46 to 16) on demand, so the frame was
complete at or before the loss in most opens; the page had no network before `online` in 24 of 24. It times the old
path's end, not a recovery. **It does not survive** as the recovery; it is a fair figure for "the in-flight frame was not
lost", which the page could say in one clause.

**For the next rise (1.55 s).** It is the first whole frame on a session dialled after the loss, the same end the page
gives the native arms. Its weaknesses: no row proves the session or the path (the page says so and names the field);
it is an upper bound by up to one poll; it includes the 464 kB frame's own transfer. One fact the page omits supports it:
no `carrier` break in any of the 28 opens, so the page never fell back to the WebSocket and the next rise came over a new
WebTransport session (*measured*, the report's `breaks`). **The choice holds**, with the page's own caveats.

## 3. Minors (wording; no fix row, §Rules of this file, the line-doc rule's last sentence)

* m1. §1 l. 48–49: "Both, as the sitting gave them (the poll's return less the loss's middle …; `read.py` reproduces both
  to the ms)". The 56 (5–90) and 52 (13–85) are the poll's return less the **earliest** address removal (as l. 41 says),
  and `read.py` prints only the next rise's sitting figure. Recomputed here: 56 and 52 from the earliest removal, −11 and
  −14 from the middle. The correction strengthens the verdict.
* m2. §3 l. 113: "The other 23 take 0.59–2.50 s from the page's notice": 0.59–2.86 s (one *nearby* open, 2864 ms).
* m3. §1 l. 67: `k` = 1/2/3/4 in 2/14/6/2 is from the page-clock read; from the host-clock figures the page quotes, 2/13/7/2:
  one *nearby* open (1873 ms read) sits on the 2 · 0.937 s edge, inside the poll's error. Say the edge is within error.
* m4. §2 l. 93: the app's `onLost` is 11 ms (3–42) before the "to 52" line, median of 28, not 12 (the first loss's).

## For the owner, in plain words

Every number in the reading came out the same when worked again from the recorded rows by a separate script, and the
Android source it quotes says what it is quoted as saying. The choice it made holds: the "56 ms" was the last picture
still arriving over Wi-Fi, so the honest recovery time is the next picture, about 1.5 s later, and nothing in the rows
contradicts that it came over a new connection on mobile data. Four small slips of wording need correcting in the page,
none of which changes what it concludes. The queued fix for the one dead connection can go ahead.
