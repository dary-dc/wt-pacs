# PAGE-KEPT-WHOLE-REVIEW: findings

Blind review, 2026-12-25, of `docs/app/evidence/page-kept-whole.md` on `claude/page-kept-whole` `95c8959a0` (PR 933),
against its brief and its own plan (`docs/queue/PAGE-KEPT-WHOLE.md` §Plan). Reading and recounting only; nothing built,
run or merged. Code read at the page's `b9af2ae54` unless named; quinn-proto 0.11.19 read from its published crate.

## Blocker

**B1. On Android the page server is a loopback socket too, so §1's defence does not hold there, and §6 step 4 as worded
moves the page's origin at every launch.** (*source*: the code; *derived*: what follows.)
`lab/viewer-shell/android/.../AssetServer.kt` serves the page from a `ServerSocket` on `127.0.0.1` (fixed
`PORT = 47200`, `MainActivity.kt:247`), "GET only, the query ignored", with no check of who asks. The page's own §1
premise is that another app can dial a loopback port. Then:

* (a) the per-launch secret that §1 puts in the `ws_url` of "the transport file it serves itself" is served by that
  socket: any local app can `GET` the transport file and read it, so the secret protects nothing on Android. The
  series metadata the app "answers" (§5) is readable the same way.
* (b) the squat §1 calls the worse case applies to the page server, not only the relay: an app already holding 47200
  serves the whole page. The app's own `ServerSocket(...)` then throws in `onCreate`.
* (c) step 4 says "the page server on port 0". The page's origin is `http://127.0.0.1:<port>`, so a new port at each
  launch empties the page's origin-scoped storage at each launch: its OPFS cache (`client/transport/cache.js:16`), its
  IndexedDB (`downloader.js:1016`) and its `localStorage` (`view/presets.js`, `viewer/list.js` usage choices).

None of this applies on iOS, where a `WKURLSchemeHandler` serves the page in-process. §6 lists the per-launch
secret under **Cannot** be left out ("a medical image from a squatting app"), and the design given does not provide it.
The page's verdict may well survive: the fix looks small (theory). But the page has to name a form that works. A
candidate the fix row should weigh, not prescribed here: a fixed page port, and the app ends if its bind fails; plus one
per-launch token that the app gives the web view through `CookieManager` and that both `AssetServer` and the relay
require. Cookies are not port-scoped: **source**, RFC 6265 §8.5, "Cookies do not provide isolation by port. If a cookie
is readable by a service running on one port, the cookie is also readable by a service running on another port of the
same server." (read 2026-12-25). Another candidate: the transport file served through `shouldInterceptRequest`. Only the
nested worker's imports failed there (`viewer-in-app-shell.md` setup run 5, *derived*).

## Major

**M1. The first usable version leaves out what §6 says cannot be left out.** "First usable version: steps 1–4". But
noticing is step 5, and §6 lists "noticing (it is the point of the app)" under **Cannot**. Either the first usable
version is steps 1–5, or noticing moves out of **Cannot**. The reader of steps 1–4 gets the browser's recovery
(*derived*): the relay's WebSocket to the page stays open across a network loss. The page waits on its own stall watch
(`stallMs: 3000`, `downloader.js:31` on `claude/release-v0`) and then re-dials the loopback, which re-dials QUIC.

## Minor

* **m1.** Queue-row names in `docs/` (`CLAUDE.md` §Names): `LINK-CARRIER-OFF-MAIN` (§1's table), `NATIVE-TRANSPORT-ARMS`
  and `NATIVE-TRANSPORT-ARMS-CHANGE` (§4, §6).
* **m2.** Kotlin is "about 100" in §Answer (line 21) and "about 110" in §4 and the plain words.
* **m3.** §2 cites "`carrier/src/lib.rs` `run`". At `b9af2ae54` that is `lab/viewer-shell/android/carrier/src/lib.rs`, and
  the top-level `carrier/` is another crate. That carrier is also the link the first version drops. The fact that matters is the relay's: it
  accepts the page's WebSocket (`lab/loopback-relay/src/main.rs:96`) before it dials QUIC with no deadline (`:109-112`).
  So on a UDP-dropping network the page sees an open session that stays silent. Its stall watch then condemns the session
  and re-dials, up to `tries: 6`, each re-dial a new handshake left running to quinn's 30 s. So the page ends on its own
  tries, not at one 30 s timeout (*derived*). "No picture" holds.
* **m4.** §2's TCP path ("about 30 lines; `tokio-tungstenite` is already the relay's"): the relay's dependency is
  `default-features = false, features = ["handshake"]` (`lab/loopback-relay/Cargo.toml`), with no TLS client. A `wss`
  upstream adds a rustls connector feature and step 2's CA verification. The count omits that dependency change (theory, still small).
* **m5.** The brief's *Checked by* asks for every count to be recomputed from a named commit. The ~100 lab lines of
  `MainActivity.kt` (and the 134 left) were counted "by hand". Name the deleted lines (their numbers, or a patch) so the
  count can be recomputed.
* **m6.** The rule should say that the `#[cfg(test)]` line above `mod tests {` is not counted. With it counted, my
  reader gets 221 and 311. Without it, every count of §4 and §7 holds: 220, 310, 133, 232, 36, 39, 14, 239, 188, 191.
* **m7.** On iOS the reader-visible costs that `viewer-in-app-shell.md`'s verdict names are missing from §6 and §7: the
  page is never cross-origin isolated, and below iOS 26 the cache does not last between visits. Name iOS 26 as the
  floor, or name the cache's loss.
* **m8.** Signing with no Mac is one of the owner's two questions, and it is left as *theory* ("Apple's and GitHub's
  signing pages not read"). A sourced answer would let the owner decide it.

## Held (rechecked)

* quinn-proto 0.11.19, verbatim at the lines cited: `cmp::max(timeout, 3 * self.pto(space))` (`connection/mod.rs:1991`);
  the reset at the first ack-eliciting packet (`packet_builder.rs:243-245`); `max_idle_timeout: Some(VarInt(30_000))`
  (`config/transport.rs:376`); `initial_rtt: Duration::from_millis(333)` (`:384`).
* `head.js:45`'s fallback for `ts` only, and `downloader.js:990`, which needs `unreached`. `MainActivity.kt:104` names
  the server's origins in the CSP only for `ts`.
* The link ratios: on `claude/link-total-cost`, `docs/app/evidence/link-total-cost.md` gives `ws` 0.96 and 1.02, and
  0.94 and 1.00 with decode on; the port 1.18 and shared 1.30 after the carrier moved off the main thread; the scheme
  1.07 and 1.03 against `ws`. The verdict of `native-transport-arms.md` §11 is quoted in its own sense.
* `websocket-fallback.md` §B gives the 475 ms and RFC 8305.
* With the loopback link, the native part carrying TCP is the simpler fallback, as the page says: no simpler form found.

## What a reader would miss first in the version proposed

On Android, if step 4 is built as worded, the reader would miss their cache. The series they read yesterday downloads
again at every launch, and their presets are forgotten (B1 c). Kept on its fixed port, the page loses nothing the
reader can see at first. The cost is unseen: another app on the phone can read the page's transport file, and with it
the frames (B1 a). Then, at the first network change, the reader of steps 1–4 sees the browser's 3 s stall and re-dial,
not the app's noticing (M1).

## Fix rows

PAGE-KEPT-WHOLE-FIX (B1, M1, m1–m7; m8 if a source is found) and PAGE-KEPT-WHOLE-FIX-REVIEW are appended to
`docs/queue-measure-2026-12-22.md`.

Gate: not run. This review changes no branch; the page's branch is unchanged at `95c8959a0`. CI did not run.

## In plain words, for the owner

The page's answer, a small shared Rust piece plus a little Kotlin and Swift, still looks right. Its link choice and its
numbers check out against the pages and the code it cites. One thing in it is wrong on Android: there the app serves
the viewer page itself from a small web server inside the phone. Other apps on the phone can reach that server too. So
the secret the page proposes to hand out through that server would be readable by them, and an app that grabbed the
server's port first could show a false page. The page's own alternative, a new port at every launch, would make the
viewer forget its cache and settings each time the app opens. A small fix probably exists: one secret cookie that both
inside servers check, and a fixed port the app refuses to run without. The page must name it, and count it. Also, its
first usable version leaves out the noticing of network changes that it calls the point of the app. A short fix row
corrects both before the app order takes the page in.
