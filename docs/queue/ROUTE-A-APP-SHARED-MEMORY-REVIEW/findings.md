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
