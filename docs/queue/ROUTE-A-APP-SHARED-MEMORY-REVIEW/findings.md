# ROUTE-A-APP-SHARED-MEMORY-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/route-a-app-shared-memory` at `bdd11dd8e` (draft PR 1076),
`docs/app/evidence/app-links-in-the-whole-app.md`, against the brief and §Reviews of `docs/queue-measure-2026-12-22.md`.

## The review's rerun, registered before it runs (2026-12-27 21:15 UTC)

The protocol's run as written (`.github/workflows/app-links-whole-app.yml` copied as `app-links-whole-app-review.yml`,
its trigger the review's branch `claude/route-a-app-shared-memory-review`), then two steps the review adds:

1. **Probes** (`Lab.kt`, visits `probe-port` and `probe-session`, `port` and `journal` arms, snapshot WebView). Why:
   in every rubbish visit of the three counted runs the app's events hold **no** `port:` note (read from
   `run-*/rows.jsonl`), though each of the eleven malformed messages and the stray buffer is written to note one
   (`MainActivity.givePort`). *Derived*: the page's script posts on `viewerApp`'s `port`, which `client/view/view.js`
   `View.dial` has by then transferred to the downloader worker (`[app.port]`); a transferred port's original posts
   nothing. `probe-port` posts the same eleven messages and the buffer once, as `viewerApp` resolves, before the page
   transfers it. **Predicted** (*theory*): twelve `port:` notes, the fill 56 of 56 exact, the app alive.
   `probe-session` adds a dial of the probe's own (`{"link":"dial"}` with a port) and, 0.5 s later, a 16-byte
   `ArrayBuffer` on that session's port. *Source*, `androidx.webkit` 1.19.0-alpha04 `WebMessageCompat.getData()`:
   `checkType(TYPE_STRING);` and `throw new IllegalStateException("Wrong data accessor type detected. " ...)`;
   `Carrier.onMessage` reads `message?.data` unguarded. **Predicted** (*theory*): the app dies, an
   `IllegalStateException` from `Carrier` in its crash buffer. Refuted by the app alive in both arms.
2. **The fallback's isolation check as a mutant**: `&& isolated == "true"` removed from `MainActivity.givePort`, the
   APK rebuilt, the visit `journal:on-demand:port:isolation`. **Predicted**: not proved as `port` (shared memory chosen
   for a page that is not isolated). Refuted by `port` proved: then the check is not what gives the port.

## The rerun (*measured*, run 52169332201 at `e4d0d3038`, 2026-12-27)

Same fixtures as the three counted runs: GitHub's `ubuntu-24.04` runner, API 36 x86_64 emulator (`google_apis`,
`BE2A.250530.026.F3`), stock WebView 133.0.6943.137, the snapshot's WebView 162.0.8232.0, series `dbts_a1` (56 frames,
67 815 143 bytes). Rows: `docs/app/evidence/app-links-in-the-whole-app/review-52169332201/` on
`claude/route-a-app-shared-memory-review` (`2336ade79`). Behaviour only; no time quoted.

* **Each arm's proof**: `carried.py` proved 14 of 14 rows, every fill 56 of 56 and on demand 3 of 3 exact; the four
  mutants 0 of 4. The three counted runs' rows recomputed: 14, 13 and 14 of 14, mutants 0 of 4 each, as written.
* **The fallback's three conditions**: stock (flag false), allowlist unset, isolation headers dropped: each the port,
  exact. The mutant (`&& isolated == "true"` removed, page not isolated): **the app died**, `IllegalStateException:
  Cannot send SharedArrayBuffer to a frame that is not cross-origin isolated` from `MainActivity.openRing` on the main
  thread (`crash.txt`). The check is load-bearing; without it the app dies, not "the page's ring `null`".
* **The memory full**: 56 of 56 exact, 103 waits, server bytes absent in seconds 6–8, 12–19, 22, 33; 1.758 bytes sent
  per byte needed (fills 1.025, `wt` 1.129); the counted runs' 1.76 and 1.02–1.18 recomputed from their rows, as written.
* **Rubbish**: the app alive in both visits; **0 `port:` notes** in each, as in all six counted rubbish visits.
* **Probes**: `probe-port` 12 of 12 messages noted (`not a JSON object` ×4, `unknown`, five give-backs refused incl.
  `1e12` read as 2147483647, two dials with no port), the fill 56 of 56 exact, the app alive, both arms.
  `probe-session`: **the app died in both arms**, `FATAL EXCEPTION: main … IllegalStateException: Wrong data accessor
  type detected … at net.wtpacs.viewershell.Carrier$1.onMessage(Carrier.kt:22)`. Both as predicted.
* Unit test redone: `a_place_not_yet_told_whole_is_not_the_pages_to_give_back` fails with `give_back`'s `whole` check
  removed (this container), passes with it (19 of 19).

## Findings

* **B1. The port's rubbish never reached the app.** Measured above: no `port:` note in any of the eight rubbish visits,
  12 of 12 once posted before the page's worker takes the port. The Results' "every malformed message noted and
  dropped", the verdict's and the plain words' "the page's rubbish does not crash the app" rest on messages that went
  nowhere.
* **B2. A page kills the app with one buffer on a session's port.** `Carrier.onMessage` reads `message?.data`
  unguarded; `getData()` throws for a non-string (*source*, quoted above); measured in both arms. The page's word is
  untrusted input by the row's own brief.
* **B3. `page-kept-whole.md` §1's gap is a death, not a `null` ring.** Its sentence "would leave the page's ring `null`
  … while the app writes the ring" is refuted on WebView 162: the post throws on the UI thread. Corrected in place by
  the fix row, with the evidence page's "closes the gap" line.
* **M1. A waste with no action.** The held visit sends 1.76 bytes for each byte needed (the page's re-dials resend each
  session's first window); the Result names it with no fix row and no reason (§Rules, *A problem found*).
* m1. `carried.py`'s `journal` proof does not require 0 arrays posted: a link that wrote the ring and posted arrays
  would pass. m2. The allowlist visit also ran not isolated, so it shows no more than the isolation visit; "each one
  false gave the port" reads as three separate checks. m3. Run 3's zero seconds omit 2 and 27. m4. Run 1's `wt` row is
  "proved" with no frame carried: the proof shows the path tried, not the bytes. m5. The lab shell's
  `MainActivity` reads the dial's `url` with `getString` (throws on the UI thread when absent), not the whole app's.

Not ready to merge: ROUTE-A-APP-SHARED-MEMORY-FIX and its review appended.
