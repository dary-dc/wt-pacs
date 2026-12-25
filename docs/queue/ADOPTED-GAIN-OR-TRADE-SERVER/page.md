# Adopted on the server, the transport, the wire and the deploy since 2026-12-01: gain or trade?

ADOPTED-GAIN-OR-TRADE-SERVER, 2026-12-25, read at `claude/release-v0` `9c7399ff8`. **Read only**: nothing was run or
measured here and no product code changed. Each verdict rests on the document or commit it cites, read at that tip.

**The rule judged against** (the owner, 2026-12-25): "we prefer something that is good for the common case and safe for
the rest, rather than adopting trade-offs for things that we don't know if they'll pay off". **gain**: nobody loses;
**bounded**: the loss is named, small, and rarer than the gain; **trade**: not so; **not shown**: the evidence does
not carry it. Mobile first (this queue's rules, 2026-12-24): a link is judged as a phone's first.

**How the list was made.** `git log --no-merges --since=2026-12-01 origin/claude/release-v0` on `server/`, `deploy/`,
`carrier/`, `common/`, `patches/`, `patched/`, `ingest/receiver` and `docs/defaults.md`: 138 commits on the product's
server and deploy paths; tests, docs and lab-only changes are left out, a change and its follow-ups are one line. The
client's own changes are ADOPTED-GAIN-OR-TRADE-CLIENT's page.

## The trades and the not shown

| # | change (date, commit) | who gains, in which gesture, on which link, how common | who loses, what, where | evidence and whether it stands | verdict | keep, undo, or the run that settles it |
| --- | --- | --- | --- | --- | --- | --- |
| T1 | **`bbr` the default controller** (12-11, `0a4a180151`; `cubic-restart` before) | a reader jumping during a fill on LTE- and loss-shaped links: jump ×0.08–0.48, fill ×0.16–0.70 of the release's (`docs/adr/stream-shape.md` §Adopted); under 1 % *random* loss BBR fills in 0.11–0.12 of Cubic's time (`docs/transport/design.md` T1) | **bytes**: quinn's `bbr` sends 2.1× what a 150 ms path delivers (relay) and 2.05× (kernel qdisc), against the kernel's `bbr` 1.07× (`docs/transport/design.md`, *quinn's `bbr` sends about twice*); on the RANKED-ADOPT check's LOSS J3 (*corrected 2026-12-25*, ADOPTED-GAIN-OR-TRADE-REVIEW m3: it read LOSS K, as the ADR's check paragraph does; K is 25.2 MB sent, 8.5 lost, against 16.2 and 0.40) it sent 28.8 MB and lost 13.6 MB against `cubic-restart`'s 14.4 and 0.16 (medians), about 1.9× against 1.01× the bytes delivered (*derived* from those medians); 2.4–3.4× the server's CPU at 150 ms. **time**: on the viewer through the relay with no random loss, 56 of 80 `bbr` sessions overflowed the queue from their first second and a far jump in them waited ×2, none under `cubic-restart`; **on the phone's Wi-Fi `cubic-restart` was faster in 9 of 10 pairs**, both failures under `bbr` (`docs/client/evidence/congestion-controller.md`, via design.md) | The adoption's rule counted time only, never bytes, and passed. Its arms changed two things at once (shared stream under `cubic-restart` against ranked streams under `bbr`). The LOSS medians mix visits that overran the relay's queue with ones that did not (14 of 30 `bbr` visits there lost 4.2–17.4 MB, RANKED-LEVERS-REVIEW M2). n = 5 a cell, 4 of the 30 readings provisional (< 4 kept visits). What `cubic-restart` was chosen for, the fill after a blink (−4.6 to −6.6 s against Cubic), was never re-measured under `bbr`, nor the jitter cells where `bbr` cost +2 to +13 % (§Adopted, verbatim: "not re-measured under `bbr`"). quinn-proto's own source: "Experimental! Use at your own risk." The later rows (sent-bytes, far-jump, the phone's sitting) all point the other way. *Corrected 2026-12-25 (m4):* the phone's Wi-Fi pairs are not later: they were measured 2026-11-11 at `962226e8`, on the shared stream, before the adoption. The undo's form, ranked streams under `cubic-restart`, is measured as far jump's arm C on the release's tree `524e57ed0`: 0 of 40 sessions overflowing, better than `bbr` in every cell, the same bytes (`docs/client/evidence/far-jump-two-modes.md` §4.1) | **trade** | **undo, provisionally**: `cubic-restart` back as the default, ranked streams kept (under Cubic they cost only behind the 800 ms FIFO, DEEP18 fill ×1.074 and ×1.081, and send less than the shared stream on LTE and LOSS, §The levers after a jump). The run that settles it is already pre-registered: Sitting C of `docs/queue/PHONE-SHORT-SITTING/page.md` (PHONE-CONTROLLER-CELL, done 12-22: `bbr`, `cubic-restart`, `bbr-bound` on the owner's phone, Wi-Fi then mobile, its rule fixed), owed the owner's evening and the lab host's TCP/UDP 4435–4436. The owner's decision (design.md T1); no row appended |
| T2 | **16 sessions from one address** (12-06 at 64, the owner's quarter 12-16, `99caa46db7`) | a host under one flooding address keeps places for others; only under attack (rare) | **readers behind one NAT**: one page holds one session (one since the pair became one session, `dff7b49a75`), so a site whose readers share a public address, as a hospital's or an office's do, refuses the 17th open page outright ("Opening handshake failed.", WIRE.md §How many sessions). Our own CI met it the day it landed: the phone check went red at 16, green at 64, fixed by raising the check's bound, not the product's (`docs/transport/evidence/admission.md` §2026-12-16) | "Both numbers are **guesses**, not measured" (WIRE.md); admission.md §Verdict: "stay guesses until the stall run sizes them". The spoofing case is already held by the retry once half of either bound is taken (§A dial must prove its address) | **trade** | **change**: the per-address bound only once the server is crowded, as the retry already is; ADMISSION-PER-ADDRESS-WHEN-CROWDED and its review appended |
| N1 | **ranked streams' gains measured with an ask behind every fill stream's header** (12-02/12-11; fixed 12-25, `4e83253ee1`) | the fix: an ask no longer waits one packet per open fill stream (≈33 ms at 18 Mbit/s for 74 KB, *derived*) | nobody | The check's "X on CLEAN ×1.19, 3 of A's 5 above every P visit" (§Adopted) is unexplained and may be this; the fix is measured only in its server test, "Not measured: the ask's wait on the product's viewer" (`docs/transport/evidence/ask-behind-fill-headers.md`) | the fix **gain**; ranked streams' numbers **not shown** at today's tip | keep; T1's phone cell runs at today's tip and reads X; nothing more |
| N2 | **`SERVER_CPUS` 2** (12-16, `99caa46db7`) | other services on the host keep their cores | a host with more cores serving many readers would bind at 2 | "a **guess** … nothing here measured how many cores a host's load needs"; tokio's workers follow the quota (measured, a probe, 4-core container); "Not run: … any load against the limit" (`deploy/README.md` §Container settings) | **not shown** | keep: the owner asked for a limit (12-15), a deploy sets it per host, and no reader meets it below the host's saturation, which nothing here measured; the load run is the lab host's, not this page's |

## Every other behaviour change

Server and transport:

| change | gains | loses | evidence | verdict |
| --- | --- | --- | --- | --- |
| every frame on its own stream, asks ranked above the fill; `--stream-mode` removed (12-02, `677eb0db84`) | a jump's frames skip what was written ahead: LTE and LOSS jumps 0.15–0.57 of the shared stream's | under Cubic, the deep-FIFO fill ×1.07–1.08 (DEEP18 only, an 800 ms queue) | stream-shape.md §Asks first, §The levers after a jump, measured, relay, one 4-vCPU container | **bounded** (its cost is behind an 800 ms queue only; its numbers at today's tip are N1) |
| a STOP_SENDING declines that frame alone; the session serves on (12-12, `8889c21fcf`) | a page that cancels one frame keeps its session | nobody | the commit's tests | gain |
| a goodbye ends the session at the next frame, a fill too (12-22, `1f2d8e8289`) | the server stops sending to a page that left | nobody | tests | gain |
| five minor defects (12-22, `f9d6e65573`); a digest refused before any open (`29c1c1716c`) | correctness, one open fewer | nobody | each a failing test first | gain |
| quinn-proto 0.11.19 (RUSTSEC-2026-0523, -0524) (12-06, `3828400d4a`) | security | nobody | the advisories | gain |
| an IPv4-mapped peer's port-only change keeps the path's window and RTT (12-21, `b4ad1c1743`) | a phone whose NAT rebinds keeps its speed | nobody | a test that failed before | gain |
| `set_priority` moves a stream already queued (12-25, `4e83253ee1`) | N1 | nobody | N1 | gain |
| admission in all, 256 (12-06, quartered 12-16) | the host stays up | a host past 256 open pages refuses; a guess | WIRE.md, not measured | not shown, kept: only a host with 256 pages open meets it, and "the stall run sizes them" (admission.md §Verdict) |
| past half of either bound, an unproved address is asked to retry (12-06, `91ef4e3693`) | Initials from spoofed addresses hold at most half the places | one round trip more for a new dial, only when crowded | WIRE.md, the crowded test (IPv4 and an IPv6 /64) | bounded |
| a session's `Origin` admitted, the dialled host's or `--allow-origin`'s, 403 otherwise (12-06, `3c34560227`, `f85a44eaa2`) | no other site's page uses the server | a page on another origin needs the flag | tests | bounded |
| health probe on its own ALPN; compose's healthcheck is the probe (12-06) | a hung server is seen | nobody | tests | gain |
| a WebSocket reader counted by the address nginx names; a named reader takes no place unless behind the proxy (12-24, `486fc5d76c`, `743e8a5b2c`) | without it every WebSocket reader behind the tunnel was one address, so T2's 16 was the whole server's | nobody | admission.md §2026-12-24 | gain |
| WebSocket: the writer yields once a frame (12-22, `4260d5b278`) | a Close mid-fill is read between frames: 1–5 frames after it, 41 of 120 without | one scheduler yield a frame (*theory*, not timed) | the test | bounded |
| WebSocket: `TCP_USER_TIMEOUT` 30 s on the listener (12-23, `399b461387`) | a vanished reader's place returns in 30.4–30.6 s, as QUIC's idle timeout does | a reader whose TCP link is silent 30 s mid-fill is dropped and re-dials (`redialMs` × `tries`) | `deploy/README.md` §The WebSocket on 443, measured on a CI runner, 16 readers | bounded (the WebSocket is `?client=ws` only) |
| WebSocket listener on hyper; a visit report's POST kept under `--reports`, one file a day, type, rate and day cap (12-24, `d2ceb17d08`) | one service fewer (nginx's receiver gone) | a POST path on the server's TCP port, capped | ADR telemetry §10.7, tests of each cap | bounded |
| `--send-window-bytes`, `--initial-rtt-ms`, the repeated-Initial reply: lab builds only (12-22) | a smaller product | nothing a default ran | the absence check | gain |
| wire asks retired: `end_session`, `?ask=frame:N`, `/harness` (12-22, `622a622aa7`) | a smaller wire | lab tools only | WIRE.md | gain |
| the pair on one session, the exact frames as entries N.. read from their own file (12-25, `dff7b49a75`) | one connection and one place a page, not two | the client page's to judge | ADOPTED-GAIN-OR-TRADE-CLIENT | gain on the server's side (halves a page's places, T2) |
| the upload's paths no client sends refused (one-shot POST, DELETE, the HTTP/3 listener, plain metadata, `update` packages) (12-01 to 12-22) | a smaller receiver | a future sender of those is refused by name | tests | gain |
| the study DB in SQLite's rollback journal, no busy timeout, `synchronous=FULL` kept (12-22, `6f4d2fb749`) | one file, nothing to clean | a reader of the DB would wait on the writer; the product has none | `docs/defaults.md`, *theory* | bounded |
| `pack-series` `fsync`s the bundle and its directory (12-06) | a bundle survives a crash | +82 ms on 107 MB (`dbts_b1`, one) | `docs/disk-layout/README.md` | bounded |
| the product refuses lossless AV1 by name (12-22) | a smaller decoder | AV1 is off by default | defaults.md | gain |

Deploy:

| change | gains | loses | evidence | verdict |
| --- | --- | --- | --- | --- |
| the WebSocket through nginx on 443 (12-07, `5afa0e7645`); keep-alive on 443 (12-23, `ec508b7edf`) | a reader whose network passes only TCP 443 reaches the WebSocket; a vanished idle reader's tunnel closes in about 12 s, not past 180 | one proxy hop on `?client=ws`; one keep-alive probe a 20 s idle on every 443 connection | deploy/README.md, measured on a CI runner | bounded |
| the transport on the host's network (`compose.host.yml`, 12-03) | each reader keeps its own address (a rootless UDP forward made every reader one, admission.md §2026-12-08) | nothing a reader sees | admission.md | gain |
| several series from one server, `/` their list (12-03); one server for a pair, the exact service gone (12-24) | one process, one place a page | nobody | tests | gain |
| with a certificate, HSTS one year and 8765 only inside web's container (12-06, `51f62f73c9`) | no plain-HTTP page on that name | an operator who drops TLS on the name is refused by browsers for a year | the deploy job's check | bounded (the operator's choice, made by supplying the certificate) |
| the timed restart only for the minted certificate (12-06) | a supplied certificate's server never restarts on a timer | nobody | tests | gain |
| CSP names `WS_URL`'s origin; `connect-src` names `wss:` (12-02, 12-24) | `?client=ws` can dial | nobody | tests | gain |
| a `dns-prefetch` of the transport's origin (12-23, `09f162730b`) | the first dial may skip a lookup | one lookup, when the transport shares the page's host | not timed | bounded |
| visit reports kept where compose's server asks (`VISIT_REPORTS=1`), only with a supplied certificate (12-03 to 12-24) | the owner reads real visits | up to 16 KiB a visit on the reader's link, only where the page offers it | ADR telemetry, the owner's choice | bounded |
| nginx 1.29.8 alpine-slim (12-22); image pushes retried (12-22) | a smaller image; fewer failed pushes | nobody | the image job | gain |

## The frame itself: where the owner's rule would have refused something we are glad of

* **Ranked streams.** Under Cubic they cost the deep-FIFO fill 7–8 % and nothing else measured, and cut LTE and LOSS jumps
  to 0.15–0.57. "Safe for the rest", read as "no cell worse", would refuse them; read as "a loss named, small, and
  rarer than the gain" (this page's *bounded*) keeps them. The rule wants that reading, or it refuses most transport work.
* **The admission bound, the `Origin` check, HSTS.** Each takes something from somebody to keep the host up or
  the page safe; none is a speed trade. The rule judges speed and bytes; safety needs its own line in it, or T2's fix
  would also undo the bound in all.
* **`bbr` against 1 % random loss.** Where loss is truly random (the lab's links), `bbr` fills in a tenth of Cubic's
  time. The rule is right to refuse it as the default only because the phone's links measured so far lost by
  congestion, not at random; if PHONE-CONTROLLER-CELL finds random loss common there, the same rule keeps `bbr` (or `bbr-bound`, Sitting C's third arm).

**Fixtures and limits.** Every number is its document's own: `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume, 50 frames);
the rig's userspace relay or a kernel qdisc on runners; one 4-vCPU cloud container, headless Chromium, software decode;
n = 5 a cell; the phone's Wi-Fi pairs from one sitting, one phone, one home link. Nothing here was re-run. The list
leaves out the client's changes, tests, docs and lab-only code; a behaviour change buried in a commit named as a
refactor would be missed.

## For the owner, in plain words

Two of the server's changes were trade-offs adopted as if they were gains.

**The congestion controller** (`bbr`, since 12-11). It was adopted because, on our test links, it made a jump during
loading much faster and never slower. But that test counted time only. Since then we measured that it sends about
twice the bytes it needs on a long or lossy path (a reader on mobile data pays for them), that a far jump waited twice as
long in most sessions on a plain congested link, and, from a month before the switch (corrected 12-25), that on your phone's Wi-Fi the previous controller was faster in
9 of 10 pairs. It wins clearly only where loss is random, which is what our lab links had. My recommendation: go back to
the previous controller (`cubic-restart`) and keep the per-frame streams, until the phone evening already written down
(Sitting C, about an hour and a half on your phone, two lab-host ports opened first) says otherwise. This is your decision.

**Sixteen sessions per address.** One page holds one session, so a hospital or office whose readers share one public
address refuses the seventeenth reader outright. The number is a guess; it protects only against one flooding address.
A fix is queued: apply the per-address limit only when the server is already busy, as the spoofing guard already does.

**One thing not yet shown**: the CPU cap of 2 per server is a guess with no load test; it is kept because you asked for a
limit. Everything else is a gain, or a small loss named and rarer than what it buys.
