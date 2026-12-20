state: done
started: 2026-12-20 19:21 UTC
heartbeat: 2026-12-20 19:26 UTC
by: BepuuBZ8
outputs: findings in docs/queue/NETWORK-CHANGE-THEORY-REVIEW.md; PR 576 at b09888154 reviewed; NETWORK-CHANGE-THEORY-FIX and -FIX-REVIEW appended

## Plan

Reviewing `docs/transport/evidence/network-change.md` at `claude/network-change-theory` b09888154 (PR 576), against
NETWORK-CHANGE-THEORY's brief and plan. Decided: findings only, in this file; not merged; blockers start the fix loop.
1. Code claims of §1/§2 (downloader.js, viewer.js, server.rs, series_tree.rs, WIRE.md, ARCHITECTURE.md) read at the tip.
2. Every quote re-fetched: RFC 9000/9002/9308, Chromium 159.0.8154.59 files (sha256 prefixes), Android NetworkCallback,
   WICG netinfo; verbatim or a finding.
3. Every number of §5 recomputed from the raw rows with my own script; §4 bands and the 1 MB slow-start sum redone.
4. The brief's deliverables (a)-(e) checked present; labels (measured/derived/source/theory) checked on each number.
Blocker: a wrong number or quote that moves a conclusion, a missing deliverable, a measured claim without rows.

## Findings

Read: `docs/transport/evidence/network-change.md` at `claude/network-change-theory` **b09888154** (PR 576), its design.md and
codecs-line edits, against NETWORK-CHANGE-THEORY's brief and plan. A session that wrote none of it (author `7CvumxRP`).

**B1 (blocker): the headline, §4's bands, design.md's line and the plain prose assume every transport pays the same `S + D`;
the sources say otherwise.** §Answer (2) and the owner's paragraph say the phone's switch and the browser's noticing are paid
"by a moved connection just the same". *Source* (Chromium `159.0.8154.59`, `net/quic/quic_session_pool.cc`, sha256
`1ea765b9c160`, fetched 2026-12-20): the HTTP/3 pool is told by the platform, `QuicSessionPool::OnNetworkDisconnected` "//
Broadcast network disconnected to all sessions." → `session->OnNetworkDisconnectedV2(...)`; `dedicated_web_transport_http3_client.cc`
(`13f494746974`) has no `NetworkChange` reference at all (0 matches), so WebTransport's `D` is the write error or the blackhole
close, HTTP/3 `fetch()`'s is the OS event. *Source* (Android `Network.bindSocket`, fetched 2026-12-20): "All data traffic on the
socket will be sent on this Network, irrespective of any process-wide network binding set by
ConnectivityManager.bindProcessToNetwork." So a native (or Chromium-pool) migration can use a network that is up but not yet
the default, and need not wait the whole `S` either. The file's own §6 item 5 allows migration saving > 0.5 s. **Fix**: add the
row "who notices, and which network a move may use" to §2; label `S`, `D` equal across stacks as an assumption (theory) in §4,
the HTTP/3 and native bands as upper bounds that use WebTransport's `D`; reword §Answer (2), design.md's handover line and the
plain prose to: a move waits for the phone's switch; whether it also waits for the browser's noticing is what §6 item 1 decides.

**B2 (blocker): deliverable (c) is incomplete.** The brief: "For each switch kept, crossed with nothing asked, reading pace, one
large frame half received and a download running: the predicted wait, as a formula and a band". §3 keeps seven switches
(three measure, four derive); §4 gives formulas for Wi-Fi lost only, a band only for Wi-Fi lost at reading pace, and prose for
Wi-Fi back. Wi-Fi fading, the two carrier changes, IPv4/IPv6 and VPN have none; the other three reader states have no band.
**Fix**: per kept switch, the formula (or "as Wi-Fi lost with term X changed", named) and a band, or "no band: term X has no
source or row", per reader state.

Non-blocking (each to fix in the same pass):
* **n1** §5 "0.01–0.04 s after it without one": recomputed −0.030 to +0.017 s off Wi-Fi, +0.020 to +0.024 s back (with the
  offset −0.751 to −0.697 s, as written). The conclusion stands.
* **n2** §1 and §2 say 28.6–29.0 s; §5 and the rows say 28.70–28.98 s.
* **n3** §5 Wi-Fi back "kept delivering for 5.2–5.6 s": the rows give 5.38–5.52 s (last frame after the switch).
* **n4** §5 "the frame waiting across it" is the first of two or three (frames 9–10, and 11 in round 7, off Wi-Fi); the later
  ones land 239–441 ms after `resumedAt`. Say "the first".
* **n5** §3 "in both directions": VPN on/off, IPv4/IPv6 and the carrier rows each hold both directions in one row; VPN off
  tears down the tunnel (the old path dies), VPN on does not. Split them.
* **n6** `T`'s lower end, `R` "on a warm HTTP/3 or HTTP/2 connection": after a change the origin's pooled connection is on the
  old network too (TCP does not move; an idle HTTP/3 one is closed, `migrate_idle_sessions = false`, the file's own §4), so
  `T` is nearer `3R`; and `followTransportFile`'s fetch has `deadlines.dialMs` = 5 s (`downloader.js`), so a hung fetch can add
  up to 5 s (theory). Raise the band's floor or say why `R` holds.
* **n7** `F` = 77 593 B is frame 37's; the waiting frames are 9–11 and 28. Use theirs or say why 37 stands for them.
* **n8** Native migrating, `R` for the probe: RFC 9000 §9.2 lets the client send non-probing frames from the new address at
  once, the server's answer held to the 3× limit until validated; the formula is an upper bound, say so.

**Checked right.** Every quote re-fetched 2026-12-20 and found verbatim, whitespace normalised: RFC 9000 §8 (3× limit), §9
("Clients are responsible…"), §9.4 (reset unless port-only); RFC 9308 §3.2, §9, §17; Chromium `159.0.8154.59` `quic_context.h`
(`a6efb8f6292c`: `migrate_sessions_early_v2 = false`, `migrate_idle_sessions = false`, `kMaxTimeOnNonDefaultNetwork` 128 s and its
comment), `features.cc` (`5e6e0b2664c8`), `dedicated_web_transport_http3_client.cc` (`13f494746974`, `OnWriteError` →
`connection_->OnWriteError`): all three sha256 prefixes match; Android `NetworkCallback.onLost`/`onLosing` (the ellipsis drops
", typically because there are no outstanding requests left for it."); the WICG netinfo use case. Code at b09888154:
`owedAsks`/`reaskOwed`/`resume`/`recycle`/`followTransportFile`/`epoch`/`prefixes`, `watch` on `online`/`offline`/`change`
re-reading silence only, `with_no_client_auth` (server.rs, websocket.rs), `SeriesRefusal::Changed`, ARCHITECTURE's 2.1–2.5 R,
4 004 ms, 12 of 16, "safe until the URL carries a credential". §5 recomputed from the raw rows with a script of my own: switch →
`resumedAt` 1 765–1 900–2 900 and 6 346–6 552–6 636 ms; first waiting frame 191–397 / 131–303 ms after; last frame before
2 221–3 343 / 970–1 179 ms; longest waits 1 625–1 697–2 668 and 251–459–647 ms; first RTT 49–61–111 / 33–37–48 ms; wait before
76–102 ms. The 1 MB slow-start sum (7 R against 6 R from 12 000 B) and every §4 band's arithmetic redone: they hold.
`scripts/check_links.py` on the branch: 0 unresolved. Deliverables (a), (b), (d), (e) present; no measured claim without rows; no
transport recommendation.

## Resume

2026-12-20 19:24 UTC: 19:55 UTC: quotes verbatim; §5 recomputed from rows (/tmp/rv/s/split.py, to be pasted in findings); code claims of downloader.js checked. Next: server-side claims, then findings B1 (D and S assumed equal across stacks) and nits into the status file.
2026-12-20 19:22 UTC: 19:40 UTC: quotes re-fetched (RFC 9000/9002/9308, Chromium 159 three files sha256 match, Android NetworkCallback, WICG netinfo): all verbatim. Next: code claims at b09888154, then §5 from the rows.
2026-12-20 19:21 UTC: 19:30 UTC: plan pushed. Next: code claims, quotes re-fetched, §5 recomputed from the rows (scratch script), then findings here.
2026-12-20 19:21 UTC: claimed. Next: the brief.

## Result

Done 2026-12-20: two blockers, fix loop started (NETWORK-CHANGE-THEORY-FIX, then -FIX-REVIEW); findings in §Findings above. Reviewed PR 576 at b09888154; documents only, nothing run, nothing merged.
B1: the study treats the phone's switch and the browser's noticing (`S + D`) as the same for every transport. Chromium's HTTP/3 pool hears the OS's disconnect (`QuicSessionPool::OnNetworkDisconnected`). WebTransport's client has no such hook, and a native app can bind a socket to a network that is not yet the default (Android `Network.bindSocket`). So "a moved connection waits just the same" is an assumption, not a result. It sits in the headline, design.md's line and the plain prose.
B2: deliverable (c) gives formulas and bands for Wi-Fi lost only. Five other kept switches and three reader states have none.
n1-n8: small number fixes (§5 offset-free placement −0.03 to +0.02 s, not 0.01-0.04; 28.7, not 28.6; 5.4-5.5 s, not 5.2-5.6), split both-direction rows, `T`'s floor (and a 5 s fetch timeout), the frame size used, the native probe.
Checked right: every quote re-fetched verbatim (RFC 9000/9002/9308, three Chromium 159 files, sha256 matching, Android, WICG), the code claims, every §5 number recomputed from the raw rows, the bands' arithmetic, and the link check (clean). The codecs line on the study's branch is left to the fix row; this row pushed only the ledger.
In plain words: the study is careful and its numbers hold. But its main message, that moving the connection would save little because a moved connection would wait for the phone and the browser just as long, rests on an untested assumption. Chrome's own HTTP/3 connections and a native app hear about a network change from the phone directly, and can sometimes use mobile data before it becomes the default. WebTransport in Chrome only learns when a send fails. The study's first proposed measurement settles which way it goes; until then the conclusion should say "maybe", and the fix row will make it say so.
