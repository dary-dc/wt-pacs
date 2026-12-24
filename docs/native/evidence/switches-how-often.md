# How often a reader's path changes, and what that is worth to reconnect first or move first

*2026-12-24. **Sources and derived numbers; nothing was built or run.** The owner, 2026-12-24: how common the cases are
"will determine whether it's something worth or not, and then if so whether reconnect goes first". Decides: whether
moving a live connection is worth building after reconnecting, or before it. Starts from
[`switch-cases.md`](switch-cases.md) (*SC*), whose §2 had one study and seven cells "not known", and from its weights
in [`switch_cases.py`](switch_cases.py). Labels: **source** (quoted verbatim, fetched 2026-12-24, the first 12 hex
digits of the fetched file's sha256 in §Sources), **secondary**, **derived**, **theory**, **not known**.*

**The answer in short.**

1. **Nothing published gives a reading hour's switches.** Two device studies bound the all-hours rate of a switch between
   Wi-Fi and mobile at **0.74 to 2.53 an hour** (2010, 97 iPhones, *derived* from its Wi-Fi stays; 2016, 89 Android
   phones, *source*). No study read gives the share of them with the app in use, abrupt against fading, or inside a transfer.
2. **The other cases mostly do not change the address a connection uses**: a temporary IPv6 address is replaced over
   hours to days and the old one "can continue to be used for established connections"; access points on one subnet,
   and controllers that tunnel or roam at layer 3, keep the address; a NAT's idle timeout (10 to 200 s, cellular median
   65 s) is passed only in a pause, where quinn's server moves the connection passively in both orders (*SC* §3).
3. **The one large operator that published a migration's gain over no migration** saw 7.87 % of its search app's
   connections closed by a network change and, with migration, 0.7 to 1.4 % fewer failed searches and 1.25 % less
   latency (2019). There the alternative was a failed request; ours is a reconnect in both orders, so that gain is not
   the move's over a reconnect (*theory*).
4. **The reader's seconds an hour** (*derived*, `switch_cases.py`, §3): across the published rates, an owed share of 2
   to 30 % and 8 to 30 Mbit/s, the move saves **0.000 to 0.042 s per reading hour** over make-before-break, and either
   saves **0.003 to 0.34 s** over the plain reconnect; at an unsourced 8 switches an hour, 0.134 s and 1.08 s.
5. **So frequency does not choose the order.** It scales both by the same factor; the order is chosen by what one wait
   costs (*SC* §5). For the move to save a second per reading hour over make-before-break, owed switches would have to
   come at about **18 an hour** at 8 Mbit/s and never at 30 Mbit/s. That threshold is checked with about one reading hour of
   visit records; estimating the rates themselves to ±20 % takes hundreds of visits (§5).

## 1. Sources by case

| case | what is published | population, date | label |
| --- | --- | --- | --- |
| Wi-Fi ↔ mobile | "We observed that auto switch occurred on average 2.53 times per hour and RTT decreased as the smartphone preferred to stay in Wi-Fi. Also, 68% of all users connected to Wi-Fi longer than the mobile data networks." [H16] | "89 participants … up to 10 days long", Android, an urban area, 2016 | *source* (the abstract; the full text refused, HTTP 403) |
| Wi-Fi ↔ mobile | "users are in a WiFi coverage zone for 70% of their time on average … They stay in a coverage area for about 2 hours on average, and after leaving the area, they return to an WiFi area within 40 minutes"; "The average connection duration is 122 minutes" [L10] | "97 volunteers who own iPhone 3G/3GS", 2010 | *source*; two switches per 122 + 40 min, **0.74 an hour**, *derived* |
| disconnections and unexpected switches | "network disruptions and signal strength fluctuations remains prevalent as we moved into the 4G era" [N18] | "2000 smartphones in the wild", 2017–2018 | *source* (the abstract; no rate in it; the full text not read) |
| a new address on one network: IPv6 | "Temporary addresses are used for a short period of time (typically hours to days) and are subsequently deprecated. Deprecated addresses can continue to be used for established connections but are not used to initiate new connections." [RFC 8981 §2.2] | a standard | *source* |
| a NAT's idle UDP mapping | "We observe that 74% of detected NATs expire idle UDP state after 1 minute or less, but we find values ranging from 10s to 200s. CGNs in cellular networks exhibit a larger median mapping timeout (65s) compared to non-cellular networks (35s)." [R16] | sessions of a measurement app, 2016; "can differ up to 10 seconds" | *source* |
| the same | "A NAT UDP mapping timer MUST NOT expire in less than two minutes" [RFC 4787 REQ-5]; a home-gateway study: "very short timeouts (min = 30 sec), almost all less than IETF recommendation" [Hä10] | a standard; home gateways, 2010 | *source* |
| the same, for QUIC | "QUIC is designed to be robust to NAT rebinding after a timeout. However, this only helps if one endpoint maintains availability at the address its peer uses and the peer is the one to send after the timeout occurs." [RFC 9308 §3.2] | a standard | *source* |
| how long an app is in front | "the average application session – from opening an app to closing it – lasted only 71.56 seconds"; "49.8% of all recorded sessions are shorter than 5 seconds" [B11] | "over 4,100 users of Android-powered mobile devices", 2011 | *source*; a viewer's reading visit: **not known** |
| a migration's use and gain (QUIC) | "At the application level: 2% requests failed with NETWORK_CHANGED"; "7.87% connections are closed due to NETWORK_CHANGED"; "In total, 8.59% connections MAY be subject to migrate"; "Text search: -0.7% failures, -0.3% cancels"; then "Text search: -1.4% failures, -1.9% cancels", "Text: -1.25% overall"; "Of all migration attempts, 31.41% has no alternate network"; "Handshake not confirmed … Spin up a new connection on the alternate network" [G19] | a search app on Android, 2019 | *source* |
| the same (MPTCP) | "Implemented since iOS 7 for Siri"; "User-feedback (Time-to-First-Word) 20% faster in the 95th percentile"; "5x reduction of network failures" [A17]; for music: "Playback buffer “hides” most networking issues" [A20] | the vendor's own assistant and music service, 2017, 2020 | *source*; no population given |
| the same (multipath QUIC) | "compared to single-path QUIC, XLINK achieved 19 to 50% improvement in the 99-th percentile video-chunk request completion time, 32% improvement in the 99-th percentile first-video-frame latency, 23 to 67% improvement in the re-buffering rate at the expense of 2.1% redundant traffic" [X21] | "over 3 million e-commerce product short-video plays", Android, 2021 | *source*; both paths at once, not a move |
| the same (a second operator) | "we plan to continue to utilize more of QUIC's existing features, such as connection migration" [F20] | 2020 | *source*; no result published that was found |
| between access points | "If the SSID is in tunnel mode, the client maintains the same IP address when roaming between the FortiAPs. If the SSID is in bridge mode, the client can maintain the same IP address when the FortiAPs are in the same subnet; otherwise, the client will request a new DHCP IP if necessary." [Fo] | a vendor's guide | *source* |
| the same | "when a user on a VoIP call roams between APs on different VLANs without layer 3 roaming, the user's session will be interrupted as the external server must re-establish communication with the client's new IP address. During this time, a VoIP call will noticeably drop for several seconds"; "Moving between APs in NAT mode will cause the source IP address of outbound wireless client traffic to change on the outside of the Meraki NAT." [M-L3], [M-S] | a vendor's guides | *source* |
| a hospital's roaming rate, its mode | **not known**: no peer-reviewed count of a clinician's roams or of the mode a hospital runs was found | — | — |

**What the sources leave unsaid** (*theory*): the switch studies count all hours, screen on or off; a reading visit is
in the foreground, where a phone in a hand is more likely moving between networks than one on a desk, or less (in a
reading room on Wi-Fi). Neither direction is sourced, so the all-hours range stands in with that caveat. The operators'
gains are against no migration or against a single path, never against a reconnect: none of them isolates what our
question asks.

## 2. What each case does to a session, both orders

The waits are *SC* §3's at its fixtures; the rates from §1. "Owed" is a frame owed and not held at the switch.

| case | how often (range, source) | reconnect costs the reader | the move costs the reader | what each cannot cover |
| --- | --- | --- | --- | --- |
| Wi-Fi lost, a frame owed | 0.74–2.53 /h × ½ × owed (2–30 %, **not known**) | 0.588 s a wait (dial) | 0.587 s; 0.112 s less at 8 Mbit/s (`ΔX`) | the move: an unreachable family (check it), a dead new path (+3 s, `move_fails` not known), a balancer by address |
| Wi-Fi back, a frame owed | the same | plain: 0.358 s; make-before-break 0 | 0 | the plain reconnect: the old path's last answers |
| a switch, nothing owed | the rest of the switches | 0 (*nearby* holds the frame) | 0 | — |
| a new address on one network (IPv6 rotation; a new subnet at a roam in bridge mode; a NAT mode at the access point) | rotation: once in hours to days, the old kept [RFC 8981]; a roam's mode: **not known** per site | 0: quinn's passive move at the client's next packet (*SC* §3) | 0, the same | both: a client whose old address is withdrawn mid-ask waits for the next send (*theory*) |
| a NAT's rebinding | only after an idle gap past 10–200 s [R16]; the client's 30 s idle timeout ends the connection first in most (*theory*) | 0 (passive), or a dial at the next ask | the same | the same in both |
| the app away, a server restart, an idle timeout | **not known** for a reader; a server's ours (*SC* §2) | a dial, 2R, hidden by *nearby* once filled | a dial, the same | neither can keep a connection that is gone |

## 3. Seconds an hour (*derived*)

`python3 switch_cases.py switches_per_hour=S owed=O rate_mbps=R`, every other weight at *SC* §4's defaults (607 kB,
`R_c` 80 ms, `R_w` 40 ms, half losses and half returns, no failed move, no unreachable family). Per reading hour:

| switches /h | owed | Mbit/s | plain reconnect | make-before-break | move | move saves over make-before-break |
| --- | --- | --- | --- | --- | --- | --- |
| 0.74 | 0.02 | 30 | 0.007 | 0.004 | 0.004 | 0.000 |
| 0.74 | 0.30 | 8 | 0.200 | 0.113 | 0.100 | 0.012 |
| 2.53 | 0.10 | 30 | 0.120 | 0.074 | 0.074 | 0.000 |
| 2.53 | 0.10 | 8 | 0.228 | 0.129 | 0.115 | 0.014 |
| 2.53 | 0.30 | 8 | 0.685 | 0.386 | 0.344 | 0.042 |
| 8 (no source; a heavy user) | 0.30 | 8 | 2.165 | 1.220 | 1.086 | 0.134 |
| 8 | 0.30 | 30 | 1.135 | 0.705 | 0.705 | 0.001 |

Assumptions: the all-hours rate applies to reading hours; `owed` is a range, not a measurement; the link rate is the
fixtures' 8 and 30 Mbit/s; a failed move without a send error is 0 (each 1 % of it costs the move about 0.03 s a
wait, *SC* §5). Under them, the move's whole gain over make-before-break is under a twentieth of a second in an hour of
reading at the published rates (0.134 s at an unsourced 8 an hour); make-before-break or the move over the plain
reconnect, under 0.35 s (1.08 s at 8 an hour).

## 4. What the unknowns would have to be to change the order

* **The switch rate alone: no value.** Every term of the per-hour figure is the rate times a per-switch cost, so the
  two orders' ratio does not move with it (*derived* from `switch_cases.py`'s form). At 30 Mbit/s the per-switch costs
  of the move and make-before-break are equal, so no rate separates them.
* **Owed switches per reading hour** (rate × owed), at 8 Mbit/s: the move's saving over make-before-break is
  0.056 s × that count (*derived*: 0.112 s × ½). It reaches 1 s an hour at **about 18 owed switches an hour**; the
  published rates with every switch owed give at most 2.5.
* **Worth building anything beyond the plain reconnect**: make-before-break's saving is 0.179 s × owed switches an hour
  (0.358 s × ½); 1 s an hour at about 5.6 owed switches an hour; at 2.53 switches and 10 % owed, 0.046 s.
* **What does move the order**, as *SC* §5 has it: a wait's own cost (a slow link, a large frame), a move that fails
  unseen in over about 3 % of switches, an unreachable family left to the silence rule, an iOS client on the system's
  QUIC, a balancer by address. A rate makes each of these weigh more or less in an hour, never changes its sign.
* **The reconnect-only cases' rate** changes how often each order's dial runs, not a wait: the rarer they are, the
  later a move-first client's dial shows its defects (*theory*, *SC* §5).

## 5. What our own visit reports could settle

The browser's record (the brief of the row that adds it: each session's end or change with its cause as the page knows
it, whether a frame was owed, the wait to the next picture) can count, per reading hour, **the ends with a frame owed and
the wait that followed**, the quantity §4 turns on, and the time away on each return. It cannot tell (*theory*): a
switch the connection survives (if the browser's QUIC moves it, not read) from no switch; Wi-Fi from mobile outside
Chromium (`navigator.connection`); abrupt from fading; an address change on one network; a family change; a move's
failure rate (the browser builds no move); an iOS app's behaviour. Those belong to the native client's record.

**How many visits** (*derived*, Poisson counts, 95 %):

* To reject "about 18 owed switches an hour": one reading hour expects 18; seeing 9 or fewer rejects it (P ≈ 0.015 under 18).
  **About one reading hour of visits**, six of ten minutes, settles the order's question at 8 Mbit/s.
* To estimate the switch rate to ±20 %: about 96 switches, so 38 to 130 reading hours at 0.74 to 2.53 an hour (230 to
  780 visits of ten minutes, the visit's length **not known**).
* To estimate the owed share near 10 % to ±5 points: about 140 switches, 55 to 190 reading hours.

## Fixtures and limits

* Nothing was run. The per-hour figures are `switch_cases.py` at this branch's tip; its fixtures are *SC* §4's: one
  607 kB frame, 8 and 30 Mbit/s, `R_c` 80 ms, `R_w` 40 ms, `S_b` 0.15 s, `D_os` 0.10 s (an assumption).
* The two switch rates are all-hours rates from 89 Android phones in one city (2016) and 97 iPhones (2010, derived from
  mean stays of a heavy-tailed distribution); neither is a reader's, and neither is recent. The 2016 figure is quoted
  from the abstract only.
* The operators' figures are their own apps' (a search app, an assistant, short videos), against no migration or one
  path; none is a viewer's, none against a reconnect.
* The roaming quotes are vendors' guides: they say what each mode does, not how many hospitals run it.

## Sources

Fetched 2026-12-24; the first 12 hex digits of each fetched file's sha256.

* [H16] Hyun et al., *Measuring auto switch between Wi-Fi and mobile data networks in an urban area*, CNSM 2016,
  doi:10.1109/cnsm.2016.7818434; the abstract from `api.openalex.org/works/doi:10.1109/cnsm.2016.7818434` `8a2d79a02097`
  (the paper at `dl.ifip.org` answered HTTP 403).
* [L10] Lee et al., *Mobile Data Offloading: How Much Can WiFi Deliver?*, CoNEXT 2010, `01b5ec297cb0`.
* [N18] *Wireless Network Instabilities in the Wild*, ICNP 2017 / ToN 2018, doi:10.1109/icnp.2017.8117568; the abstract
  from OpenAlex `543b8f66c5f1`.
* [R16] Richter et al., *A Multi-perspective Analysis of Carrier-Grade NAT Deployment*, IMC 2016,
  `icir.org/christian/publications/2016-imc-cgnat.pdf` `b165f56ffb96`.
* [Hä10] *An Experimental Study of Home Gateway Characteristics*, IETF 78 behave slides, `1132d0440317`.
* [RFC 4787] `5db82ec5f0d6`; [RFC 8981] `18f61209d7ab`; [RFC 9308] `ebe07ab0c29b` (rfc-editor.org text).
* [B11] Böhmer et al., *Falling asleep with Angry Birds, Facebook and Kindle*, MobileHCI 2011, `e4fbe0632e62`.
* [G19] *Connection Migration*, IETF 104 QUIC slides, `datatracker.ietf.org/meeting/104/materials/slides-104-quic-connection-migration-00` `0c1908a0a8a4`.
* [A17] *iOS & Linux Implementation Updates*, IETF 99 MPTCP slides, `04fe14bc5446`; [A20] *Multipath Transports at
  Apple*, QUIC interim 2020-02 slides, `1514a066313e`.
* [X21] *XLINK: QoE-driven multi-path QUIC transport in large-scale video services*, SIGCOMM 2021,
  doi:10.1145/3452296.3472893; the abstract from OpenAlex `ae320fa75903`.
* [F20] *How Facebook is bringing QUIC to billions*, engineering.fb.com 2020-10-21, `aee27223a3af`.
* [Fo] FortiAP 7.2.4 configuration guide, *Configuring Layer 3 roaming*, `098cba6572e8`.
* [M-L3] *Wireless Layer 3 Roaming Best Practices*, `168ee26bb964`; [M-S] *Seamless Roaming with MR Access Points*,
  `e711f05b7da5` (documentation.meraki.com).
* Read and not used for a number: Buchet and Pelsser, *An Analysis of QUIC Connection Migration in the Wild*,
  arXiv:2410.06066 `70c9c08f71a4` (which servers accept a migration, not how often clients make one).

## For the owner, in plain words

Nobody has published how often a person reading on a phone changes network; the two studies that count it at all say a
phone switches between Wi-Fi and mobile roughly once to two and a half times an hour, at any hour. Most other changes
(a new address on the same network, a router forgetting an idle connection, walking between access points) either keep
the address or are handled the same way whichever we build. Put through our model, the whole problem costs a reader
well under a second per hour of reading, and moving the connection instead of reconnecting beside it saves at most a
twentieth of a second of that, only on slow links. How often switches happen makes both options matter more or less,
but it cannot make one beat the other: that is decided by what a single switch costs, and by how often a move fails.
So frequency does not argue for building the move first. About an hour of real reading, recorded by the visit reports
already being added, is enough to confirm that; pinning the rates down precisely would take a few hundred visits.
