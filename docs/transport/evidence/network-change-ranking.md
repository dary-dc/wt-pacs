# Which network changes do phone readers meet most, and which cost them most?

*2026-12-21. **Sources and arithmetic; nothing was run.** It ranks the switches that
`claude/network-change-theory:docs/transport/evidence/network-change.md` §3 sorts by mechanism, and takes each one's
wait from its §4. Labels: **source** (a study, standard or vendor document, quoted verbatim, fetched 2026-12-21),
**derived** (arithmetic on sourced or measured terms, shown), **measured** (a row of this project timed it, named),
**theory** (follows from sources, not checked), **no source** (none found; no number is given).*

**The answer in short.** Two kinds of change carry most of what a reader can be spared: **Wi-Fi lost to mobile**
(about one an hour each way for urban phone users in the one study found, 1.6–2.7 s for our reader, measured) and
**mobile to Wi-Fi** (the same rate, 0.25–0.65 s, and the only one a make-before-break dial can bring to zero). The
**commonest** change, **cell to cell**, is frequent (tens a day) but keeps the address and interrupts for tens of
milliseconds; no reconnect. The **longest** is a **cellular outage or stall** (a tunnel, lost coverage): rare per
phone, minutes long, the address kept; the transport cannot shorten it, only resume fast after it and avoid a needless
reconnect during it. Everything else (Wi-Fi to Wi-Fi with a new address, an address family change, a VPN, Ethernet,
satellite, tethering) has **no frequency source** and is ranked by mechanism only. Where readers use the viewer decides
whether hospital Wi-Fi's access-point roaming, which can take "several seconds" with enterprise authentication, moves
into the top three: only the team can say (§4).

## 1. The sources

| # | source | population and period | what it counts | limits |
| --- | --- | --- | --- | --- |
| S1 | *Through the Telco Lens: A Countrywide Empirical Study of Cellular Handovers*, IMC 2024, doi 10.1145/3646547.3688452 (arXiv 2411.19586) | one top-tier operator in a European country, ≈40M UEs, 4 weeks | every handover and handover failure in the operator's core | signalling time, not user-plane interruption; all device types (59.1% smartphones) |
| S2 | *A Nationwide Study on Cellular Reliability: Measurement, Analysis, and Enhancements*, SIGCOMM 2021, doi 10.1145/3452296.3472908 | 70M opted-in Android phones of one vendor, 34 models, three operators in one country, Jan–Aug 2020 | data connection failures: `Data_Setup_Error`, `Out_of_Service`, `Data_Stall` | Android's own detectors (a stall is reported only after a minute); one vendor, one country |
| S3 | *Measuring Auto Switch Between Wi-Fi and Mobile Data Networks in an Urban Area*, CNSM 2016, doi 10.1109/CNSM.2016.7818434 | 89 Android users, up to 10 days, one city | automatic Wi-Fi/mobile-data switches | **the paper was not read**: its PDF and the publisher's page refused this session (HTTP 403); the figure below is from the search index's excerpt of the PDF and must be re-read by the review |
| S4 | 3GPP TS 23.501 V16.6.0 (ETSI TS 123 501, 2020-10) §5.6.9 | — | whether a cellular device's address survives mobility | a 5G core rule; 4G's equivalent not read |
| S5 | RFC 9308 §3.2 (QUIC applicability) | — | UDP NAT timeouts | cites a 2010 study, not read here |
| S6 | Android `NetworkCapabilities` reference | — | a suspended network | — |
| S7 | Apple, *Wi-Fi roaming support in Apple devices* (support.apple.com/102002, published 2024-09-25) | — | when an iPhone roams between access points | no roam duration given |
| S8 | *Where's that phone?: geolocating IP addresses on 3G networks*, IMC 2009, doi 10.1145/1644893.1644928 | 3G networks, 2009 | how often a phone's public address changes | only the abstract's first sentence read; the finding below is from the index's summary |

Not used, found but not fetched: an operator-analytics report of the share of time phones spend on Wi-Fi (2016;
refused, 403) — a share of time, not a rate of switches.

## 2. What each source says (quoted)

**Cell to cell (S1, S4).** "We collect traffic from approximately 40M users for 4 weeks". Table 1: "# handovers (daily)
… 1.7B+". "approximately 94% of HOs are horizontal (between 4G/5G-NSA radio sectors), complete within 90 ms (median of
43ms), and correspond to smartphone activity." "HOs from 4G/5G-NSA to 3G are one order of magnitude longer, with a median of
412ms and their 95th percentile exceeding 1s. The latency further increases for vertical HOs to 2G, where the median time matches the
95th percentile for HOs to 3G (≈1s), and the 95th percentile stretches beyond 3.8s." "only 6% of all HOs are to
2G/3G". "smartphones … exhibiting a median of 22 distinct visited sectors per day". The address: "With SSC mode 1, the
network preserves the connectivity service provided to the UE. For the case of PDU Session of IPv4 or IPv6 or IPv4v6
type, the IP address is preserved." and "the UPF acting as PDU Session Anchor at the establishment of the PDU Session
is maintained regardless of the access technology (e.g. Access Type and cells) a UE is successively using".

**A cellular outage or stall (S2, S6).** "an average of 16 Data_Setup_Error, 14 Data_Stall, and 3 Out_of_Service events
occur to a single phone in our study." "the majority (77%) of phones do not report cellular failures during the
measurement". "the average duration of cellular failures is as long as 188 seconds (= 3.1 minutes)." "∼40% of the
cellular failures are Data_Stall events, which however account for 94% duration of all cellular failures". "in most
(>80%) cases a Data_Stall failure lasts for <300 seconds". A stall is "over 10 outbound TCP segments but not a single
inbound TCP segment during the last minute". Android: "When a network is suspended, the network's IP addresses and any
connections established on the network remain valid, but the network is temporarily unable to transfer data. This can
happen, for example, if a cellular network experiences a temporary loss of signal, such as when driving through a
tunnel, etc." (`NET_CAPABILITY_NOT_SUSPENDED`, API 28).

**Wi-Fi and mobile (S3, unverified).** The index's excerpt of the PDF: automatic switches between the two "about 2.53
times per hour on average", among 89 participants over up to 10 days; 68% of users spent more time on Wi-Fi than on
mobile data. A second figure, 7.46 an hour, appears in the excerpt without what it counts. **To be re-read.**

**Access point to access point (S7).** An iPhone keeps its access point "until the received signal strength indicator
(RSSI) exceeds –70 dBm", then "the device scans for roam candidate BSSIDs for the current extended service set
identifier (ESSID)". With 802.1X: "Depending on the environment's authentication infrastructure, this might take
several seconds." and with 802.11r, "FT allows the devices to associate with APs more quickly." No rate of roams.

**A carrier's address or port change (S5, S8).** "UDP applications can assume that any NAT binding or other state entry
can expire after just thirty seconds of inactivity." and "By using a connection ID, QUIC is designed to be robust to NAT
rebinding after a timeout. However, this only helps if one endpoint maintains availability at the address its peer
uses and the peer is the one to send after the timeout occurs." S8, its abstract as indexed (not read in full): a
phone can show servers different addresses within a few minutes.

## 3. The ranking

Rate per phone, from the sources; *wait* is our reader's, from network-change.md §4 (the lab page, WebTransport as it
is, at the reading pace). *Client's part*: the share of the wait a client design can change; the rest is the network's.
The rank orders by rate × the client's part, where both exist; rows without a rate are ranked by mechanism and say so.

| rank | change | how often (label) | interruption (label) | address changes? | our reader's wait | client's part |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Wi-Fi lost, to mobile** | ≈1.3 an hour (*derived* from S3's 2.53 an hour both ways: with two networks the switches alternate; **unverified**, urban, 2016) | the phone's switch `S`, not split (network-change.md §5) | yes | 1.6–2.7 s (*measured*, 2026-12-10 rows), 1.7–3.0 s in the viewer (*derived*) | `D`, the noticing, and the re-dial's 0.1–0.3 s; how much of 1.6–2.7 s is `D` is unsplit |
| 2 | **mobile to Wi-Fi** | ≈1.3 an hour (*derived*, as above) | none needed: the old path lives 5.38–5.52 s after (*measured*, once) | yes | 0.25–0.65 s (*measured*, once) | all of it: a dial on the new network before the old one ends predicts 0 (*theory*, §4) |
| 3 | **a cellular outage or stall** (lost signal, a tunnel; Android's *suspended*) | 33 failures a phone in 8 months on average, ≈0.14 a day, 77% of phones none (*derived* from S2, 243 days) | mean 188 s; stalls >80% under 300 s (*source*, S2) | no (S6) | the outage, then, if it outlasts the 30 s idle timeout (`docs/adr/transport-idle-sessions.md`), a re-dial: `2.1R + R + X(F)`, 0.29–0.63 s (*derived*, §4); during a fill the 3 s stall dials into a dead network (*theory*) | only the resume: noticing the network is back, and not re-dialling in vain while it is down |
| 4 | **cell to cell, the same technology** | ≈42 a device a day over all devices; ≈68 a smartphone a day if 94% of 1.7B are smartphones' among 59.1% of 40M (*derived*, S1; a median smartphone visits 22 sectors a day) | median 43 ms, 95% ≤90 ms of signalling (*source*, S1; user-plane interruption not measured there) | no (S4) | ≈ the interruption plus any loss recovery, no re-dial (*theory*; network-change.md §3 *discard*) | none beyond the transport's loss recovery |
| 5 | **cell to cell, down to 3G or 2G** | 6% of handovers (*source*, S1), ≈2.5 a device a day (*derived*: 6% of 1.7B over 40M) | 3G: median 412 ms, 95th >1 s; 2G: median ≈1 s, 95th >3.8 s (*source*, S1) | no (S4) | the interruption; a fill crossing a >3 s one fires the 3 s stall and re-dials a path that was coming back (*theory*) | not re-dialling: a stall rule that knows a handover from a loss |
| 6 | **a carrier's NAT rebinding** (address or port) | after ≥30 s of silence on the path (*source*, S5); S8 reports address changes within minutes (unread) | 0 | the public address or port | 44–49 ms, port-only, lab relay (*measured*, connection-migration.md §5; not a phone); a reader idle ≥30 s has likely lost the session to the idle timeout first (*theory*) | small: the session survives a rebinding today |
| 7 | **access point to access point** | **no source** | "several seconds" with 802.1X, less with 802.11r (*source*, S7, no number) | no on one network (*theory*); yes with a new subnet, then as rank 1 | the interruption, no re-dial, unless it outlasts the 3 s stall during a fill (*theory*) | as rank 5 |
| — | Wi-Fi fading | **no source** | losses before the end | maybe | no band (§4: `D_fade` has no row) | the noticing |
| — | Wi-Fi to Wi-Fi, a new address | **no source** | as rank 1 | yes | as rank 1 (*theory*) | as rank 1 |
| — | IPv4 to IPv6 or back | **no source**; only with an interface change | as that change | yes, and the family | as the change it rides on; a QUIC connection cannot move across families (§3) | as rank 1 |
| — | VPN on / off | **no source** | on: none; off: the tunnel's teardown | yes | no band (§4) | on: as rank 2; off: as rank 1 |
| — | Ethernet, satellite, tethering | **no source** (Android has `TRANSPORT_SATELLITE` from API 35, S6) | — | — | a laptop on a phone's hotspot sees the phone's cellular changes as rank 6 (*theory*) | — |

**Expected cost an hour of reading** (*derived*, crude: S3's rate is already an hour's; the daily rates are spread over 16 waking hours; both assume the
reader is as mobile as the studies' population; scope §5):

| change | rate an hour | wait | cost an hour |
| --- | --- | --- | --- |
| Wi-Fi lost | ≈1.3 (unverified) | 1.6–2.7 s | 2.0–3.4 s |
| a cellular outage or stall | ≈0.009 | mean 188 s | ≈1.6 s on average, concentrated on the 23% of phones that have any |
| mobile to Wi-Fi | ≈1.3 (unverified) | 0.25–0.65 s | 0.3–0.8 s |
| cell to cell | ≈4.2 a smartphone | 43–90 ms | 0.2–0.4 s |
| down to 3G or 2G | ≈0.16 | 0.4–1 s median, tail >3.8 s | 0.06–0.16 s and more |

The outage costs as much as Wi-Fi lost on average, but almost all of it is the network's; the client's part is the
Wi-Fi pair's.

## 4. What this project should measure and theorise deeply

1. **Wi-Fi lost to mobile**: split `S` from `D` (network-change.md §6 item 1). It is the largest client-controlled
   cost and the one every candidate design is judged on.
2. **Mobile to Wi-Fi with a dial before the old path ends**: the one change a client can make free; whether Chromium's
   new session takes the new default network is unread (§4).
3. **A suspension or outage of 3 s to minutes, the address kept**: what the client does during it (the 3 s stall and
   the idle timeout both end the session) and how fast it resumes after; a theory of the best resume (an OS signal in
   an app, the bytes in a page) before any run. The same rule covers rank 5 and rank 7's long gaps.
4. **S3's rate, re-read**, and a second source for it: every Wi-Fi rank above rests on one study the session could not
   open.

Discard as cases of their own (*theory*): cell to cell within a technology (tens of ms, no address change), and the
carrier rebinding (survived today); both stay as the loss bursts the transport already rides.

## 5. What only the team can answer

* **Where readers open the viewer**: a hospital's Wi-Fi (enterprise authentication: rank 7 may cost seconds), at
  home, on the move (ranks 1, 3, 4)? A reader at a desk meets almost none of this.
* **On which devices**: Android, iPhone or tablets; the rates above are Android populations (S2, S3).
* **Through a VPN?** If a hospital's policy requires one, VPN on/off joins the top and its UDP may be blocked (§2).
* **How long a reading lasts and how long its pauses are**: past 30 s of silence the session ends on the idle timeout
  and a NAT may rebind (rank 6).
* **The server's address families**: an IPv6-only mobile network reaching an IPv4-only server goes through the
  operator's translation (*theory*).

## Fixtures and limits

Nothing was run. The rates are other populations' (an operator's 40M devices in one European country, 2024; one
vendor's 70M Android phones in one country, 2020; 89 urban users, 2016, unverified), not this product's readers; the
waits are this project's 2026-12-10 phone rows (one phone, the lab page) and the lab relay, as network-change.md §4
labels them. S1's times are signalling, not the user plane. No host saturates: no load was applied.

## For the owner, in plain words

A phone changes network in several ways. Most often it moves from one cell tower to the next, dozens of times a day, but
its address stays the same and the gap is a few hundredths of a second, so our reader barely notices and no new
connection is needed. The changes that hurt are leaving or joining Wi-Fi, which by the one study found happens about once
an hour each way for people moving around a city: losing Wi-Fi cost our reader 1.6–2.7 seconds on the phone, joining it
a quarter to two-thirds of a second, and the second could be made free by connecting on Wi-Fi before mobile is dropped.
The longest gaps are when the mobile signal is lost (a tunnel, a lift): rare for a given phone, but minutes long; nothing
in the transport can make those shorter, only make the picture come back quickly afterwards instead of giving up while
the network is away. So the work worth doing first is the Wi-Fi pair and the quick resume after an outage. Whether
hospital Wi-Fi's roaming between access points also matters depends on where readers actually use the viewer, which only
the team knows; and the once-an-hour figure comes from a paper this session could not open, so the review must check it.
