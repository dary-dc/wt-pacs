# First visit: round trips, HTTP/3 for the page, the transport on UDP 443 — evidence for a deployment design

Read 2026-12-23 from remote branches (fetch done). Host names, IPs and domains replaced by `<host>`; the rig's stand-in
names are given as their arm names. Labels as the sources use them: **measured**, **theory**, **derived**, **source**, **read**.

## Where things live

| branch | PR | base | state | holds |
| --- | --- | --- | --- | --- |
| `claude/first-visit-round-trips` | 698 | `claude/release-v0` | open, draft | loopback rig run, six arms, both deploy diffs |
| `claude/first-visit-h3-fair` | 700 | 698's branch | open, draft | §Re-run on the TUN plane (TCP pays slow start) |
| `claude/first-visit-h3-viewer` | 704 | 700's branch | open, draft | §On the product viewer (superset of the fair branch's file) |
| `claude/first-visit-port-hint` | 733 | 704's branch | open, draft | §The port's lookup (dns-prefetch to :4433) |
| `claude/first-visit-443` | 727 | `claude/release-v0` | open, draft | `WT_PORT=443` deploy setting, `udp-443.md` |
| `claude/first-visit-port-hint-build` | 737 | `claude/release-v0` | open, draft | the dns-prefetch hint rendered into the viewer by nginx's entrypoint |

No GitHub reviews, issue comments or inline comments on 698, 700, 704, 727, 733 or 737 (all six queried, all empty).
Reviews were done "blind" and recorded in the work ledger instead (PR 727 body: `claude/work-ledger:docs/queue/FIRST-VISIT-443-BUILD-REVIEW/findings.md`; PR 737 body: "reviewed blind, no blocker").

Diff fair vs viewer: the viewer branch only adds §On the product viewer (+129 lines), its run-viewer files, one rewritten
plain-words paragraph, and one line of `docs/transport/design.md` (the ports gap). The fair branch's text is otherwise identical.

## Today's deployment (read)

`docs/transport/evidence/first-visit-round-trips.md` §Step 1: "`deploy/nginx/entrypoint.sh` renders `listen 443 ssl; http2 on;` — TCP only;
`deploy/compose.yml` publishes the web container's `443` (TCP) and the server's UDP `4433`."
The image's nginx can do HTTP/3 (**measured** `nginx -V`): "`nginx version: nginx/1.29.8`, `built with OpenSSL 3.5.5 …` and `--with-http_v3_module`."

`claude/release-v0:docs/transport/design.md` line 185 (§Gaps), the only release line on the subject:
"ports 4433/4434 against UDP 443 on restrictive networks (in no document)". Nothing on release-v0's design.md about
first visit, Alt-Svc or an HTTPS record. Each branch rewrites that one line (quoted under §State of design.md below).

## Why the port costs a round trip (source → derived)

RFC 9460 §9.1 (quoted in `first-visit-round-trips.md` §Step 1 and `udp-443.md`): "if the scheme is \"https\" and the port is 443,
then the client's original QNAME is equal to the service name (i.e., the origin's hostname), without any prefix labels."
`docs/transport/evidence/udp-443.md`: "So a dial to `DOMAIN:4433` asks the new name `_4433._https.DOMAIN`, and a dial to
`DOMAIN:443` asks only what the page already asked." (**derived**). PR 733 measured it: the today arm asks
`_4433._https.<host>` (type 65) in 7/7 visits at every delay, at its dial.

## What a first visit costs, by milestone (measured, round trips = slope over 40/80/160 ms RTT)

Every rig: one 4-core cloud container, release image's nginx 1.29.8 (amd64 `sha256:3bcf852a…`), release `series-server`,
stand-in DNS one round trip per query (no caching resolver), cold profile, Playwright's Chromium, 7 rounds Williams-interleaved,
pre-registered. Milestones: `page`, `config` (the transport file), `dial` = session − config, `session`, `frame` (frame 0).

### A. Loopback rig, downloader page, no loss (PR 698, §Results; 126 visits, 13 VOID)

| arm | tls | page | config | dial | session | frame |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `today` (HTTP/2, transport on :4433) | 1.98 | 3.98 | 6.97 | 6.01 | 12.98 | 16.04 |
| `h3-alt-svc` | 1.96 | 3.97 | 6.94 | 6.07 | 13.01 | 16.22 |
| `h3-record` | 0.97 | 2.95 | 7.92 | 6.02 | 13.94 | 17.24 |
| `h3-record+wt-443` (2nd name/address) | 0.97 | 2.98 | 7.94 | 6.02 | 13.96 | 17.16 |
| `h3-record+wt-443+hint` | 0.96 | 2.98 | 7.99 | 5.02 | 13.01 | 17.58 |
| `today+wt-443` (page's own name, UDP 443) | 1.97 | 3.96 | 6.98 | 4.98 | 11.96 | 15.59 |

Rig bias, stated in the file: "the relay's TCP plane is relayed above TCP and pays no slow start … so every HTTP/2 arm here is
flattered past the page". The h3-record "loses two by the config" result is **superseded** by B. The other findings
(Alt-Svc alone, second name, hint, UDP 443 on the page's name) "were not re-run" on the fair plane.

### B. Fair TUN plane, downloader page (PR 700, §Re-run; 84 visits, 1 VOID, no drops)

Link: half RTT each way, 20 Mbit, 300-packet tail-drop queue; nginx TCP on CUBIC; browser and servers on one packet path.

| arm | tls | page | config | session | frame |
| --- | ---: | ---: | ---: | ---: | ---: |
| `today` | 1.00 | 4.01 | 9.04 | 15.08 | 17.45 |
| `h3-record` | 0.99 | 3.00 | 7.98 | 14.00 | 16.29 |
| `today-no-wasm-preload` | 1.01 | 4.03 | 7.00 | 13.04 | 15.59 |
| `h3-record-no-wasm-preload` | 1.00 | 3.00 | 6.49 | 12.50 | 14.50 |

h3-record − today, won: config "−34 6/6, −73 7/7, −162 7/7" ms; session "−34 6/6, −70 7/7, −160 7/7".

### C. Product viewer, fair TUN plane (PR 704, §On the product viewer; 84 visits, 1 VOID)

Queue dropped packets "in every visit at 80 and 160 ms" (the ~5 MB fill overruns the 300-packet queue), 1/28 at 40 ms.

| arm | page | config | frame | fill |
| --- | ---: | ---: | ---: | ---: |
| `reader-today` | 4.00 | 8.00 | 18.29 | 19.47 |
| `reader-h3-record` | 3.01 | 6.99 | 17.13 | 18.21 |
| `viewer-today` (lab hook) | 4.00 | 11.03 | 21.57 | 22.61 |
| `viewer-h3-record` (lab hook) | 3.01 | 10.05 | 18.45 | 20.30 |

reader pair, median ms and won at 40/80/160: page "−41 7/7, −81 7/7, −159 7/7"; config "−38 7/7, −78 7/7, −158 7/7";
frame "−12 7/7, −60 7/7, **−140 5/7**".

### D. Product viewer, the port's lookup (PR 733, §The port's lookup; 63 visits, no VOID; page HTTP/2 in all arms)

Queue drops in 41 visits (20/21 at 80 ms, all at 160 ms, none at 40 ms).

| arm | page | config | dial | shake | session | frame | fill |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `reader-today` (:4433) | 4.01 | 8.06 | 7.05 | 3.01 | 15.12 | 18.06 | 19.18 |
| `reader-hint` (:4433 + dns-prefetch) | 4.00 | 8.04 | 6.07 | 2.00 | 14.09 | 16.48 | 18.06 |
| `reader-wt-443` (page's name, UDP 443) | 4.00 | 8.05 | 6.04 | 2.01 | 14.11 | 16.67 | 18.22 |

hint − today dial "−43 7/7, −76 7/7, −158 7/7"; hint − wt-443 dial "−2 4/7, +5 2/7, −5 5/7" (a tie).

### Summary of savings on a first visit (each in its own scope)

| change | saves | evidence and scope |
| --- | --- | --- |
| Alt-Svc alone | nothing (every document HTTP/2) | A, loopback, measured |
| HTTP/3 page + HTTPS record `alpn=h3` | −1 RT on page and config on the viewer, won every paired round; frame 0 −1.16 by slope, not established (5/7 at 160 ms) | C, TUN 20 Mbit, measured |
| transport on UDP 443 of the page's name | −1 RT dial/session | A (loopback, −1.03 dial) and D (viewer, −1.01 dial), measured |
| dns-prefetch to `https://<host>:4433` | −0.98 RT dial, ties UDP 443 | D, measured |
| transport on 443 under a second name/address | 0 (pays the new name's lookup); + hint −1.00 | A, loopback, measured |
| dropping the decoder WASM preload | −2.0 RT session on HTTP/2, −1.5 on HTTP/3 | B; the product viewer already preloads none |

Not mutually exclusive in round trips: HTTP/3+record (page/config) and the hint (dial) act on different milestones.
Their combination has **not** been measured in one run (A's `h3-record+wt-443+hint` is a second-name arm on the flattered rig).

## Verdicts, verbatim, with scope

`first-visit-round-trips.md` §Verdict (loopback, scope "this rig, the downloader page, loopback, no loss"):
"**The transport on the page's own name at UDP 443 saves one round trip on the dial**, with no nginx change"
"**Alt-Svc alone buys nothing on a first visit.**"
"(a) and (c) on one address exclude each other (socket(7), derived); with HTTP/3 the transport at 443 needs a second address
and the hint, which ties the transport on its own port with the hint."

§Re-run Verdict (scope "this TUN plane at 20 Mbit, no loss, the downloader page, one container"):
"**Take the held diff** … With TCP paying its own slow start, HTTP/3 with the record keeps the round trip it saves to the page
through the config and the session, won in every paired round at every delay."
"**The earlier loss of two round trips was the rig's**, not nginx's HTTP/3".

§On the product viewer Verdict (scope "this TUN plane at 20 Mbit with its 300-packet queue, the viewer with a 12-frame synthetic series, one container"):
"**By the pre-registered rule, the third row: narrowed to the page and the config.** HTTP/3 with the record takes one round
trip off the viewer's page and its config, won in every paired round at every delay. The reader's first picture is
**1.16 round trips sooner by slope** (12, 60, 140 ms at 40, 80, 160), but it won 5 of 7 rounds at 160 ms, below the 6 the
rule asks: the gain on frame 0 is not established past the queue's drops".
"**The held diff stands as the fair re-run took it**".
"**The lab hook costs three round trips before the config** on either protocol".

§The port's lookup Verdict (PR 733 branch; scope "this TUN plane at 20 Mbit with its 300-packet queue, a stand-in resolver one round trip away, the viewer with a 12-frame synthetic series, one container"):
"**By the pre-registered rule, the first row: the hint wins the lookup back.** One `dns-prefetch` line to the transport's
origin in the viewer's HTML makes the dial on 4433 as short as the dial on UDP 443 of the page's name: −0.98 round trips
against today, +0.03 against 443, won in every paired round."
"**The lookup is no reason to move the transport to UDP 443.** With the hint, 4433 and 443 tie on the dial and the session;
the port's remaining case is reach (`udp-443.md`), not round trips."
"**Frame 0 comes about 1.4 to 1.6 round trips sooner** with either … at 80 and 160 ms every visit met the queue's drops."

`docs/transport/evidence/udp-443.md` §Which takes the port ("**derived**; provisional until a real network is tried"):
"**The page's HTTP/3, when both are on one address.** Its gain is measured on the product viewer, two milestones, every paired
round; a network that blocks UDP 443 costs it nothing a reader sees. The transport's gain is one DNS lookup, measured only on a
loopback rig; on UDP 443 it trades the networks that block 443 alone for those that open only 443, with no share of either
known, and a block there leaves no picture. The transport's setting stays for a deploy that does not serve the page over HTTP/3,
off by default."
(Written before PR 733 measured the 443 dial on the viewer too; 733's D table now also has it.)

## Why the two cannot share UDP 443 on one address (source → derived/theory)

`first-visit-round-trips.md` §Step 1, socket(7) `SO_REUSEPORT` then **derived**: "with it on both, the kernel spreads datagrams
between nginx and the server by hash, not by which connection they belong to, so a QUIC connection's packets can reach the wrong
process. nginx's HTTP/3 and the transport cannot share UDP 443 on one address: the transport on 443 needs a second address (and
name), or the server answering the page itself (not built)."
`udp-443.md`: "The HTTPS record must not advertise `h3` while the transport holds UDP 443 of that name: the browser would open
the page's own HTTP/3 to the series server (**theory** …). `deploy.sh` refuses the `Alt-Svc` form of that mistake; it cannot see
the record."

## Reach (source; no shares known)

`udp-443.md` §What a network sees: page falls back by itself (RFC 9460 §3, §7.1.1, §9): "A network that drops UDP 443 costs the
page its HTTP/3, not the page." The transport does not: "Chromium does not currently support HTTP/2 fallback"; "the product page
has no automatic WebSocket switch"; "a swallowed dial failed after 4 004 ms there (**measured**, headless Chromium)". One firewall
default blocks UDP 443 alone ("BOX-BLOCK-UDP443"); a default-deny firewall that opens HTTP/3 opens 443, not 4433 (derived).
"No source gives the share of either kind." `?client=ws` stays on TCP 4433, so it "does not reach a network that opens only the
usual web ports".

## The deploy changes

**`deploy-h3-held.diff`** (on 698/700/704 branches, not applied; `nginx -t`: "syntax is ok"): `entrypoint.sh` TLS_LISTEN gains
`listen 443 quic reuseport;` and `add_header Alt-Svc 'h3=":${TLS_PORT:-443}"; ma=86400' always;`; `compose.yml` publishes
`${TLS_PORT:-443}:443/udp` for web and passes `TLS_PORT`. The HTTPS DNS record (`<host> HTTPS 1 . alpn=h3`) is outside the repo
("one DNS record at the zone's operator"). Verdict: take it (B, C). No PR applies it yet.

**`deploy-udp-443.diff`** (698 branches): server publish `${WT_PORT:-4433}:4433/udp`. Superseded: `udp-443.md` §The deploy's
setting, **read**: "`deploy/deploy.sh` runs `compose.yml` with `compose.host.yml`, which empties the server's ports
(`ports: !reset []`), so that line moves nothing in the deploy."

**PR 727** "Deploy: the transport on UDP 443 as a setting, off by default (WT_PORT)", open draft, base `claude/release-v0`, head
`claude/first-visit-443`, 13 files, +390/−44; no `server/` change. What it changes (read from the diff):
* `deploy/host-setup.sh`: `WT_PORT` (443|4433, default 4433, also read from `deploy/.env`). With 443 it writes one nat rule
  (UDP 443 → 4433: `DNAT` to the named address, `REDIRECT` for 0.0.0.0) to ufw's `before.rules` or to `rules.v4` and live;
  `WT_URL=https://<host>/`, `WS_URL=wss://<host>:4433/`. With 4433 it removes the rule and every live copy. Writes `WT_PORT`,
  `WS_URL` to `deploy/.env`.
* `deploy/compose.host.yml`: server's `WS_URL` now `${WS_URL:-}` instead of `""`.
* `deploy/deploy.sh`: checks the transport file's `wt_url` against `.env`'s `WT_URL` (was hardcoded `:4433`); dials the WebSocket
  at the file's `ws_url` else `wt_url`; refuses ("UDP 443 for one of two") when `WT_URL` is on 443 and the page answers `Alt-Svc: h3`.
* `deploy/README.md` §The transport on UDP 443 (four-network table), tests (`host-setup_test.sh`, `deploy_test.sh`,
  `server_start_test.sh`), `docs/lines/release.md`, `docs/transport/design.md` (ports-gap line), `udp-443.md` + `udp-443/`.
* Review: two blockers (B1 the 443 WebSocket's `ws_url`; B2 ufw's live copies), both fixed on the branch 12-23. Release line doc:
  "Owed: the fixes' review; a browser through the rule on a real host."
* Measured (behaviour, not time), `udp-443/run.sh` + `redirect.py`, output `run-2026-12-23.txt`: with DNAT and with REDIRECT a
  datagram to UDP 443 "reached … 4433 … answer from …:443"; with `WT_PORT=4433` "0 nat line(s) saved / no datagram reached 4433".
  Fixtures: "iptables 1.8.10 (nf_tables), Linux 6.18, one cloud container, no Docker, no ufw, no browser, no QUIC. A browser's
  dial through the rule on a real host has not been tried." Full `scripts/gate.sh` not run (no WASM client in the container).
* Its own conclusion (`udp-443.md`, plain words): "if you turn on HTTP/3 for the page, leave this setting off. Turn it on only for a
  deploy without HTTP/3, after trying it from a real network."

**PR 737** (related, open draft, base release-v0): nginx's entrypoint writes `<link rel="dns-prefetch">` for `WT_URL`'s origin (and
`EXACT_WT_URL`'s) after `<title>` in the viewer's `index.html` at each start; "No change to the transport, its port or
`udp-443.md`'s setting." Not run: full gate, `check_equivalence.sh`, the entrypoint under busybox. Adds a §Decided row to
`docs/transport/design.md`.

## State of `docs/transport/design.md` per branch (the ports-gap line, §Gaps)

* release-v0: "ports 4433/4434 against UDP 443 on restrictive networks (in no document)"
* h3-viewer (704): "… on round trips, UDP 443 on the page's own name saves the cold dial's lookup, and the page on the release's nginx
  HTTP/3 with its record keeps the round trip it saves to the page through the session where TCP pays its own slow start, and on
  the product viewer through its config, frame 0 −1.16 round trips by slope but won 5 of 7 at 160 ms under the link queue's drops"
* first-visit-443 (727): "(a trade with no shares published; with the page on HTTP/3, the page takes UDP 443, *derived*: …udp-443.md)"
* port-hint-build (737), new §Decided row: "The viewer's page names the transport's origin, port included, in a `dns-prefetch` …
  the transport stays on 4433 | 2026-12-23 | measured: the dial −0.98 round trips, level with UDP 443, 7/7 at 40/80/160 ms
  (headless Chromium, TUN relay, stand-in resolver)"
These three edits touch the same line/section and will conflict on merge (727's body: "Overlaps PR 698 on one line").

## What is still open

1. Nothing applied to `release-v0`: HTTP/3+record (held diff, verdict "take") has no build PR; 727 and 737 are drafts.
2. Frame 0 gain from HTTP/3+record not established (5/7 at 160 ms under queue drops); the plane's drops at 80/160 ms during
   the fill confound every frame/fill number in C and D. A plane that does not drop (larger queue or smaller series) is not run.
3. HTTP/3+record and the dns-prefetch hint together (the likely deploy: page on UDP 443, transport on 4433 + hint) not measured
   in one run on the fair plane/viewer.
4. Real resolver (cache nearer the reader; negative-answer lifetime for `_4433._https.<host>`), real network, real phone,
   other browsers (Firefox/Safari treatment of HTTPS records and dns-prefetch with port) — none tried.
5. Reach: share of networks blocking UDP 443 alone vs opening only 443 — "No source gives the share of either kind"; transport
   has no automatic fallback (4 s swallowed dial).
6. PR 727: owed the fixes' review and a browser dial through the nat rule on a real host; full gate not run. Its verdict
   (which takes the port) is "derived; provisional until a real network is tried".
7. nginx served without the image's Content-Security-Policy in all runs; PR 737's hint relies on a derived (not measured) CSP reading.
8. The `h3` record + transport on 443 mistake: `deploy.sh` catches `Alt-Svc: h3` but "cannot see the record".
9. The second-address option (transport on 443 under its own name + hint) ties 4433 + hint on round trips (A, loopback) and costs
   an address, A record, certificate name and `--allow-origin`; not re-run on the fair plane.
