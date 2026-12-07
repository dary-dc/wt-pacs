# Does a browser's WebTransport session survive a network change by QUIC connection migration?

*2026-12-06. **Documents and sources only: nothing was run, no device tried.** It asks what
the vendors and the standards say in their own documents, beside the source reading of 2026-12-06
(`claude/preview-vs-preview:docs/client/evidence/preview-vs-preview.md` §13.3, at `933000929`) and of
[`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival. Every quotation is verbatim, fetched 2026-12-06;
labels: **document** (a vendor's or a standard's published text), **tracker** (a vendor's bug tracker), **source code**
(a pinned file, sha256 prefix of the fetched text).*

**The answer (scope: Chromium 159, Firefox's tracker to 2025-04, Safari 26.4's notes; no device).** No vendor or standard
document says that a WebTransport session migrates on a network change, and none says it does not. The standards allow it:
the session rides a QUIC connection, and QUIC defines migration. The one vendor document that bears on it, Chrome's
platform-status entry, says WebTransport does not use socket pooling, and Chromium migrates only pooled sessions (source
code). So the application's re-dial stays the only survival a page can rely on. For HTTP/3 *requests* the browsers differ:
Chromium migrates pooled sessions by default on Android only (source code); Firefox opens a new connection after a network
change (tracker).

## 1. The standards: migration is the transport's, and the WebTransport layers say nothing about it

* **QUIC** (RFC 9000 §9, <https://www.rfc-editor.org/rfc/rfc9000.txt>), *document*: "The use of a connection ID allows
  connections to survive changes to endpoint addresses (IP address and port), such as those caused by an endpoint
  migrating to a new network." And: "An endpoint MUST NOT initiate connection migration before the handshake is
  confirmed". And: "If the peer sent the disable_active_migration transport parameter, an endpoint also MUST NOT send
  packets (including probing packets; see Section 9.1) from a different local address to the address the peer used during
  the handshake".
* **HTTP/3** (RFC 9114 §10.10 *Migration*, <https://www.rfc-editor.org/rfc/rfc9114.txt>), *document*: "Since a QUIC client's
  address might change during a connection (and future versions might support simultaneous use of multiple addresses),
  such implementations will need to either actively retrieve the client's current address or addresses when they are
  relevant or explicitly accept that the original address might change." HTTP/3 inherits migration; it adds no rule.
* **WebTransport over HTTP/3** (`draft-ietf-webtrans-http3-17`, 2 November 2026,
  <https://www.ietf.org/archive/id/draft-ietf-webtrans-http3-17.txt>), *document*: the word "migration" does not occur.
  A session ends with its stream or its capsule: "A WebTransport session over HTTP/3 is terminated when either of the
  following conditions is met: the CONNECT stream is closed, either cleanly or abruptly, on either side; or a
  WT_CLOSE_SESSION capsule is either sent or received." So a session lives as long as its QUIC connection carries its
  CONNECT stream, and whatever keeps that connection alive across a new address (RFC 9000 §9) keeps the session. On a
  reconnect: "Clients cannot initiate WebTransport sessions in 0-RTT packets, as the CONNECT method is not considered safe".
* **The W3C WebTransport API** (Editor's Draft, 4 December 2026, <https://w3c.github.io/webtransport/>), *document*: the
  word "migration" does not occur; pooling is the page's option ("There may be multiple WebTransport sessions on one
  connection, when pooling is enabled.").

## 2. Chromium

* **chromium.org** (<https://www.chromium.org/quic/>), *document*: "Key features of QUIC and HTTP/3 over TCP+TLS and HTTP/2
  include … Connection migration". The page names no platform and does not mention WebTransport.
* **Chrome Platform Status, the WebTransport entry** (<https://chromestatus.com/feature/4854144902889472>, its
  *ergonomics risks* field, entry last updated 2025-08-25), *document*: "The API does not use cookies, HTTP authentication
  or socket pooling. This would help us avoid unexpected interactions with the other elements of the network stack."
  The 25 WebTransport-related entries the platform-status search returns name no migration.
* **Chrome's developer article** (<https://developer.chrome.com/docs/capabilities/web-apis/webtransport>) and **the
  Chromium blog's HTTP/3 launch post** (<https://blog.chromium.org/2020/10/chrome-is-deploying-http3-and-ietf-quic.html>),
  *document*: neither mentions migration or a network change.
* **Where Chromium migrates, and by default where** (tag `159.0.8154.59`, today's stable), *source code*:
  `net/base/features.cc` (`5e6e0b2664c8`): "Network-change migration requires NetworkHandle support, which are currently
  only supported on Android", `kMigrateSessionsOnNetworkChangeV2` `FEATURE_ENABLED_BY_DEFAULT` under `IS_ANDROID`,
  `FEATURE_DISABLED_BY_DEFAULT` elsewhere; `net/quic/quic_context.h` (`a6efb8f6292c`) reads it into
  `migrate_sessions_on_network_change_v2` of the session pool's parameters. Chromium's own end-to-end check,
  `content/browser/network/quic_connection_migration_android_browsertest.cc` (`fd1b1a927f8a`), drives a `fetch` of a
  subresource, and: "Currently trybots skip this test because trybots disabled real networks."
* **The WebTransport client**, *source code*: `net/quic/dedicated_web_transport_http3_client.cc` (`13f494746974`, the same
  text §13.3 read) creates its socket once in `DoConnect()`, through the socket factory, with the comment "consider
  unifying parts of this code with QuicSocketFactory (which currently has a lot of code specific to
  QuicChromiumClientSession)"; it names no migration or network-change symbol.

## 3. Firefox

* **Bug 1910991**, *HTTP/3 connections do not survive network change, leading to resource loading failures* (RESOLVED
  FIXED, landed in mozilla-central 2025-01-08, <https://bugzilla.mozilla.org/show_bug.cgi?id=1910991>), *tracker*, the
  landed change's title: "After network change, move HTTP/3 connection to the pending list to ensure we always create a new
  one".
* **Bug 1962425**, *QUIC active connection migration* (NEW, last changed 2025-04-25,
  <https://bugzilla.mozilla.org/show_bug.cgi?id=1962425>), *tracker*: "Neqo, the Firefox QUIC implementation, supports
  active connection migration. … With https://phabricator.services.mozilla.com/D232499 we always create a new QUIC
  connection on network change. We might want to consider leveraging QUIC connection migration feature on network change
  instead."
* **MDN** (<https://developer.mozilla.org/en-US/docs/Web/API/WebTransport_API> and the constructor's page), *document*:
  no mention of migration.
* Whether the move to the pending list ends a WebTransport session riding that connection is not read.

## 4. WebKit

* **Safari 26.4's release post** (<https://webkit.org/blog/17862/webkit-features-in-safari-26-4/>), *document*: "Safari
  26.4 adds support for WebTransport" and "When the underlying network environment doesn't support QUIC, WebTransport can
  run over HTTP/2 and TCP as a fallback with the same API." No mention of migration or a network change.
* No WebKit document found on migration; the session is a Network.framework connection group (§13.3 there, *source
  code*), and the framework's behaviour is not readable from source.

## Verdict, with its scope

| | HTTP/3 request (the browser's pool) | WebTransport session |
| --- | --- | --- |
| standards | migration allowed (RFC 9000 §9, RFC 9114 §10.10) | allowed: nothing in draft-17 or the W3C draft forbids or requires it |
| Chromium 159 | migrates by default on Android, not on desktop (*source code*); chromium.org lists migration, no platform | no pooling (*document*, Chrome Platform Status); no migration path (*source code*) |
| Firefox | a new connection after a network change, migration proposed (*tracker*, to 2025-04) | not documented; not read |
| Safari 26.4 | not documented | not documented |

Not covered: any device, any shipping Safari's behaviour, Chromium after 159, Firefox's tracker after 2025-04. **What would
change it**: a vendor document or a release note naming WebTransport and migration; a migration symbol in
`dedicated_web_transport_http3_client.cc`; a phone reading across a Wi-Fi to mobile change.

## 5. The phone cell: Wi-Fi to mobile data and back under a live session

*Pre-registered 2026-12-07 by the queue row that built the tool, before any phone run; the run is local (the owner's
phone and an internet-reachable host) and belongs to the phone round's card.*

**The question.** When Chrome on an Android phone leaves Wi-Fi for mobile data in the middle of a series, does the
WebTransport session **move** (the server sees the same session at a new client address), **die** and get re-dialled
by the downloader, or neither; and how long does the reader wait at the switch.

**Theory** (from §2, *source code*, and not a device result). Chromium's WebTransport client opens its socket once and
has no migration path, so the session should **die**: the reader waits until the downloader notices (its 3 s stall,
or Chromium's own close, 6.55 s with data owed, [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Session survival),
then a cold dial on mobile data. Back on Wi-Fi the re-dialled session rides mobile data until Android tears that
network down; whether it dies a second time then is not predicted here (Android's linger is not sourced). A `moved`
round refutes the theory for this phone and this Chrome.

**The instrument.**

* The server, built with `--features telemetry`, writes one path row per session every `WTPACS_PATH_TELEMETRY_MS`,
  each with `remote` (the client's address as quinn sees it now) and `unix_ms` (wall clock). quinn 0.11 exposes no
  connection ID and no migration event, so **a move is one session with two `remote`s**. The product's log is
  unchanged.
* The page, [`../../../lab/session-survival/index.html`](../../../lab/session-survival/index.html)`?pace=MS`, asks for
  frame 0, 1, … one every MS ms, a reader stepping through, and keeps each ask's time and arrival. One arm, `built`
  (the downloader as shipped). *Corrected 2026-12-07* (MIGRATION-PHONE-CELL-REVIEW B2): at a reading pace `built`'s
  3 s stall cannot fire (*A finding on the way*, below), so it already gives a slow move as long as Chromium keeps the
  session; a `patient` arm (30 s) is the same client there, **predicted equal** and measured so in the dry run (the
  table), and is dropped. Whether the stall pre-empts a slow move in a fill, where it fires at 3 016 ms, is not this
  cell's question and is not queued. *Was:* "Two arms, interleaved, order rotated a round: `built` (the downloader as
  shipped) and `patient` (silence waited 30 s, so a session that would move has the time to; a `built` death beside a
  `patient` move would mean the re-dial cost the move)."
* [`../../../lab/session-survival/handover.py`](../../../lab/session-survival/handover.py) `run` opens the page in
  Chrome on the phone over adb, switches Wi-Fi off at 8 s and on at 20 s (`cmd wifi set-wifi-enabled`), stamps each
  switch on the page's clock, and writes a row a round; `summary` joins the rows with the server's path rows by wall
  clock, a session counted in the round that opened it, and prints a line a round with **an outcome a switch**:
  `moved` (a session's address changed at the server between this switch and the next, the span 2 s earlier for the
  clocks, below; no re-dial), `died` (a re-dial between this switch and the next), `kept` (neither: the switch never reached the session); `void` for the whole round (unfinished, or
  started off Wi-Fi). Each switch's wait is the longest ask from 2 s before it to 2 s before the next, beside the
  median wait before the first. *Corrected 2026-12-07* (MIGRATION-PHONE-CELL-REVIEW B1): the verdict was one a round
  over both switches, so a session that moved off Wi-Fi and died on the return printed `died`, the theory's answer.
  *Was:* "prints a verdict a round: `moved`, `died` (a re-dial), `kept` (one address, no re-dial: the switch never
  reached the session), or `void` (unfinished, or the round started off Wi-Fi). The wait is the longest ask from 2 s
  before the switch on, beside the median wait before it."

**Commands** (the laptop with the phone on USB, debugging on, mobile data on; the host reachable from both networks):

```bash
# the host: the series, its UDP port open; the cert's cert_sha256 is in the client/dev-transport.json this writes
server/scripts/gen_dev_cert.sh
WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=200 WTPACS_PATH_TELEMETRY_PATH=path.jsonl \
  cargo run --release -p series-server --features telemetry -- --port 4433 --series <series>.sbnd \
  --cert-pem server/dev-cert/cert.pem --key-pem server/dev-cert/key.pem
# the laptop: the page over USB, so it is localhost (a secure context); the session goes over the air to the host
echo '{"wt_url": "https://<host>:4433/", "cert_sha256": "<the host's cert_sha256>"}' > client/dev-transport.json
python3 server/dev-server.py --port 8792 &
adb reverse tcp:8792 tcp:8792
# the clocks: the phone's and the host's, printed together, should agree within a few hundred ms (2 s at most)
adb shell date +%s%3N; ssh <host> date +%s%3N
python3 lab/session-survival/handover.py run --base http://localhost:8792 --out handover.jsonl \
  --rounds 8 --fill <the series' frames> --pace <60000 / frames>
scp <host>:path.jsonl . && python3 lab/session-survival/handover.py summary handover.jsonl path.jsonl
```

Eight rounds cost about 12 minutes. Two joins cross clocks, each kept by network time: a round's rows are the laptop's
(`began`, `ended`, `handover.py`'s own clock) against the host's `unix_ms`, which needs them within a round's margin
(seconds); a switch's moves are the host's (`unix_ms`) against the phone's switch stamps, so each switch's span for a move is
shifted 2 s earlier (`CLOCK_SLACK_MS`): from 2 s before the switch to 2 s before the next. That holds a phone clock
up to 2 s ahead of the host's, and one behind it by up to the 12 s between switches less 2 s less the move's own time
(*derived*); network time keeps the two within a few hundred ms (*theory*; the command above prints both, and a gap
past 2 s means the round's moves are not to be trusted). A move before the first switch's span is printed in
`unclaimed_moves`, never dropped. Re-dials and waits are on the phone's clock alone and take no slack.
*Corrected 2026-12-07* (MIGRATION-PHONE-CELL-FIX-REVIEW B3: with no slack, a fast move with the phone 500 ms ahead
fell before its switch and the round printed `kept`, `kept`). *Was:* "a switch's span is the phone's (the page's
switch stamps) against the host's, which needs them closer than the time from a switch to the server's first packet
from the new address (*theory*: under a second, so a few hundred ms; the command above prints both)." *Corrected
2026-12-07* (m1). *Was:* "The phone and the host keep their clocks by network time; the join needs them within a
round's margin (seconds), not milliseconds."

**Dry run** (2026-12-07, *measured*, the tool's check, not the question's answer): one cloud host, headless Chromium,
the real server through `link_impair.py`; a synthetic 40-frame series of 100 KB frames, 20 Mbit, one ask every 250 ms;
[`../../../lab/session-survival/handover_dry.sh`](../../../lab/session-survival/handover_dry.sh) 3 rounds, rows in
[`../../../lab/session-survival/rows/dry-2026-12-07/`](../../../lab/session-survival/rows/dry-2026-12-07/).

| the relay's event | built | patient | the server's rows |
| --- | --- | --- | --- |
| two rebinds, at 3 s and 6 s (a new client port each) | 3 of 3 `moved`, no re-dial, longest wait 44–47 ms | 3 of 3 `moved`, 44–47 ms | each session at 3 addresses |
| a cut at 3 s (the path lost for good) | 3 of 3 `died`, re-dial at 6 447–6 454 ms | 3 of 3 `died`, 6 445–6 450 ms | the dead half sampled 30 s more, to the idle timeout |

**Rerun after the fix** (2026-12-07, *measured*, the same host, page and fixtures; Chromium 158; one arm, `built`, 2
rounds an event; rows in [`../../../lab/session-survival/rows/dry-2026-12-07-fix/`](../../../lab/session-survival/rows/dry-2026-12-07-fix/)):
two rebinds, 2 of 2 `moved`, `moved` (longest wait 44–49 ms); a cut, 2 of 2 `died` (re-dial 6 451–6 452 ms after it);
**a rebind at 3 s then a cut at 6 s, 2 of 2 `moved` then `died`** (re-dial 6 465–6 473 ms after the cut), the case the
round's single verdict printed `died`.

So the tool tells the three outcomes apart on one host, a switch at a time. The phone's answer needs the phone: nothing here moves a
real interface, and Chrome on loopback is not Chrome on Android. `handover.py run`'s adb half (the tab, the Wi-Fi
switch) has not run on a phone; its first round on one is its check.

**A finding on the way** (*measured*, the dry run above; mechanism from source). At a reading pace the downloader's
3 s stall never fires: each ask stamps `issuedAt` (`client/transport/downloader.js`, `ask()`), and the stall measures
silence from the later of the last byte and the last ask, so a reader asking every 250 ms keeps the silence under
3 s. Both arms re-dialled at Chromium's own close, 6.45 s after the cut, not at 3 s. In a fill (no new asks) the stall
fires at 3 016 ms (ARCHITECTURE §Detection by the bytes). Not fixed here; the cell measures what a reader gets today.
