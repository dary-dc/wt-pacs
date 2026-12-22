# Which network changes do phone readers meet most, and which cost them most?

*2026-12-21, corrected the same day (§Corrections). **Sources and arithmetic; nothing was run.** It ranks the switches that
`claude/network-change-theory:docs/transport/evidence/network-change.md` §3 sorts by mechanism, and takes each one's
wait from its §4. Labels: **source** (a study, standard or vendor document, quoted verbatim, fetched 2026-12-21),
**derived** (arithmetic on sourced or measured terms, shown), **measured** (a row of this project timed it, named),
**theory** (follows from sources, not checked), **no source** (none found; no number is given).*

**The answer in short.** Two kinds of change carry most of what a reader can be spared per event: **Wi-Fi lost to
mobile** (1.6–2.7 s for our reader, measured) and **mobile to Wi-Fi** (0.25–0.65 s, and the only one a make-before-break
dial can bring to zero). **How often** either happens has **no readable source**: the one study found could not be
opened by this session or its review, so the two rank first by mechanism and wait, not by rate. The **commonest** change,
**cell to cell**, is frequent (tens a day) but keeps the address and interrupts for tens of milliseconds; no reconnect.
A **cellular outage or stall** (a tunnel, lost coverage) is rare per phone and keeps the address; **most (70.8%) last
under 30 s**, while a few in remote regions last hours and carry the mean of 188 s. The transport cannot shorten one,
but through a short one the session can survive if the client does not re-dial in vain, and after a long one it can
resume fast. Everything else (Wi-Fi to Wi-Fi with a new address, an address family change, a VPN, Ethernet, satellite,
tethering) has **no frequency source** and is ranked by mechanism only. Where readers use the viewer decides whether
hospital Wi-Fi's access-point roaming, which can take "several seconds" with enterprise authentication, moves into the
top three: only the team can say (§5).

## 1. The sources

| # | source | population and period | what it counts | limits |
| --- | --- | --- | --- | --- |
| S1 | *Through the Telco Lens: A Countrywide Empirical Study of Cellular Handovers*, IMC 2024, doi 10.1145/3646547.3688452 (arXiv 2411.19586) | one top-tier operator in a European country, ≈40M UEs, 4 weeks | every handover and handover failure in the operator's core | signalling time, not user-plane interruption; all device types (59.1% smartphones) |
| S2 | *A Nationwide Study on Cellular Reliability: Measurement, Analysis, and Enhancements*, SIGCOMM 2021, doi 10.1145/3452296.3472908 (read at the last author's page, tianyin.github.io/pub/cellular_reliability.pdf) | 70M opted-in Android phones of one vendor, 34 models, three operators in one country, Jan–Aug 2020 | data connection failures: `Data_Setup_Error`, `Out_of_Service`, `Data_Stall` | Android's own detectors (a stall is reported only after a minute); one vendor, one country; durations and counts highly skewed |
| S3 | *Measuring Auto Switch Between Wi-Fi and Mobile Data Networks in an Urban Area*, CNSM 2016, doi 10.1109/CNSM.2016.7818434 | 89 Android users, up to 10 days, one city | automatic Wi-Fi/mobile-data switches | **not read**: its PDF (dl.ifip.org) refused this session, its review and this correction (HTTP 403, last 2026-12-21 21:06 UTC); its figures are a search index's excerpt and are **not used** in the ranking |
| S4 | 3GPP TS 23.501 V16.6.0 (ETSI TS 123 501, 2020-10) §5.6.9 | — | whether a cellular device's address survives mobility | a 5G core rule; 4G's equivalent not read |
| S5 | RFC 9308 §3.2 (QUIC applicability) | — | UDP NAT timeouts | cites a 2010 study, not read here |
| S6 | Android `NetworkCapabilities` reference | — | a suspended network | — |
| S7 | Apple, *Wi-Fi roaming support in Apple devices* (support.apple.com/102002, published 2024-09-25) | — | when an iPhone roams between access points | no roam duration given |
| S8 | *Where's that phone?: geolocating IP addresses on 3G networks*, IMC 2009, doi 10.1145/1644893.1644928 | 3G networks, 2009 | how often a phone's public address changes | only the abstract's first sentence read; the finding below is from the index's summary |

Not used, found but not fetched: an operator-analytics report of the share of time phones spend on Wi-Fi (2016;
refused, 403) — a share of time, not a rate of switches. **A second source for Wi-Fi/mobile switch rates** was searched
for on 2026-12-21 (21:04–21:10 UTC, measurement studies first): *Wireless network instabilities in the wild*, ICNP 2017,
doi 10.1109/ICNP.2017.8117568 (2000 smartphones; its journal version doi 10.1109/TNET.2018.2885872) counts Wi-Fi
disconnections and mobile-to-Wi-Fi switches a day by its index entries, but the publisher's page returned no text here
and the only copy found refused (HTTP 403): unread, no number taken from it. An IMC 2015 study of Tokyo smartphones
(conferences.sigcomm.org) returned a page, not its PDF. No OS vendor's or operator's published switch rate was found.

## 2. What each source says (quoted)

**Cell to cell (S1, S4).** "We collect traffic from approximately 40M users for 4 weeks". Table 1: "# handovers (daily)
… 1.7B+". "approximately 94% of HOs are horizontal (between 4G/5G-NSA radio sectors), complete within 90 ms (median of
43ms), and correspond to smartphone activity." "HOs from 4G/5G-NSA to 3G are one order of magnitude longer, with a median of
412ms and their 95th percentile exceeding 1s. The latency further increases for vertical HOs to 2G, where the median time matches the
95th percentile for HOs to 3G (≈1s), and the 95th percentile stretches beyond 3.8s." Figure 8's labels: "50th: 43ms
95th: 92ms", "50th: 412ms 95th: 1087ms", "50th: 1041ms 95th: 3799ms". For Table 2 "we take as a reference the behavior
of devices connected to 4G/5G-NSA": "The vast majority of HOs are intra 4G/5G-NSA HOs (94.14%), while vertical
HOs – from 4G/5G-NSA to 3G or 2G – correspond to 5.86% and 0.001%, respectively." "smartphones primarily initiate
intra-4G/5G-NSA HOs, contributing to 88.28% of the total, with a fallback to 3G occurring in 5.84% of the cases." (re-fetched
2026-12-21 21:00 UTC, arxiv.org/pdf/2411.19586, sha256 `c1c43e964068…`). "smartphones … exhibiting a median of 22
distinct visited sectors per day". The address: "With SSC mode 1, the network preserves the connectivity service provided
to the UE. For the case of PDU Session of IPv4 or IPv6 or IPv4v6 type, the IP address is preserved." and "the UPF acting
as PDU Session Anchor at the establishment of the PDU Session is maintained regardless of the access technology (e.g.
Access Type and cells) a UE is successively using".

**A cellular outage or stall (S2, S6).** "an average of 16 Data_Setup_Error, 14 Data_Stall, and 3 Out_of_Service events
occur to a single phone in our study." "the majority (77%) of phones do not report cellular failures during the
measurement, the maximum number of cellular failures happening to a single phone can reach 198,228". "the average
duration of cellular failures is as long as 188 seconds (= 3.1 minutes)." "In detail, the duration distribution is
highly skewed—while 70.8% cellular failures last for less than 30 seconds, the maximum duration can reach 91,770 seconds
(= 25.5 hours). Closer examination reveals that such long-duration failures typically occur in remote regions"
(re-fetched 2026-12-21 21:00 UTC, sha256 `459c9023550d…`). "∼40% of the cellular failures are Data_Stall events, which
however account for 94% duration of all cellular failures". "in most (>80%) cases a Data_Stall failure lasts for <300
seconds". A stall is "over 10 outbound TCP segments but not a single inbound TCP segment during the last minute". The
paper does not say which kinds the 70.8% are; its Table 2 of `Data_Setup_Error` codes includes `SIGNAL_LOST`. Android:
"When a network is suspended, the network's IP addresses and any connections established on the network remain valid,
but the network is temporarily unable to transfer data. This can happen, for example, if a cellular network experiences a
temporary loss of signal, such as when driving through a tunnel, etc." (`NET_CAPABILITY_NOT_SUSPENDED`, API 28).

**Wi-Fi and mobile (S3, unread; not used).** A search index's excerpt of the PDF: automatic switches between the two
"about 2.53 times per hour on average", among 89 participants over up to 10 days; 68% of users spent more time on Wi-Fi
than on mobile data; a second figure, 7.46 an hour, without what it counts. Neither what the 2.53 counts (automatic only,
or manual too) nor whether it averages over hours of use or whole days could be read; §5 asks the owner for the PDF.

**Access point to access point (S7).** An iPhone keeps its access point "until the received signal strength indicator
(RSSI) exceeds –70 dBm", then "the device scans for roam candidate BSSIDs for the current extended service set
identifier (ESSID)". With 802.1X: "Depending on the environment's authentication infrastructure, this might take
several seconds." and with 802.11r, "FT allows the devices to associate with APs more quickly." No rate of roams.

**A carrier's address or port change (S5, S8).** "UDP applications can assume that any NAT binding or other state entry
can expire after just thirty seconds of inactivity." and "By using a connection ID, QUIC is designed to be robust to NAT
rebinding after a timeout. However, this only helps if one endpoint maintains availability at the address its peer
uses and the peer is the one to send after the timeout occurs." S8, its abstract as indexed (not read in full): a
phone can show servers different addresses within a few minutes; it does not say whether by a NAT rebinding or by a
renewed device address.

**A reading pause (this project, measured).** `docs/adr/transport-idle-sessions.md` §What a real Chromium does (headless
Chromium 141, loopback, an open bidi stream): "a keep-alive ping on Chromium's 15 s timer, and it restarts the idle timer
at **both** ends"; a session survived 180 s of silence. Its own caveat: "Do not lean on the 15 s."

## 3. The ranking

*Wait* is our reader's, from network-change.md §4 (the lab page, WebTransport as it is, at the reading pace). *Client's
part*: the share of the wait a client design can change; the rest is the network's. Ranks 1 and 2 have no readable rate
and are ranked by the client's part of their wait per event; the rest by rate × the client's part, then by rate; rows
without a rate are ranked by mechanism and say so.

| rank | change | how often (label) | interruption (label) | address changes? | our reader's wait | client's part |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **Wi-Fi lost, to mobile** | **no readable source** (S3 unread, §2) | the phone's switch `S`, not split (network-change.md §5) | yes | 1.6–2.7 s (*measured*, 2026-12-10 rows), 1.7–3.0 s in the viewer (*derived*) | `D`, the noticing, and the re-dial's 0.1–0.3 s; how much of 1.6–2.7 s is `D` is unsplit |
| 2 | **mobile to Wi-Fi** | **no readable source** (as rank 1) | none needed: the old path lives 5.38–5.52 s after (*measured*, once) | yes | 0.25–0.65 s (*measured*, once) | all of it: a dial on the new network before the old one ends predicts 0 (*theory*, §4) |
| 3 | **a cellular outage or stall** (lost signal, a tunnel; Android's *suspended*) | 33 failures a phone in 8 months on average, ≈0.14 a day, a mean over a long tail: 77% of phones none, one phone 198,228 (*derived* from S2, 244 days) | **70.8% under 30 s**, mean 188 s, max 25.5 h, the long ones "typically … in remote regions" (*source*, S2) | no while suspended (S6); maybe after a data connection's teardown (`Data_Setup_Error`) (*theory*) | up to about 15–30 s, by phase: the outage alone if nothing re-dials, since the session outlives it (*theory*: RFC 9000 §10.1, "An endpoint restarts its idle timer when a packet from its peer is received and processed successfully"; with Chromium's 15 s ping the last receipt can be 15 s old when the outage starts, so only one under about 15 s is surely survived), but during a fill the 3 s stall dials into a dead network (*theory*); past the 30 s idle timeout (no ping crosses an outage): a re-dial after it, `2.1R + R + X(F)`, 0.29–0.63 s (*derived*, §4) | for the under-30 s majority, keeping the session: not re-dialling in vain while the network is down; for the rest, noticing it is back |
| 4 | **cell to cell, the same technology** | ≈42 a device a day over all devices (*derived*: 1.7B / 40M); ≈63 a smartphone a day (*derived*: 88.28% of 1.7B over 59.1% of 40M, S1 Table 2; an upper bound, since Table 2's shares take "as a reference the behavior of devices connected to 4G/5G-NSA" and the 1.7B is every handover, a small difference); a median smartphone visits 22 sectors a day, so the mean is pulled up by a tail or by back-and-forth handovers (*theory*) | median 43 ms, 95th 92 ms of signalling (*source*, S1; user-plane interruption not measured there) | no (S4) | ≈ the interruption plus any loss recovery, no re-dial (*theory*; network-change.md §3 *discard*) | none beyond the transport's loss recovery |
| 5 | **cell to cell, down to 3G** | smartphones' fallbacks to 3G, 5.84% of all handovers (*source*, S1), ≈4.2 a smartphone a day (*derived*: 5.84% of 1.7B over 59.1% of 40M; an upper bound, as rank 4's); down to 2G 0.001% of all, negligible | median 412 ms, 95th 1087 ms (*source*, S1); 2G's 95th 3.8 s is a negligible share | no (S4) | the interruption, no re-dial: under the 3 s stall at the 95th (*theory*) | none: the network's |
| 6 | **a carrier's NAT rebinding** (address or port) | after ≥30 s of silence on the path (*source*, S5); S8's changes within minutes may be this or rank 6b (unread) | 0 | the public address or port | 44–49 ms, port-only, lab relay (*measured*, connection-migration.md §5; not a phone); with the product's open stream Chromium pings every 15 s (*measured*, ADR), which keeps a 30 s binding fresh while the reader pauses (*theory*; the ADR: "Do not lean on the 15 s") | small: the session survives a rebinding today |
| 6b | **a carrier renewing the device's address** | **no source** (S8 does not say which) | as Wi-Fi lost, without an interface change | yes | as Wi-Fi lost with `S` → 0 and no OS network event (*theory*, network-change.md §4); no band | the noticing, with no OS signal, then a full re-dial |
| 7 | **access point to access point** | **no source** | "several seconds" with 802.1X, less with 802.11r (*source*, S7, no number) | no on one network (*theory*); yes with a new subnet, then as rank 1 | the interruption, no re-dial, unless it outlasts the 3 s stall during a fill (*theory*) | not re-dialling during a gap of seconds, as rank 3's short outages |
| — | Wi-Fi fading | **no source** | losses before the end | maybe | no band (§4: `D_fade` has no row) | the noticing |
| — | Wi-Fi to Wi-Fi, a new address | **no source** | as rank 1 | yes | as rank 1 (*theory*) | as rank 1 |
| — | IPv4 to IPv6 or back | **no source**; only with an interface change | as that change | yes, and the family | as the change it rides on; a QUIC connection cannot move across families (§3) | as rank 1 |
| — | VPN on / off | **no source** | on: none; off: the tunnel's teardown | yes | no band (§4) | on: as rank 2; off: as rank 1 |
| — | Ethernet, satellite, tethering | **no source** (Android has `TRANSPORT_SATELLITE` from API 35, S6) | — | — | a laptop on a phone's hotspot sees the phone's cellular changes as rank 6 (*theory*) | — |

**Expected cost an hour of reading** (*derived*, crude: every daily rate is spread over 16 waking hours; all assume the
reader is as mobile as the studies' population; ranks 1 and 2 have no readable rate, so no row; scope §Fixtures):

| change | rate an hour | wait | cost an hour |
| --- | --- | --- | --- |
| a cellular outage or stall | ≈0.0085, a mean over a long tail | mean 188 s, carried by multi-hour failures in remote regions; 70.8% under 30 s | ≈1.6 s over all phones (≈6.9 s over the 23% with any, *derived*: 1.6 / 0.23), a mean over a long tail, almost all of it the tail's and the network's |
| cell to cell | ≈4.0 a smartphone | 43–92 ms | 0.17–0.37 s |
| down to 3G | ≈0.26 a smartphone | 0.41–1.09 s (median–95th) | 0.11–0.29 s |

None of these is the client's to change but rank 3's under-30 s majority, where what the client changes is whether the
session survives, not the time.

## 4. What this project should measure and theorise deeply

1. **Wi-Fi lost to mobile**: split `S` from `D` (network-change.md §6 item 1). It is the largest client-controlled
   wait per event and the one every candidate design is judged on.
2. **Mobile to Wi-Fi with a dial before the old path ends**: the one change a client can make free; whether Chromium's
   new session takes the new default network is unread (network-change.md §4).
3. **A suspension or outage under 30 s, the address kept**, S2's majority: the session outlives one up to about 15–30 s,
   by the phase of Chromium's 15 s ping (*theory*), unless the client's 3 s stall re-dials into the dead network during a fill;
   S2 does not split below 30 s, so the share survived is unknown; QUIC's backed-off probe timeout after a long gap
   also delays the resume and is to be theorised with it; a theory of what the client should do during it (an OS
   signal in an app, the bytes in a page) and how fast it resumes after, before any run. The tail past 30 s ends on the
   idle timeout and is a re-dial after the network returns. Rank 7's gaps of seconds fall under the same rule; rank 5
   does not (its 95th is 1.09 s).
4. **How often Wi-Fi is lost and joined**: S3 re-read, or a second readable source; until then ranks 1 and 2 have no
   rate.

Discard as cases of their own (*theory*): cell to cell, within a technology or down to 3G (tens to hundreds of ms, no
address change), and the carrier NAT rebinding (survived today); they stay as the loss bursts the transport already
rides.

## 5. What only the team can answer

* **Where readers open the viewer**: a hospital's Wi-Fi (enterprise authentication: rank 7 may cost seconds), at
  home, on the move (ranks 1, 3, 4)? A reader at a desk meets almost none of this.
* **On which devices**: Android, iPhone or tablets; the rates above are Android populations (S2) or all devices (S1).
* **Through a VPN?** If a hospital's policy requires one, VPN on/off joins the top and its UDP may be blocked (network-change.md §2).
* **How long a reading lasts and how long its pauses are**: in Chromium, with the product's open stream, a pause does
  not end the session (a 15 s ping, *measured*, `docs/adr/transport-idle-sessions.md`), but that is Chromium's
  behaviour, not a guarantee; another browser or a native client without the ping ends it on the 30 s idle timeout.
* **The server's address families**: an IPv6-only mobile network reaching an IPv4-only server goes through the
  operator's translation (*theory*).
* **S3's PDF** (doi 10.1109/CNSM.2016.7818434; and if possible the ICNP 2017 paper, doi 10.1109/ICNP.2017.8117568):
  a copy fetched by the owner, so the Wi-Fi rates can be read and ranks 1 and 2 given a rate.

## Fixtures and limits

Nothing was run. The rates are other populations' (an operator's 40M devices in one European country, 2024; one
vendor's 70M Android phones in one country, 2020), not this product's readers; no Wi-Fi/mobile rate was readable. The
waits are this project's 2026-12-10 phone rows (one phone, the lab page) and the lab relay, as network-change.md §4
labels them; the 15 s ping is headless Chromium 141 on loopback. S1's times are signalling, not the user plane. No host
saturates: no load was applied.

## Corrections (2026-12-21, from the blind review's findings)

* **B1**: rank 3's interruption was given as the mean 188 s; S2 calls the distribution "highly skewed" with 70.8% under
  30 s and a 25.5 h maximum in remote regions. Now quoted in §2, in rank 3, the cost table, §4 item 3, the answer in
  short and the plain words, which said "minutes long".
* **B2**: ranks 1 and 2 carried ≈1.3 an hour from S3, which no session could read. No second readable source was found
  (§1); the rate is out of the ranking, the cost table and the plain words, the two rank by mechanism and wait, and §5
  asks for the PDF.
* **M1**: rank 5 read the 2G tail (>3.8 s) as its case and said a 3 s stall could fire; 2G is 0.001% of handovers and
  3G's 95th is 1087 ms. Rank 5 is now "down to 3G", ≈4.2 a smartphone a day, none of it the client's.
* **M2**: rank 6 and §5 said a reader idle 30 s loses the session; the ADR measured Chromium's 15 s ping keeping it open.
  Both corrected and cited.
* **m1**: rank 4 used the 94% horizontal share as the smartphone share; now S1 Table 2's 88.28%, ≈63 a smartphone a day.
* **m2**: rank 3's "address changes: no" now holds while suspended only; after a teardown it may change (*theory*).
* **m3**: rank 6 merged the two carrier cases; the device's renewed address is now its own row, 6b.
* **n1**: Jan–Aug 2020 is 244 days, not 243. **n2**: the cost table now puts every rate on one basis. **n3**: the 22
  sectors against ≈63 handovers is named in rank 4.

After the correction's review (2026-12-21): rank 3's surviving window is up to about 15–30 s by the ping's phase, not
every outage under 30 s (*theory*, RFC 9000 §10.1), and §4 item 3 adds the probe backoff; the cost table's 1.6 s is over
all phones (≈6.9 s over the 23% with any); rank 5's 5.84% is a share of all handovers; the derived daily counts are upper
bounds by Table 2's reference; two section pointers name network-change.md.

## For the owner, in plain words

A phone changes network in several ways. Most often it moves from one cell tower to the next, dozens of times a day, but
its address stays the same and the gap is a few hundredths of a second, so our reader barely notices and no new
connection is needed; dropping to an older network (3G) is a few times a day and well under a second at worst. The
changes that hurt each time they happen are leaving or joining Wi-Fi: losing Wi-Fi cost our reader 1.6–2.7 seconds on the
phone, joining it a quarter to two-thirds of a second, and the second could be made free by connecting on Wi-Fi before
mobile is dropped. How often a reader meets them we do not know: the one study that counted them could not be opened, so
we ask you to fetch it. When the mobile signal is lost (a tunnel, a lift), most losses are over within half a minute; a
few last hours, mostly in remote places. Nothing in the transport can make the loss shorter, but for the short ones (up to
about a quarter of a minute, depending on when the last keep-alive crossed) the connection can simply survive if the viewer does not give up and redial too early, and after a long one it can come back
quickly. So the work worth doing first is the Wi-Fi pair and not giving up during short mobile outages. Whether hospital
Wi-Fi's roaming between access points also matters depends on where readers actually use the viewer, which only the team
knows.
