# NEXT-PATHS, reviewed (NEXT-PATHS-REVIEW, 2026-12-23)

Blind: this session wrote none of NEXT-PATHS (its `by:` YgaMv1ca, this row's zVuTCQpL). Read: the page
`docs/queue/NEXT-PATHS/page.md` (76a32e791), its three appended briefs in `docs/queue-measure-2026-12-22.md` (cb8ce4ceb),
the sources it cites at the commits it names (`claude/release-v0` `524e57ed0`, `claude/http3-switch-emulated` `77730d9ae`,
the ledger), and the ledger's status files. A reading; nothing run. The page is a ledger document: nothing to merge.

## What holds

* **Every quote checked is at its source, word for word** (line breaks aside): about 55 quoted phrases searched in the documents
  at the named commits and the ledger, every one found where the page says, among them h3-fetch.md's "No cell is worse for
  S" and "a choice of the test", http3-switch.md's "survived 20 of 20 switches" and "The WebTransport session beside it died
  at every Wi-Fi drop", SMALL-XFER-CAUSE's three, MIGRATING-CLIENT-DESIGN's "ties a re-dial at best", S40's two in
  `ARCHITECTURE.md`, fill-cut-cost.md's two. The pointers checked (`deploy/Containerfile` l. 91, `wt-pacs.conf.template` l. 37, whose
  `${TLS_LISTEN}` `entrypoint.sh` l. 19 fills with `listen 443 ssl`: TCP only) are right.
* **No refuted path is revived without a new fact.** Path 1 (frames over an HTTP/3 `GET`): the documents never refuted it;
  every run "adopted nothing" because "a GET path is a second wire, structural, and the owner's" (`stacks.md` l. 295), and
  `delivery-prior-art.md` §8 left it to "migration and 0-RTT decide it on a phone" (quoted by `h3-fetch.md` l. 550). The
  12-22 emulator run is exactly a migration fact, and nginx's refusal (12-21) is correctly kept as nginx's. Path 2 was
  blocked, not refuted ("today's nginx 1.24 does not"); the release's `web` stage is now `nginx:1.29-alpine`, a new fact.
  Path 3 has "*Evidence:* none yet". Paths 4 and 13c are open by their own sources ("open for a design"; "a start between
  the two", BBR-START item 4, theory, not queued). Nothing in §2 reappears in §1.
* **§2's refutations stand at their sources.** RULED-OUT-RECHECK (done 12-23 00:46, after this page) reopens levers "closed
  for want of a browser peer" for a *native* QUIC part (0-RTT, an endpoint per core: QUIC-PART-LEVERS) and a WebRTC data
  channel for iOS (DATA-CHANNEL-SWITCH, on an emulator); neither touches the page's browser-side lines, but 13b's "a phone
  (G, H, I)" is overtaken for H.
* **The three picked rows** need no phone and no lab host, open with their decision, pre-register before counting, and keep
  emulator and container times out of a reader's wait, as §Rules of this file asks.

## Blockers

**B1. FRAMES-OVER-HTTP3-DESIGN's emulator cell would rerun, for the return, the study the emulator already failed.** The
brief asks for "the order of events at a Wi-Fi drop and return" on the emulator. `emulator-network-switch.md` §Verdict
(rewritten 2026-12-22, **measured**): "The pilot **fails at check 3** … the emulator keeps its cellular network up beside
Wi-Fi (`mobile_data_always_on` `1`, one cellular id throughout), so the return never reaches the session. So the
event-order study does not run on the emulator". The page lists that refutation (§2) but the brief does not name the
fixture that gets past it: `http3-switch.md` §No cellular network up at the drop (pre-registered 2026-12-22) ran the cell
with `CELLULAR_HOLDERS_OFF=1` and void drops that still had cellular up, and there the return differed ("WebTransport
`died` at the cellular network's teardown, about 30 s later"). Without it the return half's order is the emulator's, not a
phone's. Fix: the brief's cell runs with `CELLULAR_HOLDERS_OFF=1` and that section's void rule, or reads the drop only.

**B2. The owner's plain words say more than the page's own quotes.** §5: "HTTP/3 downloads were also never slower than
ours on the lab path". The page's §1 quotes SMALL-XFER-CAUSE on the release: "The 34 MB fill now favours W (+6 to +8 %)";
`h3-fetch.md` §C3 again (H3-ASK-FILL-RERUN, **measured**) has the fill during an ask "+11.4 % … not decided" and "+14.8 % …
S worse" for Sa, and the ask itself +16.8 % and +33.4 % in run 1 (not decided). And §5's "while our WebTransport session
dies and the reader waits 1.6–2.7 s for a new one" reads as the saving, where the page's own source puts a move's lead
over a re-dial in "the unmeasured noticing and early binding, not migration, which ties a re-dial at best against this
server's quinn except a half-received frame" (MIGRATING-CLIENT-DESIGN, theory). The owner decides path 1 on §5. Fix:
"never slower" replaced by what the rows say (faster on single frames and small transfers; the large fill a tie or W ahead
on the release); the gain stated as the noticing, unmeasured, plus a half-received frame (`fill-cut-cost.md`).

## Minor

* **m1. Rows done before the page was written are called "queued".** By `docs/queue/DONE.log`: HTJ2K-TRANSPORTS-RUN (12-22
  06:12; paths 1 and 3b), SHORT-TRANSFER-GAP-FIX (02:26; path 9), WEBSOCKET-FALLBACK (17:54, built: PR 650; path 6),
  DAV1D-ON-NEED (17:42, built: PR 649; path 11), DISK-READERS-PLAN (17:41; path 10), KEEP-AHEAD-DEPTH (18:38, "Outcome Z,
  provisional: K = 0 (nearby) stays the default"; 13b's E); the page was done at 22:17. The one that bears on the ordering:
  HTJ2K-TRANSPORTS-RUN (**measured**, reviewed, fixed; PR 603) found "Fill: WT ties H3", and "every HTTP arm reaches frame 40
  in ×0.30–0.55 of WT's time, clean forms included", the cause theory ("our server finishes frames it has already started
  before answering"), with its fix's caveat that at 150 ms the QUIC arms' sender lost about half its packets at the relay's
  queue. That jump gap is path 1's largest measured number and its likely cause is WebTransport's planner, not the wire
  (theory): the design should weigh it against fixing the planner (ONE-DOWNLOADER, EXACT-PAUSES-FILL) before crediting a
  second wire. The FRAMES-OVER-HTTP3-DESIGN brief already says to cite those cells; the page's §1 should say they ran.
* **m2.** The brief's "the smallest server change it needs is built on the row's branch only" should start from the lab
  `GET` path that exists (`claude/htj2k-transports`, `server/src/transport/lab_get.rs`, `--features lab-get`, its own port
  and one file), not write a second one.
* **m3.** FIRST-VISIT-ROUND-TRIPS's "(they cannot bind the same port: a second address or name, or the server answering the
  page)" is stated as fact with no source; its step (1) should source it (`SO_REUSEPORT` across two processes, the
  containers' network namespaces) or label it theory. That the release's `nginx:1.29-alpine` image carries
  `ngx_http_v3_module` is not checked here; the row's step (1) reads it (`nginx -V`).
* **m4.** Path 1's gain column calls the WebSocket's TCP twin over HTTP/2 "for free (*theory*)": a second listener on TCP
  and a second protocol stack are not free; "at little server code (*theory*)" at most.

## Verdict

The list, its order and its three rows stand; one appended brief and the owner's paragraph do not as written. Fix rows
appended: **NEXT-PATHS-FIX** (B2, m1, m4 on the page, corrected in place with a dated note) and its review. B1, m2 and m3 are
written under the two briefs as *Added by NEXT-PATHS-REVIEW* notes, since FRAMES-OVER-HTTP3-DESIGN starts on this review's
end and would otherwise run without them.

Fixtures and limits: documents only, at the commits above; nothing measured, nothing fetched from outside; every number is
its source's, on its source's fixtures, as the page lists them (§4).

## For the owner, in plain words

The sorting of the shelved paths is sound: every quotation is accurate, and nothing that had been ruled out was brought
back without a new reason. Two things needed correcting. First, the summary told you HTTP/3 downloads were never slower
than ours; on the current release our server is a little faster on the big load, so HTTP/3's edge is on single pictures
and small things, and the time it would save when a phone leaves Wi-Fi is not measured yet. Second, the emulator test
planned for the HTTP/3 idea must switch off the emulator's always-on mobile data, or it repeats a test the emulator has
already failed. Also, a run finished yesterday morning shows ordinary web servers reach a far picture two to three times
sooner than ours; that is most likely our own server's ordering, which can be fixed without a second way of sending.
