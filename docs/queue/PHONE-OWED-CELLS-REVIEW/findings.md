# PHONE-OWED-CELLS-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of `docs/queue/PHONE-OWED-CELLS/page.md` at ledger `2f448d341`,
2026-12-23, by a session that wrote none of it. A reading: nothing was run. Pins read: `claude/release-v0` `d38be878b`,
`claude/hardware-table` `bc30ac817`, `claude/middle-phone-bench` `c73669770`, `claude/phone-decode-memory` `23048eb7b`
(PR 606), the ledger at `5ec727890`. A quote is *found* when its words appear at the pin once line breaks and markdown are
removed.

**Verdict: no blocker.** All nine entries of the brief are covered, each with its decision and either a protocol cited or
the reason none is needed. The page's own proposal (sitting D) can go to PHONE-SITTING-3-SHEET once M1 and M2 are carried
there. Nothing is merged: the page lives on the ledger.

## What was checked

* **Quotes.** About 30 quoted spans searched at their pins. Found: `levers.md` (decoder count, `followQueue`, `startOnNeed`,
  P-COPY, "first free + 1"), `fill-bound-on-phone.md` (both), `device-model.md` §3, `ARCHITECTURE.md` (R122, R138, R120),
  `exact-frame-by-htj2k-layout.md` (four), `exactness-in-production.md`, `devices.md` §7, `next-round.md` §3 and §4,
  `hardware.md` §23.2 and §23.4 and §24.2 at `bc30ac817`, `checkcost/README.md`, `residual/README.md` (0.26 ns a byte),
  PR 606's 78–109 ms and `decodeStart`, the owner's words withdrawing Q14 (`queue-2026-11-30.md`:430–432). Exceptions: m1, m2.
* **Code claims** at `d38be878b`: `perDecoder: 2` at `downloader.js:26`, `stallMs: 3000` and `frozenMs: 1000` at :29; `wakeLock`
  only in `lab/devices/runner.js` and a doc; `hwdbt.js` on `claude/hardware-table` only. All hold.
* **Arithmetic, recomputed (derived).** Sitting D 15 + 30–60 + 40 = 85–115 min. Cell D 10 + 12 × (30 + 180 + 30) s = 58 min.
  Cell 1's static form: 3 Williams rows × 10 arms + 4 drift arms = 34, matching `lab/devices/README.md` §Cell 1 from static
  HTTPS. R138 2 × 135 ms = 0.27 s. R73 1.9 % × 233 ms = 4.4 ms. R136 18 × 4 + 10 = 82 min. R122: 12 untouched tries of 90 s,
  6 of 95 s and 6 of 150 s = 42.5 min with the holds, "about 40" holds. All hold.
* **Decisions.** Each of Q14, cell D, R135 and R122 has a decision, its outcomes and what each leads to. Q14's and R135's are
  the protocols' own, cited unchanged. R122's is new (§2.3): M1. The five "no cell" entries each give a reason a source
  backs; R136's "removal goes ahead" is marked provisional and the owner's, as it must be.

## Findings

**M1 (major, carried by the sheet; not a blocker of the page). R122's 60 s hold sits on the server's 60 s idle timeout.**
§2.3's theory predicts a short lock resumes and "a lock longer than the session's idle timeout" re-dials once, and picks
H ∈ {5 s, 60 s}. The timeout is 60 s with a server keep-alive every 20 s (`adr/transport-idle-sessions.md`:11, found).
A 60 s hold plus the unlock's own seconds straddles that bound, so the cell cannot tell its two predictions apart. And
(*theory, not checked*) Chrome's network process may go on answering keep-alives while the page is hidden, so the
session may outlive any lock the phone does not doze through. A verdict "the pair buys nothing" from locks of at most 60 s
would then reach past its fixtures, to the minutes-long locks a reader leaves. Fix where the cell's page is written
(before its first counted run, §2.3 says): a hold clearly past the timeout (120–180 s; +6 to +12 min, *derived*), the
re-dial count read per try so the mechanism is seen, and the rule's "plus one re-dial" given in seconds (as written it is
not a time: `redialMs` 1000 and `dialMs` 5000 are its candidates).

**M2 (major, for the sheet). §4 understates what is owed beyond the brief's list.** "The rest wait on the owner or on a
protocol not yet written" does not hold for these, from the same `areas/` tables:
* **D14, WebGPU HTJ2K block decode on a phone** (`area-decode.md`): the tool is built (`lab/av1/decode/webgpuht`) and its
  phone stage is pre-registered (`decode/levers-protocol.md` §L3 at `d38be878b`: "*Stated now for the phone stage:* worth a product design
  only if, on each phone measured, a warm…"; "Only a phone decides the little-core case"). Wi-Fi and 0 GB if served as cell 1 is (*theory*, not checked): a candidate for
  sitting D beside cell 1, which reads the same decoders.
* **Q31, element playback for the ultrasound clip** (`area-queue.md`): its phone cells are built and dry-run
  (`docs/queue/US-ELEMENT-PHONE-CELL.md`, `claude/us-element-play` `f1d83caad`). Shelved by the owner ("the video element
  leaves the release"), so it waits on the owner, but the page should say a built cell is there to run.
* **N45, a native client on a phone** (`area-native.md`): M4 PHONEFIRST is written (`native/README.md`:410). It waits on
  an app shape (APP-OPTIONS), not on a protocol.
* **C12 (`readMin` on cellular) and C49 (a late frame kept, far jump on cellular)**: each names "one phone cell" and has no
  protocol. Mobile data; they wait on one being written.
* **R1, R2, R13** (server cancel, server ordering, the deep ask window): "no longer holds" or "unclear" because cellular RTT
  meets their stated flip. Their settle is netem at phone RTTs, not a phone; no sitting time, but no row holds them either
  (not in RULED-OUT-RECHECK §2's rows; R13 is not on its page at all).
None of these blocks the page's nine; the sheet should carry D14 and mark the rest with where each waits.

**m1. Sitting C's rule is quoted in a form it no longer has.** §2.5's "a candidate is proposed if on both links no time is
slower than `bbr`'s … one of F, J, R better" is not found; sitting C's rule was re-fixed by PHONE-CONTROLLER-CELL-FIX (a
median bound 1 + δ, δ = 0.05, and "neither is *higher*"). The conclusion (already in) is unaffected.

**m2. Two citations.** The Q14 withdrawal is in `areas/area-queue.md`:24, not `area-decode.md`. "P2" and "P3" for the
Lossless request and the store are not labels in `exact-frame-by-htj2k-layout.md` §Owed (:78–86), which names them in prose.

**m3. §23.2 asks for the phone "on battery"; its commands use `adb reverse` over USB**, which charges the phone (*theory*).
The sheet should say how both hold (charging off, or adb over Wi-Fi as cell D does), without changing the protocol.

**m4. Unlabelled theory.** §2.6's "a hardware view would make the scroll's D faster still, which widens S★'s loss" is theory
and not labelled.

**m5. R122's driver row is owed and not appended.** §2.3 says so and leaves it to the coordinator, within the brief; the
sheet cannot give step 3 a build without it.

## For the owner, in plain words

The page is right on all nine ideas it was asked about: its quotes are where it says, its sums add up, and the three short
tests it proposes each say in advance what result leads to what. Two things to fix before the phone is in hand. The
screen-lock test locks the phone for 5 or 60 seconds, but the server gives up on a silent connection at exactly 60
seconds, so it cannot tell whether a long lock is survived; one longer lock (two or three minutes) fixes that. And there
is one more short Wi-Fi test ready to run that the page missed: the graphics-chip decoder for the exact pictures, already
built, with its phone rule written. A few other phone ideas are waiting on you or on a protocol nobody has written yet.
