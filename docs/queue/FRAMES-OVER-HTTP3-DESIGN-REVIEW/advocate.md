# The case for (a): WebTransport alone, with the WebSocket fallback

*Advocate's brief, 2026-12-23, written before the frames-over-HTTP/3 verdict. Labels: measured / derived / theory / source.*

## 1. What a re-dial costs, and what the client already keeps

* **Nothing needs the old connection** (theory): "every piece of state a reader depends on is in the downloader's records or in
  the server's shared store, and a re-dial rebuilds the rest" (`release-v0:docs/transport/evidence/network-change.md` l.10-12).
* **The phone's whole wait off Wi-Fi is 1.6-2.7 s, back 0.25-0.65 s** (measured, one phone, one carrier, 8 rounds):
  "the reader's longest wait 1 625-2 668 ms at the switch to mobile data, 251-647 ms back to Wi-Fi"
  (`release-v0:docs/transport/evidence/h3-fetch.md` l.474).
* **Of that, the re-dial's round trips are 0.1-0.3 s** (derived): "of which the re-dial's own round trips are about 0.1-0.3 s;
  the rest is the phone's switch `S` and the client's noticing `D`" (`network-change.md` l.13-14). The browser dial is
  "2.1-2.5 RTT with early SETTINGS" (measured, same file l.49); W's dial 372 / 354 ms on the host path, "about three round
  trips" (measured, `h3-fetch.md` l.57). A GET path saves one: "A death costs S a new connection, one round trip fewer than
  W's re-dial" (theory, `h3-fetch.md` l.491).
* **Owed asks are re-sent, nothing that arrived is asked twice** (source): `resume()` — "A new session, then exactly what the
  records still owe: nothing that arrived is asked twice" — then `reaskOwed()` (`release-v0:client/transport/downloader.js`
  l.656-668); a lost ask is re-asked after `RETRY_MS = 1000` (`client/view/controller.js` l.8-9).
* **Every fill completed on the phone** (measured): "Survival H1 and H2 (5 runs each), O (6), I (9), H3 (3): every fill completed,
  0 withheld; H3 noticed in 2 095-2 296 ms" (`h3-fetch.md` l.474-475).
* **The gap is a half-received frame, and it is small** (measured, relay): today it is re-sent whole (`fill-cut-cost.md` l.3-5);
  resending costs "≤ 11 ms median" on 30 kB, "≤ 60 ms" at 50 Mbit/s 40 ms, 0.10-0.55 s only on 262 kB-1 MB at 10 Mbit/s or 80 ms
  (`release-v0:docs/transport/evidence/fill-cut-cost.md` l.136-140). "Moving the connection, rather than reconnecting, saves
  little against our server: at best the resend of a picture half downloaded" (derived,
  `migrating-client-design:docs/native/evidence/migrating-client.md`, §For the owner).
* **On the fill, a GET wins no bytes** (measured, relay 20 Mbit/s): "Fill: WT ties H3 and beats HTTP/2 and WS"
  (`work-ledger:docs/queue/HTJ2K-TRANSPORTS-RUN.md` Result 3; table in `htj2k-transports:.../exact-frames-under-loss.md` §11,
  F 15.1 s WT / 15.3 s H3 at `b3-150`).

## 2. What (a) can do without a second wire

* **Notice sooner** (theory; code exists, lab-only): `networkChanged()` re-dials on `navigator.connection` `change` or recycles
  (`downloader.js` l.645-653, `cfg.networkChange`, off). Bound: "between `S` + 0.3 s and" today's (derived, migrating-client §3).
* **Make-before-break on Wi-Fi's return** (theory): `recycle()` dials "while the old one still delivers" (`downloader.js` l.625);
  predicted "no wait beyond the pre-switch median 76-102 ms" (migrating-client §3) against 0.25-0.65 s measured today.
* **Drop the transport-file fetch before each re-dial**: "adding two or three round trips (and up to 5 seconds if that fetch
  hangs)" (theory, `network-change.md` l.486-487) — larger than the round trip (b) saves.
* **Resume a half-received frame by offset**, open for design (`docs/transport/design.md` l.147-150): keeps (b)'s one real gain,
  for every browser and on the WebSocket too.
* **Planner fixes on WebTransport**: pause-with-resume, press "−1 321 ms ... LOSS, −827 ... DEEP18" (measured, relay,
  `EXACT-PAUSES-FILL.md` Result); HTTP's jump lead ×0.30-0.55 is "because our server finishes frames it has already started
  before answering" (`HTJ2K-TRANSPORTS-RUN.md`, owner note) — a scheduler fix, not a reason for a second wire.
* **The WebSocket fallback** is built, off (`design.md` l.61); it already covers a UDP-impaired network.
* **Outside Chromium on Android, (b) gives nothing at a switch** (source): migration is "only supported on Android"
  (`http3-switch.md`, Chromium's source); "Firefox opens a new connection after a network change" (`h3-fetch.md` l.592); Safari
  "not documented" (`connection-migration.md` l.94). Desktop: "A desktop runner never migrates" (`h3-fetch.md` l.481).

## 3. What (b) adds

* A second wire on the quinn endpoint: h3, h3-quinn, http deps; the lab's stand-in is 178 lines serving one file
  (`htj2k-transports:server/src/transport/lab_get.rs`), with no series naming, envelope or check; the product's would need them.
* The client: a ranged-fetch carrier, its retry (`Range: bytes=<have>-`, `Content-Range` checked, `h3-fetch.md` l.460-461), and
  one owner of "held" across two wires so no frame is fetched twice; a fill moving between wires on every switch.
* Discovery: `Alt-Svc` or forced QUIC; a request "still waiting for its headers" falls to HTTP/2 and "HTTP/3 is then skipped
  for 300 s" (source, `h3-fetch.md` l.452-455) — a TCP fill the design forbids "unless proven" (`design.md` l.61).
* Tests for both paths on every gate; Safari and Firefox exercising a path that buys them nothing; the comment and doc budget.
* It survives only with a request open: "an idle connection (closed on any switch, by source)" (`http3-switch.md` Verdict);
  at a reading pace "about 0.1-0.3 of switches find a GET in flight" (derived, migrating-client §3). Holding one open is more state.

## 4. What would make (a) lose, stated now

(b) is worth it if, **on a phone** (not the emulator), interleaved with (a) at its best (dial on `change`, make-before-break,
no transport-file fetch first): a fill crossing Wi-Fi lost shows the reader's longest wait below (a)'s by more than the
round trips (≥ 0.17 s, the bar migrating-client §5.7 uses), in most rounds, with cellular *not* already up; **and** the
reader's frames are large (≥ 262 kB) on slow or far links, where an offset resume on WebTransport would not close the gap;
**and** Android Chromium is a material share of readers who switch networks while reading. If the noticing `D` dominates
and only the OS-told HTTP/3 pool avoids it, (a)'s fixes cannot reach it, and (b) wins on Android.

## 5. Numbers likely to be misquoted

* "Moved 333-543 ms after the drop" (`http3-switch.md`, no-cellular run): an **emulator** whose cellular rises in 0.6-1.9 s,
  a stand-in server, a body paced 1 part/s; "no time here is a phone's". Not a reader's wait, nor comparable to 1.6-2.7 s.
* The return's move "4.1 to 4.8 s after it" — emulator too; the fetch kept flowing on cellular meanwhile, so not a wait.
* "40 of 40 carried": with a request always active; an idle connection closes.
* C1x "451 vs 125 ms" (`h3-fetch.md` l.49) is W's never-used session; on the release the single-frame lead is 30-60 ms
  (`SMALL-XFER-CAUSE.md` Result 3).
* fill-cut-cost's 0.10-0.55 s: after the re-dial, excluding the 3 s stall, a counterfactual on a loopback relay.
* 6.45 s WebTransport close after a cut: loopback. 1.6-2.7 s: the whole wait (switch + noticing + dial), one phone.
