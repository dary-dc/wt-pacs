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
Re-checked 2026-12-20 at Chromium 160, Firefox 162.0.1 and Safari 27.3, every platform and native networking: §6.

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
  each with where quinn sees the client now and `unix_ms` (wall clock). quinn 0.11 exposes no
  connection ID and no migration event, so **a move is one session at two places**. Since 2026-12-22 a row holds no
  address: `client_address` numbers each distinct address in order of first sight in the process, beside
  `client_port` and `client_family` (`server/telemetry/src/path.rs`); a port change, an address change and a re-dial
  from another network stay told apart. The product's log is unchanged.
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
# corrected 2026-12-22: at the release the server also wants --allow-origin http://localhost:8792 (its origin check)
WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=200 WTPACS_PATH_TELEMETRY_PATH=path.jsonl \
  cargo run --release -p series-server --features telemetry -- --port 4433 --series <series>.sbnd \
  --cert-pem server/dev-cert/cert.pem --key-pem server/dev-cert/key.pem --allow-origin http://localhost:8792
# the laptop: the page over USB, so it is localhost (a secure context); the session goes over the air to the host
echo '{"wt_url": "https://<host>:4433/", "cert_sha256": "<the host's cert_sha256>"}' > client/dev-transport.json
python3 server/dev-server.py --port 8792 &
adb reverse tcp:8792 tcp:8792
# the clocks: the phone's and the host's, printed together, should agree within a few hundred ms (2 s at most)
adb shell date +%s%3N; ssh <host> date +%s%3N
python3 lab/session-survival/handover.py run --package <the browser under test> --base http://localhost:8792 --out handover.jsonl \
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
*Fixed 2026-12-22* (*measured*, this dry run, both arms interleaved, 3 rounds an arm): silence is now counted from the
oldest work still owed, and the re-dial comes 3 010–3 019 ms after the cut, against 6 418–6 435 ms for the release
([`stall-at-a-reading-pace.md`](stall-at-a-reading-pace.md)).

## 6. By platform, at today's versions (2026-12-20)

*2026-12-20. **Documents and sources only: nothing was run, no device tried.** The question: which platforms keep a
connection across a network change, and on what conditions. The working claim it was set to verify or refute: "in a
browser, HTTP/3 migrates only in Chrome on Android, and only with a request in flight; WebTransport migrates nowhere."
Every quotation is verbatim, fetched 2026-12-20; source code at a named tag, each file with the sha256 prefix of the
fetched text. Labels as above, plus **derived** (follows from a quoted source by a step written out) and **theory**
(expected, not read through). The versions: Chromium 159 (the bulk of stable) and 160 (a rollout), source read at
`160.0.8195.60` and the decisive facts re-read at `159.0.8154.112`. Google's version-history API, releases serving now
(fetched 2026-12-21 13:56 UTC): Android `159.0.8154.107` at fraction 0.4975, `.109` and `.112` at 0.24875 each,
`160.0.8195.60` at 0.0025; Android WebView `159.0.8154.107` at 0.995, `160.0.8195.60` at 0.0025; Windows and macOS
`159.0.8154.113` at 1, `160.0.8195.44` at 0.005, `160.0.8195.45` at 0; Linux `159.0.8154.112` at 1. Edge desktop
`159.0.4402.72` (its release notes, 18 December 2026); Firefox `162.0.1` (tag `FIREFOX_162_0_1_RELEASE`, desktop and
Android, Mozilla's product-details); Safari 27.3 (its features post, 14 December 2026); WebKit `main` at `a633ccc4`
(fetched 2026-12-20; no Safari tag maps to it in a document found). Corrected in place 2026-12-21 after its blind
review: Cronet's default (it was *derived* on, the file it cited sets it off), the version scope, where Safari offers
WebTransport, and the restated claim's next request; every source those corrections quote was fetched 2026-12-21.*

### 6.1 What still holds from §2–§4, re-read at today's tags

* **Chromium's default, unchanged at 160** (*source code*, `net/base/features.cc` `a5f37c0cc8ca`): "Network-change
  migration requires NetworkHandle support, which are currently only supported on Android (see
  NetworkChangeNotifier::AreNetworkHandlesSupported)." `kMigrateSessionsOnNetworkChangeV2` is `FEATURE_ENABLED_BY_DEFAULT`
  under `IS_ANDROID`, `FEATURE_DISABLED_BY_DEFAULT` elsewhere.
* **Chromium's WebTransport client, unchanged at 160** (*source code*): `net/quic/web_transport_client.cc`
  (`dc30f752811b`) builds every `https` session as a `DedicatedWebTransportHttp3Client`;
  `net/quic/dedicated_web_transport_http3_client.cc` (`a78377e91093`) creates its socket once in `DoConnect()`, bound to
  `target_network_`, under the same "consider unifying parts of this code with QuicSocketFactory" comment; the file has
  no `migrat` or `NetworkChange` symbol.
* **Firefox's bugs** (*tracker*, read 2026-12-20): 1910991 RESOLVED FIXED, last changed 2025-04-24; 1962425 *QUIC active
  connection migration* still NEW, last changed 2025-04-25. Nothing newer in Core › Networking names migration in its title.
* **Safari**: the features posts for 26.6, 27.0, 27.1, 27.2 and 27.3 name no WebTransport, QUIC, HTTP/3 or migration
  change (*document*, each searched).

### 6.2 New sources

**The condition in Chromium: a request in flight** (*source code*, tag `160.0.8195.60`).
`net/quic/quic_chromium_client_session.cc` (`40179ad50058`): on the network's loss, on a new default network
(`OnNetworkMadeDefault`) and on a write error, each path checks `if (!migrate_idle_session_ && !HasActiveRequestStreams())`
and closes the session with `ERR_NETWORK_CHANGED` (or, on a write error, "Write error for non-migratable session")
instead of migrating. `net/quic/quic_context.h` (`a6efb8f6292c`): "If true, an idle session will be migrated within the
idle migration period." `bool migrate_idle_sessions = false;`. In Chrome the value comes only from a field trial:
`components/network_session_configurator/browser/network_session_configurator.cc` (`8f4058362bc5`) sets it when the trial
parameter `migrate_idle_sessions` is `"true"`. A field trial's live value is Google's server configuration and is not
readable; the shipped default is off.

**Why Chromium's HTTP/3 moves and its WebTransport cannot** (*source code*, tag `160.0.8195.60`, read 2026-12-30). Both
clients send on a **connected** UDP socket, and on Linux `connect()` fixes the socket's source address
([`../../native/evidence/native-migration.md`](../../native/evidence/native-migration.md) §2), so either needs a new socket
to send from a new address. Only one of them opens it:

| | HTTP/3 session (`quic_chromium_client_session.cc`, `quic_session_pool.cc`) | WebTransport (`dedicated_web_transport_http3_client.cc`) |
| --- | --- | --- |
| its socket | connected, on all three branches (pool `:1293–1299`; `udp_client_socket.cc` `5a35a1bae0a4`, `:86`, `:116`, `:162`) | connected (`ConnectAsync`, `:825`) |
| hears a network change | yes, where the platform has network handles (pool `:2966–2970`) | no such symbol in the file |
| a new socket on a live connection | yes: created `:4502`, connected `:4538`, then QUICHE's `MigratePath` `:4726` | no: created only in `DoConnect()`, `:809` |
| a failed send | a migration is scheduled if the feature is on and the handshake is done (`HandleWriteError`, `:2445`) | the error is returned (`:1198`) and passed to QUICHE (`:1206`), which closes the connection silently (`quic_connection.cc:4221` at `848d07c2`) |

Both hand their packets to the same writer, `quic_chromium_packet_writer.cc` (`66ba93340c1e`), whose comment on a failed send
says its delegate "may be able to migrate and rewrite packet on a new socket" (`:189–191`): the choice is the delegate's.
It is not QUICHE's either: `QuicPacketWriter::WritePacket` receives both addresses, and Chromium's writer ignores them and
writes to its connected socket (`:145–181`). **Not found**: any statement of why the WebTransport client has none of this.
That the code belongs to the pooled sessions and was never carried over is *theory*.

**Desktop Chromium on an address change** (*source code*). `net/quic/quic_session_pool.cc` (`759e96f51033`),
`OnIPAddressChanged`: "Do nothing if connection migration is turned on." Off (desktop), it closes or marks going-away
only if `close_sessions_on_ip_change` or `goaway_sessions_on_ip_change`, both `false` in `quic_context.h` ("If true, all
QUIC sessions are closed when any local IP address changes.") and set only by a field trial. Separately, `quic_context.h`:
"If true, sessions with open streams will attempt to migrate to a different port when the current path is poor."
`bool allow_port_migration = true;`, on every platform; `OnPathDegrading()` calls
`MaybeMigrateToDifferentPortOnPathDegrading()`, which probes a new socket to the same server. *Theory, not read through:*
on desktop that probe's socket follows the OS's current route, so an HTTP/3 connection with a request open might land on
the new interface by port migration after a network change; nothing here says it does, and no document claims it.

**Android WebView** (*source code*). The WebView build is an Android build, so the `IS_ANDROID` default above applies to
it (*derived*). None of `android_webview/browser/aw_field_trials.cc` (`31a9df536541`), `aw_browser_context.cc`
(`a76a3a2f3886`), `android_webview/common/aw_features.cc` (`4fbc9ea95fb9`) or `aw_content_browser_client.cc`
(`1d001b51c04e`) overrides the migration feature; `aw_browser_context.cc` sets
`context_params->quic_idle_connection_timeout_seconds = 300`. Other WebView files were not searched.

**HttpEngine** (Android's platform HTTP stack, `android.net.http`, API 34; *document*, the reference "Last updated
2026-12-17 UTC"). `ConnectionMigrationOptions.Builder.setDefaultNetworkMigration`: "Sets whether to enable the possibility of
migrating connections on default network change. If enabled, active QUIC connections will be migrated onto the new
network when the platform indicates that the default network is changing." `setPathDegradationMigration`: "Sets whether to
enable the possibility of migrating connections if the current path is performing poorly. Depending on other
configuration, this can result to migrating the connections within the same default network, or to a non-default
network." `setAllowNonDefaultNetworkUsage`: "Requires setting setPathDegradationMigration(int) to MIGRATION_OPTION_ENABLED
to have any effect." `MIGRATION_OPTION_UNSPECIFIED`: "Option is unspecified, platform default value will be used." The
document does not state the platform default. The package's classes (`HttpEngine`, `UrlRequest`, `BidirectionalStream`,
…) include no WebTransport.

**Cronet** (the same stack as an app library; *source code*, `components/cronet/android/api/src/org/chromium/net/ConnectionMigrationOptions.java`
`0632dd920048`): the same options plus `migrateIdleConnections`, marked `@Experimental`: "If set to true, idle connections
will be migrated too, as long as they haven't been idle for too long." `components/cronet/url_request_context_config.cc`
(`1417eaabc543`) maps them onto the session pool's `migrate_sessions_on_network_change_v2` and `migrate_idle_sessions`.
Cronet's default for network-change migration is **off**: the same file, lines 963-965, sets it before the app's
experimental options apply (*source code*, tag `160.0.8195.60`; the same lines at `159.0.8154.112`): "// Explicitly
disable network-change migration on Cronet. This is tracked // at crbug.com/1430096."
`quic_context->params()->migrate_sessions_on_network_change_v2 = false;` *Theory*: HttpEngine's platform default is off
too, if HttpEngine is built from this file (not read). No WebTransport API in Cronet's public classes (*not found*).

**Firefox, what a network change does** (*source code*, tag `FIREFOX_162_0_1_RELEASE`). `modules/libpref/init/StaticPrefList.yaml`
(`7526de88bab5`): `network.http.move_to_pending_list_after_network_change`, `value: true`.
`netwerk/protocol/http/nsHttpHandler.cpp` (`7a4b2f3c546d`): on `NS_NETWORK_LINK_TOPIC` it calls
`mConnMgr->VerifyTraffic()`. `netwerk/protocol/http/ConnectionEntry.cpp` (`2438c7dc474e`), `VerifyTraffic()`: every active
HTTP/3 connection (`HttpConnectionUDP`) goes to `MakeConnectionPendingAndDontReuse(connUDP)`. `Http3Session.cpp`
(`e089622650e2`), `DontReuse()`: `mShouldClose = true;` and `Close(NS_OK)` at once only `if (HasNoActiveStreams())`; the
file has no `migrat` or network-change symbol. So (*derived*): an idle HTTP/3 connection closes at once, one with open
streams keeps them on the old socket, is never migrated, and closes when they end; new requests open a new connection.
`ConnectionEntry.cpp` notes a WebTransport connection's pooling: "A WebTransport connection reports CanReuse()==false for
its whole lifetime (pooling is disabled while it carries a WebTransport session)". Whether a WebTransport session counts
as an active stream there was not read (*theory*: it does, so it rides the old path until that path fails). Android
(Fenix) runs the same Gecko networking; bug 1993595 (NEW, last changed 2026-12-17, *tracker*) names this pref on Fenix.
Bug 2054388 (UNCONFIRMED, 2026-11-17, *tracker*): "HTTP/3 connections not invalidated after macOS sleep/wake or network
change; requests hang indefinitely on dead QUIC sockets"; a report, not confirmed.

**Apple's native networking** (*document*). WWDC22 *Reduce networking delays for a more responsive app* (session 10078,
<https://developer.apple.com/videos/play/wwdc2022/10078/>): "When a device moves from Wi-Fi to cellular, it takes time to
reestablish new connections and that can make your application stall. Using connection migration eliminates those
stalls. To opt in, set the multipathServiceType property to .handover on your URLSession configuration, or on your
NWParameters." Its code, titled "Enable connection migration on URLSessionConfiguration for HTTP/3" and "Enable
connection migration on NWParameters for QUIC": `configuration.multipathServiceType = .handover` and
`parameters.multipathServiceType = .handover`. Apple's reference, `NWParameters.MultipathServiceType.handover`: "Enable
multipath, but only use other interfaces when the primary interface is lost."; `URLSessionConfiguration.MultipathServiceType.handover`:
"A Multipath TCP service that provides seamless handover between Wi-Fi and cellular in order to preserve the connection.
Specify this option for long-lived or persistent connections. You must also set the
com.apple.developer.networking.multipath in the Xcode Capabilities pane for your app." The default: "The default value is
none, meaning Multipath TCP is disabled." Whether the entitlement is also needed for QUIC's handover is not stated. No
public Network.framework or URLSession WebTransport API in Apple's reference (*not found*: `NWProtocolQUIC` and its
options, no WebTransport entry under Network).

**WebKit (Safari, WKWebView, every iOS browser)** (*source code*, `main` at `a633ccc4`).
`Source/WebKit/NetworkProcess/cocoa/NetworkSessionCocoa.mm` (`f28672222aa1`) builds the `NSURLSessionConfiguration` and
never sets `multipathServiceType` (its one `multipath` is a metrics field); `NetworkDataTaskCocoa.mm` (`1854cf19bd14`)
neither. `Source/WebKit/NetworkProcess/webtransport/cocoa/NetworkTransportSessionCocoa.mm` (`5f933988d52e`) builds the
session from `nw_parameters_create_webtransport_http(...)` and `nw_connection_group_create(...)`, and has no multipath,
handover or migration symbol. So (*derived*): WebKit leaves both at Apple's default, `none`, which by WWDC22 is not opted
in to migration; what CFNetwork does beneath that default is closed (*not readable*). Where Safari offers WebTransport
at all (*source code*): `Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml` (`a96face0c1c5`) gives
`WebTransportEnabled` the default `WebKit::defaultWebTransportEnabled()`; `Source/WebKit/Shared/WebPreferencesDefaultValues.cpp`
(`1497c83aa99a`) returns true when built for macOS or iOS 27 or later (`HAVE(WEBTRANSPORT_WITHOUT_SOFT_LINKING)`,
`Source/WTF/wtf/PlatformHave.h` `d7eb2de24fec`), and on 26 only when the OS provides
`nw_parameters_create_webtransport_http` and the other Network.framework functions it lists: "This makes it so TahoeE+
has WebTransport, even if a TahoeA SDK was used to build WebKit."; false elsewhere. So (*derived*, at `main`, not a
Safari tag): Safari on macOS and iOS 27 has WebTransport on by default, on 26 only with a late enough OS. The App Store Review Guidelines
(last updated 16 October 2026), 2.5.6: "Apps that browse the web must use the appropriate WebKit framework and WebKit
JavaScript. You may apply for an entitlement to use an alternative web browser engine in your app. Learn more about these
entitlements for the EU and Japan." So Chrome, Edge and Firefox on iOS are WebKit outside those entitlements.

**Edge and Samsung Internet.** Edge's stable release notes (to 159.0.4402.72, 18 December 2026) and its policy list name
no QUIC migration; the policy `QuicAllowed` ("Allow QUIC protocol") is the only QUIC switch found (*document*). Samsung
Internet's release notes stop at 23.0.1.1 (30 November 2023) and last name a Chromium base at 14.0 ("Web engine is
upgraded to Chromium 87.4280"); no migration, QUIC or WebTransport entry (*document*). Both rows below are Chromium's,
**derived** from their being Chromium builds and not confirmed by a document of theirs.

**The server's part** (*document*, RFC 9000 §9.3): "Receiving a packet from a new peer address containing a non-probing
frame indicates that the peer has migrated to that address." The server must route by connection ID rather than by the
client's address (the half-the-time loss behind more than one worker, `h3-fetch.md` §A network change), must not send
`disable_active_migration` (Chromium honours it: `MaybeMigrateToDifferentPortOnPathDegrading` stops on
`connection_migration_disabled_`, "Migration disabled by config"), and validates the new path. Ours allows it:
`quic.migration(true)` in `server/src/transport/server.rs`, one endpoint a socket.

### 6.3 The table

"Migrates" means a live connection keeps its streams on a new network. Native networking on desktop: none, by the brief.

| platform, engine | HTTP/3 `fetch` | WebTransport | native networking |
| --- | --- | --- | --- |
| Chrome on Android (Chromium 159 / 160) | **migrates** on the OS's default-network signal, **only with a request stream open**; idle closes with `ERR_NETWORK_CHANGED` unless a field trial sets `migrate_idle_sessions` (*source code*, §6.2) | **no**: dedicated client, socket bound once, no migration path (*source code*); every switch `died` on one S23, Chrome 158 (*measured*, `h3-fetch.md` §A network change) | HttpEngine (API 34) / Cronet: **migrates when the app enables** `setDefaultNetworkMigration` (*document*); Cronet's default off (*source code*), HttpEngine's not documented (*theory*: off); idle needs Cronet's experimental option; no WebTransport |
| Edge on Android | as Chrome (*derived*, no Edge document) | as Chrome (*derived*) | as above |
| Samsung Internet on Android | as Chrome (*derived*; base version not documented since 2021) | as Chrome (*derived*) | as above |
| Android WebView in an app (159 / 160) | as Chrome: the `IS_ANDROID` default, no override in four WebView files (*source code*, *derived*) | as Chrome (*source code*: the same client) | as above |
| Chrome on Windows, macOS, Linux (159 / 160) | **no network-change migration** (feature off, "only supported on Android"); the connection is left alone on an address change. Port migration on a degrading path with streams open is on everywhere; whether it carries a connection to a new interface: *theory, not read* | **no** (*source code*) | none |
| Edge on Windows, macOS, Linux (159) | as desktop Chrome (*derived*) | as desktop Chrome (*derived*) | none |
| Firefox on desktop and Android (162.0.1) | **no**: on a link change the connection is marked don't-reuse; open streams stay on the old socket, new requests get a new connection (*source code*); migration proposed, bug 1962425 NEW (*tracker*) | **no** migration path (*source code*: none in `Http3Session.cpp`); whether the session survives on the old path is *theory* | none on desktop; Android apps as above |
| Safari on macOS and iOS (27.3, WebKit `a633ccc4`) | **not opted in**: WebKit leaves `multipathServiceType` at `none` (*source code*); beneath it closed (*not readable*) | **not opted in**: no multipath on its Network.framework parameters (*source code*); closed beneath; offered on macOS and iOS 27, on 26 only with a late enough OS (*derived*, §6.2) | URLSession (HTTP/3) and Network.framework (QUIC): **migrate when the app sets** `multipathServiceType = .handover`, "only use other interfaces when the primary interface is lost" (*document*); no public WebTransport API |
| every browser on iOS | as Safari: WebKit by guideline 2.5.6, outside the EU and Japan entitlements (*document*) | as Safari | as above |
| WKWebView in an app | as Safari (*derived*: the same network process); no WKWebView setting for it found (*not found*) | as Safari | as above |

In every row the server must keep a moved connection: route by connection ID, not send `disable_active_migration`,
validate the new path (RFC 9000 §9).

### 6.4 The claim, as it stands

**Held, with scope** (Chromium 159 and 160, Firefox 162.0.1, WebKit `main` 2026-12-20, Safari 27.3's notes; no device beyond
the one phone measured earlier): *in a browser, HTTP/3 migrates on a network change only in Chromium on Android*
(Chrome, Android WebView, and by derivation Edge and Samsung Internet), *and only while a request stream is open*,
unless Google's field trial turns on idle migration, which is not readable. In plain words: Chromium on Android moves a
connection that has any request open at the switch, an on-demand ask as much as a download (`HasActiveRequestStreams()`
counts every open request stream), and closes an idle one with `ERR_NETWORK_CHANGED`. The next request then opens a new
QUIC connection on the new network (*source code*, `quic_session_pool.cc` `759e96f51033`): on the new default network
`OnNetworkMadeDefault` marks QUIC as not yet worked there (migration on), and `FinishCreateSession` then creates the session with
`require_confirmation = true` ("Wait for handshake confirmation before allowing streams to be created if either this
session or the pool require confirmation."). Whether that request still goes out in 0-RTT is not settled by the code read:
`quic_chromium_client_session.cc` (`40179ad50058`), `SetDefaultEncryptionLevel`, releases the waiting request at
`ENCRYPTION_FORWARD_SECURE` or `ENCRYPTION_ZERO_RTT` even with confirmation required (*theory*: 0-RTT when a ticket for
the server is cached; not read through). *WebTransport migrates in no browser*:
Chromium's client has no path to migrate, Firefox migrates nothing, WebKit does not opt in. Two refinements: Apple's
apps, not Safari, can opt in to migration with `.handover`; Android apps can with HttpEngine or Cronet. Neither offers
WebTransport, so for this product a moved session needs a native client on its own QUIC (*derived*); Cronet has
migration off unless the app turns it on. **What would
change it**: a migration symbol in `dedicated_web_transport_http3_client.cc` or `Http3Session.cpp`; a WebKit commit
setting `multipathServiceType`; a device reading on Safari or desktop Chrome across a network change.

**For the owner, in plain words.** When a phone leaves Wi-Fi, a web page's ordinary HTTP/3 download can keep going only
in Chrome-family browsers on Android, and only if a request was under way at that instant (any request, not only a
large download); an idle connection is closed, and the next request opens a new one on the new network. A WebTransport session, the
one our viewer uses, survives in no browser: every one drops it, and our client re-dials, as the phone already showed.
Apple's and Android's own networking can move a connection when an app turns it on, so a native app could keep its
session across the change, but neither offers WebTransport; it would need its own QUIC. Nothing here was run.
