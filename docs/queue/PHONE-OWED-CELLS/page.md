# Phone-owed cells: which enter the sitting

Written 2026-12-23 by PHONE-OWED-CELLS (`docs/queue-measure-2026-12-22.md`), from `docs/queue/RULED-OUT-RECHECK/page.md`
§2 (a) and §3 and its `areas/` tables. Nothing was run, on a phone or anywhere. Read at `claude/release-v0` `d38be878b`
(paths below are `docs/` there unless a branch is named), `claude/hardware-table` `bc30ac817` (its reviewed tip:
HW-ENERGY-PROTOCOL-FIX-REVIEW's outputs), `claude/middle-phone-bench` `c73669770` (PR 489, reviewed: MIDDLE-PHONE-BENCH-FIX-3-REVIEW),
`claude/phone-decode-memory` (PR 606), and the ledger's `PHONE-SHORT-SITTING/page.md` and `PHONE-SITTING-PLAN/page.md`.
Labels: *stated* (the cited document's words), *measured* (with its file), *derived* (computed here), *theory*.
No existing protocol is rewritten; where a reading is added to one, it is marked *outside that protocol's rule*.

"The sitting" below is the set of short sittings on `PHONE-SHORT-SITTING/page.md` (1–6 and C), which replaced the one
long sitting of the queue's §The phone: one sitting; PHONE-SITTING-3-SHEET orders them.

## 1 · The answer, one line each

| entry | decision it would move | protocol | sitting time | proposal |
| --- | --- | --- | --- | --- |
| Q14, the DBT view on the phone's hardware decoder | whether the hardware view is built as the DBT view's path where a phone takes it (the owner's, on this evidence) | **exists**: `decode/hardware.md` §23.2, with §23.4's G 8 sets (hardware-table) | 30–60 min (*stated*, §23.4, theory); 0 GB | **add** |
| Q14, its energy cell D | whether the hardware view also saves power (an argument, not the build's rule) | **exists**: `decode/hardware.md` §24.4, cell D | about 60 min (*derived*); 0 GB; cable out | **add, after §23.2 and only if its speed holds** |
| R135, the decoder count on a phone | whether `min(3, cores)` stays the phone's default or rises for HTJ2K | **exists**: cell 1 (`phone-rows/next-round.md` §4), its static form on `claude/middle-phone-bench` | about 15 min (*derived*); 0 GB | **add** |
| R122, the screen lock during a fill | whether to build the pair: a wake lock while a fill runs, a close on `freeze` and re-dial on `resume` | **none**; one written in §2.3 below, its driver a build | about 40 min (*derived*); 0 GB | **add, today's client only** (no pair built) |
| R138, cancelling queued decodes | whether to build an out-of-band cancel | none needed: a reading of rows sitting 5 and C already take | 0 | **no cell**; a derived bound to the owner |
| R93 against N72, `bbr` against `cubic-restart` | the server's default controller | **exists and is in**: sitting C (`PHONE-SHORT-SITTING/page.md` §Sitting C) | 90 min, 3.5 GB (*stated*) | **already in**; nothing to add |
| R157, HTJ2K at the screen's level for the scroll | none: the withdrawal stands on bytes, and its phone question is answered | — | 0 | **no cell** |
| R136, `startOnNeed`; P-COPY | keep a lab flag off by default, or remove it | none; one would be the energy cell's form | about 80 min (*derived*) | **no cell**; the removal proceeds (provisional, owner) |
| R120, `recycleAtBytes` for WebKit's stall | whether to turn it on for iPhones | needs an iPhone | — | **not this sitting**: no iPhone in it |
| R73, sampling the exactness check | none: the "not recommended" stands on safety | the desktop bench has no phone driver | — | **no cell**; the phone's hash speed stays *Open* |

**Added in all** (*derived*): about 85–115 min, 0 GB of mobile data, plus about 60 min for cell D when it runs.
They need no switch, no lab-host hold and no mobile data, so they make one short sitting of their own (§3), on Wi-Fi.

## 2 · Each entry

### 2.1 Q14: the DBT view through the phone's hardware decoder — add

*Where it stands.* "discard for V0, recommended" (`queue/DBT-HW-VERDICT.md`), withdrawn the same day: "speed is reason
enough to try it, and an unchecked painted view is already accepted elsewhere" (RULED-OUT-RECHECK `areas/area-decode.md`,
Q14, quoting the owner's decision). The arm is built and the phone cells pre-registered before any phone row.
*Protocol (stated, hardware-table `decode/hardware.md`).* §23.1 predictions ("hardware `output` 7-39 ms at full, software
85-181 ms", per DBT-HW-TRY's Result), §23.2 the cells (`prefer-hardware` against `prefer-software`, 8 rounds, A B B A,
latency, `fill1`, `fill3`, the depth read), its commands, and "**What it decides**: whether the hardware view is fast
enough at the view's size, and deep enough in our window, to build as the DBT view's path on the phones that take it,
with software kept as every phone's fallback." §23.4 adds the G 8 sets: "The phone run doubles: theory 30–60 min for 8
rounds".
*Cost.* 30–60 min (theory, stated). It runs from the laptop's `collector.py` through `adb reverse`, so no mobile data
and no server of ours. Precondition: the units, built on the laptop by `make_dbt_units.py` from the ingest tools.
*Build.* `claude/hardware-table` `bc30ac817`, `lab/devices/` only. It is not in `claude/lab-tools` or `claude/release-v0`
(checked: `hwdbt.js` absent at both), so the sheet names a separate checkout.
*Q62 rides on it:* the 8-bit depth cut's "DBT-HW-TRY's phone cells read for 8-bit" are these rows.

**Cell D** (§24.4): stage 0, a 10-min probe, then 12 blocks of 30 s settle, 180 s read and 30 s rest: 58 min (*derived*).
Cable out, adb over Wi-Fi, battery between 80 % and 40 % (stated). It decides nothing about the build alone. Theory
(stated, §24.2) puts DBT at "+35 to +1 200 mW (hardware cheaper)"; §24.3 resolves 100 mW in 18–20 of 20 modelled seeds.
**Proposed only after §23.2, and only if §23.2's speed holds**: a hardware view too slow to build makes its power moot.

### 2.2 R135: the decoder count on a phone — add (cell 1, static form)

*Where it stands.* `levers.md`: "Decoder count `min(3, cores)` | … a third decoder wins 7/7 on 4 cores, loses on 2 |
held (phones unmeasured)". The only phone row: "A frame's decode is 133–135 ms on both links and under both
controllers: about 21 frames a second at three decoders" and "Nothing past three software decoders on this phone is
claimed" (`client/evidence/fill-bound-on-phone.md`, one Android 16 phone, Chrome 157, `dbts_b1-q8-g8`). The phone's
model is theory: "HTJ2K has no saturation point within four decoders" (`decode/mobile/device-model.md` §3).
*The pool that follows the queue* (`followQueue`) is not re-entered: the flag was removed by row 224, and its gain was
CPU and wake-ups, not time (`levers.md`: fill ×0.998–1.002).
*Protocol (stated).* Cell 1 (`phone-rows/next-round.md` §4): HTJ2K and the view × decoders {1, 2, 3, 4}, 50 frames in
memory, 3 Williams repetitions, the drift arms last; the rule "the *saturation point* is the smallest count whose
effective time is within 10 % of the next count's". Its static form, built for a device cloud and reviewed ("Nothing
blocks the phone run", MIDDLE-PHONE-BENCH-FIX-3-REVIEW), runs on the owner's phone as it is, adding `route-policy.md`
§6's two split arms. No row of cell 1 from a phone was found in `docs/phone-rows/` or `docs/decode/mobile/`.
*Outcomes.* HTJ2K's saturation point above 3: the phone's default rises for HTJ2K (a client change, its own row); at 3:
the default holds, now measured; below 3: the phone's efficiency cores cost a decoder, and the default falls.
*Cost (derived).* Both bundles fetched once (107.4 MB and 23.2 MB, `MIDDLE-PHONE-BENCH` Result) on Wi-Fi; 34 arms of 50
frames, 2–6 s each at the model's bands, one page with no reload: under 5 min of decoding, about 15 min with setup.
*Precondition.* An HTTPS origin sending COOP and COEP (stated, `lab/devices/README.md` §Cell 1 from static HTTPS on
that branch). Whether the sitting's hosts or a `localhost` origin through `adb reverse` serve it is the sheet's check.

### 2.3 R122: the screen lock during a fill — add, today's client only

*Where it stands.* "**Not built, not measurable here**: a screen wake lock held only while a fill runs, and a deliberate
close on `freeze` with a re-dial on `resume` / `pageshow`, so the session dies on the client's terms with its records
intact" (`ARCHITECTURE.md` §A fill outlasts the screen lock). The product holds no wake lock (`wakeLock` appears only in
`lab/devices/runner.js`, which holds one to keep the screen on during lab rounds).
*What decides first, without building anything:* what today's client does when the screen locks mid-fill. If it
already finishes, exact, after unlock, the pair buys nothing; if it does not, the pair is built and measured against
today's at a later sitting.
*Theory (sources quoted in `phone-rows/next-round.md` §3, fetched 2026-11-14 by that row, not re-checked):* "screen wake
locks are released when a document loses visibility"; a locked screen hides the page. Today's client re-dials a
stalled session (`stallMs` 3000, `downloader.js:29`) and treats a decode deadline a second late as a stopped thread
(`frozenMs` 1000). So a short lock is predicted to resume on unlock, and a lock longer than the session's idle timeout
(`adr/transport-idle-sessions.md`) to re-dial once on unlock. Records lost or a fill that never ends refutes it.
*The cell (proposed; its page is pushed before any counted run, the queue's rule).* The product's viewer on the
deploy, `dbts_a1`'s exact fill (≈ 69 MB, `htj2k-tiles.md`), Wi-Fi only. Arms: *locked* (`adb shell input keyevent
KEYCODE_POWER` at 30 % of the fill's frames, unlocked after H) and *unlocked* (the same fill, untouched), H ∈ {5 s, 60
s}, 6 pairs a hold, the order seeded. The phone is set to unlock with no PIN for the cell, saved and restored as the
sheet's other settings are. Read per try: the fill ended or not, every frame exact or not, re-dials, and the time from
unlock to the fill's end against the unlocked arm's remaining time from the same frame.
*Rule.* The pair is not built if every locked fill ends exact and its time after unlock is within the unlocked arm's
remaining time plus one re-dial, in 6 of 6 pairs at each hold. Otherwise it is built (a client row), and the cell runs
again with the pair against without.
*Cost (derived).* 24 tries of about 90 s (a fill on Wi-Fi, the hold, the reset): about 40 min. 0 GB of mobile data.
*Owed before it runs:* a lock step in `lab/phone/viewer_cells.py` (a build row and its review); this page is not that row.

### 2.4 R138: cancelling queued decodes — no cell

*Its own condition* (stated, `ARCHITECTURE.md` §Open): "only if a phone shows a decode long against a switch".
*Derived bound, from a measured input.* The client keeps two frames outstanding a decoder (`perDecoder: 2`,
`downloader.js:26`). Work queued ahead of a new ask is then at most the frame decoding and one queued behind it (theory,
from the dispatch rule "first free + 1", `levers.md`): at the phone's 133–135 ms a view frame (measured,
`fill-bound-on-phone.md`), at most about 0.27 s. The exact frame's per-decoder time on a phone is predicted at 78–109 ms
(theory, PR 606 §2) and is measured by sitting 4's cell E.
*Reading, outside the protocols' rules, written before their runs:* sitting 5's cell J (an ask during the fill against
the same ask filled) and sitting C's J (the jump's wait) give the wait an ask pays inside a fill. If that excess is
under 0.27 s, queued decodes are all it could be and a cancel saves at most that; if it is several times that, the wire
explains it and a cancel cannot. The bound and those readings go to the owner; no cell is added.
*Limit.* Neither cell's report separates a frame's queue wait from its wire wait; the bound is derived, not measured.

### 2.5 R93 against N72: `bbr` against `cubic-restart` — already in

Sitting C (PHONE-CONTROLLER-CELL, `PHONE-SHORT-SITTING/page.md` §Sitting C) is the cell: three servers (`bbr`,
`cubic-restart`, `bbr-bound`) on the lab host, 12 pairs, Wi-Fi then mobile, its rule fixed ("a candidate is proposed if on
both links no time is slower than `bbr`'s … failures no more than `bbr`'s + 1, and one of F, J, R better"). The old run's
second link was USB tether ("Tether against Wi-Fi: USB is a wired link with no airtime contention", `devices.md` §7);
no reader's link is a tether, and its reading was "no difference shown at n = 11" (sitting C's page), so mobile in its
place is right. Owed by that page, not here: the lab host's TCP/UDP 4435–4436 reachable from the phone. R40, Q4 and
D69 of the areas tables are the same question and ride on it.

### 2.6 R157: HTJ2K at the screen's level for the scroll — no cell

The withdrawal stands on bytes: "where the fit is level 0 S★ sends the whole exact series, every slice ×11–14 later at
5 Mbit/s" (`client/evidence/exact-frame-by-htj2k-layout.md`), true on any device. The caveat ("this host's software AV1,
which a phone with hardware AV1 may not share") touched only the decode-bound cells, and its phone question — "whether
its fill is decode-bound" — is answered: "it is, on the one phone measured" (same file). A hardware view (§2.1) would make
the scroll's D faster still, which widens S★'s loss. Owed from the same verdict, and **not in the brief's list**: P2 (the
Lossless request on a phone: D, D+T3, D+L★) and P3 (the store on a phone), both behind Layout 1, a store change the
owner has not taken. Named for PHONE-OWED-CELLS-REVIEW and the coordinator, not proposed: no decision waits on them yet.

### 2.7 R136: `startOnNeed` and P-COPY — no cell

Both were refused "by a fixed bar, not by a loss" (`levers.md`: `startOnNeed` fill ×0.994–1.004, CPU ×0.86–0.96;
P-COPY grey ×0.95–1.05, peak −5 to −25 MB), and `paths-inventory.md` C10 proposes removing `startOnNeed` with
`readMin`. On a phone their case is energy and memory, not time. No protocol exists; one would take §24.4's form with
three arms (off, on, A/A): 6 rounds, 18 blocks of 4 min and the probe, about 80 min (*derived*), for a flag that is off
by default. P-COPY's frame-memory question is carried by sitting 4's cell M (shared against transferred, C9), the
product's two paths. **Proposed: no cell; the removal goes ahead** — provisional, the owner's to overturn.

### 2.8 R120: `recycleAtBytes` for WebKit's 16 MB stall — not this sitting

"it belongs where the stall is, and the detection rule is a device's" (`ARCHITECTURE.md`, quoted in the areas table).
The stall is WebKit's; the sitting's phone is an Android phone in Chrome. It needs an iPhone, which no sitting has.
Owed to the first iPhone the owner has (with C70's WebKit cells and N14, N26), not to this sitting.

### 2.9 R73: sampling the exactness check — no cell

The reason has two halves: it "saves at most XXH3's 1–10 % and lets a fault in an unsampled frame through"
(`adr/exactness-in-production.md`). The second is a safety judgement that holds on any device, so a phone's hash speed
cannot reverse the verdict alone. *Derived:* XXH3 at ~0.26 ns a byte on the desktop (`lab/av1/delivery/residual/
README.md`) is about 4.4 ms over a 17 MB frame; a phone several times slower (theory) stays under a tenth of its 78–109
ms predicted decode. Cell E reads `decodeMs` from `decodeStart` to `decodeEnd` (PR 606 §3), the span the checkcost bench calls "around the
decode and the check" (`lab/av1/exact/checkcost/README.md`): the check is inside it, not apart.
The desktop bench (`lab/av1/exact/checkcost`) drives Playwright and has no phone driver. **No cell**; "Open: phones'
hash speed" stays open, and R76 (the hash inside the WASM heap), which waits on it, waits with it.

## 3 · Proposed for the sitting table

One short sitting, **D: decode and the screen lock** (about 85–115 min, 0 GB, Wi-Fi and USB; no lab-host hold, no
switch), in this order:

1. Cell 1, static form (R135), about 15 min: first, on a cool phone; the battery's temperature before and after.
2. §23.2 with §23.4 (Q14), 30–60 min, after five minutes idle (§23.2's own condition).
3. The screen-lock cell (R122), about 40 min, once its driver is built and reviewed; without it, D runs 1–2 only.

And later, in its own sitting because it wants the cable out: **cell D of §24.4**, about 60 min, only if step 2's
speed holds. The coordinator or the owner adds these; this page adds no row.

## 4 · Beyond the brief's list

The areas tables hold 78 more entries whose cheapest settle names a phone or a device. Not sorted here. Those that
already ride on a sitting's cells, by the tables' own words: R40, Q4, D69 (sitting C); Q12, N39, N42 (sitting 3);
Q24, R164, C61, Q25 (sitting 4's cells M and E); Q39, C15 (sitting 6); Q43, N36 (DATA-CHANNEL-SWITCH); Q62 (§2.1); R76
(§2.9); C14, Q3 (sitting 2's arms, if a `?client=ws` arm is in it: not checked here). The rest wait on the owner or
on a protocol not yet written.

## 5 · For the owner, in plain words

Nine ideas were set aside because there was no phone to test them on. Three are worth a short evening, about an hour
and a half on Wi-Fi with no mobile data: timing the phone's video chip on the tomosynthesis preview (you asked to try
it; the test is written and built), timing how many decoders the phone should run at once (we guess three and have
never checked), and seeing what happens when your screen locks in the middle of a download (we have never looked; if
it already recovers, nothing needs building). The congestion-controller question is already in its own sitting. The
other five need no phone time: two are settled by arithmetic on numbers we will already have, one needs an iPhone, and
two would cost more sitting time than the small decision they move.
