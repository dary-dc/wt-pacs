# 2026-12-20: what a network change costs, and what connection migration is worth

Opened by the coordinating session at the owner's word. The standing rules of [`queue-2026-11-30.md`](queue-2026-11-30.md), its
amendments and the worker's procedure it cites ([`queue-2026-11-24.md`](queue-2026-11-24.md)) hold here unchanged, the review fix
loop included. Documents only: nothing is built or run, nothing holds the lab host, nothing is merged; the owner reads both studies
and then chooses what is measured.

Closes 2026-12-27 23:59 UTC.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| NETWORK-CHANGE-THEORY | 12-20 00:00 | — | `claude/network-change-theory` from `claude/migration-official`: `docs/transport/evidence/network-change.md`; its status file; draft PR | 12-24 12:00 |
| NETWORK-CHANGE-THEORY-REVIEW | 12-20 00:00 | NETWORK-CHANGE-THEORY done | blind; every derivation redone, every quote re-fetched; findings in its status file; not merged | 12-25 12:00 |
| NETWORK-CHANGE-THEORY-FIX (appended by NETWORK-CHANGE-THEORY-REVIEW, 12-20: blockers B1, B2; n1-n8) | 12-20 20:00 | NETWORK-CHANGE-THEORY-REVIEW done | `claude/network-change-theory`, pulled first; PR 576 updated; its status file; documents only, not merged | 12-24 12:00 |
| NETWORK-CHANGE-THEORY-FIX-REVIEW (appended by NETWORK-CHANGE-THEORY-REVIEW, 12-20) | 12-20 20:00 | NETWORK-CHANGE-THEORY-FIX done | blind; findings in its status file; not merged | 12-26 12:00 |
| APP-SHELL-OPTIONS | 12-20 00:00 | — | `claude/app-shell-options` from `claude/release-v0`: `docs/native/evidence/app-shell-options.md`; its status file; draft PR | 12-24 12:00 |
| APP-SHELL-OPTIONS-REVIEW | 12-20 00:00 | APP-SHELL-OPTIONS done | blind; every quote re-fetched; findings in its status file; not merged | 12-25 12:00 |
| MIGRATION-BY-PLATFORM (added 12-20 19:20 at the owner's word) | 12-20 19:20 | — | `claude/migration-by-platform` from `claude/migration-official`: a dated section of `docs/transport/evidence/connection-migration.md`; its status file; draft PR | 12-24 12:00 |
| MIGRATION-BY-PLATFORM-REVIEW | 12-20 19:20 | MIGRATION-BY-PLATFORM done | blind; every quote re-fetched; findings in its status file; not merged | 12-25 12:00 |
| APP-SHELL-OPTIONS-FIX | 12-20 00:00 | — | `claude/app-shell-options` (PR 575): APP-SHELL-OPTIONS-REVIEW's B1, M1–M3, m1–m3 closed in `docs/native/evidence/app-shell-options.md`; its status file | 12-25 12:00 |
| APP-SHELL-OPTIONS-FIX-REVIEW | 12-20 00:00 | APP-SHELL-OPTIONS-FIX done | blind; each finding's closure checked, every new or changed quote re-fetched; findings in its status file; not merged | 12-26 12:00 |

## Briefs

### NETWORK-CHANGE-THEORY

*Question.* When a reader's network changes, what does a reconnect cost against a migrated connection: in waiting, in bytes sent
again, and in what else is lost? *Two questions kept apart:* (1) does anything in the client or the server need the same connection to
survive; (2) what the reader waits. (1) is answered by reading the code, not by a time.
*Read first:* `claude/migration-official:docs/transport/evidence/connection-migration.md`; the phone's rows,
`claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/e-migration/`; `claude/h3-outage:docs/transport/evidence/h3-fetch.md`
§Outages and network changes; `docs/native/quic-compared.md` §4.5, §8.5. Extend them, repeat nothing.
*Deliver:* (a) every difference between the two, each with its source: a half-received frame, owed asks, the congestion restart, the
server place the old session keeps, several server processes, a new network without UDP, a login per session; look for more.
(b) The switches, sorted by whether the address changes and whether the old path is alive meanwhile, in both directions: Wi-Fi lost,
mobile to Wi-Fi, Wi-Fi fading, a carrier's address change, access point to access point, cell to cell, IPv4 to IPv6, VPN on or off.
Each is marked measure, derive or discard, with the reason. (c) For each switch kept, crossed with nothing asked, reading pace, one
large frame half received and a download running: the predicted wait, as a formula and a band, for WebTransport as it is, WebTransport
dialling at once on the change, HTTP/3 fetch, native QUIC reconnecting and native QUIC migrating. (d) The phone's 2026-12-10 waits split
into what its rows can show: the phone's own switch, detection, the dial, the first frame; say what they cannot. (e) The fewest
measurements that would change a decision, each with the result that would refute the theory.
*Rules out:* a measured claim without rows; a recommendation to change transport. *Checked by:* every number labelled measured, derived,
source or theory; quotes verbatim with dates.

### NETWORK-CHANGE-THEORY-FIX (appended by NETWORK-CHANGE-THEORY-REVIEW, 12-20: blockers B1, B2; n1-n8)

*Plan.* Decided: `docs/queue/NETWORK-CHANGE-THEORY-REVIEW.md` §Findings holds each finding with its source and the fix it asks;
documents only, on `claude/network-change-theory` (pulled first), nothing run. In order: B1 (one §2 row on who notices and which
network a move may use; `S`, `D` labelled an assumption; the HTTP/3 and native bands marked upper bounds; §Answer (2),
`docs/transport/design.md`'s handover line and the plain prose reworded), then B2 (per kept switch of §3 and per reader state, a
formula or "as Wi-Fi lost with term X changed", and a band or "no band: term X has no source or row"), then n1-n8 as written.
Checked by: every new number labelled, every new quote verbatim with its date, `scripts/check_links.py` clean; nothing else
changes. A session that wrote neither the study (7CvumxRP) nor its review (BepuuBZ8).

### NETWORK-CHANGE-THEORY-FIX-REVIEW (appended by NETWORK-CHANGE-THEORY-REVIEW, 12-20)

A session that wrote none of the study, its review or the fix: each finding closed or argued, every new quote re-fetched, every
new number and band recomputed, nothing else changed. Blockers left: the second round, then `blocked` for the owner.

### APP-SHELL-OPTIONS

*Question.* Could the browser client run inside an installed app, opened from a link, with a native QUIC connection under it, keeping
the page's code so that a return to the browser is cheap? Time-boxed: answer these and stop, "not found" being an answer.
(1) The shells: Electron, Tauri, Capacitor, Android WebView and WKWebView used directly; which platforms each covers. (2) In each, the
features the client needs: workers, WebAssembly, cross-origin isolation and SharedArrayBuffer (`client/transport/consumer.js` refuses a
page without isolation; Android WebView's state after the 2026-10 changes, from an official page), WebCodecs, OPFS, OffscreenCanvas,
WebGL2. Whether what needs SharedArrayBuffer could do without it. (3) How native code hands frames to the page: a WebSocket or HTTP server
on the device, an intercepted scheme, a message port; the copies each makes, any published throughput, the security of a local port.
Whether the client's WebSocket path (`docs/WIRE.md` §The WebSocket mapping) fits unchanged. (4) The QUIC libraries for the native part
on Android and iOS, from `docs/native/quic.md`, extended only on migration and how each learns of a network change. (5) A link that opens
the app: App Links and Universal Links, what happens when it is not installed. (6) Distribution and updates. (7) The rough work for each
option against a full native client, in parts, not days. (8) The smallest trial that would prove or refute the best option.
*Deliver:* one table of options, what rules each out, a recommendation and what decides it. *Rules out:* an option dropped on anything
but a sourced hard constraint. *Checked by:* official sources, verbatim, each with its date.

### APP-SHELL-OPTIONS-FIX

*Plan.* Decided: the findings in `docs/queue/APP-SHELL-OPTIONS-REVIEW.md` §Findings, on `claude/app-shell-options` (PR 575),
documents only. (1) B1: name `docs/transport/evidence/network-change.md` beside its branch's commit so
`scripts/check_links.py` is back to `claude/release-v0`'s count; run it and `scripts/check_personal_paths.sh`. (2) M1: R grows by
the app origin answering the page's root-relative metadata and transport-file fetches (a transport file naming the loopback
`ws_url` and the `ws` client), those fetches unmigrated, and the server's `--raw-quic`; say whether the client's code still
does not change. (3) M2: App Review 2.5.2 and 4.7 beside 4.2 in §6, quoted verbatim with the fetch date. (4) M3: Capacitor's
desktop and web written "not found" unless an official page says otherwise; the recommendation's wording follows. (5) m1–m3: S18's
update reported and the WebSocket gating's current state found or written "not found"; the allowlist's `@RequiresFeature` and
the probe's `isFeatureSupported`; quinn's `rebind` and its iOS status. (6) The line doc `docs/lines/native.md`. Options: none; a
finding the worker thinks wrong is answered in the status file with its source, not silently left. *Checked by:* the two scripts'
output in the status file; each change named against its finding.

### APP-SHELL-OPTIONS-FIX-REVIEW

*Plan.* Blind (a session that wrote neither the evidence nor the fix): each of B1, M1–M3, m1–m3 closed or answered with a source;
nothing else changed (`git diff af59be27a..` read whole); every new or changed quote re-fetched; `scripts/check_links.py` count
equal to `claude/release-v0`'s. Findings in its status file; not merged.

### MIGRATION-BY-PLATFORM

*Question.* Which platforms can keep a connection across a network change, and on what conditions? The working claim to verify or
refute: in a browser, HTTP/3 migrates only in Chrome on Android, and only with a request in flight; WebTransport migrates nowhere.
*Read first:* `docs/transport/evidence/connection-migration.md` (2026-12-06) and `claude/h3-outage:docs/transport/evidence/h3-fetch.md`
§A network change; re-check their claims at today's versions, repeat nothing that still holds.
*Deliver:* one table, a row per platform and engine: Chrome, Edge and Samsung Internet on Android; Chrome and Edge on Windows, macOS
and Linux; Firefox on desktop and Android; Safari on macOS and iOS, and every browser on iOS (they use WebKit); Android WebView and
WKWebView in an app. Columns: HTTP/3 fetch, WebTransport, and the platform's own native networking (URLSession and Network.framework on
Apple, HttpEngine or Cronet on Android, none on desktop), each with: migrates or not, on what condition (a request in flight, an idle
connection, the OS's signal, a setting), what the server must do, and the source with its date and version. Then the claim restated
as it stands, with its scope. *Sources:* vendor documentation, release notes, standards and source code at a named tag; a blog or
forum only beside a primary source. *Rules out:* a cell filled from inference without a label; "not found" is an answer.
*Checked by:* quotes verbatim with dates; source code by tag and file.

