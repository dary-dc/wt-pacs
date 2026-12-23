# Options ruled out: for what goal, and does it still hold

*2026-12-23, one session. **A reading: nothing built, run or fetched from the web.** Read: the product's documents at
`claude/release-v0` `2e57ee97a` (`docs/**`, the ADRs, `docs/lines/`), two unmerged evidence files
(`claude/app-frameworks` `1cf44dde3`: `docs/native/evidence/app-frameworks.md`, *AF*; `claude/native-parts-survey`
`0e2e88df9`: `docs/native/evidence/native-parts.md`), and on `claude/work-ledger` every `docs/queue-*.md`, the status
files' Results and `docs/lines/`. Five read-only sweeps, one per area, each wrote a table: [`areas/`](areas/) holds
them, **the plain list** (537 entries, ids N, C, D, R, Q). Each entry quotes its reason, names the goal it was judged for
and the kind of reason, and says whether it still holds. Limits: "still holds" is judged against the documents as of
12-23; a fact outside the repository (a library's release, a browser's ship) is marked **not re-checked** in the tables
and is not claimed here. Each sweep merged duplicates within its area; across areas an option can appear twice (N72
and R93, for one); §2 merges them.*

## 1 · The count (derived, from the tables)

| area | entries | still holds | unclear | no longer holds |
| --- | --- | --- | --- | --- |
| native and transport (N) | 102 | 60 | 32 | 10 |
| client, viewer, phone (C) | 80 | 36 | 38 | 6 |
| decode, codecs, ingest, disk (D) | 106 | 65 | 34 | 7 |
| ADRs and top-level docs (R) | 173 | 104 | 58 | 10 |
| queue files and line docs (Q) | 76 | 44 | 25 | 7 |
| **all** | **537** | **309** | **187** | **40** |

By kind of reason: a judgement 219, a measurement with a fixture 193, a sourced hard constraint 107, an assumption
nobody checked 16. **A judgement is the commonest reason an option is out, and a measured one is mostly a container or a
relay, not a phone** (the sweeps' reading of each M row's fixture). Most sourced hard constraints still hold; most
"no" and "unclear" entries are judgements, or measurements whose fixture or goal has since moved.

## 2 · No longer holds (named first), with the cheapest thing that settles each

**(a) The goal moved and nobody went back.**

| entries | option | judged for | why it no longer holds | cheapest settle | row |
| --- | --- | --- | --- | --- | --- |
| N5, N7, N9, N10 | Slint; Flutter; Compose Multiplatform; .NET MAUI and React Native (`native/README.md` §4) | "Desktop is the first target … phones are the goal" (README.md:63–64, 2026-10-11); MAUI and RN out for "no Linux" alone | phones are the goal; `native/design.md` names Slint, Flutter, Compose for candidate C; React Native is back in *AF* §2 | APP-OPTIONS (queued 12-23) frames each; **MAUI is not on its list** | none (APP-OPTIONS); MAUI to the owner, §6 |
| N8 | Tauri 2 as the native app's shape | a wgpu surface on every OS | "a web UI again" was a cost; it is now the point: Tauri is A's recommended host (`app-shell-options.md`:50) | moot for C; A's probe decides | none |
| R147, Q12 | the native client and the raw-QUIC door, paused 11-15 | the browser page shipped first | candidates A and C need a native QUIC part; the paused crate is its start | re-opened as the QUIC part by the network-change queue | none |
| C69, Q13 | resilience (outages, network changes) parked, `client/design.md`:97 | the 11-10 phase plan | it is the open question since 12-20 | correct the line in place | RULED-OUT-CORRECTIONS |
| N36, Q43 | a WebRTC data channel (H) | throughput on exact delivery (12-10) | for a network change it is the only family found that keeps a browser's association on iOS with no app (`candidate-discovery.md`:192); no switch has run with it | one emulator switch, `restartIce()` on the change, against the WebTransport re-dial | **DATA-CHANNEL-SWITCH** |
| R114 | one QUIC endpoint per core | the desktop server's throughput | a migrating client's packets must reach its connection; a new address was "Not modelled" | theory first: connection-ID steering with N endpoints | **QUIC-PART-LEVERS** |
| R66, R119, R144, C10, N47, N52 | 4000 B UDP payload; 0-RTT re-dial; ACK frequency; the raw-QUIC receive-cost arm | closed for want of a browser peer, or of a raw door | a native QUIC part on quinn is that peer; the door exists (`--raw-quic`) | one page listing each with its existing cell; 0-RTT is already among the network-change queue's arms | **QUIC-PART-LEVERS** |
| R122, R138, Q14; R93 against N72 | the screen-lock pair; cancelling queued decodes; the DBT hardware arm; `bbr` the default though the phone's Wi-Fi run favoured cubic-restart 9 of 10 | not built or withdrawn for want of a phone; `bbr` adopted on relay rows | phones are the goal; one complete sitting is planned | decide which enter the sitting, each with its protocol | **PHONE-OWED-CELLS** |
| Q39 | frames over HTTP/3 `GET` | a second wire not worth its cost | revived 12-22: an emulator `fetch` survived 20 of 20 switches | queued (FRAMES-OVER-HTTP3-DESIGN) | none |

**(b) Superseded by a later decision; the old line still reads as if the option were out** (`CLAUDE.md` §Docs:
corrected in place). D2, D44 (`av1/README.md`:48, :50: "AV1 alone", no lossy picture first, against the 11-09 decision
at :2443); C30, Q2 (no reduced-resolution picture, against the resolution level since 12-01); C31, C41 (no
re-decoding; the cache outside the downloader: lifted 11-30, built 12-01); D83 (rsync, "not ruled out" since 10-28);
D99 (the catalog's engine, chosen 10-25); Q8, Q11 (the 4:2:0 grey form and the unchecked hardware view, reopened 11-14
and 12-05); N43 (`native/design.md` Open 5 still open, though the patch was built 12-21/22); D51, D52 (no 10-bit split;
no GPU digest, against `decode/hardware-10bit.md` §5.4). Cheapest: one docs pass, each line corrected in place with its
later decision's date. **Row: RULED-OUT-CORRECTIONS.**

**(c) A fact moved.** R143: `getStats()` was ruled out as absent; `decode/engines.md`:105 records it on Chromium 160
and Firefox, so a stall could read the stack's RTT instead of waiting out silence: a correction and one *Open* line in
the client's design, in RULED-OUT-CORRECTIONS, no run. D33: dav1d-WASM's entropy decoder was set aside while AV1 was not
served; it is the path wherever WebCodecs AV1 is missing: DAV1D-ON-NEED (queued) covers it. N17: the Android app-scheme
link ranked second partly for a 64 KiB holdback the emulator refuted: the app-shell probe's sitting cell decides it.

## 3 · Unclear (187): the themes, by entry

* **Judged on a desktop container or a relay, for a mobile question** (the largest group): BBR and tail duplication on
  emulated iid loss (D69–D75), `readMin` and keeping late arrivals (C12, C49), element playback with software decode
  (Q31), "a native client buys nothing" at two container cores (N45), "ingest keeps HTJ2K" in the old 5–50 Mbit/s band
  (D1), WebGPU decode (D14). Each has a reopen condition its own document wrote; most name a phone.
* **"The browser cannot", which flips inside an app:** hardware decode only through WebCodecs (D13), GREY420 (D11),
  `navigator.connection` declined for WebKit (C39; Android's event is already in the switch driver).
* **A stand-in for a phone:** the 4× CPU cap (R157, R135, R136, R120, R73).
* **An assumption nobody checked:** IPv6 port-only changes "rare" (N42); multipath "not yet a product choice", with
  RFC 10069 since published by the repository's own reading (N32, not re-checked).
* **A flip condition that cellular RTT now meets:** server cancel and server ordering, rejected near RTT 0 with a
  stated flip above ~100 ms (R1, R2).

No row for these: each waits on the phone sitting, a queued row or the owner; PHONE-OWED-CELLS sorts the phone ones.

## 4 · The frame (proposed; the owner decides)

**Each option set aside carries three lines** in its evidence file, beside what `CLAUDE.md` §Measurement already asks
(how it works, what it needs, costs and gains labelled, a best-effort design per survivor):

1. **Judged for:** the goal, quoted, dated, whose.
2. **Out because:** one kind — a sourced hard constraint (quoted), a measurement (its fixture), a judgement (whose), or
   an assumption nobody checked. Only the first eliminates; the others rank or shelve.
3. **Back if:** the fact or goal change that would reverse it, checkable by a later reader. Left out when the reason is a
   sourced constraint whose source would itself have to change.

**When a goal changes**, whoever records it (the owner's word, a design's *Open* moving) greps the "Judged for" lines
naming the old goal and lists them in the new question's evidence file, each *holds*, *re-open* or *moot* in one line.
Until then none of them is cited as ruled out for the new goal.

**A good case, `client/evidence/cache-plan.md` §2 (2026-11-14), the store screen.** It holds the three lines in
substance: the goal and its rules quoted and dated; every out a sourced refusal or the owner's rule; and the back-if
where it matters: coded bytes out on the no-re-decoding rule, with its deciding number "what the owner would need to
lift the rule". The rule was lifted 11-30 and the coded-bytes cache built 12-01. **The frame changes nothing there.**

**A failed case, `native/README.md` §4 (2026-10-11), the app shapes.** "Judged for" was stated once for the plan
("desktop first … phones are the goal"), not per row. React Native and MAUI were out for failing "desktop first on
Linux", a constraint true only under that goal, though phones were already the goal; Tauri's "a web UI again" sat in a
cost column and read as a dismissal. No back-if. With the frame those rows read "back if phones come first" and "back if
a web UI is wanted"; the goal-change rule would have listed them when the native line paused (11-15) and again when the
question became a connection across a network change (12-20). **It would have caught the case.** Today's practice
caught it the day the new question was written (12-20), not over the ten weeks the table stood with phones as the goal.

**The advocate for today's practice** ([`areas/advocate.md`](areas/advocate.md), a session that wrote none of this):
§4 was a cost table, not a ruling-out, and the owner's open decision never listed Tauri (README.md:427–430); the goal was
dated and owned (README.md:63–64); the first study of the new question re-read §4 on day one, and the next day's survey
applied `CLAUDE.md`'s own rule and found five families missed; most of a six-line draft repeats `CLAUDE.md`; six lines
an option is 42–66 lines a study, against "Lean". It conceded "Back if", for options set aside on a goal or a judgement.
**Taken:** the draft cut from six lines to three, the back-if optional on a sourced constraint. **Not taken:** that the
process self-corrects. It did, once the new question was written down; §2 (a) lists eight more groups whose goal moved
with nobody going back. The goal-change rule costs one grep and one short list per change, which is what was missing.

## 5 · Rows appended (to `docs/queue-measure-2026-12-22.md`)

* **RULED-OUT-CORRECTIONS** and its review: §2 (b), C69 and R143, each line corrected in place with the later
  decision's date; docs only, a draft PR, not merged.
* **DATA-CHANNEL-SWITCH** and its review: candidate H on the Android emulator's switch rig, behaviour only.
* **QUIC-PART-LEVERS** and its review: the levers closed for want of a browser peer, read for the QUIC part (theory).
* **PHONE-OWED-CELLS** and its review: which cells set aside for want of a phone enter the one sitting (a protocol only).

## 6 · For the owner, in plain words

Of 537 options the documents set aside, 309 still stand for the reason given. 187 rest on a test made on a desktop or a
stand-in, and are worth a look when the phone sitting runs. 40 no longer hold. Most of those 40 were set aside for a goal
that has since changed: building for desktop first, or for a browser that has no network signal. Others were overtaken
by your own later decisions, while the old line still reads as if the option were out. Four new rows act on them: a docs
pass that corrects the stale lines; one emulator test of a WebRTC channel that may keep a browser's connection on an
iPhone; a page on what a native QUIC part regains that the browser lacked; and a list of the phone tests owed to the one
sitting. The fix proposed is small. Each option set aside says which goal it was judged for and what would bring it back.
When a goal changes, whoever writes the change lists the options judged under the old one. **Yours to decide:** whether
that frame goes into `CLAUDE.md`; whether .NET MAUI joins the app-options study, since it was set aside for "no Linux"
alone; and whether `bbr` stays the default before the phone rerun, since your phone's Wi-Fi run favoured cubic-restart 9
of 10.
