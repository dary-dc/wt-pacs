# What a view asks for: a model of the reader, and one rule

**Question:** What should a view ask for, in what order, while a reader scrolls, plays or jumps, under a memory bound
and a link bound, as one rule?

*Written 2026-11-22 (ASK-MODEL). **Theory and sources; nothing built, run or timed.** It reads the client at
`origin/claude/unified` `4a2b4277f`. Each number is labelled **(S)** a source quoted in §11, **(M)** measured in this
repository and cited, **(D)** arithmetic on (S) or (M) numbers, **(T)** this file's model, or **(A)** assumed. The
earlier proposal is [`what-a-view-asks-for.md`](what-a-view-asks-for.md) (2026-11-02); §8 says where this file keeps
it and where it differs. The design it would change is [`../design.md`](../design.md) §Open, *What a view asks for*.
§12 (2026-12-02) is the rule's first build design, window v0;
§13 (2026-12-10) asks whether one window can replace the fill and on demand.*

## 1 · The answer, short

**One key, used three times.** For every frame of every series a view shows, the client keeps one number, its
**need time**: how soon the display can require it, along the paths the reader's mode allows. The want lists the
missing frames by need time, soonest first. The store, over its budget, lets go the held frame whose need time is
latest: while the reader moves, a frame behind needs a turn first, so the farthest behind goes before any frame
ahead; while the reader dwells, the farthest either side. The transport commits (writes where
no later ask can pass) no more than keeps the link busy. A fill, an ask, a cine run, a window and an arbiter over
several series are this rule at different parameter values; none is a mechanism of its own (§4).

Four things follow that no earlier text here states:

1. **With no slice skipped, the order inside each direction needs no model of the reader.** The display reaches
   frame c + 2 only through c + 1, so nearest-first on each side is never worse (§3.1). The whole ordering problem
   is one merge of two lists.
2. **With no slice skipped, where the window sits at a turn is not the store's choice.** When the pipeline is
   slower than the reader (ρ < 1, the pipeline's rate over the reader's), the display is held at the pipeline's
   rate once the held frames run out, so nothing builds up ahead: at a turn every hold has about W − 1 frames
   behind, the leg just crossed. The hold decides only when the pipeline may fetch past them on the way back, and
   which side a dwell fills. Letting go behind first while the reader moves, and centred while the reader dwells,
   is the best or tied-best arm in every case of §5's simulation (derived, not measured). *Corrected 2026-11-22
   (ASK-MODEL-FIX): this item first said the window belongs behind a back-and-forth reader, by ρ ahead to 1
   behind; under the file's own model that split is the worst arm in every case without a dwell and the best in
   none, and it is struck (§5).*
3. **`waitAhead`'s k is not a constant.** It stands for "the frames already committed", C ÷ b: 38 frames of CT, 13
   of the DBT view, 2 of the exact DBT frame, under Chromium's 6 MiB (§6). The measured k = 8 was adopted on CT cells
   only; on DBT it had no vote.
4. **The window is the normal case for DBT, on a workstation too.** One DBT hanging, four views current and prior,
   is 5–6 GB decoded (D, [`what-a-view-asks-for.md`](what-a-view-asks-for.md) §3), so "hold the whole series"
   fails as a design premise wherever the hanging is complete, not only on a phone.

## 2 · The model

**The reader** has a mode and two positions.

* The **display's frame** s is what is painted. The **target** p is where the reader's input has asked the display
  to be. They differ whenever input outruns the pipeline. Today's client has one index for both.
* **Cine** at rate r: the path is known exactly (a loop, a sweep or a stop: the three IHE requires, S1). **Scroll**
  at rate v with a direction: the path is known one step ahead, and the reader may turn at any step. **Dwell**:
  v = 0, no direction. **A jump** sets p to any frame and then dwells.
* Sources for the scroll: eleven DBT readers' search "most closely aligns with a type of vigorous drilling
  strategy" (S6's abstract, fetched); its body, as this repository recorded it and **not verified** here, has them
  scroll "through 3.8 image slices during a single fixation" and make "sawtooth plots as the observer moves back
  and forth through the stack multiple times". So the back-and-forth reader rests on "drilling". The three naïve
  observers and three radiologists of a lung CT study scrolled at "25-30 fps" at detection, against their own
  "subjective estimate of 5 frames per second" (S4); adjacent looks on film "averaged 0.54 seconds" (S5). So v
  runs from about 2 to 30 frames a second, and a scroll is a sawtooth whose leg length, and whether a reader dwells
  before a turn, no source gives **(unknown)**.

**The pipeline** is one server with a head start.

* b the coded bytes a frame, G the session's goodput, d the effective decode a frame. Its rate is
  **μ = 1 ÷ max(8b ÷ G, d)** frames a second ([`../../transport/link-profiles.md`](../../transport/link-profiles.md)
  §2's rule, turned over).
* **C, the commitment**: bytes written where a later ask cannot pass them. An uncommitted frame asked now is held
  after the **lead** L = RTT + (C + b) × 8 ÷ G + one decode. Measured here: "the ask's wait is B, and every gain
  came from shrinking it; the queue alone moves nothing" (M, [`ask-during-a-fill.md`](ask-during-a-fill.md)
  §Verdict; its B is this C).
* **ρ = min(1, μ ÷ v)**: how much of the reader's rate the pipeline keeps up with.

**Memory** is W frames a series: the budget's bytes over s_d, one decoded frame.

**A frame's value** is the chance the display needs it before it can arrive. Need time is when; the lead and the
queue ahead of it are "before it can arrive". The cost to minimise is the reader's total **wait**: the time the
display stands on a frame because the next one on the path is not held. With no slice skipped (§3.4) a late frame is
never passed over, so every late frame is a wait, and stale pictures do not exist.

## 3 · The premises, questioned

### 3.1 "The order needs a prediction of the reader"

Only one number of it does. **Claim (T):** under no-skip, sending c + δ before c + δ − 1 never shortens a wait.
*Proof:* the display shows c + δ only after c + δ − 1, so the wait at c + δ − 1 ends no earlier than that frame
arrives; swapping the two arrivals leaves the later of them unchanged and makes the first needed one later. The same
holds behind. So each side is sent nearest-first whatever the reader does, and frames between s and p come before
both (the display must cross them: need time now, chance 1). What is left to choose is how the two sides
interleave, and how deep each is held. That is what a reader model is for, and §5 needs one number from it.

Every surveyed viewer orders by index distance too ([`how-viewers-and-readers-ask.md`](how-viewers-and-readers-ask.md)
*What viewers do*); the claim says why that is right and that it stops being right the moment a display may skip.

### 3.2 "A fill runs from the first frame, in order"

It is the rule's answer in one case: a path that starts at frame 0 and never turns (a cine from the first frame,
which is how an ultrasound clip is played, S2). For a view that opens elsewhere, or a reader who scrolls, frame 0
has no claim: the path starts at the frame the view opens on. Measured here on a 29-frame DBT series: the centre
five frames in 1.19 s asked first against 3.65 s in index order, at 20 Mbit/s (M,
[`what-a-view-asks-for.md`](what-a-view-asks-for.md) §5). Which frame a DBT view opens on is the viewer's and
unsourced; the rule takes it as the start of the path and needs nothing else.

### 3.3 "A whole series must be held"

| | decoded (D) | fits 256 MiB | fits 1 GiB |
| --- | ---: | --- | --- |
| one `dbts_b1` frame, 2560 × 3328 × 2 B | 17.04 MB | 15 frames | 63 ≥ n = 50 |
| `dbts_b1`, 50 frames | 852 MB | no | yes, alone |
| a DBT hanging, four views, current and prior | 5–6 GB ([`what-a-view-asks-for.md`](what-a-view-asks-for.md) §3) | 1 frame a view | 7 frames a view |
| an ultrasound clip (`usb_cine` 64 × 512², `us_liver` 70 × 760 × 421 RGB) | 17 MB grey, 67 MB | yes | yes |

* **What a device gives a tab has no source.** The platform states physical memory only: a class-V phone "MUST have
  at least 8 GB of physical memory", and a handheld under 1 GB must call itself low-RAM (S3). The Device Memory API,
  which the earlier proposal built M on, is since 2026-10-20 a W3C *Discontinued Draft*: "It is inappropriate to
  cite this document as other than abandoned work" (S7); WebKit declined it ([`../../CLIENTS.md`](../../CLIENTS.md)
  §On WebKit) and the earlier proposal records none in Firefox. So M is a deployment
  setting with one default, **(A)** 256 MiB a page, until a device session reads where a tab is killed
  ([`../../decode/mobile/device-model.md`](../../decode/mobile/device-model.md) §5: one `dbts_b1` series is "most of
  what a 3–4 GB phone has free").
* **So the window is the rule and "the series fits" its special case W = n.** That holds for every ultrasound clip
  and for one DBT volume on a workstation; it fails for a DBT hanging everywhere (§1 item 4).
* **Two options the arithmetic offers, named and not pursued:** holding the *coded* bytes of frames outside the
  window (the view is 464 KB a frame against 17 MB decoded, ×37, D), so a return costs a decode and no round trip;
  and holding frames at the screen's size. The first reopens "no re-decoding" (2026-10-10), the second "no
  low-resolution preview" (§10). *Corrected 2026-12-23:* "no re-decoding" was lifted 2026-11-30 and the coded-bytes
  cache built 2026-12-01; a resolution preview no smaller than the screen is a delivery since 2026-12-01
  ([`../design.md`](../design.md) §Decided).

### 3.4 "A slice may be skipped"

The profile, verbatim (S1): "The Image Display shall not skip slices during manual or automatic scrolling." Its
note: "if the Image Display is unable to keep up with the user’s requested frame rate, then the display will show
all slices rather than scrolling faster." And: "a maximum scrolling rate of at least 25 frames per second for an
entire 5 MP display is desirable"; "Scrolling shall be in spatial sequence".

* **The stride ADR's argument does not survive it for DBT.** The ADR
  ([`../../adr/stride-is-bandwidth-conservation.md`](../../adr/stride-is-bandwidth-conservation.md)): "the alternative
  to skipping a frame is not that the reader sees it, but that it arrives after the reader has already moved past
  it." Under S1 the reader cannot move past it: the display holds the reader at the pipeline's rate. So the frame
  the ADR would not fetch is the next frame the display must show, and fetching it is the only way forward. Its
  9 slices a second is no source's ([`scroll-rate-and-skipping.md`](scroll-rate-and-skipping.md)).
* **What S1 leaves open, and this file does not decide:** a jump. S1 binds "manual or automatic scrolling"; a link
  to a finding's slice is not scrolling. Whether dragging a scroll bar's thumb is a scroll (every slice) or a jump
  (none between) is the owner's reading (§9).
* **What it does to input.** If the display shows every slice at its own pace, input beyond it is a backlog p − s
  that plays out after the reader's hand has stopped. S1's note describes the other reading: the scroll *is* as
  fast as the display, so input is taken at the display's rate and the backlog stays at a step or so. The viewer's
  choice; the rule below works for both.
* **It simplifies the asking.** The measured comparison of what a scroll ahead asks
  ([`what-a-scroll-ahead-asks.md`](what-a-scroll-ahead-asks.md)) judged *stale* time, the cursor showing another
  frame than its own, and its only policy that lost no cell, the cursor's frame only, drops the frames the cursor
  passed. Under no-skip those frames are the path: the policy is not admissible for DBT, and *stale* is not the
  measure. The cine on this branch still steps on a timer whether or not the frame was painted
  ([`cine-shows-every-slice.md`](cine-shows-every-slice.md): the fix is on its branch).

### 3.5 "An ask and the fill are two mechanisms"

They differ in one quantity, C. A run is the want's ascending head written without waiting for the client; an ask
is the want's head when it is not the next index. The run's advantage is the server reading ahead and no request a
frame; its price is that everything written is committed, and a turn or a jump then waits L. The measurements
agree: the one queue alone, which keeps a fill alive through an ask, read as today's server wherever the fill was
already written, and the send window that follows cwnd took the ask to ×0.24–1.01 of today's in every cell (M,
[`ask-during-a-fill.md`](ask-during-a-fill.md)). The smallest C that costs no throughput is what keeps the link
busy: about a congestion window and the frame being written (T; the lab flag's cwnd + two frames is that with a
margin). Under it a run and asks held at the saturating depth carry the same order, and whether the run is still
needed is one owed measurement ([`how-viewers-and-readers-ask.md`](how-viewers-and-readers-ask.md) G1).

## 4 · The rule

```
path(mode)     cine: the loop or the sweep from s, exactly.   scroll, dwell, jump: s → p, then outward from p.
need(i)        the path's distance to i ÷ the mode's rate (r for cine, v for a scroll; dwell: the distance alone).
want           the frames not held, by need, soonest first; replaces the one before.
               scroll: s → p first, then ahead of p.  dwell and after a jump: behind and ahead in turn.
hold           over the budget, let go the frame whose need is latest; refuse a fetch it would let go at once.
               cine: the frame just shown is the farthest on the path.  scroll: every frame behind before any
               ahead, the farthest first.  dwell and after a jump: the farthest either side (centred).
commit         no more than keeps the link busy; never ask a frame committed to arrive sooner than the ask would.
show           the next frame on the path once held and painted; none passed over (S1).
```

The rule needs no estimate: the mode and the direction of the last step asked are what the client already knows.
ρ decides how long the waits are, not which frame goes (§5). *Corrected 2026-11-22 (ASK-MODEL-FIX): the hold first
weighed a frame ahead at δ ÷ ρ̂, with ρ̂ estimated in the session; §5 strikes that split, and ρ̂ with it.*

**What each existing piece is, in the rule.**

| built or proposed | the rule at |
| --- | --- |
| the fill from frame 0 | a path from 0 that never turns, W = n, C whatever the server writes |
| an ask | a want of one frame |
| nearest-first (c, c + 1, c − 1, …) | dwell: both sides in turn |
| `waitAhead`'s ascending want | a path that never turns from c: cine's order, used for a scroll |
| the memory window of [`what-a-view-asks-for.md`](what-a-view-asks-for.md) | hold, with a fixed three quarters ahead |
| the useful frames first | a path that starts where the view opens |
| the play gate of a cine | need against arrival, checked before the first step (below) |
| one fill at a time across viewports | the want merged over series, C deep (§4.2) |

### 4.1 Cine

The path is exact, so need is exact, and the display steps only onto a held, painted frame. Starting at once is
right when each miss arrives before its turn. Number the path's next n places 0 to n − 1, place 0 the frame shown
now, places 0 to h − 1 held: place j is needed at j ÷ r and its miss arrives at (j − h + 1) ÷ μ. This holds for
every j when **h ≥ n − ρ(n − 1)**, about n(1 − ρ) (D, ρ = μ ÷ r); otherwise the cine stalls at the hole however
it is started. Then there are two honest behaviours, and the modality picks:

* **wait, then play at the clip's rate**: for ultrasound, where a slowed clip misstates motion. The rate rule read
  here is the Basic Image Review profile's cine ("The default shall be the frame rate specified in the DICOM
  attributes, if present", S2), a general viewer profile: no profile read here binds breast ultrasound;
* **play every frame at μ and say the rate**: what S1's note describes for DBT.

Every ultrasound clip fits memory (§3.3), so after one pass nothing is asked again; the gate matters once a clip.

### 4.2 Several series under one arbiter

The key does not stop at a series: need(series, i) orders one want across everything the page shows.

* **A visible viewport's frame on screen** has need 0. **The focused viewport** runs its mode's path. **A visible
  viewport not being moved** dwells: a short centred window. **Linked scrolling** moves both, so both are focused.
  **A series not on screen** has the need of its place in the hanging's order (**(A)**: the reader goes through the
  hanging in order; no source gives the order).
* **Memory follows need, not equal shares.** The earlier proposal split M by visible viewports. Under the key a
  dwelling viewport keeps a lead's depth either side and the focused one takes the rest; when focus moves, so does
  the budget, and what the old viewport lets go is its farthest frames.
* **The link.** Each series is its own session today, so two fills are two congestion controllers and two deep
  commitments, and no client order survives that. A client arbiter can gate which session is asked, and it holds
  the merged order only if each session's C is shallow: the same condition as §3.5. Carrying several series in one
  session is the clean form and a wire change (§6).

## 5 · What the hold decides at a turn

*Rewritten 2026-11-22 (ASK-MODEL-FIX, after ASK-MODEL-REVIEW's B2). The first version derived a window kept
behind by ρ ahead to 1 behind, with a leg of (W − 1) ÷ (1 − ρ²) frames and no wait, from a pipeline that keeps
adding frames ahead while the reader crosses the tail. Under no skip that fetch is what the split's hold refuses,
and the window it assumed at a turn never forms. The split and its table are struck; what follows is the same
model run through.*

Let a scroll be a sawtooth of legs ℓ frames at v, the window W, one fetch at a time at μ, ρ = μ ÷ v < 1, a store
that lets go only past its budget (`client/view/store.js:52`), and a hold that refuses a fetch it would let go at
once. The client learns of a turn when the input asks for the step back (§2's target).

1. **The window at a turn.** Once the held frames run out the display is held at μ, each frame fetched as it is
   needed, so nothing is ahead at the tip under any hold: about W − 1 frames are behind, the leg just crossed,
   less the frame in flight past the tip when the turn comes (T).
2. **What the hold controls on the way back** is when the pipeline may fetch past that tail: each fetch must let
   go a frame the reader has just crossed. If it may only after k₀ steps, the leg with no wait is
   **n = (β − ρk₀) ÷ (1 − ρ)**, β ≈ W − 1 (D). Letting go behind first gives k₀ = 0 and n = (W − 1) ÷ (1 − ρ);
   centred waits until the reader is halfway, k₀ = W ÷ 2; the struck split until k₀ = W ÷ (1 + ρ).
3. **A dwell before the turn.** While the reader stands, the client cannot know the next direction. Filling
   ahead spends the tail; centred keeps half of it. With p the chance a dwell ends in a turn and a fraction f of
   the window kept behind, the next leg's free run is about [pf + (1 − p)(1 − f)] (W − 1) ÷ (1 − ρ): linear in f,
   so the best split is all one side, set by p, and **centred is the best worst case when p is unknown** (T). No
   source gives p.

**Simulated** (derived: §2's model run as events, `claude/work-ledger:docs/queue/ASK-MODEL-FIX/legs.py` and
`legs-output.txt`; it reproduces ASK-MODEL-REVIEW's toy,
`claude/work-ledger:docs/queue/ASK-MODEL-REVIEW/sawtooth.py`, exactly where the two share a case, and adds the
turn seen only by the input and a dwell at each turn). W = 15, v = 25 frames a second, no RTT, a lead of 0, a
constant μ. Wait a leg after warm-up, seconds:

| case | behind first, moving or not | three quarters ahead | centred (as built) | the struck split | behind first moving, centred dwelling |
| --- | ---: | ---: | ---: | ---: | ---: |
| ρ = 0.216, legs of 12 (≤ W − 1) | 0 | 0 | 0 | 0.03 | 0 |
| ρ = 0.216, legs of 20 | 0.50 | 0.50 | 0.87 | 1.24 | 0.50 |
| ρ = 0.216, legs of 40 | 3.40 | 3.40 | 3.77 | 4.14 | 3.40 |
| ρ = 0.5, legs of 40 | 0.56 | 0.72 | 0.88 | 1.04 | 0.56 |
| ρ = 0.8, legs of 40 | 0 | 0 | 0.05 | 0.10 | 0 |
| ρ = 0.216, legs of 40, a 1 s dwell at each turn | 4.29 | 4.29 | 4.29 | 4.66 | 4.29 |
| ρ = 0.216, legs of 40, a 3 s dwell at each turn | 5.85 | 5.29 | 4.55 | 4.75 | 4.55 |
| ρ = 0.8, legs of 40, a 0.5 s dwell at each turn | 0.29 | 0.29 | 0.09 | 0.13 | 0.09 |

The closed form of item 2 orders the no-dwell rows the same way and reads 0.2–0.4 s lower: it leaves out the frame
in flight past the tip (one 1 ÷ μ, 0.19 s at ρ = 0.216) and the steps before the input shows the turn. A leg of at
most W − 1 frames is held whole after one pass under every hold that lets go only past its budget (ASK-MODEL-REVIEW
B1). Every dwell in the simulation ends in a turn (p = 1), the case most favourable to keeping frames behind; the
struck split wins no row even there. The limits: no RTT, one frame at a time, legs of one length, no reader data.

A reader who never turns is a cine, whose path the client knows: the hold lets go the frame just shown.

**What ρ is on a phone** for the `dbts_b1` view (3.71 Mbit a frame), at a reader's 25 frames a second (derived on
theory: [`../../decode/mobile/device-model.md`](../../decode/mobile/device-model.md) §4's effective decode, which that
file labels (T), and [`../../transport/link-profiles.md`](../../transport/link-profiles.md)'s goodputs):

| | μ, frames a second | ρ at 25 |
| --- | ---: | ---: |
| decode-bound, premium phone (33–48 ms) | 21–30 | 0.83–1 |
| decode-bound, middle (41–132 ms) | 7.6–24 | 0.30–0.98 |
| decode-bound, entry (90–200 ms) | 5–11 | 0.20–0.44 |
| wire-bound, LTE one far stream (27–85 Mbit/s) | 7.3–23 | 0.29–0.92 |
| wire-bound, 20 Mbit/s (the lab's `r20000`) | 5.4 | 0.22 |

So S1's "desirable" 25 frames a second past what is held is out of reach on most phones whatever the link, by the
decode alone (derived; the decode ranges are the device model's, one phone measured). Inside what is held a step
costs a paint. The window's place is what the client controls.

## 6 · The three settings, and what the wire would need

| setting | its evidence | in the model | default |
| --- | --- | --- | --- |
| `waitAhead` k | **(M)** k = 8 adopted by its rule on five decided CT cells, both engines, forward wait −88 to −1 044 ms, fill ×0.92–0.95; on DBT "no vote" at 8, and k = 2 and 4 later by +1.7 to +5.2 s at 5 Mbit/s in Chromium ([`ask-order-during-fill.md`](ask-order-during-fill.md) §Run) | two things under one name. Its order is the cine's path used for a scroll. Its wait is "never ask a committed frame": k\* = C ÷ b, at 6 MiB **38** for `ct_lidc`'s 164 kB, **11** for `dbt10_ea1141`'s 0.57 MB, **13** for the `dbts_b1` view, **2** for its exact frame, **1** for a 4.8 MB mammogram (D). Under a window that follows cwnd, 2 or 3; under one queue the wait is the server's ("skipping a frame already sent") and k has nothing to do | **stays off.** The scope is DBT and ultrasound stacks and no DBT cell voted for it. The model does not explain the DBT cells that got worse (k = 2, 4 are under its k\* of 11): a miss, and P3's first cell |
| `span` g | **not run**: on its review's model spanning costs 1.90–1.96× where the rule needed ≤ 0.6× ([`spanning-small-gaps-in-the-misses.md`](spanning-small-gaps-in-the-misses.md)) | a run crossing held frames. Under the rule the held frames of a series are one interval around the display (each side is filled nearest-first and let go farthest-first), so the misses have no small gaps to span. A single hole (a frame that failed its check, a failed cache read) is one ask | **0, and removed** |
| `holdEveryOther` | a lab lever that makes the half-held store `span` was to be tested on | no state the rule produces | **removed with `span`** |

**What the wire would need**, each structural and the owner's, none designed here:

1. **A shallow commitment** (`--send-window-follows-cwnd`, lab only today): the one lever every measured gain came
   from. It is also what lets a client arbiter order several sessions (§4.2).
2. **An ask that does not end the fill** (the one queue, PR 96, M3): the server's queue is then the want, and the
   client's re-ask of the rest, its three `refill` modes and `waitAhead`'s wait go. Measured alone it moves no time.
3. **A want as ordered ranges that replaces the queue**: `stream_frames` taking a list. Only if G1's owed
   measurement shows asks at the saturating depth lose to runs; a tie means the client holds the want and the wire
   stays as it is.
4. **Several series in a session** (a series field in each message): only when a viewer has viewports.

## 7 · Predictions a cloud run could refute (an outline for the next queue; nothing run)

A protocol row by another session writes the bands, the VOID rule and the A/A pair before any row. The existing
drivers: the sawtooth and cine traces of `lab/viewer/trace.js`, the viewer check's `--cine`, the store's budget as
the memory lever (never the browser's own pressure). Two things must be built first, as lab levers: a display
that never skips with p apart from s, and the hold key. Each cell measures μ̂ first, with no reader, and ρ is the
cell's own.

| | cell | prediction (T) | refuted when |
| --- | --- | --- | --- |
| P1 | `dbts_b1` view, W = 15, a sawtooth at 25 a second, ρ ≈ 0.22, no dwell, legs of 20 and of 40; arms, each letting go only past its budget: behind first, three quarters ahead, centred (as built), the struck split | wait a leg after the first pass (§5, simulated): legs of 20, 0.50, 0.50, 0.87, 1.24 s; legs of 40, 3.40, 3.40, 3.77, 4.14 s. The run adds an RTT and decode jitter, so the order and the gaps are predicted, not the values | centred or the struck split is the shortest, or behind first is not within the A/A spread of the shortest |
| P1b | legs of 40, a dwell of 3 s at each turn, every dwell ending in a turn; arms: behind first always, centred, behind first moving and centred dwelling | 5.85, 4.55, 4.55 s: the last two within the A/A spread of each other, behind first always longer by about 1.3 s | behind first always is not the longest |
| P1c | two controls: legs of 12 (≤ W − 1), and ρ ≥ 0.8 with legs of 40, no dwell | every arm within the A/A spread of the others (simulated: at most 0.03 and 0.10 s); legs of 12, no bytes received after the first pass in any arm | any arm differs: the hold acts where the model says it cannot |
| P2 | a one-way cine over W < n, the arms of P1 | behind first the shortest, the struck split the longest | the struck split wins a path that never turns |
| P3 | `waitAhead` k ∈ {1, 4, 8, 16, 32} on today's server: `ct_lidc`, `dbt10_ea1141`, the `dbts_b1` view | the forward wait falls until k ≈ C ÷ b (38, 11, 13) and is flat after | a minimum at one k across frame sizes, or the DBT cells again worse at k < 11 with C read at 6 MiB (then the model of C is wrong, and why is the finding) |
| P4 | the same under the window that follows cwnd | k from 1 to 32 within the A/A spread | any k differs |
| P5 | a cine at the clip's rate on `usb_cine` and `us_liver`, links with ρ < 1; started at once against gated at h ≥ n − ρ(n − 1), ρ from the cell's μ̂ | gated: no stall after the first step; at once: stalls, all of them at the first hole | a gated cine stalls, or the ungated one does not |
| P6 | two series, a client arbiter, each session's commitment shallow against deep | shallow: the focused series' forward wait within its single-series A/A; deep: later by about the other's C ÷ G | the two tie |
| P7 | every visit of P1–P5 | the held frames of a series are one interval at every sample; a mutant hold that lets go the nearest fails it | a hole appears without a failed check |

What a cloud run cannot decide: M on a phone and where a tab dies; ρ on a phone (the decode); the leg lengths of
real readers, which only a viewer's own log could give and telemetry is off.

## 8 · Against the earlier proposal

Kept from [`what-a-view-asks-for.md`](what-a-view-asks-for.md): one rule and not two modes; W from the budget and
the frame's size, not from the modality; the client arbiter before any wire change; its implementation steps 2
(the page view sends a want), 3 (a frame memory that frees: without it a window bounds bytes, not memory) and 5.

Kept too: "link rate stays out": no estimate enters the hold (§4).

Differs: the window's place (under no skip a scroll's window is the leg just crossed whatever the split, so the
hold lets go behind first while the reader moves and is centred while the reader dwells, not three quarters
ahead); `waitAhead` k = 8 as a default (not for DBT); M from `deviceMemory` (abandoned, S7); equal memory shares a
viewport (by need); and the reader's target apart from the display's frame. *Corrected 2026-11-22 (ASK-MODEL-FIX):
the first version differed here by a window behind by ρ̂ and took the link rate into the hold; both are struck.*

## 9 · For the owner, through the `asking` page

1. **The rule of §4**, as the design of *what a view asks for*: yes or no. Its hold changes the store as built in
   one case only: while the reader moves it lets go behind first; while the reader dwells it stays centred. A yes
   queues a protocol row for §7 (P1 and P1b decide the hold) and, after it, the two structural steps the earlier
   proposal already names (the page view's want; a freeing memory).
2. **Contradiction 1**: no slice skipped for DBT and ultrasound stacks, in a scroll and in a cine; the stride ADR
   corrected in place as not holding where S1 binds. And the reading of a scroll bar's thumb: a scroll or a jump.
3. **The three settings**: `waitAhead` stays off for the scope until P3; `span` and `holdEveryOther` removed.
4. **M3** (PR 96): the one queue moves no time alone; with the shallow commitment it deletes client code and makes
   the server's queue the want. The two together, the window alone, or neither.
5. **The budget M**: a deployment setting defaulting to 256 MiB, assumed, until a phone session reads the limit.

## 10 · What it would reopen, and builds nothing on

* The coded-bytes tier and frames held at the screen's size (§3.3): "An OPFS cache …, no re-decoding" (2026-10-10)
  and "no low-resolution preview" ([`../design.md`](../design.md) §Decided).
* The one queue removes "the downloader re-asks the rest of a fill on the asked frame's head" (*the rule*,
  2026-10-15). A want that replaces the server's queue drops what is not yet written, which
  [`../../adr/reject-server-cancel.md`](../../adr/reject-server-cancel.md) rejected as a server-side cancel; the
  order stays the client's, so [`../../adr/reject-server-ordering.md`](../../adr/reject-server-ordering.md) stands.

Amendment 22 (only a lost ask is asked again) is untouched: the want re-lists a miss, it does not retry a refusal.

## Where it holds, and its limits

**Fixtures: none used.** The measured numbers quoted are earlier rows': `ct_lidc` and `dbt10_ea1141` on 5 and
20 Mbit/s links through a relay, Chromium and Firefox headless, 4-core cloud hosts without a GPU, which voided up to
a third of their visits; `dbts_b1` of one DBT dataset; one phone on one home link behind the decode ranges; no
breast ultrasound cine, no reader, no radio.

**To DBT stacks:** §3.1 and §3.4 hold by S1 itself. §5's turns rest on one study's abstract, "a type of vigorous
drilling strategy" (S6); its leg lengths, and whether readers dwell before a turn (P1b), are unknown. §5's
numbers are a simulation of the model, not a measurement. **To ultrasound clips:** they fit
memory and are played, so the rule is the cine's (§4.1) and the hold never acts; that a breast ultrasound study is
many short clips makes §4.2's order across series its main part, and no source for that order was found.
**Not known:** M on any device; ρ on any phone but one; whether S1's rule is the right one for ultrasound scrubbing,
which no profile read here covers.

## 11 · Sources

Fetched 2026-11-22; sha256 of the file as fetched.

* **S1** IHE Radiology Technical Framework, Volume 2 (IHE RAD TF-2), "Revision 23.0 Final Text, August 8, 2025",
  §4.16.4.2.2.1.3.9 *Scrolling through Multi-frame Tomosynthesis Images* (lines 6170–6197),
  `https://www.ihe.net/uploadedFiles/Documents/Radiology/IHE_RAD_TF_Vol2.pdf`,
  `23b6e028b038ac7cedd0af958057b9be07c342d4ea42866d463189ec982e35ad`.
* **S2** The same, §4.16.4.2.2.6.9 *Cine* (line 6947), under §4.16.4.2.2.6 *Display of Images for Basic Image
  Review*: the Basic Image Review profile, not a DBT or ultrasound requirement.
* **S3** Android 16 Compatibility Definition, §2.2.7.3, the Media Performance Class requirements ([7.6.1/H-2-1], in
  full: "MUST have at least 8 GB of physical memory, with at least 6.64 GB available to the kernel as reported by
  android.app.ActivityManager.MemoryInfo.totalMem") and §2.2.1 ([7.6.1/H-0-2]: "MUST return "true" for
  ActivityManager.isLowRamDevice() when there is less than 1GB of memory available to the kernel and userspace"),
  `https://source.android.com/docs/compatibility/16/android-16-cdd`. The page is dynamic: its footer reads "Last
  updated 2026-08-04 UTC" and its body "Last updated: December 2, 2025", and its sha differs on each fetch
  (`f38fc852…` on 2026-11-22 by ASK-MODEL, `d4231f1e…` by its review, `0b74583c…` by ASK-MODEL-FIX); the quotes
  were found verbatim each time.
* **S4** Diaz et al., "Eye-tracking of nodule detection in lung CT volumetric data", Med Phys 2015;42(6):2925-32,
  the abstract, PubMed 26127046 (`eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=26127046`),
  `8282edb7c3d6c1aa64b01247be93e8a5d5ffaa884893d6321ccb126b69ddcfba`: "The scrolling speed of the naïve observers
  and the radiologists at the moment the signal was detected was measured at 25-30 fps."
  Three naïve observers and three radiologists; abstract only.
* **S5** Beard et al., "Eye movement during computed tomography interpretation", J Digit Imaging 1994;7(4):189-92,
  the abstract, PubMed 7858015, `3d96e53ba91a550ca0d74df5f533ba1a38a6013c23cf1a91a38bfba1a2ecdb65`: "Adjacent eye
  movements (+/- 1 image in sequence) averaged 0.54 seconds." Film, not a stack.
* **S6** Aizenman et al., "Comparing search patterns in digital breast tomosynthesis and full-field digital
  mammography: an eye tracking study", J Med Imaging 2017;4(4):045501, doi 10.1117/1.JMI.4.4.045501, the abstract,
  `eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=5658515` (the publisher withholds the body from
  that form), `8f699f7408adbbcdc899e6d22962376af895e1b26ee6fc2476df72b4c7a6611c`, fetched 2026-11-22 by
  ASK-MODEL-FIX: "Eleven radiologists examined eight DBT and FFDM cases"; "we found DBT viewers did not align with
  previously identified “driller” or “scanner” strategies, although their search strategy most closely aligns with
  a type of vigorous drilling strategy." The body's "3.8 image slices" and "sawtooth" are **not verified** (the
  article page answered an automated-client check); quoted as
  [`how-viewers-and-readers-ask.md`](how-viewers-and-readers-ask.md) recorded them on 2026-10-28.
* **S7** W3C, *Device Memory API*, "W3C Discontinued Draft, 20 October 2026",
  `https://www.w3.org/TR/2026/DISC-device-memory-1-20261020/` (fetched as `https://www.w3.org/TR/device-memory/`),
  *Status of this document*, `9101a1a4c32a6e0d4261c8295521e870ecf2b90999661708d13c6f24235a46d3`.

Not read: the ACR–AAPM–SIIM practice parameter and AAPM report 260 (quoted in the files linked above, not here).

## 12 · Window v0: one mechanism for the scroll, the fill its case (WINDOW-V0-DESIGN, 2026-12-02)

*Written 2026-12-02 by row WINDOW-V0-DESIGN (`claude/work-ledger:docs/queue-2026-11-30.md`, Amendment 4), which wrote
none of §1–§11. **Design and theory only: nothing built, run or timed.** Labels as §1: (S) source, (M) measured here
and cited, (D) derived, (T) this section's model, (A) assumed. Code read at `claude/eval-release` `014822c5e`, with the
three open PRs it builds on read at their heads: 458 (the downloader's cache of coded frames, `claude/cache-design-1130`
`6a036d29f`, [`cache-plan.md`](cache-plan.md) §11.15), 453 (a group in flight not asked again from its keyframe,
`claude/window-refetch-1130` `7103a820e`) and 461 (`waitAhead`, `span`, `holdEveryOther`, the other `refill` modes
removed). The view is the view worker's (VIEW-DECISION; Amendment 4), so the page view's paths are not designed for.*

### 12.1 · The design on one screen

```
 the order: every group of the series, ranked once per step by the controller (one key, §1)
   moving (two steps agree):  own group, then ahead by distance, then behind by distance
   dwelling, rocking, a jump: nearest first both sides (today's rank, its one-frame margin kept)

 frame:  0 ........................ c ===>.................................. n-1
                         [ decode ][ decode ][ keep ][ keep ][ keep ] ...   ← the order, cut twice
                          └── W frames, whole groups ──┘└─ up to G·T bytes ─┘
   decode  the first W frames of the order (256 MiB, at least two groups): decoded, held, painted (today's store)
   keep    the next frames of the order, as far as G·T bytes: fetched, their coded bytes kept by the
           downloader's cache (PR 458) on arrival, never decoded until they enter the decode part (rule 4)
   fill    the case where the keep part reaches the series' end: the series' bytes cross in T or less
   G       the session's goodput, measured: a run's coded bytes ÷ its first byte to its last (rule 3)
   T       10 s (A, §12.3)
```

**What happens on each step.** `show(i)` is unchanged (the app's API, `client/view/view.js`). The controller ranks the
groups (above) and sends the downloader one list and one number: the order, and how many of its first frames to
decode. The downloader serves the order's head first, as today (one run while it ascends, else asks); a frame of the
decode part arrives into a decoder, a frame of the keep part into the cache. A frame that enters the decode part and
is kept is read from the cache (PR 458's `reading` rule), not asked. A frame passed by a reader who outruns the link
leaves the order on the next step: if it is on the wire it is kept, not decoded (it is behind the reader); if it is
not, it is not asked. So the window shrinks by itself when the scroll outruns the link, and nothing is asked twice in
a session (the cache does not evict: Amendment 1, 20:35).

**Three rules decide everything a build must get right:**

1. **A group is kept or decoded whole.** The choice is the keyframe's, made when the keyframe arrives (in the decode
   part: decoded; else kept); the group's later frames follow it. A kept group entering the decode part is read from
   the cache from its keyframe. This keeps `decoderFor`'s chain rule (a mid-group frame only to the decoder that took
   the frame before it) true without a new state.
2. **The keep part is asked one group per run**, the next run at the last one's end. A jump during it then waits behind
   at most one group's bytes, not Chromium's 6 MiB credit (§12.4, the price). At g = 1 (the exact series) a run is one frame. The decode part keeps today's runs.
3. **The keep part starts once G is measured**: after the opening run (the decode part) has delivered. So the first
   picture and the window's fill take today's path, byte for byte (§12.5's first two predictions). G is each run's
   coded bytes ÷ its first byte to its last, the latest run's, so an idle wire or decode-paced arrivals between runs
   never enter it; a run of the keep part updates it.
4. **A kept frame is admitted on arrival and checked at its first decode** (**provisional**: a departure from the
   letter of the owner's answer (a), Amendment 2, "view frames kept on a decode that did not fail"; for the owner's
   confirmation). A keep-part frame's coded bytes go to the cache as they arrive, stored under their XXH3 as PR 458
   stores every frame. Its first decode, on entering the decode part, is the check a first arrival's decode is today:
   an exact frame's digest, a view frame's decode that did not fail; a frame that fails it is dropped from the cache and
   asked of the wire once ([`cache-plan.md`](cache-plan.md) §11.3 N1's counted exception, widened from "fails its check
   on read" to "or its first decode"). What is painted passes the same checks as today; what changes is when a bad
   frame is found (at its first decode, not at arrival) and that it holds store space until then. **Writes run when
   the decode part owes nothing and no decoder is busy**: PR 458's `quiet()` counting the decode part only, so a write
   never runs beside a decode; with no keep part this is 458's rule unchanged. The keep part runs only while the cache
   can keep (`onDisk()`, or room under `MEMORY_BYTES` where OPFS refuses); else it stops where the window stops today.
   If the owner refuses rule 4, the keep part is decoded and its picture dropped: §12.4's decode saving is withdrawn
   and a phone pays ~4.6 s of one decoder for `dbts_b1`'s view (D, §12.4).

### 12.2 · What it removes from today's code, and what it adds

| removed | where | why it can go |
| --- | --- | --- |
| fill mode, the `fillMode` flag and `?fill=0` (*on demand*) | `viewer.js` (`fillMode`, the status line's *filling* / *on demand*), `Controller` (`#fillMode`, `wantFrom`'s `fillMode`), `ViewWorker`, `view-worker.js` | on demand is the window with nothing held: a jump's group is the order's head, asked first; there is no second mode |
| `#have`/`#fillSize`'s two counts and `fillMs` as "the fill" | `controller.js` | progress becomes two counts, frames decoded of the decode part and frames held of the series; `fillMs` becomes the time the series is held, when it is (the fill case) |
| the asks-during-fill path, what is left of it after 461 and the view's removal | the page view's ask-by-ask `show` (`#asks`, `#steps`, `client.cancel`, `requestFrame` from `show`), the `fill` command and `addToFill` (the page view's `cfg.fill`) | the worker view asks only by `want`; a moved want is the window moving. What stays: the exact frame's `ask` (`showExact`, its own downloader), and the run ended by an ask on the server with its remainder re-issued on the head (`refill: "head"`, [`../../WIRE.md`](../../WIRE.md) §An ask during a fill): the wire is unchanged |

If SIMPLIFY-BUILD-VIEW has merged first, the second and third rows are already gone and v0 removes only fill mode.

**Added**, all behind `?window=v0` until the swap rule passes (§12.6): in the controller, the direction-first rank (one
term) and the decode count sent with the want (a few lines); in the store, the keep part passed through (its misses
are the downloader's to find, since only the downloader knows the cache); in the downloader, G and the mean coded
frame b̄ from arrivals, the keep part served after the decode part one group a run, the keyframe's choice at
arrival, the keep part's write on arrival and `quiet()` counting the decode part only (rule 4); in `cache.js`, a
`drop(i)` for a kept frame whose first decode failed (~50 lines, estimated). No wire change, no server change.

### 12.3 · The fill as a case, and T

The fill is the keep part reaching the series' end: **series bytes ≤ G·T**. Before G is measured the client knows
neither (the metadata carries no frame sizes), so the series' bytes are n·b̄ from the frames arrived (D; a group is
whole, so b̄ is taken over whole groups).

**What T is for.** Under nearest-first order, fetching ahead never delays a frame nearer the reader (it is asked
first), so the keep part is not a latency lever but a **cost cap**: the bytes a reader who leaves at once has made the
server read and the link carry are at most the decode part's W frames plus G·T (T). A reader who reads the series through, which DBT reading is (a
"vigorous drilling strategy", S6), wastes none of it, so for DBT any T that fills is free (T). T matters for large
series, which the owner names a main use case (Amendment 3): a multi-gigabyte series is not fetched whole on open.

**T = 10 s (A).** No source or measurement here gives how long a reader stays on a series; 10 s is chosen so every
view in this release fills on the measured and median home Wi-Fi and on LTE above ~19 Mbit/s, and the exact `dbts_b1` (107 MB,
Amendment 3) does not fill below ~86 Mbit/s. Where it lands (D, n·b̄ ÷ G):

| series (measured bytes) | CLEAN, 90 Mbit/s | LTE, 6–50 Mbit/s | LOSS, 3–20 Mbit/s | T for a fill on LTE's low end |
| --- | --- | --- | --- | --- |
| `dbts_b1-q8-g8` view, 23.2 MB, W 16 of 50 (two groups) | fill, 2.1 s | fill above 18.6 Mbit/s; 16 frames kept ahead at 6 | fill at 20 Mbit/s; 8 frames kept ahead at 3 | 31 s |
| `dbts_b1` exact, 107 MB, W 15 of 50 (g 1) | fill, 9.5 s (inside T by 5 %) | window; 3.5–29 frames ahead | window; 1.8–12 frames ahead | 143 s |
| `dbts_a1` view, W 65 ≥ 56 | the decode part is the series: today's fill, unchanged | the same | the same | — |
| `dbts_c1` view, W 54 of 69 | bytes not read here; TIMED reads them | | | |
| breast ultrasound clips (`us_liver` as the stand-in, W 279 ≥ 70) | the decode part is the series: unchanged | | | |

Rates: CLEAN is the lab's relay at 90 Mbit/s (`claude/reviews-2026-11-28:docs/decisions/delivery-per-link.md`
§3); LTE's 50 and LOSS's 20 Mbit/s are the relay's lines, and their low ends are goodputs
under loss: 6–11 Mbit/s **derived** from MEASURE-3's group crossings on LTE (`claude/work-ledger:docs/queue/WINDOW-REFETCH-DIAGNOSIS.md`
§3) and ~3 Mbit/s at 1 % loss (D, [`ask-during-a-fill.md`](ask-during-a-fill.md) §What sets the wait). So on LTE and
LOSS the case flips inside the profile; the TIMED row's relay decides which side this release's cells fall on.

### 12.4 · The overfetch, in theory

With the cache keeping every frame for the session (no eviction), a frame crosses the wire at most once, so the only
overfetch is **bytes fetched and never shown**. Three sources, each bounded (T unless marked):

| source | bound | per group length g | per scroll speed | per series |
| --- | --- | --- | --- | --- |
| **a group asked whole**: entering at frame k needs the keyframe and frames 1 to k−1 to decode (an inter frame decodes from the one before it, `downloader.js` `decoderFor`), so those are not overfetch; the frames after k are, only if never shown | under a scroll with no skip, only the group at each **extreme** of the reader's path (where a leg ends and is not crossed again): at most g − 1 frames an extreme | grows with g: 7 frames at g 8, 0 at g 1 | none: speed changes the order frames arrive in, not which | at most two extremes for a read that turns once; DBT drilling turns more but over the same frames (S6) |
| **the keep part past the reader's farthest point** | G·T bytes, once a series | — | — | zero for a series read through; ≤ G·T for one left early |
| **frames passed by a fast scroll** | none for the session: passed frames on the wire are kept and read from the cache on the way back; a passed frame not on the wire is not asked | — | the faster, the more frames are kept undecoded (decode saved, not bytes lost) | — |

**The brief's premise, questioned**: "a group's frames after its keyframe are small". Not measured for the view. The
one related row is the lossless crops at half q 40, not the q8 view: a keyframe every 8 costs ~1 % over one keyframe
for the series there ([`../../av1/README.md`](../../av1/README.md), row 25: 1.010 and 1.012 against 1.002), a keyframe
about 1.1 times an inter frame (D, solving (r + 7) ÷ 8 = 1.01 · (r + 49) ÷ 50); whether the view's inter frames are
small is open. So the bound above counts frames at b̄ each, an upper bound on a group's tail whatever the sizes (a
larger keyframe leaves its g − 1 followers smaller): g − 1 = 7 frames of `dbts_b1`'s view is at most ~3.2 MB an
extreme (D), 14 % of the series. The TIMED row reads the frame sizes from the bundle.

**The price, a jump outside the keep part while it runs.** Today, once the decode part has filled, the wire idles and
a jump waits RTT + the target group's bytes to k ÷ G. In v0 a run of the keep part may be on the wire: an ask ends it
on the server, but what was handed to the transport goes first (the ask's wait is B, [`ask-during-a-fill.md`](ask-during-a-fill.md)
§Verdict, M). Rule 2 bounds B by one group: up to 3.7 MB for `dbts_b1`'s view, **+0.33 s on CLEAN, +0.6 to +4.9 s on
LTE's 50 to 6 Mbit/s** (D), half that on average over when the jump lands (T). A jump inside the keep part loses its
wire term instead: −(RTT + (k + 1)·b̄ ÷ G), −0.2 s a frame on LTE at 22 Mbit/s (D; 22 a point inside the profile, A). Once the series is held (the fill
case) no jump pays anything but its decode. The cost of rule 2: one RTT idle a group, 3 % of LTE's group time at
22 Mbit/s (D, 38 ms ÷ 1.35 s).

**On a phone the keep part saves decodes**: a frame kept is not decoded until it enters the decode part, where the simpler
alternative, a want of the whole series through the decoders, would decode it and let it go. `dbts_b1`'s view past its decode part is 34 frames, ~4.6 s
of one decoder at 133–135 ms a frame (D, [`cache-plan.md`](cache-plan.md) §11.2, M on one phone). A turn after a long
forward leg pays a group's decode from the cache, up to g decodes in a chain on one decoder: ~1.1 s for `dbts_b1` on that
phone (D), the case §5's simulation counts as the turn's wait; it shows letting go behind first is the best or tied arm
(D, a simulation of the model, not a measurement).

### 12.5 · Predictions, per cell, written before any run

Cells: `dbts_b1-q8-g8`'s view in the worker view, `dbts_c1` and `dbts_a1` where named; the relay's CLEAN, LTE and LOSS;
readers by the stand-in and the browser rig of WINDOW-WHOLE-GROUPS-MEASURE-3 (1× and 4×). Today = `claude/eval-release`
with 458 and 453 merged (the parent v0 is built on).

| cell | today | v0, predicted | label |
| --- | --- | --- | --- |
| first picture, every link | the opening run | the same run: **a tie**, inside the A/A floor | T (rule 3) |
| the decode part filled (today's "fill") | W frames | the same: **a tie** | T |
| the series held (bytes) | never past W while the reader dwells | `dbts_b1` view: CLEAN ~2.1 s after open; LTE ~8.4 s at 22 Mbit/s (A, a point inside the profile); LOSS: the keep part only | D |
| scroll forward 1×, LTE | waits at group edges | **no wire wait once the keep part is ahead**; a decode-bound wait unchanged | T |
| scroll back 1×, LTE (the waits at 31, 23, 15, 7, M) | 4 waits, 0.4 s each on the stand-in | **0 waits** when the pass starts after the series is held; fewer when it starts during | T, from WINDOW-REFETCH-DIAGNOSIS §3's cause (the link's rate) |
| fast scroll (the reader outruns, 50 ms a step on the stand-in) | 34 frames on the wire, 0.7 s waited (with 453) | **frames on the wire ≤ 34; frames decoded fewer** (passed frames kept, not decoded) | T |
| a two-frame rock | 0 refetched with 458 (the cache serves it) | **unchanged** (the dwell's rank is today's) | T |
| a jump inside the keep part, LTE | RTT + the group's bytes ÷ G + decodes | **minus the wire term**: −0.2 s a frame at 22 Mbit/s | D |
| a jump outside it while it runs | as above | **plus up to one group's bytes ÷ G**: +0.33 s CLEAN, up to +4.9 s at 6 Mbit/s | D, **the regression to watch**; its cells are §12.6's J1 |
| refetched bytes, any reader | 0 with 458 | 0, but a kept frame whose first decode fails, asked once (rule 4) | T |
| coded bytes waiting in memory for a write (`cache.js` `pending`), at most | the decode part's: 7.4 MB view, 32 MB exact | where flash keeps up with the wire (desktop, ~490 MB/s, M, R8): W's + one group, **11.1 MB view, 34 MB exact**; at 5 MB/s, the flash band's low end (S), on CLEAN: **~20 MB view, ~76 MB exact**; beside the 256 MiB decoded window. With 458's quiet unchanged it would be W's + the whole keep part: 23.2 MB view, 107 MB exact | D (b̄ 0.464 MB view, 2.14 MB exact, FIXTURES.md) |
| bytes a session, a read-through | the series' bytes | the same | T |
| bytes a session, a reader who leaves after 1 s | W frames' bytes | up to + G·T | T |
| CLEAN, decode-bound (the cloud host's two cores) | | a tie on every cell: the wire is not the bound | T |
| `dbts_a1`, clips (W ≥ n) | | identical: the decode part is the series | T |

### 12.6 · The swap rule, written before any run

v0 becomes the default in this release (WINDOW-V0-SWAP) only if **all** hold, read by
[`measurement-noise-floor.md`](measurement-noise-floor.md)'s rule (an A/A arm interleaved in the widest cell; each
tolerance the larger of 30 ms or 5 % and the A/A arm's |ratio − 1|; under loss, 21 runs a cell):

1. **No cell regresses beyond its tolerance**: first picture, the decode part's fill, scroll waits forward and back,
   the rock, on CLEAN, LTE and LOSS, `dbts_b1` and `dbts_c1`. A jump outside the keep part is the one cell §12.4
   predicts worse; it **counts as a regression** if its median is later beyond tolerance (no exception is made for a
   predicted cost).
2. **At least one goal improves beyond its tolerance**: a scroll's waited time on LTE or LOSS, a jump inside the keep
   part, or the time the series is held.
3. **The gate passes and every claim in the PR is backed** by a row or a test, each new test mutated.

Else v0 stays behind `?window=v0` until the later link work (Amendment 4), and RELEASE-ASKS-FIRST becomes due. If
only rule 1's jump fails, the knob is rule 2's run length; it is not tuned on this release's cells (that would fit the rule
to its data); the swap is refused and the run length is the link work's first cell.

**The jump cells, fixed before any run.** `dbts_b1-q8-g8`'s view in the worker view, opened at frame 0; the relay's
CLEAN, LTE and LOSS; the parent and v0 (`?window=v0`) interleaved ABBA, with the A/A arm in LOSS's cell; **21 runs a
cell under LTE and LOSS, 9 on CLEAN** (the noise-floor rule (3); 9 a side as its own runs). The clock starts when the
decode part has filled (its 16th frame decoded, the status line's count reaching W); the measure is the jump's
`show(j)` to frame j painted. Each cell's jump is the run's only input after the open.

| cell | jump to (group, k) | issued | where it lands in v0 | predicted, v0 against the parent |
| --- | --- | --- | --- | --- |
| **J1, outside the keep part while it runs** | 49 (group 6, k 1) | 0.5 s after the decode part's fill | the keep part on the wire, not yet at 49: on LTE and LOSS always (the series is held 3.7 s or more after open at 50 Mbit/s, the decode part filled by 1.2 s; or never, D); on CLEAN when the decode part's fill is wire-bound (keep part ~0.66 to ~2.1 s after open) | **later by up to one group ÷ G**, median about half: CLEAN +0.16 s (0 to 0.33), LTE +0.3 to +2.4 s, LOSS more (D, §12.4). On CLEAN a tie where the cloud host's decode bounds the fill and the keep part has ended before it |
| **J2, after the series is held or the keep part has stopped** | 49 | 15 s after the decode part's fill (T + 5 s) | CLEAN, LTE ≥ 18.6 Mbit/s: held, a decode from the cache; LTE below, LOSS: the keep part stopped at G·T short of 49, the wire idle | where held, **earlier by RTT + two frames ÷ G**: −0.08 s and the RTT on CLEAN, −0.38 s at 22 Mbit/s (D); elsewhere **a tie** (today's path) |
| **J3, inside the keep part** | 20 (group 2, k 4) | 2 s after the decode part's fill | kept on CLEAN and wherever G ≥ ~9.3 Mbit/s (frames 16 to 20, 2.3 MB, in the 2 s at least that the keep part has run, D); on the wire below, as on most of LOSS | **earlier by RTT + five frames ÷ G**: −0.21 s and the RTT on CLEAN, −0.88 s at 22 Mbit/s (D, §12.4's −(RTT + (k + 1)·b̄ ÷ G)); on LOSS by what arrived before the jump |

**The predicted verdict: a refusal.** Rule 2 is met (J2 and J3 improve), but J1 regresses on LTE and LOSS beyond any
tolerance the rule allows (a median of tenths of a second against the larger of 30 ms, 5 % and the A/A arm), and on
CLEAN unless decoding bounds the fill. The cost is structural, not a tuning: whatever was handed to the transport
crosses before the jump's bytes, and a shorter run only shrinks it (one frame a run still costs ~0.17 s at 22 Mbit/s,
D). So **WINDOW-V0-BUILD is scoped as a setting**, `?window=v0`, off, for the later link work and as this release's open question;
WINDOW-V0-TIMED still runs these cells, since a prediction can be wrong and the numbers decide;
WINDOW-V0-SWAP reads the rule as written. The lever that would remove J1's cost is not rule 2 but the transport's:
the jump's ask on a stream ranked above the keep part's (the lab's `--ask-stream-priority`, QS in
[`ask-during-a-fill.md`](ask-during-a-fill.md)), which leaves only the bytes in flight ahead of it (T); the link work's
first v0 cell.

### 12.7 · Where it holds, and what it does not cover

**Fixtures: none opened.** Bytes and windows are read from [`../../FIXTURES.md`](../../FIXTURES.md) and
[`cache-plan.md`](cache-plan.md) §11.2: `dbts_b1` (the largest fixture, 107 MB exact; a limit every verdict states,
Amendment 3), `dbts_a1`, `dbts_c1`, `us_liver` as the clips' stand-in. Rates are the lab relay's lines and goodputs
derived from earlier rows on one cloud host; no phone's goodput, no radio. **Not designed**: several series under one
arbiter (§4.2; one viewport in this release); cine's wrap (a loop's step from n − 1 to 0 reads as one backward step, so the
direction resets for two steps: no worse than today); a multi-gigabyte series' preview of the whole (Amendment 3,
later); eviction (none, Amendment 1); a margin wider than one frame for wider rocks (WINDOW-REFETCH-DIAGNOSIS §2,
after this release). **Assumed**: T = 10 s; that a reader's input reaches `show` one step at a time (a wheel's burst arrives as
several steps; a jump as one).

### 12.8 · The design in brief (DESIGN-PAGES-CLIENT)

```mermaid
flowchart LR
  R[reader: show i] --> C[controller: rank the groups<br/>direction first when moving]
  C -->|order + W| D[downloader]
  D -->|first W frames| DEC[decoders] --> S[decoded store, 256 MiB] --> P[paint]
  D -->|next frames, up to G·T bytes| K[cache of coded bytes]
  K -->|a kept frame entering the first W| DEC
```

The client keeps one ranking of the series' frames around the reader, ahead first when the reader is moving. The
nearest frames, as many as 256 MiB of decoded pictures holds, are decoded; the next ones, as many as the link carries
in ten seconds, are only downloaded and kept as compressed bytes; nothing is downloaded twice. When the whole series
crosses in ten seconds or less, that is simply the old "fill": the same rule, no second mode. What it buys: on a slow
or lossy link, scrolling into frames already downloaded waits only for their decode. What it costs: a jump far away
while the download runs waits behind up to one group of frames; the rule for adopting it says that cost must not show.

### 12.9 · In plain words, for the owner

Today the viewer has two behaviours: a *fill* that downloads and decodes the series from the start, and an *on demand*
mode; and when a series is too big to hold decoded (your `dbts_b1` view holds 16 of its 50 slices in the 256 MiB
budget, two whole groups of eight), it downloads only those 16 and waits for the rest until you scroll there. That waiting is the slow spot
measured on the LTE link: four pauses of about 0.4 s scrolling back, caused by the link, not by the code.

v0 makes it one behaviour. The viewer ranks every slice by how soon you can reach it, ahead of you first when you are
scrolling. It decodes the nearest 16 (as today), and keeps downloading the next ones without decoding them, storing
their compressed bytes in the cache that PR 458 adds (half a megabyte a slice instead of 17). It stops at ten seconds'
worth of the link: on home Wi-Fi that is the whole `dbts_b1` view in about two seconds, which is the old fill; on a
slow link it is a stretch ahead of you, which moves as you scroll. Nothing is ever downloaded twice.

The numbers are theory (marked so): no new waits for the first picture or the first screenful, because the extra
download starts only after them; the LTE pauses should disappear once the bytes are there; and one thing can get
worse, a jump far away while the download runs, by up to one group of eight slices of the link's time (a third of a
second on home Wi-Fi, more on a slow link). The rule for making it this release's default is written above before any
measurement: nothing slower beyond noise, that jump included, and something faster. Otherwise it stays a switch
(`?window=v0`) for later. The ten seconds is my assumption, not a measurement: it caps what a reader who opens a
series and leaves at once costs the server; a radiologist reading through a stack wastes none of it.

### 12.10 · Review (WINDOW-V0-DESIGN-REVIEW, 2026-12-02)

*A blind review by a session that wrote none of §12, against the row's brief, `CLAUDE.md` and the measured window
findings. Read: §12 at `claude/window-v0` `8b469b176`; `client/view/controller.js` at `claude/eval-release`
`014822c5e`; PR 458's `client/transport/downloader.js` and `cache.js` at `claude/cache-design-1130` `6a036d29f`;
[`cache-plan.md`](cache-plan.md) §11.2, §11.3, §11.5 and §11.15 on that branch; [`measurement-noise-floor.md`](measurement-noise-floor.md);
[`../../av1/README.md`](../../av1/README.md) on row 25; `claude/work-ledger:docs/queue/WINDOW-REFETCH-DIAGNOSIS.md`.
Nothing built or run; no fixture opened.*

**The brief's four questions.**

| question | answer |
| --- | --- |
| Is the fill truly a case of the window? | **Yes where W < n**: the keep part reaching the series' end is the old fill, one order, no second mode. **`?fill=0` is not a case**: on demand is W = 1, T = 0, so removing it drops a comparison arm (fine; say so rather than "the window with nothing held"). Where W ≥ n (`dbts_a1`, the clips) T plays no part and the decode part is the series, as today. |
| Is the overfetch bounded? | **Yes**: g − 1 frames an extreme of the reader's path, plus G·T once a series. Counting frames at b̄ is an **upper bound** on the tail (if a keyframe is larger, its g − 1 followers are smaller), so the bound holds whatever the view's sizes are. |
| Is the swap rule written before the runs? | Written, but **its deciding cell is not defined** (blocker B2). |
| Is the build small enough for a day? | **Yes, once PR 458 has merged** and B1's write path is named: ~40 lines estimated plus a keep-part write path, and the tests. Without 458 there is nowhere to keep, so the build cannot start "on the tip" as WINDOW-V0-BUILD's brief allows. |

**Arithmetic checked (D, all reproduced)**: 23.2 MB at 90 Mbit/s 2.06 s; the fill threshold 18.6 Mbit/s; 16 and 8
frames kept ahead at 6 and 3 Mbit/s; 31 s and 143 s; 85.6 Mbit/s for the exact `dbts_b1`; one group 3.7 MB, +0.33 s,
+0.59 s and +4.9 s at 90, 50 and 6 Mbit/s; 8.4 s at 22 Mbit/s; rule 2's idle 38 ms of 1.35 s; the keyframe ratio
r ≈ 1.095 from (r + 7) ÷ 8 = 1.01 · (r + 49) ÷ 50. The measured inputs match their sources (cache-plan §11.2's 23.2 MB
and 133–135 ms; WINDOW-REFETCH-DIAGNOSIS's 0.40 s waits at 31, 23, 15, 7 and 34 frames, 0.7 s on a fast scroll).

**Blockers.**

* **B1. The keep part has no way into PR 458's cache, and the way in that design names conflicts with an answered
  rule.** 458 keeps a frame only from a copy taken at dispatch to a decoder, written once that decode reports `exact`
  `true` or `unchecked` (`downloader.js` `dispatch` and `keep`); [`cache-plan.md`](cache-plan.md) §11.3 N1 and §11.5 D4, and
  the owner's answer (a) (Amendment 2: "view frames kept on a decode that did not fail"). §12's keep part is "never
  decoded until it enters the decode part", so as written it is never kept, and every claim built on it (no refetch,
  the scroll waits gone, decodes saved) fails. Second, 458's writes to disk wait for `quiet()` (nothing owed, queued or
  decoding; §11.15 *Writes wait for quiet*): the keep part keeps the wire owed for as long as it runs, so its bytes sit
  in `cache.js`'s `pending` map, in memory and uncapped (`MEMORY_BYTES` bounds only the no-OPFS store), up to G·T
  (~107 MB for the exact `dbts_b1` on CLEAN) and longer on a slow link where the window keeps moving; a tab closed
  before quiet keeps none of them. **The fix states**: (1) the admission rule for an undecoded kept frame (e.g. kept on
  arrival under its stored bytes' XXH3, its first decode on entering the decode part the check, a failed decode
  dropping the copy and asking the wire once, N1's counted exception), marked as a departure from the letter of
  answer (a) and **provisional** until the owner confirms; or (2) the keep part decoded and its picture dropped, with
  §12.4's "saves decodes" withdrawn and the phone's decode load counted. And whether writes may run during the keep
  part, with the pending bytes added to §12.5 as a memory row (Amendment 2, Q5: every memory difference reported).
* **B2. The jump cell that decides the swap is not pre-registered.** §12.4 predicts a jump outside the keep part while
  it runs to wait up to one group longer (+0.33 s on CLEAN, half that on average), far beyond rule 1's 30 ms or 5 %; a
  jump after the series is held pays nothing. So rule 1 passes or fails by **when the jump lands**, and §12.5 leaves
  that to the TIMED row, which would then choose the cell that decides its own verdict. **The fix states**, before any
  run: the jump cells (the delay after the first picture or after the decode part's fill, the target frame and its
  distance, runs a cell) for CLEAN, LTE and LOSS, and the predicted verdict of §12.6 on them; if that verdict is a
  refusal, say so now, so WINDOW-V0-BUILD is scoped as a setting for later rather than this release's default.

**Not blocking** (the fix takes them if cheap):

* N1. The decode part of `dbts_b1`'s view is **16 frames, two whole groups**, not 15: the store's budget is
  `max(15, 2·8)` and `nearestGroups` keeps at least two groups (`controller.js`). §12.4's "34 frames" past it is right
  for 16; §12.3's table and §12.9 say 15.
* N2. §12.3's cost cap "at most G·T" is W frames' bytes plus G·T (§12.5's last-but-two row has it right).
* N3. G's "time frames were owed" is undefined when the wire idles or a decode-bound downloader paces arrivals: name
  the span measured (e.g. the opening run's first byte to last byte) and test it.
* N4. Row 25 is the lossless crops at half q 40, not the q8 view; "says the opposite for DBT" overreaches. "An upper
  bound whatever the sizes" (above) is the claim it supports.
* N5. **A queue gap**: §12 builds on PR 453, which has no review row; this review appends
  WINDOW-REFETCH-DIAGNOSIS-REVIEW, and WINDOW-V0-BUILD's needs gain PR 458 merged.

**Verdict**: the shape is right and small, and the fill is a case of it; **two blockers**, both in what the design
leaves unstated rather than in its mechanism. The fix loop starts: WINDOW-V0-DESIGN-FIX and -FIX-REVIEW appended to
`claude/work-ledger:docs/queue-2026-11-30.md`; WINDOW-V0-BUILD waits on the re-review.

### 12.11 · Fixed (WINDOW-V0-DESIGN-FIX, 2026-12-02)

*By a session that wrote none of §12 nor §12.10. Design only: nothing built, run or timed; no fixture opened.*

* **B1**: §12.1 rule 4 (new): a keep-part frame is written to PR 458's cache on arrival and checked at its first
  decode, a failure dropped and asked once; **provisional**, a departure from the letter of answer (a), with option
  (2) named as the fallback if the owner refuses. Writes run when the decode part owes nothing and no decoder is busy;
  the keep part stops when the cache cannot keep. §12.2's *Added* gains the write path and `cache.js` `drop(i)`;
  §12.5 gains the memory row of bytes waiting for a write, and the refetch row its counted exception.
* **B2**: §12.6's jump cells J1 to J3 (target, distance, delay after the decode part's fill, runs a cell, the links)
  and their predicted verdict: **a refusal**, by J1; WINDOW-V0-BUILD is scoped as a setting for later. §12.5's
  jump row points to J1.
* **N1**: the view's decode part is 16 frames, two groups (§12.3, §12.9); the exact series' stays 15 (g 1).
  **N2**: §12.3's cap is W frames plus G·T. **N3**: G is a run's bytes over its first to last byte (rule 3; the build
  tests it). **N4**: row 25 cited as the lossless crops, the bound stated as an upper bound. N5 was the review's own.
* The review's pointer to the queue file names its branch (`check_links.py` found it unresolved).

### 12.12 · Re-review (WINDOW-V0-DESIGN-FIX-REVIEW, 2026-12-02)

*By a session that wrote none of §12, §12.10 nor §12.11. Read: §12 at `claude/window-v0` `090ee3f76` and its diff from
`2386f6fe8`; PR 458's `client/transport/cache.js` and `downloader.js` (`write`, `store`, `remember`, `isQuiet`,
`quiet`, `keep`) at `claude/cache-design-1130` `6a036d29f`. Nothing built or run; no fixture opened.*

**Scope held.** The diff touches only rule 4 (§12.1), §12.2's *Added*, the legend's G, §12.3's cap and W, §12.4's row 25
paragraph, §12.5's jump, refetch and memory rows, §12.6's jump cells and verdict, §12.9's 16 and the review's pointer:
B1, B2, N1 to N4, nothing else.

| blocker | closed? | how, checked |
| --- | --- | --- |
| **B1**, the keep part's way into 458's cache | **Yes** | Rule 4 names the admission (on arrival, under the stored bytes' XXH3, as 458's `store` writes every frame), the check (the first decode, in any session: a frame never decoded stays in the store and is checked when it is), the failure path (dropped, asked once, N1's exception widened) and the fallback if the owner refuses (decode and drop, ~4.6 s of one phone decoder). It is marked **provisional**. What is painted passes today's checks: the exact frame's digest, the view's decode that did not fail. Writes during the keep part: `quiet()` counting the decode part only, which equals 458's `isQuiet` when there is no keep part (checked). The memory row is added. |
| **B2**, the deciding jump cell | **Yes** | J1 to J3 fix target, group and k, the delay after the decode part's fill, runs a cell (21 under LTE and LOSS, 9 on CLEAN), ABBA with an A/A arm, the measure, and a predicted verdict (a refusal, by J1) before any run. Arithmetic reproduced (D): the series held 3.71 s after open at 50 Mbit/s, the decode part by 1.19 s; J1 +0.30 to +2.47 s on LTE; J2 −0.083 s on CLEAN, −0.375 s at 22 Mbit/s with a 38 ms RTT; J3 frames 16–20 = 2.32 MB, 9.3 Mbit/s to keep them in 2 s, −0.206 s on CLEAN, −0.88 s at 22 Mbit/s. |

**Not blocking** (for WINDOW-V0-BUILD and WINDOW-V0-TIMED; none changes the verdict):

* R1. **§12.5's memory row understates its "at most".** A write waits for no decoder busy, and rule 3 starts the keep
  part when the opening run has *delivered*, not decoded. Wherever decoders stay busy while the keep part arrives (a
  decode-bound fill on a phone, 133–135 ms a view frame; a steady scroll decoding each group it enters), writes wait
  whatever the flash's speed, and `pending` grows toward W's bytes plus the whole keep part: up to the series' coded
  bytes, 23.2 MB view and 107 MB exact for `dbts_b1` (D), the row's own last clause. The "W's + one group" figure
  holds only where decoders go idle while the keep part arrives. The build exposes `pending`'s peak beside the
  256 MiB line (Amendment 2, Q5) and TIMED reads it; a multi-gigabyte series under a long scroll is unbounded by this
  rule (later, with Amendment 3's large series).
* R2. **"Room under `MEMORY_BYTES`" is not visible to the downloader.** 458's `remember` drops a frame silently past
  the cap, so a keep part run where OPFS refuses would fetch frames it does not keep, a refetch §12.5's refetch row
  counts as zero. The build has `write` say whether it kept the frame (or `cache.js` expose its room) and stops the
  keep part on a no; a few lines inside §12.2's ~50. Not reached by any fixture (107 MB < 256 MiB).
* R3. J2's and J3's CLEAN figures leave the RTT out ("and the RTT") while the 22 Mbit/s ones include 38 ms: say one
  way when TIMED reads them.
* R4. Rule 4 is provisional: since v0 is built off by default (`?window=v0`), the
  owner's answer gates only a swap, not the build. The question for the owner, recommended yes: *keep a slice
  downloaded ahead in the cache before its first decode, checked at that decode, so nothing ahead is fetched twice?*
* For the queue: a refusal is predicted, so RELEASE-ASKS-FIRST is likely due after WINDOW-V0-SWAP; WINDOW-V0-BUILD
  still needs PR 458 merged.

**Verdict: both blockers closed, no new blocker.** WINDOW-V0-BUILD may start once PR 458 has merged, behind
`?window=v0`, off, with R1 and R2 in its brief.

### 12.13 · Built (2026-12-02)

*Built on `claude/eval-release` `1d341e10f` (PR 458 merged; PR 453 not yet), branch `claude/window-v0-build`, behind
`?window=v0`, off by default; named **keep-ahead** in code and in the [glossary](../../glossary.md). Tested in node
only, on stand-ins (transport, decoders, OPFS); not run in a browser with a series larger than its memory window (no
such fixture on the cloud host); the timed cells of §12.6 run it on the DBT volumes.*

| part | where | as §12 | tests (each mutated, `lab/window-v0/mut.sh`) |
| --- | --- | --- | --- |
| the order: moving, the reader's group, then ahead, then behind, by distance; still, nearest first with today's one-frame margin; the decode part the window's groups, at least two | `controller.js` `windowOrder`; the store's want takes the decode count, holds and lets go by the decode part alone | §12.1, as designed; active only where the memory window holds less than the series (`dbts_a1` and the clips run today's path) | ranking and decode count; the want sent and the store's let-go |
| one list and one number to the downloader | `store.js`, `consumer.js` `want(indices, decodeFirst)` | §12.1 | the counts sent |
| the keep part: once the decode part owes nothing and a run has been timed, one group a run, the next at the last one's end, as far as G·T bytes | `downloader.js` `serveKeep` | rules 2 and 3; G is a run's bytes after its first frame over its first frame to its last (frame arrivals, so it can read low where arrivals are paced by the decoders' ring); **G is not updated by a keep run of one frame** (g = 1: a run's G needs two frames), so the exact series keeps the opening run's G all session, against rule 3's "a run of the keep part updates it" | K1 (one frame a run, stops at G·T), K6 (a whole group a run) |
| a keep-part frame kept on arrival, unless the decode part wants it by then | `downloader.js` `keptAhead` | rule 1, **simplified**: a frame's own place decides, not its keyframe's; a kept frame the decode part reaches is read from the cache in order, so the chain rule holds without a per-group state | K1, K2 |
| writes while the keep part runs | `isQuiet` counts the decode part only | rule 4 | K3 |
| a kept frame whose decode fails: dropped from the cache, asked once; then failed by name | `downloader.js` `uncached`, `cache.js` `drop` | rule 4, **for a keyframe only** (every frame at g = 1): a frame past its keyframe fails at once with its decode's reason, since a copy asked again cannot reach the decoder, which has moved past it; an **inexact** decode (`exact: false`) is painted as today's first arrival is and **stays cached** (not built: a re-ask would bring the same bytes) | K4 (g = 1), K8 (g = 4); the cache's drop, and a drop racing a write in flight (the drop wins: not listed, the file removed, its bytes off the waiting count once) |
| a keep-part run the wire refuses: nothing failed to the view, not asked again by the keep part | `fail` → `unkeep` | not in §12 (a keep frame is no view's frame); a lost session takes the same path (`resume()` fails every wanted frame), so its keep frames are not asked again by the keep part for the session's life, only by the decode part when it reaches them | K5 |
| R1, the write queue's peak | `cache.js` `waitingPeak`; `DownloaderClient.stats().cached` (`ahead`, `decoded`, `waitingPeak`), read by the lab's ledger | R1; **not on screen** (the live metrics panel is separate work) | the cache's waiting count |
| R2, the cache's room, and its letter: a write that did not keep its frame stops the keep part | `cache.js` `room()`, an estimate from the mean frame: the keep part asks nothing while it is under one group's bytes; `downloader.js` `keepAhead`: the frame not in the cache after its write stops the keep part for the cache's life, and the keep part asks each frame once, so a write that fails later on disk is not asked again either | R2 | the cache's room; K7 (memory only, 20 MiB frames, a 40 MiB one with 36 MiB of room: asked once, nothing after it), K9 (a disk write failing without filling the store: asked once) |

**Not built**: fill mode and `?fill=0` stay (§12.2's removals come with the swap, if the rule passes); a decode-part
fill frame passed by the reader while on the wire is still decoded, not kept (§12.1's "if it is on the wire it is
kept" applies to keep-part frames only); the page view refuses `?window=v0` by name, as does `?fill=0`.

**The default path's edits** (`?window` unset), all inert in behaviour: counters; `isQuiet`'s decode-part count (equal
to the old one with no keep part); the `onError` run-end guard below; `keep()` posts a `cached` message for every frame
it keeps (one more message a frame on the downloader's port, inside the timing tie below); the cache's `store` checks
that its frame was not dropped while it waited or wrote, always true without `drop`.

**The run's end issued twice**: where a run's last frame's own arrival issues the next run, the run's end issued it a
second time, and a second `stream_frames` ends the first and sends it again. PR 453 (merged while this was built)
fixed it for `onFrame`; this build adds the same guard to `onError`, where a refused keep-part run's own failure starts
the next (K5 kills its mutant).

**Timed, the default path against its parent** (measured, `lab/window-v0/default-vs-parent-1202.tsv`, from
`lab/cache-build/first-open.sh`: 12 rounds, a Williams order of the parent `1d341e10f` (A), this branch's first open
(B) and its reopen (R), both views; 200 × the contract's 160 × 160 16-bit HTJ2K frame, loopback, headless Chromium,
SwiftShader, one 4-vCPU container, CPU-bound): medians B ÷ A, fill page 0.980 (246 against 251 ms), worker 1.014 (295
against 291), first picture page 0.970, worker 1.006, none past the noise rule's 30 ms or 5 %; no void run. Again on
the merged tree (`fbc38d872`) against the new parent `d15ef333c` (PR 453 in), `default-vs-parent-453-1202.tsv`, 12
rounds: fill page 0.940, worker 0.997; first picture page 0.928, worker 1.041. No cell slower past the tolerance;
the page view's 6-7 % gain is read as the rig's spread (no A/A arm run here; the cache build's A/A on this rig, `lab/cache-build/rows/`,
reached x0.95 and x1.09), not as a gain: the default path's change is a few counters. **A tie.**
Keep-ahead itself is not timed here: this fixture fits its memory window, so `?window=v0` runs today's path (checked:
`check.mjs --view worker --window v0`, 50 of 50 exact; `--view page --window v0` refused by name). Gate `--quick` green
at `79babbb74` and on the merged tree `fbc38d872` (nginx's check and the decoders' rebuild skipped).

### 12.14 · Timed (WINDOW-V0-TIMED, 2026-12-02)

*By a session that wrote none of §12. Measured: rows `lab/window-v0/jump-1202.jsonl` (650 visits, 632 kept, 18
voided by the relay's self-timing, no error), by `lab/window-v0/jump.mjs`; summary `jump-1202-summary.txt` by
`jump-summary.mjs` (median per arm, ratio to P with a bootstrap 95 % interval, the tolerance the larger of 30 ms, 5 %
and the A/A arm's |ratio − 1|). On `claude/window-v0-timed`, from `claude/window-v0-build` `dd17e31d8`.*

**Rig.** Arms interleaved in `lab/order.mjs`'s Williams order, a fresh browser each visit: **P** the parent
`claude/eval-release` `d15ef333c`, default; **AA** P again (LOSS only); **V** `dd17e31d8` with `?window=v0`;
**F** the parent with `?fill=0` (the brief's reference, outside the rule). The worker view, `dbts_b1-q8-g8` and its exact
series (§12.6's cells), and `dbts_c1-q8-g8-cut` (added: J1, J2, a scroll). Both planes through `link_impair.py` on its
own core, CLEAN, LTE (without its blackout) and LOSS as `lab/delivery/plan.mjs` (on `claude/delivery`, `22987dc86`); servers, static
hosts and headless Chromium (SwiftShader, software decode) on the other three cores of one 4-vCPU container. The clock
of §12.6: from the view worker's progress event that carries `fillMs` (the decode part filled) to the `shown` event
of the frame jumped to, read off the view worker's messages on the page; the jump is one slider input. F's clock
starts at frame 0 shown. Runs a cell: 21 a side on LTE and LOSS, 9 on CLEAN, as pre-registered. The scroll cell
**S** (not pre-registered, so fewer runs: 9, 9 and 5): from 0.5 s after the decode part's fill, one step a frame to
the last and back, 300 ms after each frame is shown (WINDOW-WHOLE-GROUPS-MEASURE's pace). Bytes: the relay's
server-to-client packets on the series' port, a proxy, not bytes.

**`dbts_b1-q8-g8`, jump ms, median, V ÷ P [95 %]** (measured):

| cell | CLEAN | LTE | LOSS (A/A ×0.93–1.00) | §12.6's prediction |
| --- | --- | --- | --- | --- |
| J1, 49 at 0.5 s | 481→428 ×0.89 [0.81–1.01] | 584→2 048 **×3.51** [3.07–5.43] | 1 521→6 981 **×4.59** [4.41–4.76] | later by up to a group ÷ G: LTE +0.3 to +2.4 s (met, +1.46 s), LOSS more (met, +5.5 s); CLEAN a tie or earlier (met: the decode bounds it) |
| J2, 49 at 15 s | 479→441 ×0.92 [0.81–1.02] | 551→585 ×1.06 [1.00–1.09] | 847→1 196 ×1.41 [1.18–2.12] | earlier where held (LTE: **missed**, a tie or later); a tie on LOSS (**missed**, later) |
| J3, 20 at 2 s | 1 153→1 260 ×1.09 [1.00–1.25] | 1 060→772 **×0.73** [0.59–0.77] | 3 558→2 043 **×0.57** [0.51–0.61] | earlier: met on LTE (−0.29 s) and LOSS (−1.5 s); on CLEAN missed |

The first
picture and the decode part's fill tie on LTE and LOSS in every cell (×0.98–1.05); on CLEAN the decode part's fill is
**slower** with V, ×1.13 (J1), ×1.08 (J3), ×1.09 (J2), ×1.16 (S), the host decode-bound and V's keep part, its writes and its
cache reads on the same three cores (derived: the cells where the wire is not the bound are the ones that slow).
Packets a visit: V ×1.30 (J1 LTE) to ×1.94 (J2, the series held), the keep part's bytes, as designed.

**Scroll, S** (measured, sum of the 98 steps' ms, V ÷ P): no step over 100 ms on CLEAN or LTE in either arm; every
step is slower with V by ~3–5 ms: LTE forward ×1.13 [0.88–1.23], back ×1.15 [1.11–1.23]; CLEAN ×1.13 and ×1.19.
On LOSS forward V waits less, 13.4 against 14.5 s (×0.92 [0.81–1.03]), 23 steps over 100 ms against 27; back ×1.09.

**`dbts_c1-q8-g8-cut`** (69 frames, 6.24 MB, held by both arms on these links): J1 ×1.57 LTE, ×2.14 LOSS; J2 ×1.89
LTE, ×1.08 LOSS; S a tie. Here the frame jumped to is read from the cache by V and asked of the wire by P, and the
cache's way is the slower by ~150–200 ms on LTE (measured, not diagnosed: OPFS read, the decode's start, or the order).

**Frame sizes, read from the bundles** (measured; §12.4's premise "a group's frames after its keyframe are small"):
`dbts_b1-q8-g8` keyframe 0.470 MB, inter frame 0.463 MB (1.01 : 1), largest group 3.79 MB; `dbts_c1-q8-g8-cut`
0.092 and 0.090 MB (1.02 : 1). **The premise does not hold for the view**: its inter frames are as large as its
keyframes, so §12.4's bound counted at b̄ a frame is the exact figure, not an upper bound.

**Verdict by §12.6, as written: refused.** Rule 1 fails: J1 regresses beyond tolerance on LTE and LOSS (as predicted)
and on `dbts_c1`; J2 on LTE and LOSS, the scroll on CLEAN and LTE, and CLEAN's decode-part fill do too (not
predicted). Rule 2 holds (J3 on LTE and LOSS; the LOSS forward scroll). So keep-ahead stays behind `?window=v0` and
RELEASE-ASKS-FIRST becomes due (WINDOW-V0-SWAP reads this). Beyond the prediction: where the series is already held,
reading a frame back from the cache was no faster than asking the link for it, on both series, so the keep part's
latency gain is confined to frames it holds that the link would have had to carry *while busy*.

**Where it holds.** Two DBT volumes (`dbts_b1`, 107 MB exact, the largest fixture; `dbts_c1`), their q8 g8 views
only; `dbts_a1` not run (its window holds the series, so V runs P's path, §12.13); no ultrasound. One cloud container,
4 vCPU, no GPU, SwiftShader, software decode, headless Chromium; the host is decode-bound on CLEAN, so CLEAN's cells
claim an order on this host only. A userspace relay, LTE without its blackout; one jump a visit at fixed times; one
scroll pace. No phone, no Firefox, no real link. The scroll and `dbts_c1` cells were added here, with fewer runs.

### 12.15 · Not swapped in (WINDOW-V0-SWAP, 2026-12-02)

*By a session that wrote none of §12 and none of its rows: §12.6's rule read as written on §12.14's rows, nothing
re-timed.*

| rule (§12.6) | read on §12.14 | holds |
| --- | --- | --- |
| 1, no cell regresses beyond its tolerance | J1 later ×3.51 on LTE and ×4.59 on LOSS (A/A ×0.93–1.00), both intervals clear of 1; also J2 on LOSS ×1.41, the scroll back on LTE ×1.15, CLEAN's decode-part fill ×1.08–1.16 | **no** |
| 2, at least one goal improves | J3 ×0.73 on LTE and ×0.57 on LOSS, both intervals clear of 1 | yes |
| 3, the gate and every claim | PR 468's gate green on the merged tree, its mutants killed (WINDOW-V0-BUILD-FIX-REVIEW) | yes |

**Refused.** Keep-ahead stays merged behind `?window=v0`, off by default (PR 468, `claude/eval-release` `5d0d454cc`);
nothing of §12.2's removals is made (fill mode, `?fill=0` and the asks-during-fill path stay); RELEASE-ASKS-FIRST is
due. As §12.6 asks, the run length is not tuned on these cells; the link work's first v0 cell is the jump's ask on a stream
ranked above the keep part's.

**The fix after the timing does not move the verdict** (derived, not timed): §12.14 timed `dd17e31d8`; PR 468's fix
(§12.13: a write that did not keep its frame stops the keep part; a mid-group decode failure; a drop racing a write)
changes behaviour only where the cache refuses a frame or a decode fails, and neither happened in §12.14's 632 kept
visits. J1's cost is the keep part's bytes already handed to the transport, which the fix does not touch.

**In plain words.** The "download ahead" switch was given its exam with the pass mark written in advance: nothing may
get slower, something must get faster. Something got faster (a jump to a nearby frame it had already fetched), but a
far jump while it is still downloading got much slower, because the frames already sent ahead must arrive before the
one you asked for. So it fails the exam and stays an off-by-default switch (`?window=v0`) for later, when the jump
can be put on a faster lane than the download-ahead traffic. This release's viewer keeps today's behaviour.

## 13 · One window in place of the fill and on demand? (MODES-ONE-WINDOW, 2026-12-10)

*Written 2026-12-10 by row MODES-ONE-WINDOW (`claude/work-ledger:docs/queue-client-2026-12-09.md`), at the owner's ask
of 12-10: "one window approach in place of fill mode and on demand, if it is no worse on every metric we care about".
**A decision page: nothing built, nothing run.** Corrected in place 2026-12-10 by MODES-ONE-WINDOW-FIX on
MODES-ONE-WINDOW-REVIEW's two blockers and two minors (`claude/work-ledger:docs/queue/MODES-ONE-WINDOW-REVIEW.md`); each
correction is dated where it stands and keeps the old text. The answer, no, did not change. Labels as §1: (M) measured and cited, (D) derived from cited rows,
(T) theory, (N) not measured. Code read at `claude/release-v0` `71a3c6d7e`. The three are named as in code: **P** the
default (the fill of the memory window, `wantFrom`), **F** on demand (`?fill=0`), **V** the window (`?window=v0`,
keep-ahead, §12).*

### 13.1 · The answer, short

**No: not as built, and not as one setting.** V is worse than P past tolerance on a far jump during the download
(×3.51 LTE, ×4.59 LOSS), on a far jump into a series it holds whole (`dbts_c1-q8-g8-cut`: J1 and J2, ×1.08–2.14), on single-frame
reading and on the exact press (M, below); F is worse than P on a turn and in cine but better on single-frame reading
under loss, on later jumps (timed on another clock than P's, §13.2) and on data (M). *Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (B1, m2)*: this
did not name the held series' jump, and said "on later jumps" without the clock caveat. No one of the three is no worse on
every metric, and no single setting can be: every byte fetched ahead is a byte on demand saves, and every frame not
fetched ahead is a round trip when the reader turns (D, from §13.3's two data rows and MODES-ONE-RUN's turn).

**What can be one is the mechanism.** In code the three are already one order cut twice (§12.1): a decode count D and
a keep budget K. P is D = the memory window, K = 0; V is the same D with K = G·T; F is D = the reader's frame, K = 0;
"the fill" is any setting whose cut reaches the series' end, which P already does for every series that fits its
memory window (`dbts_a1`, both clips, `dbts_c1-q8-g8-cut`). V runs P's path only on `dbts_a1` and the clips (§12.13).
On `dbts_c1-q8-g8-cut` V's keep part runs, the frame jumped to is read from the cache, and V was slower with the series
held by both arms: J1 ×1.57 LTE, ×2.14 LOSS; J2 ×1.89 LTE, ×1.08 LOSS (M, §12.14). So holding the series whole does not
make V into P. *Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (B1)*: this said "which for every series that fits its memory window (`dbts_a1`, both
clips, `dbts_c1-q8-g8-cut`) P already does, V runs P's path there (§12.13)"; §12.13 names only `dbts_a1` and the
clips, and §12.14 timed V's keep part on `dbts_c1`. So the switches can go
and the behaviours stay as two numbers (T); which numbers are the product's default is the decision, and it waits on
the wire (§13.4) and on the measurements of §13.6.

### 13.2 · The metrics, for the three

Fixtures of the cited runs: §12.14 (WINDOW-V0-TIMED, `lab/window-v0/jump-1202-summary.txt`, `dbts_b1-q8-g8` and
`dbts_c1-q8-g8-cut`, parent `claude/eval-release` `d15ef333c`) and MODES-ONE-RUN (`claude/modes-one` `6de386331`,
`docs/client/evidence/one-mode.md`, `lab/modes/summary-1206.txt`; `dbts_b1-q8-g1`, `-g8`, `usb_cine_long-q8-g8`,
`uscine_crc1-q8-g8`; tree `claude/release-2026-12-07` `972b5fe3b`). Both: one 4-vCPU cloud container, headless
Chromium, SwiftShader, software decode, the userspace relay (CLEAN, LTE without its blackout, LOSS); CLEAN is
decode-bound, so its cells give this host's order only. Ratios are medians against P. **F's clock in §12.14 starts at
frame 0 shown, P's and V's at the decode part's fill**, so F's jumps there are not like for like (D).

| metric | V (the window) against P | F (on demand) against P | source |
| --- | --- | --- | --- |
| first picture | tie on LTE and LOSS, ×0.98–1.05; CLEAN J3 ×0.93 better (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (m2)*: this said "tie, every cell") | tie; CLEAN better in two cells (×0.92 J1; `g1` RT −77 ms) | M: §12.14; one-mode.md §Results |
| far jump during the download (J1, frame 49 at 0.5 s) | **×3.51** LTE, **×4.59** LOSS, CLEAN ×0.89; `dbts_c1` ×1.57 LTE, ×2.14 LOSS | LTE ×0.95 tie, **×3.00** LOSS, CLEAN ×1.10 | M: summary J1 |
| jump into what V keeps (J3, frame 20 at 2 s) | **×0.73** LTE, **×0.57** LOSS, CLEAN ×1.09 | ×0.82 LTE, **×1.59** LOSS, ×0.72 CLEAN | M: summary J3 |
| far jump later (J2, at 15 s) | **×1.06** LTE (worse past its ±5.4 % tolerance), **×1.41** LOSS, CLEAN ×0.92; `dbts_c1`, the series held, **×1.89** LTE, **×1.08** LOSS (worse past ±7.7 %) (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (B1)*: this gave `dbts_b1` only, LTE unflagged) | ×0.74 LTE, ×0.72 LOSS, ×0.66 CLEAN | M: summary J2 |
| reading through, turning, bursts (`g1`) | worse: R +388 ms LTE, B ×1.30 LTE, ×1.29 CLEAN, T ×1.17 CLEAN | LTE: T ×2.95, R 8 more slices passed; LOSS: R ×0.84, T ×0.89, B ×0.63 (better) | M: one-mode.md |
| the same (`g8`) | tie, every cell | T ×2.62 LTE (re-run: +615 ms, unresolved), T ×1.23 CLEAN worse (+316 ms); R better, ×0.88 LTE, ×0.92 CLEAN (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (m2)*: CLEAN's T was left out) | M: one-mode.md, §HEAD-FIRST |
| cine (long clip) | tie (CLEAN, the only form run) | 30–35 of 250 frames skipped on LTE and LOSS (P 0–1) | M: one-mode.md |
| the scroll, one step a frame | ×1.13–1.19 slower on CLEAN and LTE; LOSS forward ×0.92, back ×1.09 worse (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (m2)*: LOSS back was left out); `dbts_c1` LTE a tie | not run | M: §12.14 S |
| the whole series' time | the decode part's fill ties on LTE and LOSS, ×1.08–1.16 slower on CLEAN; the time to hold the whole of `dbts_b1`'s view **not read** | the series is never fetched unless read through | M (fill); N (whole) |
| memory | the same 256 MiB decoded cap (`VIEW_MEMORY`); plus the coded cache, on disk (OPFS) or at most 256 MiB in memory where OPFS refuses (`cache.js` `MEMORY_BYTES`) | at most the same cap, holding what was asked | T, from code; **N**: no run read a heap |
| data used (relay packets, a proxy) | ×1.01–1.94 on `dbts_b1` J cells; ×0.98–1.25 on reading; ×1.09–3.14 on the exact press | ×0.38–0.65 on J cells; ×0.63–1.02 on reading; ×0.50 on the exact press (LTE, CLEAN) | M |
| the exact frame (X, the lossless press, `g8`) | ×1.08 LTE, **×3.75** CLEAN, LOSS unresolved (the keep part has no pause) | tie on all three forms | M: one-mode.md |

Read across (D): V regresses past tolerance on the far jump, the later jump (LTE and LOSS, both series),
single-frame reading, the scroll, CLEAN's fill and the exact press, and gains only where it holds the frame jumped to
while the link is still busy (J3 on LTE and LOSS). Where the series is held whole by both arms (`dbts_c1`), V still
costs every jump it was timed on, ×1.08–2.14: the frame read back from the cache was the slower way (§12.14, measured,
not diagnosed). *Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (B1)*: this named "the later jump on LOSS" only, and said nothing of the held series. F trades: worse on a turn and cine on slow links, better on data and
on lossy single-frame reading. The MODES-ONE-RUN verdict stands as written: "removal not proposed" for F, "stays off"
for V.

### 13.3 · A jump as a new want, and what the wire then needs

In the window a jump is not an ask beside a fill: it is a new want, the order re-ranked around the new frame (its own
group, then ahead and behind by distance, §12.1) and a new decode count, sent as one list and one number
(`store.js` → `consumer.js` `want(indices, decodeFirst)` → `downloader.js` `setWant`). What the reader waits for is
whatever of the old order is already on the wire ahead of the new head. §12.15 names it for V's J1: "the keep part's
bytes already handed to the transport". Three wire answers:

| wire | what a jump waits behind | measured | what it deletes | what it adds or keeps |
| --- | --- | --- | --- | --- |
| **today**: a request ends the run, the remainder re-issued on the head (`refill: "head"`, [`../../WIRE.md`](../../WIRE.md) §An ask during a fill) | everything written into the send window, up to Chromium's 6 MiB receive credit; V puts the keep part there | V's J1 ×3.51–4.59 (above) | nothing | — |
| **ranked streams** (`per-frame-asks-first`, PR 473, `claude/release-asks-first`) | only what is already in flight on the asked frame's own stream: a jump's frames outrank every fill or keep frame | relay: jump during the fill LTE ×0.57/×0.49, LOSS ×0.15/×0.26, CLEAN ×0.98/×0.90; fill after a jump +6–12 % behind deep FIFOs (DEEP18, DEEP103), so refused for the release (RELEASE-ASKS-FIRST, -FIX, -FIX-REVIEW). Lab host, form N: J1 −34.9 %, J3 −43.7 %, fills ≤ +2.7 %; a tie by its rule, **provisional**: form L unrun (HOST-ASK-QUEUE, its review) | the server's `--stream-mode`, `StreamMode` and the shared stream (PR 473 already removes them) | keeps the run's end and the client's head re-ask; one stream a frame |
| **one queue** (row 249, [`../../WIRE.md`](../../WIRE.md) §Proposed: one queue): the server keeps the client's ordered want and moves a request to its front | what of the queue is already written to quinn | alone a tie or worse (×0.988–1.267); with `--send-window-follows-cwnd` ×0.32–0.90, the gain the window lever's (WIRE.md, 2026-10-16 and 10-22); W alone on the lab host N: J1 −7.8 %, J3 −29.0 % (HOST-ASK-QUEUE) | in the client `asksInFlight` and its gate, the hold-and-release in `ask()`, the head re-issue, the head callback through `requestFrame`; in the planner the run's end on a request | the planner's position across the requests it serves, and its read-ahead restarted after each (unmeasured cost) |

**V on ranked streams has never been run** (N). Its J1 cost is the keep part ahead of the jump on one ordered stream
(§12.15, D), which is what ranked streams remove (T); whether the keep part then costs the fill or the scroll anything is
the first owed cell (§13.6, O1).

### 13.4 · The lab's fill as a setting

The lab reads "the fill" as a time (`fillMs`, the series held). In the window it is the case where the cut reaches
the series' end, series bytes ≤ G·T (§12.3), or D ≥ n. So the lab's fill is a setting of D or K (a `?opts` key under
the typed configuration, the lab's alone), not a mode, and `fillMs` stays defined as the time the decode part is held,
which is what the status line and `progress` report today (T). That setting is P's way of holding the series (K = 0,
the frame jumped to asked of the wire), not V's: with the series held, V's cache read cost the jump on `dbts_c1` (§13.1).
*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (B1)*: this did not say which way the setting holds the series. The browser checks that use F as a lever, one frame asked
and nothing else (the restart checks, the strip's reopen), would take D = one group, K = 0 from the same key (T).

### 13.5 · What goes if both modes go

Counted at `claude/release-v0` `71a3c6d7e` (D, by `grep` and reading; line counts approximate). **The window's own code
stays**: keep-ahead's ~95 product lines and ~260 test lines (MODES-ONE's count, at `claude/release-2026-12-07`) become the product path.

| what | where | size |
| --- | --- | --- |
| `?fill=0` and `fillMode` | `viewer.js` (`fillMode`, `show(0)` on open, the report's `fill`, the hooks' `fillMode`, the refusal with `?window=v0`, `firstWant`, the status line's *filling* / *on demand*); `controller.js` (`#fillMode`, `wantFrom`'s first line, the `fillMs` guard, `#have`'s branch); `view.js`, `view-worker.js` (the field passed) | 20 product lines name it (`git grep` in `client/` at `71a3c6d7e`; the review counted 21 with another scope); about 6 deleted, the rest edited (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (m1)*: this said 19 and ~8) |
| the fill's own order | `controller.js` `wantFrom` and `nearestGroups`, replaced by `windowOrder`; `#parts`' branch, `#fillSize` | ~25 lines |
| `?window=v0` and `keepAhead` as a switch | `viewer.js` (the switch, its two refusals, the report's `window`, `startOf`'s `keepAhead` and `firstWant` branch); `controller.js` `#keepAhead`; `consumer.js`'s `keepAhead` key; `downloader.js`'s two `cfg.keepAhead` guards | ~15 lines |
| unit tests | `controller.test.mjs` (10 `fillMode` uses: 5 tests run on demand to test other things and are rewritten, not deleted; 3 `wantFrom` tests re-aimed at `windowOrder`); `view.test.mjs` 4, `view-worker`, `window`, `depth-cut` tests 1 each; `client/transport/downloader.test.mjs`'s keep-ahead block (11 `keepAhead` uses, `keepAheadWorld`) | ~20 tests touched, plus the keep-ahead block (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (m1)*: this said 4 fill-window tests and left out the downloader's block) |
| browser checks | `check.mjs` (the reopen on demand under `?strip=1`, the restart on demand), `demo-check.mjs` (its on-demand pass, `ON_DEMAND`), `series-check.mjs` (the restart), `level-check.mjs` (`&window=v0`), `run_check.sh` (the strip under the three); `check.mjs`'s own `--fill` and `--window` flags; `crafted.mjs` 143 and 147 (the "window v0 needs the fill" refusal rows, run by `scripts/gate.sh`) and 81 (`fill: "0"`) | 6 files; the lever they need moves to §13.4's key (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (m1)*: this said 5 files and left out `crafted.mjs` and `check.mjs`'s flags) |
| docs | `client/README.md` (16 lines), `docs/defaults.md` (`?fill`, `?window` rows), `docs/glossary.md` (*keep-ahead*, the status line's *on demand*), `docs/ARCHITECTURE.md` §An open page follows a server restart, `docs/design/api-v0.md` (the switch list, D3, `startOf`'s keys), this page's §12 status; `README.md` (3 places), `docs/design/client.md` §Window v0, `docs/ARCHITECTURE.md`'s worker `start {…, fillMode, keepAhead, …}` | 8 files (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (m1)*: this said 6 and left out the README, `client.md` and the worker's `start` line) |
| lab cells | `lab/window-v0` (arms F and V), `lab/modes` (on `claude/modes-one`), `lab/viewer/*.sh`, `lab/demo-metrics/fill.sh`, `lab/window-strip/time.mjs`, `lab/page-open/order-trace.mjs`, `lab/av1/delivery/*`, `lab/proposals/*`, `lab/cert-swap/swap.sh`, `lab/decode-bench/netrules/run.sh`; `lab/viewer/levers.js`, `levers.test.mjs` (run by the gate), `hooks.js` (`fillMode`), `check-page.js` (`onDemand`); the report's `fill` and `window` fields (`viewer.js` 204–205) and the summaries that read them (`lab/proposals/p2_summary.py`, `r2_summary.py`) | 18 files pass a switch, 4 more read it, 2 summaries read the report's fields; their rows stay as history, their scripts take the key (*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (m1)*: the last three groups were left out) |
| **to build** | keep-ahead under a level series (refused today, `viewer.js` `delivered`); a pause of the keep part on the exact press (X ×3.75 CLEAN) | not sized |

The server changes for neither mode: the downloader never branches on `fillMode`, and the keep part is ordinary
`stream_frames` runs (T, from code; MODES-ONE).

### 13.6 · Owed before deciding, each rule written first

* **O0, the owner's: does data used count against F?** If yes, no window setting with K > 0 can pass against F (§13.1),
  and the question becomes whether F's default use (a metered link) is a product setting or a lab one.
* **O1, V on ranked streams.** Arms P (today's wire), AA, V on PR 473's wire, P on PR 473's wire, F; cells J1, J2, J3, S
  and MODES-ONE-RUN's R, T, B, C; `dbts_b1-q8-g1`, `-g8`, `dbts_c1-q8-g8-cut` (the held series), the long clip; relay
  CLEAN, LTE, LOSS, DEEP18, and the lab host's forms N and L. **Every arm's jump is issued at the same time after frame 0
  is shown** (the one event all three arms have; §12.14 started F's clock there and P's and V's at the decode part's
  fill), so the J cells compare like for like. **X is left out**: the keep part has no pause on the exact press (§13.5,
  *to build*), so V would fail X by construction, as MODES-ONE-RUN's ×3.75 on CLEAN did; X joins O1 as its own cell once
  that pause is built, under the same rule. **Rule**: V replaces P and F on the cells and forms O1 ran, X apart, only if
  on each its median is no worse than the better of P and F beyond the larger of 30 ms, 5 % and the A/A spread (data
  excepted if O0 says so); else nothing moves. Until X passes, `?fill=0` and P's way stay for the exact press.
  *Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (B2)*: this listed X among O1's cells, did not align F's clock, and left out `dbts_c1`.
* **O2, memory.** The same arms on `dbts_b1` exact, the heap (`performance.measureUserAgentSpecificMemory`) and the
  cache's bytes read at the end of each cell. **Rule**: V's decoded bytes ≤ P's; its coded bytes ≤ G·T + one group;
  either broken refuses V.
* **O3, the window at F's setting.** D = one group, K = 0, against F on every cell where F beat P in §13.2: `g1` LOSS
  R, T, B; `g1` CLEAN B; `g8` R on LTE and CLEAN; J2 on LTE, LOSS and CLEAN; J3 on LTE and CLEAN; CLEAN's first picture
  (J1, `g1` RT); and the long clip's cine on CLEAN (one-mode.md: 2 frames better). The J cells on O1's aligned clock.
  **Rule**: a tie within tolerance on every one of these lets `?fill=0` go as a switch and stay as a setting; a
  regression on any keeps the switch. *Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (B2)*: this listed four of F's wins (`g1` LOSS R, T, B; `g1` CLEAN B),
  so a pass would have licensed the removal on cells it never ran.
* **O4, HEAD-FIRST-AGAINST-P's owed cell** (the long clip's cine on CLEAN, `claude/modes-one` `6de386331` `lab/modes/run.mjs`'s header) as written.

### 13.7 · Where it holds

Two DBT volumes (`dbts_b1`, `dbts_c1`), their q8 views at g1 and g8 and the exact `dbts_b1`; two clips, the long one
lossy-sourced and the sound one liver B-mode, both inside the memory window, so no clip tests a series larger than its
window. One cloud host with software decode (CLEAN decode-bound); a userspace relay; the lab host's form N only, one
GitHub-hosted runner. No phone, no radio, no Firefox, no far jump in MODES-ONE-RUN, no memory read anywhere. The cited runs
timed older trees (`d15ef333c`, `972b5fe3b`) than the release read here; the paths they time are unchanged in kind (T).

### 13.8 · In plain words, for the owner

You asked whether one window could replace "fill" and "on demand" without being worse anywhere. On what we have
measured, no. The download-ahead window makes a far jump three to five times slower on mobile-like links while it is
still downloading, because the frames sent ahead sit in front of the one you asked for. Even on a volume small enough
to be held whole, the window made a far jump 1.1 to 2.1 times slower, because it read the frame back from its own cache.
*Corrected 2026-12-10, MODES-ONE-WINDOW-FIX (B1): the last sentence added; this paragraph did not say it.* On demand is slower when you
turn back or play a clip, but it uses half the data and is faster on lossy links for single-slice volumes. Since
fetching ahead always costs data and not fetching ahead always costs a wait, no single behaviour wins on both. The code,
though, is already one mechanism with two numbers (how much to decode, how much to fetch ahead), so the two switches can
become those numbers. Two things decide the rest: whether data used counts against on demand (your call), and a run of
the window on the wire that lets a jump overtake the download (ranked streams), which has never been tried together.

## 14 · D and K: the modes become two numbers (VIEW-DK-DESIGN, 2026-12-10)

*Written 2026-12-10 by row VIEW-DK-DESIGN (`claude/work-ledger:docs/queue-client-2026-12-09.md`), at the owner's word of
12-10: "the modes become D and K; O0 answered: a low-data option, a preset". **A design page: nothing built, nothing
run** but one derivation from the code (`lab/view-dk/order-compare.mjs`, its output beside it). Labels as §13: (M)
measured and cited, (D) derived from code or cited rows, (T) theory, (N) not measured. Code read at `claude/release-v0`
`62a084283`; this page sits on `claude/modes-one-window` because it builds on §13, which is not yet in the release.
Corrected in place 2026-12-10 by VIEW-DK-DESIGN-FIX on `claude/work-ledger:docs/queue/VIEW-DK-DESIGN-REVIEW.md`'s B1, M1,
m1, m2 and n1; each correction is dated where it stands and keeps the old text. Its derivation: `lab/view-dk/dk-exact.mjs`,
its output beside it.*

### 14.1 · In plain words, first

Today the viewer has three behaviours chosen by two switches: the default (decode the frames around you that fit in
memory), on demand (`?fill=0`: fetch only the frame you look at) and the window (`?window=v0`: also fetch further
frames and keep them compressed). The proposal: the part that decides what to fetch, the view worker, stops knowing
which behaviour it is in. It knows one order of frames around where you are, and two numbers: **D**, how many frames
of that order to decode and hold, and **K**, how many more to fetch and keep compressed. A behaviour becomes a
**preset**, a named pair of numbers, and the presets live in one small table that nothing else reads by name: the
default is D = the memory window, K = 0; on demand and your *low data* option are D = 1, K = 0; the window is D = the
memory window, K = the rest of the series, as far as ten seconds of the link, and **nothing** when the memory window
already holds the whole series, which is every ultrasound clip: today the window quietly behaves as the default there,
and the presets keep it so. The messages to the downloader and to the server do not change. With that, every preset asks
exactly what today's switch asks, wherever the memory window holds two frames or more. *Corrected 2026-12-10, VIEW-DK-DESIGN-FIX (B1)*: this
said "K = the rest of the series, as far as ten seconds of the link. The messages to the downloader and to the server do
not change.", which reordered the frames and decoded two fewer wherever the series fits its memory window. One honest catch, found by comparing the code's two orders: the default and the window do not
order the frames around you the same way while you scroll in one direction, so "one order" today still needs one
rule that picks the default's shape when K is 0. That rule can go once a run says which shape is better; until then
nothing you see changes.

### 14.2 · What the view worker knows

**One order around the reader, cut twice** (§12.1): the first D frames decoded and held, the next K kept coded, the
rest not asked. The store's budget stays the memory window (`memoryWindow`, 256 MiB) in every preset: D is how much
a want *asks* to decode, not how much the store may hold, so on demand still keeps what it was shown, up to the
budget, as today (D, `Controller` constructor and `FrameStore`).

**The order is not yet one (D, by `lab/view-dk/order-compare.mjs`).** On 168 inputs (series of 50, 64 and 250 frames,
groups of 1 and 8, windows of 1 to 120 frames, the reader at 4 places, still and moving either way, with and without
a last-want group), today's default decode set (`wantFrom`, fill mode) equals the window's decode part
(`windowOrder(...).decode`) in 131 and has the same order in 65. They differ where:

* the reader moves (`toward` ±1) at g = 1 (10 of 48 such inputs): the default keeps both sides by distance, the
  window its own frame and then ahead first (§12.1's ranking);
* the series fits its window (w ≥ n) at g > 1 (24 of 24): the default asks all n, the window whole groups only (48
  of 50); today the controller never runs the window there (`#keepAhead` needs `budget < n`);
* w = 1 at g = 1 (3 of 24): the window's one decoded frame can be the last want's neighbour, not the reader's own,
  since a `wanted` group ranks one frame nearer and ties go to the later frame;
* at the same set, the default alternates ahead and behind frame by frame, the window ranks whole groups.

And at D = 1 the default's group rule (`nearestGroups`' floor of two groups) asks two groups where on demand asks the
reader's frame alone (`wantFrom(c, n, false)` is `[c]`, which the downloader widens to that frame's group from it on,
`wholeGroups`).

So **one function, exact for all three** is: `order(c, n, D, K, g, wanted, toward)`, with K first clamped to
n − D (K = 0 when D ≥ n, as today's `#keepAhead` needs `budget < n`) = `[c]` when D = 1, followed when K > 0 by the
rest of `windowOrder(c, n, 1, ...)`'s order (decode 1, so `setWant`'s `keepOrder` is that rest); else `wantFrom`'s
nearest set when K = 0; else `windowOrder`'s. The branch on K is the last trace of a mode, kept only so the refactor
changes no byte; it goes when O5 (§14.7) says which shape a K = 0 preset should use. `lab/view-dk/dk-exact.mjs` runs it
against today's `#parts` on the review's 5 472 inputs (D): **0 differ wherever the memory window holds two frames or
more**; the unclamped form, its mutant, differs on 365 (101 at g 1 and 264 at g 8, all with the series inside its window).
At a memory window of one frame 215 still differ: today's default at g 8 asks two groups (`nearestGroups`' floor of two)
where D = 1 asks `[c]`, and the window's one decoded frame can be the last want's neighbour. That needs one decoded frame
over 128 MiB (`memoryWindow`'s 256 MiB ÷ 2); no fixture comes near (DBT's 2457×1996 at 16 bit is 9.8 MB, a window of
27), so the design accepts it, the trace test of §14.6 runs on fixtures whose window is two frames or more, and "exact"
means that (m1). Outside the controller, `viewer.js` and `lab/viewer/hooks.js` (`run()`'s end condition
`!fillMode && progress().have`, `fillMode` passed by `viewer.js`) read `fillMode`; both move (§14.6). *Corrected 2026-12-10, VIEW-DK-DESIGN-FIX
(B1, M1, m1, m2)*: this said "`[c]` when D = 1; else `wantFrom`'s nearest set when K = 0; else `windowOrder`'s" and "No
other code reads `fillMode` or `keepAhead`."; unclamped, the window preset reordered and cut the decode part wherever
the series fits its window, and `[c]` left no keep part whatever K.

**K's unit.** Today the keep part runs "as far as G·T bytes" (`downloader.js` `serveKeep`: `goodput × KEEP_MS ÷ mean
frame bytes`, T = 10 s, §12.3 *A*, assumed). K is therefore a frame count **capped by T of the link**: the keep part
fetches at most K frames and at most what the measured goodput carries in T. The window's preset is K = n, which the
cap turns into exactly today's G·T (D). Two consequences, both from the code (D):

* the cap needs a timed run (`goodput` is measured only in `fillHandlers`, on fill runs). On demand at g = 1 asks
  frame by frame (a run needs `askDepth`, 4, ascending), so **D = 1 with K > 0 at g = 1 keeps nothing**: the keep
  order is there (63 frames of `n` 64, `dk-exact.txt`), but `goodput` starts at 0 and the cap's slice is empty; at
  g = 8 the widened group is a run and the cap is measured (57 frames kept in order at `n` 64). *Corrected 2026-12-10, VIEW-DK-DESIGN-FIX (M1)*:
  the keep order was empty at D = 1 before the branch of §14.2 carried it; this sentence said only "keeps nothing". A low-data preset with a small K needs goodput timed from asks
  too, or the cap waived below some K; not designed further until that preset is chosen;
* the lab's *fill to the series' end* (K = n with no cap) is the cap lifted, `T = ∞`: a lab setting (§13.4's key),
  not a product preset.

### 14.3 · The presets, in one place

One new module beside the controller, a presets file (not built), exports the table; the page resolves `?preset=` (or the user's choice)
to `{ decode, keep }` and hands those to `View`; the view worker, the store and the downloader see only the numbers.

| preset | D (decode) | K (keep coded) | today | capability it keeps |
| --- | --- | --- | --- | --- |
| `default` | the memory window | 0 | no switch | the nearest frames decoded, a turn or cine from memory (§13.2) |
| `on-demand` | 1 | 0 | `?fill=0` | the least data: only what is shown (§13.2: ×0.38–0.65 on J cells) |
| `low-data` | 1 | 0, or small (O6) | none: the owner's, a user's choice | as `on-demand` at K = 0, the same numbers under the user's name |
| `window` | the memory window | n − D, 0 when the window holds the series (capped by T) | `?window=v0` | a far jump into what is kept, while the link is busy (J3 ×0.73 LTE, ×0.57 LOSS) |
| `fill` (lab) | the memory window | n, cap lifted | none | the series held whole, coded past the window: **new**, never run |

`low-data` at K = 0 is `on-demand`: two names for one pair, kept apart only if the owner wants the product to say
*low data* and the lab *on demand*; else one row. Of the window's two refusals, one stays on the numbers: K > 0 under a
level series (`viewer.js` `delivered`, not built). The other goes: K > 0 with D = 1, refused today ("window v0 needs
the fill"), is allowed: the order carries the keep part after `[c]` (§14.2), which keeps nothing at g = 1 until
goodput is timed from asks (O6). *Corrected 2026-12-10, VIEW-DK-DESIGN-FIX (B1, M1)*: the window's K read "n (capped by T)", unclamped; and
this said "is allowed, and keeps nothing at g = 1 (§14.2)", while `[c]` left no keep part at any g.

### 14.4 · From the want to the wire

Nothing new on either message set:

* **view worker → downloader**: `want(indices, decodeFirst)` as today (`consumer.js` `want`, `downloader.js`
  `setWant`). D is `decodeFirst`. The order is sent whole only when K > 0; at K = 0 it is cut at D, as today.
* **K**: a start key, `keep` (frames) replacing `keepAhead` (boolean) in `consumer.js`'s `CONFIG` and `configOf`; T
  stays `KEEP_MS`. A K changed mid-view (a low-data toggle) would need `keep` on the want message: one field, not built
  until a control asks for it.
* **downloader → server**: unchanged. The decode part's head goes out as a run (`fillFrames`, `stream_frames`) when it
  ascends `askDepth` frames or more with nothing owed, else as up to `askDepth` asks (`requestFrame`); an ask during a
  run ends it, the remainder re-issued on the head (`docs/WIRE.md` §An ask during a fill). The keep part goes out one
  group a run once the decode part owes nothing (`serveKeep`).

### 14.5 · Four sequences, read from the code

```
OPEN (every preset)                      page        View/worker(controller,store)   downloader          server
 metadata, dial, decoders in parallel     |-- start(meta, D, K) -->|                       |                    |
 the first want rides the start            |-- startAndDial(firstWant = order(0)[:D]) ---->| fillFrames 0..  -->|
                                           |                       |-- link: want(misses, D) (if it differs) ->|
 decode part held → fillMs; then K>0:      |                       |<-- frames (decoded) --|<-- stream_frames --|
                                           |                       |                       |-- keep: one group a run -->|
STEP (show(i), i near)
                                           |-- show(i) ----------->| current = i; order(i) |                    |
                                           |                       |-- want(misses, D) --->| head held? nothing  |
                                           |                       |   painted from store or from the frame's arrival
FAR JUMP (show(j), j far)
                                           |-- show(j) ----------->| order(j); want(...) ->| head j not in run:  |
                                           |                       |                       |-- requestFrame(j) ->| ends the run
                                           |                       |                       |<- j behind what was written (K>0: the keep group too, §12.15)
                                           |                       |                       |-- run re-issued on j's landing -->|
THE EXACT FRAME (lossless press, a pair)
                                           |-- press ------------->| exactClient.requestFrame(i) on the exact series' own session
                                           |                       | the view's want unchanged; K>0's keep runs on: X ×3.75 CLEAN (§13.2)
```

D (decode) and K only change which frames are in the want and whether `serveKeep` runs; every arrow above exists today.

### 14.6 · What moves, and what the switches become

From §13.5's list (counted there at `71a3c6d7e`; the client is unchanged at `62a084283` for these files, D):

| what | change | size (D, approximate) |
| --- | --- | --- |
| the presets file, beside `controller.js` | new: the table above, one function from a name to `{ decode, keep }` | ~15 lines, one test file |
| `controller.js` | `fillMode`, `keepAhead` → `decode`, `keep`; `#parts` the one `order` of §14.2, K clamped to n − D; `#have`, `#fillSize`, the `fillMs` guard on D; `#have`'s `!fillMode` → wholes keyed on D = 1 | ~25 lines edited |
| `lab/viewer/hooks.js` | `run({ fillMode })` takes `decode`; its end condition `!fillMode && progress().have` keyed on D = 1 | ~2 lines |
| `viewer.js` | `fillMode`, `keepAhead`, `show(0)`'s guard, the refusal, `firstWant`, the status line read the preset | ~15 lines edited |
| `view.js`, `view-worker.js` | the two fields passed renamed | ~4 lines |
| `consumer.js`, `downloader.js` | `keepAhead` key → `keep`; `serveKeep`'s slice `min(K, G·T)` | ~6 lines |
| tests | `controller.test.mjs`'s 10 `fillMode` uses and the keep-ahead block, re-aimed at numbers; **one new trace test**: every preset's wants on a scripted session (open, steps both ways, a jump, a press) equal today's switch's, message for message, mutated | ~20 tests touched, one added |
| `?fill=0`, `?window=v0` | kept one release as aliases of `?preset=on-demand` and `?preset=window` so the lab's 18 scripts and checks keep running; then the scripts take `?preset=` | 2 lines while aliased |
| the report | `fill` and `window` fields → `preset`, `decode`, `keep`; `lab/proposals/p2_summary.py`, `r2_summary.py` read them | 2 lines and 2 summaries |
| docs | `client/README.md`, `docs/defaults.md`, `docs/glossary.md` (*decode part*, *keep part*, *preset*, one entry each), `docs/ARCHITECTURE.md`'s worker `start` line, `api-v0.md` | 5 files |

Two behaviours of the page that follow on-demand today and must still follow D = 1: `show(0)` on open (`viewer.js`,
`if (!fillMode)`, there since the viewer's first commit `43b2bfb77`, its reason not written: kept under D = 1 until
the trace test shows it redundant), and the status line's *on demand* where *filling* would be wrong. `fillMs`
stays "the decode part held", so `on-demand`'s report gains a `fillMs` it lacked (D = one group): a lab field, said.
**Which guard keys on D = 1** (n1): `#have`'s count of wholes, which the status line and `progress` show, and
`hooks.js`'s end condition with it, so the status line and the lab's end stay exact; `show(0)` and the status line's
*on demand* as above. None keys on K. *Corrected 2026-12-10, VIEW-DK-DESIGN-FIX (m2, n1)*: the table had no `hooks.js` row and named
`#have` without its D = 1 branch.

### 14.7 · Owed before the default moves, each rule written first

The refactor itself changes no behaviour, and its proof is the trace test above, not a timing. What is owed is for
moving the **default's numbers or shape**:

* **O1, the window on the adopted wire, after RANKED-LEVERS.** RANKED-LEVERS (`claude/ranked-deep-cause`
  `docs/adr/stream-shape.md` §The levers after a jump) measured ranked streams under `bbr` (AB) against the release in
  none of 30 readings worse, 18 better, and brought it to the owner, not adopted (BBR overfills a shallow lossy queue;
  7 of 120 ranked visits failed a decode). So O1 runs §13.6's arms and cells **on AB and on today's wire**: `default`,
  `window`, `on-demand` on each; the same rule (the window replaces the default on a cell only if no worse than the
  better of the other two beyond the larger of 30 ms, 5 % and the A/A spread); X left out until the keep part pauses
  on the press. If AB is not adopted, only the today's-wire half decides. §13.6's clock carries an open blocker
  (`claude/work-ledger:docs/queue/MODES-ONE-WINDOW-FIX-REVIEW.md`: timed from frame 0 shown with the old offsets, J1
  lands before the decode part is held and the keep part is never reached), so O1 is not runnable as §13.6 writes it:
  its J offsets must be set after the decode part's fill on each form, or J1 says it tests the opening only.
* **O2, memory**, as §13.6.
* **O3 retires.** It asked whether the window at on demand's setting ties on demand, to remove `?fill=0`; with O0
  answered, `on-demand`/`low-data` is a preset by the owner's word and is exact by construction (§14.2), so no timing
  can license or refuse it.
* **O4** as written.
* **O5 (new), one shape for K = 0.** `default` with `wantFrom`'s symmetric set against `default` with `windowOrder`'s
  ahead-first decode part (K = 0 both): cells S (the scroll, both ways), `g1` R, T, and J3, on CLEAN, LTE, LOSS.
  **Rule**: the window's shape replaces `wantFrom` (and §14.2's K branch goes) if no cell is worse beyond the larger of
  30 ms, 5 % and the A/A spread; else the branch stays and the window takes `wantFrom`'s shape at K > 0 only if O1
  passes with it.
* **O6 (new, only if the owner wants K > 0 under `low-data`)**: goodput from asks or a fixed-frame K, then K ∈ {0, one
  group, 2 s of the link} at D = 1 against `on-demand` on data and on a turn (`g1` T, `g8` T, LTE). **Rule**: the
  smallest K whose turn is within tolerance of `default`'s becomes `low-data`'s, if its data stays under half of
  `default`'s; else `low-data` keeps K = 0.

### 14.8 · Where it holds

Read from the code only; the one derivation runs the release's own `wantFrom` and `windowOrder` on synthetic inputs
(n 50, 64, 250; g 1, 8; w 1, 16, 20, 50, 120), not on a session; the fix's, `dk-exact.mjs`, the review's 5 472 (n 1 to
250, w 1 to 300, four reader places, still and both ways, with and without a last-want group), not on a session either. Every number quoted is §13's, with its fixtures (two
DBT volumes and two clips, one cloud container, software decode, the userspace relay; no phone, no radio, no
Firefox). Nothing here was timed.

## 15 · Three quarters ahead, a quarter behind (2026-12-18)

**The choice (the owner, 2026-12-18).** Once two steps agree on a direction, the want order runs three groups ahead of the
reader for each one behind, nearest first on each side, one behind from a window of three, a side that ends giving its
share to the other (`AHEAD_PER_BEHIND` in `client/view/controller.js`). The direction changes only when two steps agree on
the other way: a stop and a one-step turn keep it. After a turn of one frame the groups held go first, so a rock over a group
boundary fetches nothing twice (`window.test.mjs`); the share alone refetched a group at every step of such a rock at two groups.
A jump against the direction (the slider, `Home`, the cine loop's wrap) is no turn: its want is around the new frame at once,
as the release's is (`controller.test.mjs`; until the fix of 2026-12-18 such a jump kept the old place's groups first for two
wants, *derived*, never timed: no timed cell jumps).
Before any direction, the two sides in turn, as before. At `dbts_b1`'s W = 15: 10 frames ahead, 4 behind at G 1; at G 8
the window is two groups, so nothing behind, and only the kept direction and the held groups differ from the release.

**Theory.** §5's simulation and the exact-series cells (W 15, 20 Mbit/s, 40 ms, 10 visits a cell; seconds of wait a leg,
all ahead / three quarters / centred) gave legs of 20: 5.23 / 5.25 / 6.14; legs of 12: 0.42 / 0.10 / 0; one way: 22.26 /
22.83 / 23.40 (*measured*, an exact series, not the view). Predicted here: a tie on a pass one way, less wait on the legs back
over the frames kept behind, and fewer bytes where the release fetched again what it had let go.

**Protocol** (pre-registered 2026-12-18 14:58 UTC in the row's status file, before any counted run). Arms interleaved each
round: the release (`claude/release-v0` `262f2969b`), the release again (A/A), this build. `lab/window-v0/jump.mjs` on
its LTE form (19 ms one way, 50 Mbit/s, 0.1 % loss, the userspace relay), default preset, page view; `dbts_b1-q8-g1` and
`dbts_b1-q8-g8`. Cells from frame 0: to the last frame and back at 300 and 40 ms after each frame is shown (F300, F40);
six legs of 12 and of 20 at 40 ms (L12, L20); to 24, 3 s stopped, back to 0 at 40 ms (STOP). A step's wait is input to
picture, the paint included (about 70 ms here). Worse: the median of a leg's summed waits or of the first picture over
the release's by more than the larger of 10 % (5 % for the first picture) and the A/A gap, and by more than 30 ms.

**Results** (*measured*, 10 rounds, 300 visits, none void or failed; medians, release / A/A / this build).

| series | cell | legs, ms each, release → this build | bytes MB, release → this build |
| --- | --- | --- | --- |
| G 1 | F300, F40 | every leg within 1 %; F40 4 056 → 4 020 and 3 911 → 3 878 | 23.91 → 23.91 |
| G 1 | L12 | five of six legs lower, 3–7 % (1 063 → 1 000, 1 059 → 982); one +2.5 % | 13.01 → 11.05 |
| G 1 | L20 | within the rule: −4 % to +8 % (the A/A arm −0 % to +8 %) | 16.86 → 14.94 |
| G 1 | STOP | back after the stop 2 149 → 1 971 (−8 %), forward 2 017 → 1 958 | 18.76 → 16.86 |
| G 8 | all but one leg | within the rule (−6 % to +10 %, the A/A arm −6 % to +6 %) | equal |
| G 8 | STOP, forward | **1 812 → 1 999 (+10.3 %, A/A +4.5 %): past the rule by 0.3 %** | 19.95 → 19.94 |

First picture within 2 % in every cell (1 151–1 194 ms). The step p90 is 27 ms at 300 ms a step and 95–112 ms at 40 ms in
every arm; at G 1 this build's is equal or lower in every cell.

**The one leg past the rule.** On that leg, 24 steps forward from frame 0 at G 8, both builds send the same 24 wants, frame
for frame (*derived*: `lab/window-share/same-wants.mjs` on both trees); F40's first 24 steps, the same path in the same
cells, went the other way (release 1 938, this build 1 850 ms, medians). Its visits spread 1 704–2 099 ms on the release and
1 821–2 129 on this build. That reads as run-to-run spread the A/A arm did not catch, but the rule was written to end
the row on it, and it does: the verdict is the owner's.

**Decided: a tie (2026-12-18 18:10 UTC, at the owner's word, re-read apart from the build).** The rule is not changed; this says
why the number is not the build's. *Derived, re-run in node 22:* on that leg the release `262f2969b` and this build send the
same 24 want lists, byte for byte, where at G 1 the lists differ from the second step. *Measured:* against the release and the
A/A arm together, the same code, this build is ×1.062 (permutation test, two-sided, p = 0.15); against the release alone ×1.103
(p = 0.016, uncorrected, one leg past the rule of 36 read); the same 24 steps inside F40 went the other way. A blind re-read
of the raw rows (`legs.py`, written apart from `summary.mjs`) matched every median within 1 ms and agreed. Same wants say
nothing of the cost of computing the order, which was not timed alone.

**Verdict, with its scope.** A tie or better on every leg the share changes (G 1: up to 8 % less wait on the legs back
over the frames kept behind and 10–15 % fewer bytes on legs and the stop); one leg past the rule where the two builds ask
the same frames. One tomosynthesis dataset (`dbts_b1`, 2560 × 3328, 50 frames, W = 15), one emulated link (LTE without its
blackouts), one 4-core cloud container without a GPU (software decode, SwiftShader paint), headless Chromium, no reader
data. Where the host saturates: the software paint, about 70 ms a step, is the floor of every wait at 40 ms a step, so
nothing under it is resolved; the link is not (the fill of the window takes about 1.8 s). Raw rows:
`lab/window-share/rows/share.jsonl`; summary `lab/window-share/summary.txt` (`summary.mjs`).
