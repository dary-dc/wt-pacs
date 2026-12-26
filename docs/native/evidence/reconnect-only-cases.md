# The cases only a reconnect serves: how often they come in a reading hour, and what they cost

*2026-12-24. **Sources and derived numbers; nothing was built or run but a counting script on synthetic lines (§5).**
The owner, 2026-12-24: whether a reconnect is needed, and is not rare, apart from standing in for a moved connection,
"has to be investigated". Decides: how much work the reconnect deserves in the native client, and whether it comes first.
Starts from `claude/switch-cases:docs/native/evidence/switch-cases.md` (*SC*) and `switches-how-often.md` (*SHO*) beside
it, at `6bf157237`, which leave these cases **not known**; the Wi-Fi to mobile rates are theirs and not redone. Labels:
**source** (quoted verbatim, fetched 2026-12-24, the first 12 hex digits of the fetched file's sha256 in §Sources),
**derived**, **theory**, **not known**, **measured** (only where a page here measured it).*

**The answer in short.**

1. **Not rare: the pause.** In the one count found of a reader's interruptions (30 radiologists in three reading rooms,
   2024), they came 5.2 an hour, and the median of each of the three kinds it gives one for (179 of 225) lasted longer
   than the 30 s idle timeout, so **about 2.1 to 5.2 pauses an hour** outlive the connection (*derived*) (*corrected 2026-12-25:* with the app in front a pause no longer does, §2's first bullet), and each phone call that takes the phone away (about 1.1 an hour)
   is an absence past it. Neither is a phone reader's own rate: **not known**.
2. **But they cost a reader almost nothing**: once a series is held, the next step paints from memory and no dial
   happens; only an ask for a frame not held after the pause waits for the dial, about one round trip and a fresh
   window more (*theory*). At the fixtures, **0 to about 1.6 s per reading hour** (*derived*, §3), and the dial on the
   next ask that serves it is already the native client's rule ([`idle-session-redial.md`](idle-session-redial.md)).
3. **The case that costs most is one no reconnect serves**: a network that blocks UDP, "4.4% of clients" in 2016 and
   "commonly found in corporate networks" (a hospital's is one, *theory*). There the reader gets no picture over QUIC
   at all; the browser falls back to its WebSocket ([`../../transport/evidence/websocket-fallback.md`](../../transport/evidence/websocket-fallback.md));
   the native client has no TCP route.
4. **Server restarts are rare in a reading hour** (a planned one once in 9 to 60 days, *source*; crashes **not known**)
   and a closed session is dialled at once; an unreachable address family is **not known** and costs 0 when checked (*SC* §0).
5. **So the reconnect deserves little work and is needed first anyway**: the dial on the next ask is built and serves
   every case here but the blocked network; a keep-alive would remove the pause's dial at a battery cost on mobile
   data out of proportion to the tenths of a second it saves (§4). What the first native version must add is a TCP route.

## 1. The table: one line a case a move cannot serve

Waits are a reader's for the first frame asked after the event; "held" means *nearby* or the memory window already
holds it (*SC* §3). `R` the round trip, 80 ms on mobile and 40 ms on Wi-Fi at the fixtures (*SC* §4).

| case | how often in a reading hour | its population, date, label | wait, frames held | wait, not held | something cheaper removes it? |
| --- | --- | --- | --- | --- | --- |
| a pause past the idle timeout, the app in front | **2.1 to 5.2** | interruptions of reading-room radiologists on workstations, one site's three rooms, 2024 [Y24]; *derived*: at least half of the 179 of 225 whose kind has a median (phone, in-person, Teams; the 46 "other" have none) outlast 30 s, 0.5 × 179/225 × 5.2 = 2.1, and at most all 5.2; a phone reader's own pauses **not known**; a phone left alone past its screen lock turns this row's pause into the next row's absence, the split **not known** | 0: no ask, no dial | the dial: about `R` more than a warm ask, and the window regrown from fresh (*theory*) | a client keep-alive under 30 s or a longer idle timeout on both ends (§4); neither needed while frames are held |
| the app away past what the system lets it run | system: iOS "five seconds" then suspended; Android 14 and later frozen "10 seconds after entering the cached state" (*SC* §1, [AOSP]); the connection outlives the freeze only within the 30 s idle timeout; **about 1.1** phone calls an hour [Y24], *derived*, if the call comes on the reading phone (*theory*); other app switches **not known** | as above; Android 15 and 16 are under "14 and higher" [AOSP]; iOS 18 and 26 per version **not read** | 0 on return if the process lived | the dial, as above; a cold start if the system killed the process (not a connection's cost) | **no**: a frozen or suspended app sends nothing, so no keep-alive; a longer idle timeout serves an absence under it if the socket was not reclaimed, which on iOS is "purposely not documented" (*SC* §1) |
| a server restart, planned | one at each certificate renewal, "an event every 60 days or so"; the development certificate's every 9 days (*SC* §2, `deploy/README.md` §Renewal); deploys not decided: **at most 1/216 an hour** if they fall in reading hours (*derived*) | ours | 0: the close is heard and the dial goes at once | `2R` and a fresh window | schedule them outside reading hours (*theory*): then 0 |
| a server crash | **not known**: no crash is recorded anywhere read | ours | 0 until an ask | the silence rule, 3 s, then the dial (*SC* §3); a reset the client trusts would end it at once, not read for quinn across processes | not known until a crash rate exists |
| an address family the new network cannot reach | **not known** (*SC* §0, §2) | — | 0 | 0 if the client checks the new network before moving, else 3 s (*SC* §3) | the check, one part (*SC* §0) |
| a network that blocks UDP | "4.4% of clients are unable to use QUIC" (video clients, November 2016) [L17]; "between 3% … and 5% … of networks block all UDP traffic" [RFC 9308]; hospitals **not known** | *source*, both all-traffic populations | **no picture over QUIC**: a reconnect over QUIC fails as the first dial did | the same | **a TCP route**, not a reconnect: the browser's WebSocket fallback; none in the native client |

The sources, verbatim: [Y24] "Two hundred twenty-five interruptions (43 Teams, 47 phone, 89 in-person, 46 other)
occurred, averaging 2 min and 5 s with 5.2 interruptions per hour"; "The median interruption time for phone was 1 min
and 52 s, in-person was 1 min and 12 s, and Teams was 49 s"; "30 radiologists (14 attendings, 12 residents, and 4
fellows) were directly observed for approximately 90-min sessions across three different reading rooms (body,
neuroradiology, general)"; phone interruptions came "97.9% during cases". [L17] "We used video playback metrics gathered
in November 2016 to measure UDP blocking and throttling in the network. … 4.4% of clients are unable to use QUIC,
meaning that QUIC or UDP is blocked or the path's MTU is too small. Manual inspection showed that these users are
commonly found in corporate networks, and are likely behind enterprise firewalls." [AOSP] "In Android 14 (API level 34)
and higher, the cached apps freezer includes the following robust behaviors: App processes in the cached state are
frozen 10 seconds after entering the cached state."; "If all processes for a particular app are frozen, the system
terminates any active TCP sockets maintained by the app."

**What a reading hour holds** (for scale, not used in a rate): a digital breast tomosynthesis case took a median "66
seconds" to read, "from 31.9 seconds to 180.6 seconds" [C12] (2012, an enriched set: "likely to have a higher rate of
abnormalities than screening mammograms"), so a reading hour is tens of cases, each a burst of steps; *SHO* §1's 71.56 s
mean app session (2011, Android, every app) is not a reader's.

## 2. What each wait is made of (*theory*)

* **After a pause or an absence past 30 s** ~~the session is gone on both ends (the server's quinn default; the client's
  own timer fires on its next turn).~~ *Corrected 2026-12-25:* a pause with the app in front keeps its session, the client
  pinging every 15 s ([`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md) §The native client,
  *measured* on loopback, behaviour only); an absence, the app frozen or suspended and sending nothing, still loses it on both ends. The native client dials only once the want is not empty (rule **a**,
  [`idle-session-redial.md`](idle-session-redial.md), *measured* on one emulator, behaviour only). If every frame the
  reader then steps to is held, the dial never shows. If not, the ask waits the handshake, one `R` before the request
  can go (two for the first answer, *SC* §3's `2R`), and the frame comes on a fresh window rather than the one the
  server keeps across an idle spell (`server/src/transport/restart.rs`, `an_idle_spell_keeps_the_window`).
* **The browser** sends the same steps; whether its WebTransport session outlives a 30 s pause is the browser's QUIC
  stack's idle timeout against the server's (the shorter wins, RFC 9000 §10.1, not re-read here); Chromium's own **not read**.

## 3. Seconds lost an hour, ranked (*derived* at the fixtures)

The extra wait of an ask not held after a dial: `R` for the handshake and the window's regrowth for a 607 kB frame
from quinn's 12 000 B initial window, which at 30 Mbit/s and `R` 80 ms takes about three round trips more than a
warm window (*theory*: 12, 24, 48, 96, 192 kB a round trip against the 300 kB the path holds); so **about 0.3 s**
on mobile, about half on Wi-Fi. `u` the share of first asks after a pause that find their frame not held: **not known**;
0 once a series is filled within the memory window.

| rank | case | seconds an hour | label |
| --- | --- | --- | --- |
| 1 | UDP blocked | the whole visit, for the readers behind such a network: if 3–5 % of readers are, about 110 to 180 s an hour averaged over all of them (0.03 to 0.05 × 3600) **without a TCP route**; 0 with the WebSocket in the browser | *derived* on two populations, neither readers: [RFC 9308]'s 3–5 % are networks, [L17]'s 4.4 % video clients that QUIC failed for, UDP blocked "or the path's MTU is too small"; a hospital's share **not known** |
| 2 | pause past the idle timeout | ~~2.1 to 5.2 × `u` × 0.3 s: **0 to 1.6**~~ **0** with the app in front (*corrected 2026-12-25*, §2's first bullet); the 1.6 was the client without keep-alive | *derived*; `u` not known |
| 3 | app away past 30 s | 1.1 × `u` × 0.3 s: **0 to 0.3** | *derived* |
| 4 | server crash | **not known** (3 s each, with a frame owed) | — |
| 5 | unreachable family | **not known**; 0 checked | *SC* §0 |
| 6 | server restart, planned | under 0.002 (1/216 × 0.4 s), 0 if scheduled outside reading | *derived* |

For comparison, *SHO* §3 gives the whole network switch 0.007 to 0.69 s an hour with the plain reconnect at the published rates.

## 4. The cheaper remedies, and what each costs

* **A client keep-alive** (quinn's `keep_alive_interval` under the idle timeout; tried at 10 s as arm **b** of
  [`idle-session-redial.md`](idle-session-redial.md): no faster on one emulator's loopback). *Data* (*theory*): a
  1-RTT packet with a PING is 29 B of QUIC (1 B header byte, an 8 B connection ID, a 1 B packet number, PING and 2 B
  of padding for the header-protection sample, a 16 B tag), 57 B with UDP and IPv4 (77 B on IPv6), and as much again
  for its acknowledgement: about 114 to 154 B a ping, **41 to 55 kB an hour at 10 s, 16 to 22 kB at 25 s**, under a
  tenth of one 607 kB frame. *Battery* (*derived*): on LTE each packet holds the radio in its tail, "11.6 seconds
  configured by an LTE network", at "1060mW vs 11mW for LTE" idle [H14]; a ping every 10 s keeps it there for the whole
  pause, about 1.05 W more; every 25 s, about 46 % of it (11.6 / 25), each promotion not priced. At 2.1 to 5.2 pauses of
  about two minutes an hour, **about 280 to 680 J an hour** at 10 s (2.1 to 5.2 × 125 s × 1.05 W), for at most 1.6 s of the reader's wait. On Wi-Fi
  the cost is far lower, not priced here. It cannot help an absent app (frozen or suspended, §1), which a phone past
  its screen lock is: the share of a pause spent locked is **not known**, so the keep-alive is priced here on the whole pause.
* **A longer idle timeout on both ends** (`max_idle_timeout`, a server setting this server leaves at quinn's default,
  `server/src/transport/tuning.rs`): no packet while idle. A NAT that forgot the mapping in the pause (10 to 200 s,
  *SHO* §1) is crossed because the client speaks first after it, the case RFC 9308 §3.2 names: "this only helps if one
  endpoint maintains availability at the address its peer uses and the peer is the one to send after the timeout
  occurs" (*source*). Its cost is the server holding each idle session, its memory and its admission place, for the
  timeout (*theory*). It also serves an absence shorter than it.
* **Neither is proposed**: both save only `u` × 0.3 s a pause, under 1.6 s an hour at most, and `u` is 0 for a filled
  series. A row that finds `u` large on real visits (§5) would reopen it, the idle timeout first (no battery).

## 5. What the visit reports already kept can count

A kept report (`server/src/transport/reports.rs`, one line `{"at", "report"}` a report, schema 4 and later) carries the
reader's steps as `[atMs, frame, waitMs]` from the page's opening (`client/viewer/telemetry.js`, `stepsOf`), and the page
sends one report at the fill's end and one at each hide, each with its `openMs`. **A pause over 30 s** is two
consecutive steps more than 30 000 ms apart; **in front** when no report other than the fill's was sent between them,
**with a hide inside** otherwise; the step after it carries the reader's wait, a few ms when held and the dial and the
frame when not. [`lab/visit-report/pauses.py`](../../../lab/visit-report/pauses.py) counts them from the day files
(`visits-<date>.log`), one row a visit and a summary on standard error; `--over S` changes the bound.
[`pauses_test.py`](../../../lab/visit-report/pauses_test.py), in the gate, checks it on synthetic lines, its later reports carrying `fillMs` as the page's do; seven of eight
mutants fail it (the survivor moves a hide at the exact millisecond of the step after a pause, *measured*). On those
lines:

```
visit	open_s	steps	left_out	in_front	in_front_s	hidden	next_waits_ms
a	200	6	0	1	38	1	180
b	90	2	0	0		1
# pauses over 30 s: 1 in front, 2 with a hide inside; 0.08 h open, 12.4 in front per open hour
```

*Its limits* (*theory*): only visits whose reader chose to send; a hide report refused by the receiver's rate (one an
address each 30 s after five) hides a hide, so its pause reads as in front; a cine run is a gap with no steps, which is
right for the connection (nothing is asked once filled) and wrong for "the reader paused"; the time back from a hide is
not stamped, so an absence's length is bounded by its gap, not read; steps past the 16 KiB report are cut
(`left_out`); a visit that ends hidden with no later report keeps its last pause uncounted; a hide while the fill's
report is being gathered (`sendFilled` awaits `view.telemetry()`) is sent first with `fillMs` already set, so it is
taken for the fill's report and the fill's for a hide, a narrow window (*theory*). The "per open hour"
divides by the time the page was open, hidden time included. Running it on the deployment's reports is the owner's.

## Fixtures and limits

* The waits are *SC*'s fixtures: one 607 kB frame, 30 Mbit/s, `R` 80 ms on mobile, 40 ms on Wi-Fi; the window's
  regrowth is reckoned, not measured. Nothing ran on a phone, an emulator or the lab host.
* The pause and absence rates come from 30 radiologists' about 90-minute observed sessions at workstations (about 43
  hours, 225 / 5.2, *derived*), one 2024 study; a phone reader's pauses and app switches are **not known**. The UDP
  rates are 2016 video clients and network surveys, not hospitals. The keep-alive's power is a 2012 LTE network's
  figures, quoted from a 2014 paper; a current 5G radio's is **not read**.
* iOS 18 and 26's background limits are **not read** per version: Apple's background-execution text is not versioned,
  and the "five seconds" is its current text via *SC*. Android 15 and 16 fall under [AOSP]'s "14 and higher".

## Sources

Fetched 2026-12-24, sha256 of the fetched file (first 12 hex digits):

* [Y24] Yacoub, Weitz et al., *Reading Room Interruptions are Less Disruptive When Using Asynchronous Communication
  Methods*, Journal of Imaging Informatics in Medicine, 2024, `pmc.ncbi.nlm.nih.gov/articles/PMC11522212`, `389c24fb28cf`.
* [C12] Connor, Lim et al., *A comparison of reading times in full-field digital mammography and digital breast
  tomosynthesis*, Breast Cancer Research, 2012, `pmc.ncbi.nlm.nih.gov/articles/PMC3542700`, `6f57206f347c`.
* [L17] Langley et al., *The QUIC Transport Protocol: Design and Internet-Scale Deployment*, SIGCOMM 2017, a course
  mirror of the paper's PDF, `e0e622044a20`.
* [RFC 9308] `rfc-editor.org/rfc/rfc9308.txt`, `ebe07ab0c29b` (the same file *SC* cites).
* [AOSP] *Cached apps freezer*, `source.android.com/docs/core/perf/cached-apps-freezer`, `f8d382cbbccf`.
* [H14] Huang et al., PAM 2014, `web.eecs.umich.edu/~zmao/Papers/HuangPAM2014.pdf`, `8a85b4a8372d`, quoting the
  authors' MobiSys 2012 LTE measurement ([8] there); the 2012 paper's own text was not fetched (its mirror returned HTML).

## For the owner, in plain words

Besides a change of network, a phone app needs a fresh connection after a pause or an absence of more than 30 seconds,
after a server restart, and on a network that cannot reach the server's kind of address. The pauses are not rare: the
only count of a radiologist's interruptions found says about five an hour, many longer than 30 seconds. But they cost
almost nothing, because after a pause the reader usually looks at images already on the phone, and the app reconnects
only when it needs one it lacks, which costs about a third of a second, at most about a second and a half per hour of reading.
Keeping the connection alive with small packets would save that time but keep the phone's mobile radio awake, which
costs far more battery than it is worth. Restarts are rare and can be scheduled. The case that matters most is
different: about one network in twenty to twenty-five blocks the kind of traffic the product uses, and there no
reconnect helps, only a second route over ordinary web connections, which the browser already has and the native app
does not. So the reconnect is small, is needed first whatever else is built, and is already built; the native app's
real gap is that second route.
