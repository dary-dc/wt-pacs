# What a view asks for: a model of the reader, and one rule

**Question:** What should a view ask for, in what order, while a reader scrolls, plays or jumps, under a memory bound
and a link bound, as one rule?

*Written 2026-11-22 (ASK-MODEL). **Theory and sources; nothing built, run or timed.** It reads the client at
`origin/claude/unified` `4a2b4277f`. Each number is labelled **(S)** a source quoted in §11, **(M)** measured in this
repository and cited, **(D)** arithmetic on (S) or (M) numbers, **(T)** this file's model, or **(A)** assumed. The
earlier proposal is [`what-a-view-asks-for.md`](what-a-view-asks-for.md) (2026-11-02); §8 says where this file keeps
it and where it differs. The design it would change is [`../design.md`](../design.md) §Open, *What a view asks for*.
§12 (2026-12-02) is the rule's first build design, window v0.*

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
  low-resolution preview" (§10).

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
* **S8** The same volume as S1, §4.16.4.2.2.6.5 *Scrolling* (lines 6790–6817), under §4.16.4.2.2.6 *Display of Images
  for Basic Image Review*, and Table 4.16.4.1.3.3.1.2-1 *SOP Classes for Basic Image Review Profile* (it lists "Ultrasound
  Multi-frame Image Storage", 1.2.840.10008.5.1.4.1.1.3.1); fetched 2026-12-03 by WINDOW-V1-PATH, the same sha256 as S1.
  A basic review profile, like S2.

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
RELEASE-ASKS-FIRST becomes due (WINDOW-V0-SWAP reads this). ~~Beyond the prediction: where the series is already held,
reading a frame back from the cache was no faster than asking the link for it, on both series, so the keep part's
latency gain is confined to frames it holds that the link would have had to carry *while busy*.~~ **Corrected
2026-12-03** (WINDOW-V1-KEPT-READ, measured, `claude/work-ledger:docs/queue/WINDOW-V1-KEPT-READ/answer.md`): on
`dbts_c1` the frame was read from the cache in 9 ms and the jump was slower because the whole window was handed to the
three decoders at once (the jumped group decoded at 103 ms a frame against 51); on `dbts_b1` the keep part never held
frame 49 (it stopped near frame 39, its G read off decoder-paced arrivals), so ×1.06 compared two wire paths and LOSS's
×1.41 was J1's mechanism. The cache read is not the cost; the decode order is (§13).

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

## 13 · Window v1: a proposal for the owner's discussion (WINDOW-V1-DESIGN, 2026-12-03)

*Written 2026-12-03 by row WINDOW-V1-DESIGN (`claude/work-ledger:docs/queue-2026-11-30.md`), a session that wrote none
of §1–§12 nor the rows it reads. **Theory only: nothing built, run or timed; no fixture opened.** Labels as §1: (S)
source, (M) measured here before and cited, (D) derived, (T) this section's model, (A) assumed. Code read at
`claude/eval-release` `759e4a11a`. Inputs: §12; the four rows of 2026-12-03 on `claude/work-ledger`, `docs/queue/`
WINDOW-V1-COMMIT, -GROUPS, -KEPT-READ and -READER (each `answer.md`); the phone's G-scroll cell as SCROLL-BACKLOG's
brief reads it (`claude/device-round-3` `090cbdd90`, one phone, home Wi-Fi, `dbts_b1`, 12 pairs a cell);
CACHE-INV-QUOTA's result; [`../../WIRE.md`](../../WIRE.md) §An ask during a fill. Each owner's choice is marked
**owner** and is not assumed.*

### 13.1 · The target on one screen

```
 the reader ──► show(i) ──► controller: one ladder, the reader's frame on top (rule 1)
                                 │
   rank 0  the exact frame asked (its own session: no stream rank)    ── on request (O3)
   rank 1  the frame under the reader, and the jump's                 ── an ask: never ends a run (rule 2)
   rank 2  the decode part: W frames, ahead first when moving, a tail behind (rule 4)
   rank 3  the keep part: coded bytes only, to G·T, T ≈ 30 s           (rule 5)
                                 │
            the wire, a stream a frame, ranked 1 > 2 > 3 ──► downloader ──► cache (every coded frame, no eviction)
                                                                    │
            decoders: the reader's frame alone first, then the order; never more queued than they finish
                      before it is needed (rule 4)  ──► store (256 MiB) ──► paint, under its own number (rule 6)
            scrolling: the reader held at the display's pace, no slice skipped (S1, S8; O1 (d) recommended)

 frame:  0 ............ [tail][c][==== ahead ====][ - - - - keep: coded, not decoded - - - - ] ......... n-1
                         └──────── W decoded ────────┘└──────────── ≤ G·T bytes ──────────────┘
```

| rule | what it says | where it stands |
| --- | --- | --- |
| **1. One ladder** (earliest design, idea 8) | exact frame asked > the reader's frame and a jump's > the decode part > the keep part; ranks 1–3 on the wire as stream ranks of one session, so nothing of a lower rank written to the transport stands in front of a higher one; rank 0 is its own session, so it shares the link with the others (bound: Q plus a share of the link, T) | in part: the exact frame has its own connection (`exactClient`); the shared stream knows two ranks, the want's first `askDepth` = 4 frames *ask*, the rest *fill* (`downloader.js` `serveWant`); a stream a frame with asks first is built and **out of the release** (PR 473, its rule failed); the third tier (decode part above keep part) **not built**: a wire change |
| **2. An ask does not end a run** | the server serves the ask and resumes the run behind it, skipping frames already sent; the client re-asks nothing | **not built**: [`../../WIRE.md`](../../WIRE.md) §Proposed: one queue (row 249, the owner's idea); today an ask ends the run and the client re-asks the remainder (`refill: "head"`) |
| **3. DBT views in groups of one; clips in groups** (Amendment 6) | a DBT view frame decodes alone; ultrasound clips keep groups of 8 | built: the client serves G 1 as it serves the exact series; the ingest makes both (`scripts/demo-series.sh`); **G 1 is not the demo's DBT view**: **owner** (O2) |
| **4. Decoding follows the reader** (idea 6, KEPT-READ, SCROLL-BACKLOG) | the reader's frame (its group at G > 1) is decoded alone first; no more frames are handed to the decoders than they finish before each is needed; a queued frame the want no longer holds leaves the queue, its coded bytes stay in the cache. Scrolling a DBT view, the want drops no slice on the path: the reader is held at the display's pace (S1, §3.4; O1 (d)), so only a jump, or a scroll under O1 (a)–(c), drops queued frames. The decode part keeps a tail of ⌈0.3·W⌉ behind a moving reader (step 5) | the queue half **in review** (SCROLL-BACKLOG, `claude/scroll-backlog`, not merged); the reader's frame first is a lab lever (H, `?headfirst=1`, `stamps.patch`), **not built** |
| **5. The keep part is bounded by bytes, T ≈ 30 s** | coded bytes only, up to G·T, G measured on the wire's bytes, not on arrivals the decoders pace; T a reader's time on a volume | **built and off** (`?window=v0`, keep-ahead): T is 10 s and G is read off arrivals, so it stops ~30 frames short on `dbts_b1` over LTE (KEPT-READ, M) |
| **6. A missing frame is never shown under another's number** (idea 1) | while the reader's frame is not here, the last frame painted stays, and every label on screen names the frame painted | **not met today** (read in code, not seen in a browser): the canvas keeps the last painted frame and its mark, while the status line's `frame k of n` is the frame last asked (`viewer.js` `status()`, `view.current`); **owner** (O1) |

### 13.2 · The states, and what each rule does in each

A state is read from the steps alone, as today: *moving* when two steps agree (`controller.js` `#toward`), *resting*
after no step for 200 ms (A, the earliest design's value), *outrun* when the reader's frame is not held at its step,
*turning* the first two steps after a change of sign, a *jump* any step over more than one frame, *opening* until the
decode part is held.

| state | 1 ladder | 2 runs | 3 groups | 4 decode | 5 keep part | 6 what is shown |
| --- | --- | --- | --- | --- | --- | --- |
| **opening** | the first frame is the opening ask | the opening run is the decode part | first picture one frame at G 1 | the want's order | starts when the decode part has arrived (§12.1 rule 3) | nothing until the first frame |
| **moving** | the reader's frame, then ahead, then the tail | each want's new frames join the run behind | one decode a step at G 1 | ahead first; nothing queued past the decoders' reach | runs ahead at rank 3 | the reader's frame |
| **outrun** (the reader faster than link or decoders) | the frame under the reader asked at rank 1 above the runs | the run is not ended; under (a)–(c), frames passed on the wire land in the cache (under (d) none is passed) | — | scrolling DBT under O1 (d): nothing is passed, the reader's position goes no further than the slice after the one painted; under (a)–(c), frames passed leave the decode queue undecoded (bytes kept) | unchanged | (d): every slice in order, at the display's pace; (a): the last painted frame, labelled as itself, passed frames not painted late |
| **turning** | the tail is now ahead | — | at G 8 a turn's frame needs its group's chain (~1.1 s on one phone, §12.4, D); at G 1 one decode | the tail is already decoded: the first steps cost no decode | the keep part's direction flips after two steps (today's rule) | the reader's frame |
| **resting** | nearest first both sides, the reader's frame on top | — | — | — | runs | the reader's frame; the exact frame on request (O3) |
| **jump** (a guard, READER) | the jump's frame at rank 1 above the decode and keep runs | the run resumes behind it, not re-asked | one frame's bytes and one decode at G 1 | the jumped frame decodes alone first | the window is rebuilt around the reader; the skipped path is not fetched (idea 5) | the last painted frame, labelled, until the jump's |

Not every cell follows from rules 1–6. Today's behaviour, kept and no rule of v1: *turning*'s flip after two steps
(`controller.js` `#toward`) and *resting*'s nearest first both sides (`wantFrom`). Idea 5, adopted as the state and not a
rule: *jump*'s skipped path not fetched. An owner's choice: *outrun*'s painting (O1). The tail is rule 4's; the rest
follows from rules 1–6 and the state's definition. Cine is *moving* at a fixed pace on
the view worker's clock and needs nothing more.

### 13.3 · The quantities and what fixes each

| quantity | value | fixed by |
| --- | --- | --- |
| **W**, frames decoded | 256 MiB ÷ a decoded frame (`memoryWindow`): `dbts_b1` 15 at G 1 (16 at G 8, the two-group floor), `dbts_c1` 54 of 69; `dbts_a1` and clips hold the series | the device's memory, the owner's line (Amendment 2, Q5) |
| **tail**, frames of W behind a moving reader | ⌈0.3·W⌉, at least one group: 5 of `dbts_b1`'s 15 | **A**, the earliest sketch's 70/30. The reason for a tail at G 1 is latency, not rate: a turn's first frame, if not decoded, waits one decode, 133–135 ms on the one phone (READER §3's d, M), above the 100 ms line; held decoded it waits none. Today's default window holds exactly 7 of W 15 behind (centred, step 5; corrected in place by WINDOW-V1-PATH, §13.12 N1); judged by READER's R2 turn legs |
| **T**, the keep part's horizon | ~30 s | a reader's time on a DBT volume, 24–44 s (S-T), ~33 s a view of a 66 s two-view case (S-C) (READER §5, D); for DBT any T that fills is free, since every slice is shown on a read-through |
| **G**, goodput | a run's wire bytes over its first byte to its last, the latest run | the link; measured on bytes the transport delivers, not on arrivals that wait for a decoder slot (KEPT-READ §4.2) |
| **the commit bound**, what stands before an ask | after rules 1 and 2: one RTT plus Q, the link's own queue: ~0 on LTE and LOSS, up to 0.36 s DEEP103 and 0.8 s DEEP18 (COMMIT §2, T); plus the asked frame's own bytes (one frame at G 1, 0.47 MB) | the transport (rank, ranks 1–3 only; the exact frame's own session is bounded by Q plus its share of the link, T) and the link (Q); today on the shared stream: min(6 MiB, quinn's 10 MB, the run's remainder), seconds on LOSS (COMMIT §3, M fitted) |
| **decode reach**, frames queued for the decoders | at most what they finish before the reader passes it: today `decoders` × `perDecoder` = 3 × 2 outstanding | the device's decode rate against the reader's pace |
| **rest**, time still before *resting* | 200 ms | **A** (the earliest design); only O3 would use it |

### 13.4 · The changes, smallest first, each able to ship alone

| step | change | where | predicted, on READER's cells | removes |
| --- | --- | --- | --- | --- |
| 1 | the status line names the frame painted, beside the reader's position (rule 6) | client, the page | no time changes; a correctness fix | — |
| 2 | DBT views coded at G 1 (rule 3) | ingest setting only (`--lossy 8 1`), no code | +1.2 % bytes on `dbts_b1` (M, GROUPS); J3 −4 chained decodes, a phone's turn ~1.1 → ~0.13 s, backward waits spread a frame at a time (D/T, GROUPS §4) | at G 1 nothing in code, while clips use groups |
| 3 | the decode queue follows the want (rule 4, first half) | `downloader.js` | the phone's 25-a-second scroll: the last step's picture within about one decode, not 0.4–0.9 s after the stop (T; SCROLL-BACKLOG times it); under O1 (d) it acts on jumps only, since a held reader drops nothing | the backlog |
| 3b | scrolling, the reader held at the display's pace (O1 (d), S1; a clip too if O1's clip half is taken, S8); a thumb drag read as a scroll has each value change turned into single steps, read as a jump it is not (§13.14 M2; today a change of more than one slice an event is a jump, §13.2) | client, the page, `slider.js` and `controller.js` | the painted share 1 by construction; the label and the picture never part; the gesture moves at most the display's pace: ~21 slices a second on the phone from the cache (D, its decode rate), and on a first pass from the wire as fast as the link brings frames (the phone's first pass painted 6 frames where the hand asked 25, M, G-scroll cell as SCROLL-BACKLOG's brief reads it) | the backlog, on a scroll |
| 4 | the reader's frame decoded alone first (rule 4, second half) | `downloader.js` `pump` | J2 on `dbts_c1`, H against today's two arms (M, lab lever H, one host): ×0.67 of P, today from the wire (170 ÷ 254 ms), ×0.45 of V, today from the cache (170 ÷ 376 ms, D); the window decoded ~66 ms later than without it (M) | — |
| 5 | a tail of ⌈0.3·W⌉ behind a moving reader | `controller.js` | against today's default (centred: at G 1 `wantFrom` alternates c, c + 1, c − 1, … and ignores the direction, so ⌊(W − 1) ÷ 2⌋ = 7 of W 15 behind and 7 ahead exactly; `nearestGroups` is its G > 1 branch): a re-split, behind 7 → 5, ahead 7 → 9 beside the reader's frame (corrected in place, §13.12 N1); R2's turn legs a tie (both keep the first steps after a turn decoded), R1 slightly earlier on a first pass (T). Against keep-ahead (v0, off: `windowOrder` puts the whole decode part ahead): a tail added, R2's first steps after a turn ~one decode earlier each, 133–135 ms on the phone (T) | — |
| 6 | keep-ahead's G on wire bytes, T 30 s (rule 5) | `downloader.js`, still behind `?window=v0` | the keep part reaches `dbts_b1`'s view end on links above ~6 Mbit/s, its exact series above ~29 (D, READER §5) | — |
| 7 | an ask does not end a run (rule 2) | server planner, client | the re-ask gap gone; the fill after a jump no longer pays the duplicates COMMIT §4 fits (+0.4 s DEEP18, T) | `refill: "head"`, `asksInFlight`, the hold-and-release (WIRE.md §Proposed) |
| 8 | a stream a frame ranked 1 > 2 > 3 (rule 1; rank 0 stays its own session) | wire: the server must know a keep run from a decode run | J1 with keep-ahead on LTE and LOSS within tolerance of today (T, COMMIT §6: −1.46 s and −5.5 s of §12.14's cost); deep FIFOs keep Q | §12.1 rule 2's one group a run (the bound becomes Q) |
| 9 | keep-ahead the default, if READER's rule passes | client | — | fill mode, `?fill=0`, `wantFrom`'s fill branch (§12.2) |

Step 8 needs step 7: asks first alone (PR 473) re-asks what it overtakes (COMMIT §4). Steps 1–6 change no wire.
**Steps 7 and 8 are structural** (`CLAUDE.md`: propose before implementing): **owner** (O4).

**What no window can do** (D). A first pass of `dbts_b1`'s 23.2 MB view at 9.4 slices a second lasts 5.3 s, so it
needs ~35 Mbit/s of goodput from an empty start, ~24 Mbit/s once the opening window's 16 frames are held. Below that
the first pass waits whatever the order (READER §3: 0.4 s on LTE at 22 Mbit/s, 1.0 s on LOSS at 20, D). Only bytes
carried before the pass (a rest at the open while rule 5 runs) or fewer bytes (FIT, a coarser view) shorten it.
So v1's gains are on turns, bursts, jumps and decode-bound devices, not on a first pass over a slow link.

### 13.5 · Judged by READER's cells and rule, as written

The cells R1–R5 (goals, weights 3, 3, 2, 1, 1), the guards C (cine), O (the open), J (§12.6's J1) and B (bytes after
30 s), and the rule (no guard regresses; the weighted wait ratio below 1 by more than the A/A spread; the gate) are
WINDOW-V1-READER's (`answer.md` §4), taken unchanged. Two additions, as measures reported beside the waits, not in the
rule (idea 7): **the painted share**, slices passed that were painted before the reader left them (1 by construction under O1 (d),
which IHE's "The Image Display shall not skip slices during manual or automatic scrolling" asks for DBT, S1; below 1
under (a)–(c) wherever the decoders or the link cannot keep up); **bytes fetched and never shown**; and the **share of a scroll's time on a black or an old picture** (idea 15). Under (d) a
scroll's wait moves into the gesture: the hand asks more slices than are shown, so the gesture-to-paint stays short and
the distance covered falls; READER's waits then read as the display's pace against the hand's. Predictions for the whole of v1 against today (T,
from the rows above):

* on the cloud relay (decode-bound only on CLEAN): R1, R4 a tie (the link's deficit, §13.4); R2 a tie (today's later
  legs already decode-bound, READER); R3 earlier where the dwell refills the decode part; R5 a tie; J a tie within its tolerance
  (COMMIT §6: with the rank, keep-ahead's J1 cost vanishes, V ÷ P within the tolerance; J1 is taken after the window
  filled, when today sends nothing, so asks first's measured gains, jumps during a fill, do not apply); O a tie; B up
  to G·T more for a reader who leaves, as designed: **B's tolerance is written here as G·T bytes over today's** (READER:
  "the cost cap T stands for"); without it v1 fails READER's rule (1) by construction, whatever the goals show. So rule 2 of READER's rule
  may **not** pass on the relay alone: its goals are link-bound there.
* on a phone (decode-bound, ~21 view frames a second): R5 and R3 from the cache earlier by the backlog (steps 3b, 4; step 3 under O1 (a)–(c); corrected in place, §13.12 N2); R2's
  turns earlier at G 8 by the chain (step 2 or 5). The decode-bound cells are the ones v1 moves; a slowed decoder in
  the headless rig (SCROLL-BACKLOG's lever) or the phone must be in the cells, or the rule judges the link alone.

### 13.6 · The project's earlier ideas, each placed

| idea | verdict | why, or what would decide |
| --- | --- | --- |
| 1. what is shown while a frame is not here | **adopted** as rule 6; the option is **owner** (O1) | today mislabels on the status line (§13.1) |
| 2. a decoded tail behind the reader, 70/30 | **adopted**, ⌈0.3·W⌉ (step 5) | today's centred default already keeps exactly 7 of W 15 behind; only keep-ahead (v0) has none, and there a turn's first frame waits a decode (or a chain at G 8). The share is A, R2 decides it |
| 3. drilling and scanning as two states | **refused** | no rule here reads the pace: rule 4 reads the decoders' reach, the ladder the distance; *moving* and *resting* already split the two. Reopened if a cell shows a rule that must differ by regime (R3 against R1) |
| 4. after a rest the reader's frame rises above everything | **adopted**, already true (rule 1); the exact frame unasked is **owner** (O3) | its cost: 2.1 MB and one HTJ2K decode a rest for `dbts_b1` (M, FIXTURES.md), at 22 Mbit/s 0.78 s of the whole link (D); its own session shares the link with a sending keep run, so up to about twice that (T, equal shares) |
| 5. after a jump the window refills around the reader, the skipped path not | **adopted**, as the jump state | gaps met later fill by the ordinary nearest-first order: from the cache at the decoders' pace if kept, else at the link's |
| 6. back-pressure from the decoders | **adopted**, rule 4 | measured: the phone's freeze (SCROLL-BACKLOG's brief) and the cache's flood (KEPT-READ) |
| 7. measures beside waits | **adopted**, §13.5 | the painted share guards rule 4's skips; the gesture-to-paint is READER's wait |
| 8. one ladder of priorities | **adopted**, rule 1 | the exact neighbours of a frame being read (the fourth rank) **left open**: they exist only if O3 is yes |
| 9. leaving a frame whose exact version is arriving: stop the rest | **refused for v1** | our exact frame is one codestream checked whole by its digest, so a kept part is worth nothing to the client; stopping saves only what the server has not yet written of 2.1 MB, once per abandoned request, rare while the exact frame is on request. Reopened with O3 = yes, where every rest would fetch one |
| 10. what is kept for how long | **left open**, as today: no eviction (Amendment 1) | CACHE-INV-QUOTA: the store is keyed by the server's address and one series replaces another there; before a host serves many series from one address, key by series, evict the least recently opened on a refused write, and the owner's `persist()` (next week). **Checked (read, not run)**: several series of one host do not share a cache directory: `scripts/series-root.sh` writes each id's `wt_url` as `$WT_URL/id/<the id in hex>`, and the cache's key is that URL (`viewer.js` `cacheOf`) |
| 11. a sparser path when the hand is fast (every second or fourth frame, keyframes only), the gaps filled on slowing (the earlier notes, WINDOW-V1-PATH) | **refused**, kept refused by WINDOW-V1-FAST: O1 (e), the same skip with no gap filled, is weighed in §13.7 and not recommended | on DBT it is a skip during a scroll, which S1 forbids (§3.4: the stride ADR's argument does not survive it); on a clip under O1 (d) likewise, and under (a) it saves nothing once the clip is held whole: its gain would be the opening's, about a tenth of a second on the liver cines (D). Reopened by a clip longer than the memory window or a link where its opening takes seconds |
| 12. a second coding of the view made only for scrolling, every frame alone, beside the one in groups (the same) | **refused** | on DBT, O2's G 1 is that coding at +1.2 % bytes (M, GROUPS) with nothing beside it; on clips it would add ×1.96–2.10 of the clip at Q 8 (M, GROUPS: 0.3 MB becomes 0.9–1.1 MB on disk, D), a second series directory per view from the ingest (`scripts/demo-series.sh`), and buy nothing once the clip is held whole, since scrolling it then decodes nothing. Reopened by the same clip as idea 11, where a turn would wait a group's chain |
| 13. work stopped only for frames behind what the device already keeps, never on a change of direction (the same) | **adopted**, as rule 4 and rule 2 | on the client it is in the release: a frame read from the cache leaves the decode queue once outside the decoders' take, its bytes kept (`downloader.js` `serveKept`, PR 478); a turn re-ranks, drops no byte. On the wire today a turn's frame not yet held becomes an ask that ends the run and the rest is re-asked (`refill: "head"`): rule 2, behind O4, is what removes that stop |
| 14. a frame sent at most once a session, kept by the server (the same; read as the server remembering what it sent) | **adopted as rule 2's consequence; a session-wide record on the server refused** | the client never asks for a frame its cache holds (every coded frame, no eviction, Amendment 1), so the duplicates left are those of a run an ask ends and re-asks (COMMIT §4), which rule 2 removes by resuming behind the ask and skipping what was sent. A record across the whole session would add only frames the cache refused to keep: reopened if the browser's quota refuses writes (CACHE-INV-QUOTA) |
| 15. one more measure: the share of a scroll spent on a black or an old picture (the same) | **adopted**, beside the painted share in §13.5, not in the rule | the painted share counts slices, so one long stall counts once; this counts time: from the steps' times beside the `shown` events (an old picture: the reader's frame not yet painted; black: before the first frame, or a withheld one). Under O1 (d) it is the share of the gesture spent waiting for the next slice; under (a)–(c) it also catches a picture left behind. Not built: the steps' times are not logged today |

### 13.7 · The owner's choices

* **O1, a missing frame, and a scroll faster than the display.** (a) keep the last painted frame, every label naming it,
  the slider showing the reader, and passed frames not painted late (the current frame only, today's controller);
  (b) the nearest held frame to the reader, labelled as itself; (c) nothing; (d) **S1's own option**: "if the Image
  Display is unable to keep up with the user’s requested frame rate, then the display will show all slices rather than
  scrolling faster" (§3.4): input taken at the rate frames are painted, so the reader passes no slice unpainted and the
  label and the picture never part (rule 6 by construction). Costs: (a)–(c) keep the gesture-to-paint short and the
  distance the hand asks, and paint fewer than every slice passed (the painted share below 1 on R3 and R5 wherever the
  decoders or the link cannot keep up); (d) paints every slice and covers less distance than the hand asked: ~21
  slices a second on the phone from the cache (D) and as fast as the link brings frames on a first pass, against 25
  asked. **(a)–(c) do not meet S1 for DBT**, and §3.4 and §4 stand: §3.4 rules the current frame only "not admissible
  for DBT" on S1's words, and nothing found here since contradicts it. A jump is not a scroll (§3.4: S1 binds "manual
  or automatic scrolling"), so after a jump (a) applies; whether dragging the slider's thumb is a scroll or a jump is
  the owner's reading (§9). **Recommended: (d) for every scroll, DBT views and ultrasound clips alike (step 3b), (a) for a
  jump**; step 1 fixes today's label under every option. (e), two speeds, is weighed below and not recommended. *Changed in place by WINDOW-V1-PATH (2026-12-03): the clip half
  was (a), "which S1 does not bind"; why, and the other side, below.*

  **O1 on an ultrasound clip whose frames all fit in memory** (W ≥ n). The project's earlier design notes (July and
  August 2026; the WINDOW-V1-PATH brief records their rule, the notes are not in this repository) make the path rule
  every stored series', clips too. Theory, code read at `claude/eval-release` `c5b811b9b`; nothing run.

  * *Where (a) and (d) differ at all*: only where a step comes before the last step's frame is on screen. A clip held
    decoded paints a step from the store with no fetch and no decode, so that happens in two places. **(1) While it
    opens**: under (a) the reader goes on and the frames passed are never painted; under (d) the reader stops one past
    the frame painted. The three liver cines open on 0.3 MB at G 8 (M, GROUPS): about 0.12 s of a 20 Mbit/s link plus a
    round trip (D); their decode on a phone is not measured, and no breast clip stored without loss exists to size.
    **(2) A hand faster than the paints**: each wheel notch or key is one step (`viewer.js`), and `repaint` keeps one
    paint in flight and one waiting, always of the latest step (`controller.js`), so under (a) steps faster than the
    display's refresh, or than a busy painter, pass unpainted. Key repeat, about 30 a second (A), stays under a 60 Hz
    display; a free-spinning wheel or a trackpad may not. **Not checked**: whether the browser merges wheel events to
    one a displayed frame; if so, each merged event is still one step (the handler reads only the sign of `deltaY`), the
    wheel cannot outrun the display and the two options coincide for it. **Nowhere else**: nothing is evicted (W ≥ n),
    cine keeps its own clock (`clock.js`, a late tick skipping frames by design), and a jump is (a) under both.
  * *What each costs there.* (d): the hand covers less distance than it asked; at 60 Hz (A) a 28-frame clip takes at
    least 0.47 s end to end (D). Its visible case is the phone, whose only manual input is the slider: if a thumb drag is
    a scroll (§9, the owner's reading) and step 3b turns it into single steps (§13.14 M2), the picture trails the thumb by
    up to that; read as a jump, as today's `oninput` acts on a change of more than one slice, it does not trail. (a): the frames passed are never
    shown; above the refresh each would have stood under 17 ms (D, 60 Hz), and during the opening the reader lands where
    the hand stopped once it decodes, and can go back over a clip that is then held whole.
  * *What the sources say, and do not.* S1 is the tomosynthesis profile's and says nothing of ultrasound. The same
    volume's Basic Image Review profile lists "Ultrasound Multi-frame Image Storage" among its SOP classes and, for
    scrolling "between frames when multiple frames are present in a single image", asks for "acceleration of the rate
    of scrolling by a keyboard modifier or detection of the rate of mouse movement" and states "Unaccelerated scrolling
    shall not skip frames." (S8). It is a basic review profile, not a diagnostic display's, and it does not say what a
    display that cannot keep up does: S1's note is DBT's alone. This viewer has no acceleration, one frame a step, so
    it scrolls unaccelerated: (d) meets S8's last sentence by construction, (a) only while the paints keep up; neither meets
    S8 whole, whose list "shall include" the acceleration this viewer lacks and "a Scroll tool that selects scrolling by mouse
    movement with the left (or only) mouse button held down", which this viewer's primary drag gives to window and level
    (§13.14 M1). (e) below meets no more of it: it raises no gain (§13.16 B1). *Changed in place by WINDOW-V1-FAST-FIX
    (2026-12-03): the pointer read "(§13.14 M1; (e) below)" as if (e) supplied the acceleration.* Nothing read here says
    how readers move through an ultrasound clip by hand (READER; [`how-viewers-and-readers-ask.md`](how-viewers-and-readers-ask.md):
    no non-cardiac rate).
  * *Code and states.* One rule for both removes the test that would tell them apart: the controller reads no series
    kind today, and the split would add one (the modality, or the clip's frame time) to step 3b, with its tests. It
    removes no state: a jump keeps (a)'s path under both, and step 1's label fix is needed for the jump either way.
  * *The other side.* (a) for clips keeps the hand's whole distance on the phone's slider and during the opening; S8
    lets an accelerated scroll skip (D: read from the contrast with its last sentence, not S8's words); and a clip's main review is cine (S2: "typically used as the primary means of
    displaying FrameSets that were acquired with a dimension of time in the first place"), so the manual scroll is the
    lesser path whichever rule it follows. Either way the difference lasts under half a second on these clips (D). A
    clip longer than the memory window (W < n) is DBT's case, and (d) is the rule there on the same reasoning.
  **O1 (e), two speeds** (WINDOW-V1-FAST, 2026-12-03, on the owner's point: past some speed of the hand nobody sees
  every slice, so holding the reader there makes little sense). Every slice shown, as (d), while the hand moves under a
  speed V; above V the gesture moves the reader through the stack and slices may pass unpainted, as (a). Theory, code
  read at `claude/eval-release` `c5b811b9b`, S1 and S8 fetched again (the same sha256); nothing run.

  * *What tells the two apart.* By input alone (a wheel notch or a key a scroll, a slider drag a jump), the phone has no
    scroll: its only manual input is the slider, since a drag on the canvas moves window and level (`viewer.js`); and a
    desktop wheel spun hard is still held. So by speed: steps a second over the last few steps, a clock the controller
    does not keep today (it reads a step's sign only). V's candidates:
    * *the device's paint rate* (~21 view slices a second on the phone from the cache, D): (e) is then (a) exactly where
      the device cannot keep up, the case S1's note answers the other way. Refused.
    * *the display's refresh* (60 Hz, A; readable from the page's animation frames, not read today): past it a slice
      would stand under one refresh, 17 ms (D). The phone paints below it, so a hand between ~21 and 60 is still held:
      (e) differs from (d) only for a wheel spun or a trackpad flicked past 60 steps a second, and not even there if the
      browser merges wheel events to one a displayed frame (not checked here).
    * *the fastest reading paces measured*: "The scrolling speed of the naïve observers and the radiologists at the
      moment the signal was detected was measured at 25-30 fps." (S4, lung CT, six observers); DBT cine read at "three
      different frame rates (9, 14 and 25 fps)", and "Cine loops at slow frame rates were ruled out as inefficient."
      (S-T, `claude/work-ledger:docs/queue/WINDOW-V1-READER/answer.md` §2); S1's note: "a maximum scrolling rate of at least 25 frames per
      second for an entire 5 MP display is desirable". These are paces readers read and detect at, not paces past which
      they cannot see, and S1 gives speed as the reason to scroll fast: "to take advantage of the human visual system's
      sensitivity to motion in order to detect subtle abnormalities". **No source read here gives a speed past which a
      slice is unseen: any V is A.** The lowest the sources leave room for is about 30 a second; key repeat, about 30 a
      second (A), would sit on it.

    Slices pass only where the hand outruns both V and the device's paints (`repaint` paints every step it is not
    behind), so V ≥ 30 skips nothing on a device that paints faster than the hand (a desktop from the cache, not
    measured) and, on the phone, holds a hand between ~21 and 30 as (d) does.
  * *The sources, each for its own profile.* S1 (DBT), verbatim: "The Image Display shall not skip slices during manual
    or automatic scrolling." "Note: I.e., if the Image Display is unable to keep up with the user’s requested frame rate,
    then the display will show all slices rather than scrolling faster." Nothing in S1's profile allows acceleration:
    the volume's only "acceleration of the rate of scrolling" is S8's, and the basic review profile leaves mammography to
    its own: "There is no explicit requirement to provide full support for other DICOM SOP Classes, since at this time
    these are either thought to be beyond the capability of basic image review (e.g., the Enhanced family of objects),
    or are specifically addressed by other profiles (e.g., mammography)" (§4.16.4.1.3.3.1.2, below S8's table).
    **(e) on a DBT view departs from S1: a fast manual scroll that passes slices is what S1 forbids, whatever V is.**
    S8 (an ultrasound clip): the support "shall include" "acceleration of the rate of scrolling by a keyboard modifier or
    detection of the rate of mouse movement", and "Unaccelerated scrolling shall not skip frames." S8's acceleration is a gain: the
    rate is detected so that a fast hand moves more frames than the same hand slow (D, from "acceleration of the rate of
    scrolling"). (e) raises no gain: past V the reader moves one frame a step at the hand's own rate, and only the hold is
    dropped. On a device that keeps up (e) is (d) exactly; on one that does not it is (a), an unaccelerated scroll that
    passes frames, which S8's last sentence forbids. **So past V on the phone (e) departs from S8's last sentence for a
    clip as it departs from S1 for DBT, and meets no item of S8 that (d) misses.** No option here meets S8 whole: its list
    also "shall include" "a Scroll tool that selects scrolling by mouse movement with the left (or only) mouse button held
    down", and this viewer's primary drag moves window and level (`viewer.js`). That an accelerated scroll may skip is
    read from the contrast (D). *Changed in place by WINDOW-V1-FAST-FIX (2026-12-03, §13.16 B1): this read "(e) read from
    the hand's speed is S8's 'detection of the rate of mouse movement', so for a clip it meets S8 whole where (d) meets
    only its last sentence".* The release claims no IHE
    profile (no claim found in `docs/`).
  * *Past V.* Fetched: the frame under the reader at rank 1, as a jump's (rule 1); the path between not asked (idea 5);
    the keep part goes on at rank 3, so a passed frame may still land in the cache. Decoded: only the frame under the
    reader, when a decoder is free; queued frames the reader passed leave the queue, bytes kept (rule 4, step 3, which
    under (d) acts on jumps only and under (e) on fast scrolls too). Painted: the last frame painted, until the reader's
    is ready (`repaint`: one paint in flight, one waiting, of the latest step). The label: the frame painted (rule 6,
    step 1) and a mark that slices are being passed unshown, "passing" beside the number (T: no source asks for it; it
    tells a reader who expects S1's display that this one skips).
  * *On slowing down.* Under V the rule is (d) again from the reader's frame, so every later slice is shown and no hole
    opens ahead: the stride ADR's gap ("Stride chosen for fast motion leaves holes in exactly the region a decelerating
    reader begins to examine", `docs/adr/stride-is-bandwidth-conservation.md`, *Deceleration is a real gap*) does not
    open where the reader goes next. Two things remain. The slices passed in the fast leg stay unshown until the reader
    goes back over them, then shown as (d); a reader who slowed because something caught the eye has overshot it by the
    last fast steps. And a speed read over a window still reads fast for the first steps after slowing: about the window
    × V slices pass in the slowdown, ~5 at 0.15 s × 30 (T, A for the window). Read from the last step's interval alone,
    that falls to one step, but the mode then flips on every uneven wheel notch; a hysteresis (V up, a lower V down) is a
    second constant. Either way the constants are A.
  * *Its cost against (d).* (e) adds the steps' clock, V and its window (both A), the mode, the label's mark, and tests
    on both sides and across the switch; §13.5's painted share falls below 1 above V by design. (d)'s cost to the reader
    who wants the far end: the stack ÷ the paint rate, `dbts_b1`'s 50 slices ÷ ~21 a second = 2.4 s on the phone from the
    cache (D), and on a first pass as fast as the link brings 23.2 MB: ~8.4 s at 22 Mbit/s (D). A jump already serves
    that reader: End or Home, or a tap on the slider's track, is a step over more than one frame (§13.2), which S1 does
    not bind: one frame's bytes (0.47 MB at G 1, ~0.17 s at 22 Mbit/s, D) and one decode (133–135 ms on the phone, M),
    about 0.3 s against 2.4 s.
  * *Where it lands: the phone's slider.* `sliceSlider`'s `oninput` shows the thumb's value, so a drag faster than one
    slice an event already moves as a jump (§13.14 M2): (e) by the step's size, not its time. Steps an event = the hand's
    speed ÷ the input's event rate (D; the slider's pixels a slice matter only on a slider shorter than the stack), and
    the range's `input` events come at most one a displayed frame (A: 60 a second, 120 on a 120 Hz phone; not checked in
    a browser), so V is that event rate, not the paint rate. *Changed in place by WINDOW-V1-FAST-FIX (2026-12-03, §13.16
    B2): this read "its V set by the input's event rate and the slider's pixels a slice (neither read: not checked)".* If the drag is read as a scroll and step 3b
    turns it into single steps, the picture trails a whole drag of `dbts_b1` by up to 2.4 s on the phone (D): the
    visible cost the owner's point names. So §9's open reading (a thumb drag: a scroll or a jump) is (e)'s question on
    the phone, and a fast drag read as a jump is (e) under another name, which S1 does not settle either way.

  **Recommended: no (e).** DBT: (d) for the wheel and the keys; the thumb as today, a drag of one slice an event a
  scroll (every slice), a faster one a jump, which adds no state and no constant and keeps step 3b's drag half unbuilt.
  *Its cost on the phone*: the split is at the input's event rate (A, ~60 a second, ~120 on a 120 Hz phone), not at the
  paint rate, so a drag between the phone's ~21 paints a second and that rate is held as (d) holds it: a 50-slice drag of
  `dbts_b1` at 40 slices a second takes the hand 1.25 s and the picture 2.4 s, ~1.1 s behind at its end (D, from the
  cache; more on a first pass). Only a hand above the event rate (the whole stack in under ~0.8 s at 60, ~0.4 s at 120)
  jumps, and near that rate a drag mixes one- and two-slice events and flips between held and jump event by event, the
  flipping counted above against (e)'s one-interval reading. The usual hand is far below the phone's ~21: "On average,
  scrolling speed was 6 (SD=2) slices per second." (S-W, chest CT, volumetric reading, READER §2), so (d) holds a reader
  only in the tail.
  A clip, if S8 whole is wanted: its keyboard-modifier form (a modifier held, several frames a step), which the reader
  chooses and needs no clock and no V; not for Friday. *The other side*: the owner's point holds where the device
  cannot keep up. On the phone a reader moving faster than ~21 slices a second waits under (d), and (e) keeps the hand's
  distance there and for a desktop wheel spun hard; and the reading of a fast thumb drag as a jump concedes the point
  for the one input the phone has, but only above the event rate: the band from ~21 to ~60 slices a second, where the
  point bites, still waits under this recommendation (up to ~1.1 s on `dbts_b1`, above). For a clip (e) is not S8's
  acceleration (B1 above). Against it: S1 forbids it for DBT in plain words, no source
  gives a speed past which slices go unseen, the fast paces measured are paces of detection, and a jump reaches the far
  end in about 0.3 s. **owner** (O1). *Changed in place by WINDOW-V1-FAST-FIX (2026-12-03, §13.16 B1 and B2): the other
  side read "for a clip it is S8's acceleration as written" and gave no band. The corrected costs do not move the
  recommendation: (e) would release the band only by dropping S1's hold for DBT, which the correction makes no cheaper.*
  *Since decided, Amendment 9 (the owner, 2026-12-03, `claude/work-ledger:docs/queue-2026-11-30.md`): "One scroll rule
  for every series." (O1: (d) for both) and "No fixed cap on the scroll's speed."; whether a thumb drag is a scroll or a jump (§9) is not among its decisions.*
* **O2, DBT views at G 1.** Decides: DEVICE-ROUND-RELEASE's jumps (Amendment 6), and its G-scroll cell timed again after
  step 3, since its G 1 freeze was the backlog, not G 1 (SCROLL-BACKLOG's reading). **Recommended: G 1** (+1.2 % bytes,
  M; system B's two volumes +6–7 %).
* **O3, the exact frame on a rest** (what was rule 7: after a rest the reader's frame is already on top by rule 1, so
  the only open part is this). On request (today), or fetched after a rest of 200 ms (A). It comes on its own session,
  outside the stream ranks, so it shares the link with a sending keep run: 2.1 MB a rest for `dbts_b1`, 0.78 s of a
  whole 22 Mbit/s link, up to about twice that beside a keep run (T). Decides: bytes and decodes a session against the
  time to lossless. **Recommended: on request for Friday**, the automatic one a switch to time
  (coordination §Resume 2026-12-03's open question, unchanged).
* **O4, the wire change** (steps 7 and 8). Decides: structural, so the owner's yes before any build. Its cost: a
  server planner that resumes a run behind an ask and tells a keep run from a decode run, and the client's re-ask path rewritten; the one measured try of a
  stream a frame (PR 473) failed its rule, and COMMIT's account of that failure (the duplicates, which step 7 removes)
  is a fit, not a run. **Recommended: yes, as the link work's first step**, 7 before 8, with keep-ahead's J1 retimed on
  READER's guard J; the recommendation rests on that fit.
* **O5, keep a slice before its first decode** (§12.12 R4, still open): keep a slice downloaded ahead in the cache
  before its first decode, checked at that decode, so nothing ahead is fetched twice? Refusing it costs what §12.1
  rule 4 does today: the keep part is decoded on arrival and its picture dropped, a decode spent on every frame kept
  ahead. **Recommended: yes.**

### 13.8 · What it removes, its cases, and what it does not design

**Removed once all steps land**: fill mode and `?fill=0`; the client's re-ask path (`refill: "head"`, `asksInFlight`,
the hold-and-release); §12.1 rule 2's one group a run. **Kept**: the group path (`wholeGroups`, `decoderFor`'s chain,
`nearestGroups`' two-group floor) while clips use groups (GROUPS §4).

**Ultrasound clips** (W ≥ n, groups of 8): the decode part is the series, the keep part empty, T unused; rules 1, 2
and 4 act on the opening and on a jump; cine plays at the file's rate once held. **A series that fits in memory**
(`dbts_a1`): the same, today's fill. **Not designed**: several series at once, a stride that grows with speed, a
multi-gigabyte series' preview of the whole. **The WebSocket client** (`?client=ws`, in the release, off): one
ordered byte stream, so rules 1 and 2 cannot act there; a send cap following cwnd (COMMIT's lever 2) is its only bound.

**Where it holds.** Theory over rows taken on `dbts_b1-q8-g8` and `dbts_c1-q8-g8-cut` (two DBT volumes, the largest
107 MB exact) on one 4-vCPU cloud container through the userspace relay, and one phone over home Wi-Fi (`dbts_b1`, 12
pairs a cell); bytes on fifteen DBT volumes and five ultrasound series (GROUPS); reading paces from published
studies, the DBT pace derived from two means (READER). No breast clip stored without loss, no real mobile link, no
Firefox or Safari timed. Every prediction above is T or D until a row measures it.

### 13.9 · In plain words, for the owner

The window is the part of the viewer that decides which slices to download and decode while you scroll. The four
studies of last night each found one thing wrong with it, and this proposal puts the fixes in one order.

First, a jump waits behind data the server already handed to the network: today up to 6 MiB, seconds on a lossy link.
The fix is one ladder of priorities (your exact slice, then the slice under you, then the slices around you, then the
download-ahead) carried on the wire, so nothing lower stands in front of something higher, and a request that no
longer stops the download, so nothing is sent twice. That is a change to the wire, so it is yours to approve first.

Second, the phone could not decode 25 slices a second, and frames it had already passed kept queueing, so the picture
froze and caught up late. The fix is to queue no more than the decoders can finish in time, your slice first. What
happens to the slices you scroll past faster than they can be shown is your choice (O1): the breast-imaging display
standard asks that none be skipped for tomosynthesis, and its own answer is that the scroll then goes only as fast as
the display (about 21 slices a second on that phone, from the cache). That is the recommendation for scrolling a
tomosynthesis view, and now for scrolling an ultrasound clip too: on a clip already in memory the two behaviours differ only
while it opens and when a hand moves faster than the screen refreshes, a fraction of a second either way, and one rule for
both keeps the viewer simpler; the general review profile in the same standard asks that an unaccelerated scroll skip no
frame of an ultrasound clip. The cost is on the phone's slider, where a fast drag would see the picture trail the thumb by
up to half a second, if you count a drag as a scroll. After a jump the viewer shows the slice you land on and skips the rest. Third, the
tomosynthesis view in groups of one slice costs about 1 % more data and makes every jump and turn one decode instead
of up to eight; clips keep their groups. Fourth, a small honest thing: when you scroll faster than slices arrive, the
screen keeps the last slice, but the status line already names the slice you asked for. It should name the one shown.

Two corrections since the review: today's window already keeps about seven slices behind you, so the tail of step 5
is a re-split, not a new protection; and a far jump after the window has filled is predicted a tie with today, not
faster, because today sends nothing at that moment.

What no window can do: on a first pass at a reader's speed over a 20 Mbit/s link, the data simply is not there yet;
only fewer bytes or bytes fetched before you start shorten that. So the gains are on turns, bursts, jumps and phones,
and the test must include a slow decoder, or it will only measure the link. Nothing here is built; the steps are small
and each can ship alone, smallest first.

### 13.10 · Review (WINDOW-V1-DESIGN-REVIEW, 2026-12-03)

*Blind: by a session that wrote none of §13, §1–§12 or the rows it reads. Read against this file's §3.4 and §4, §12,
the four WINDOW-V1 rows' `answer.md` and the code at `claude/eval-release` `759e4a11a`. Nothing run; every code claim
below is read, not seen in a browser. Fixtures as §13.8: no fixture opened here.*

**Verdict: two blockers** (B1, B2), the fix loop appended (WINDOW-V1-DESIGN-FIX and its -FIX-REVIEW). Neither touches the
release: nothing in §13 is built.

**B1. Rule 4 and O1's recommendation drop passed slices; this file has already ruled that out for DBT, and §13 says
neither.** §3.4 quotes S1 verbatim, "The Image Display shall not skip slices during manual or automatic scrolling", and
concludes that the policy "the cursor's frame only, drops the frames the cursor passed" is "not admissible for DBT";
§4's rule writes it as `show: the next frame on the path once held and painted; none passed over (S1)`. §13 adopts
that policy: rule 4 ("a queued frame the want no longer holds leaves the queue"), *outrun* ("frames passed leave the
decode queue undecoded", "passed frames not painted late") and O1's recommended "(a), the current frame only". §13.5
names the IHE line only as a measure, "the owner's to weigh". So either §3.4 and §4 are wrong for DBT and must be
corrected in place, with the reason (`CLAUDE.md` §Docs), or rule 4 and O1 are. And O1 is missing the option S1's own note
gives: "if the Image Display is unable to keep up with the user’s requested frame rate, then the display will show all
slices rather than scrolling faster" (§3.4, the reader held at the display's pace: input taken at the rate frames are
painted, so the label and the picture never part and rule 6 holds by construction). The fix: put that option in O1
beside (a)–(c) with what each costs (the painted share against the gesture-to-paint, R3 and R5), say plainly that (a)
does not meet S1 for DBT, and reconcile §3.4/§4 with rule 4 either way. The same question reaches SCROLL-BACKLOG (rule
4's first half, in review), whose reviewer should weigh it; it does not block that row here.

**B2. Three predictions are written against the wrong baseline, and they are the ones a run would refute.**

* *Step 5, the tail.* §13.3/§13.4 and idea 2 say a turn "costs a decode … without it". Today's default window is
  centred, not tail-less: `nearestGroups` (`client/view/controller.js`, `wantFrom`) ranks groups by distance with one
  group's bonus toward the reader, so a moving reader at W 15, G 1 holds about seven frames behind (READER's model uses
  A = W ÷ 2 for the same reason). Only keep-ahead's `windowOrder` (v0, off) puts the whole decode part ahead. So against
  the default, step 5 is a re-split (behind ~7 → 5, ahead ~7 → 10), which helps R1's first pass a little and does not
  add the turn's protection; against v0 it adds a tail. The step must name its baseline and predict both.
* *Guard J.* §13.5 predicts "J much earlier with keep-ahead on (step 8)" against today. COMMIT §6 predicts the
  opposite size: with the rank, v0's J1 cost vanishes and "V ÷ P within the tolerance on J1", a tie with today, as
  §13.4's own step 8 says ("within tolerance of today"). J1 is taken after the window filled, when today sends nothing,
  so asks first's measured gains (jumps during a fill) do not apply to it.
* *Guard B.* READER's rule (1) is "no guard regresses beyond its tolerance"; §13.5 predicts B "up to G·T more … (as
  designed)" without saying B's tolerance. Unless it is written as G·T (READER: "the cost cap T stands for"), v1 fails
  READER's rule by construction whatever the goals show.

**Each rule struck, and what breaks** (the brief's first question):

| struck | what breaks | needed? |
| --- | --- | --- |
| 1, the ladder | an ask waits behind S, up to 6 MiB on the shared stream: seconds on LOSS (COMMIT §2–§3, M fitted) | yes |
| 2, a run an ask does not end | the rank alone re-asks what it overtook and the server sends it twice: the fill after a jump +0.4 s (COMMIT §4, fitted); step 8 needs step 7 | yes, and before 1's third tier |
| 3, DBT at G 1 | a jump pays its group's chain and bytes; v0's J1 cost is a group, not a frame (GROUPS) | yes for jumps; a coding setting, not a window rule |
| 4, decoding follows the reader | the phone's 25-a-second freeze (SCROLL-BACKLOG's brief) and the cache's flood, J2 ×1.48 (KEPT-READ, M) | yes for the order; its skip half is B1 |
| 5, keep part by bytes, T 30 s | keep-ahead stops ~30 frames short on `dbts_b1` over LTE (KEPT-READ, M) | only once keep-ahead is the default (step 9) |
| 6, the label | the status line names a frame not shown (confirmed in code, below) | yes |
| 7, resting | **nothing**: it restates rule 1 and today's on-request exact frame; its only content is O3 | **no**: fold into §13.7 O3 |

**Do the states follow from the rules alone?** Not all; §13.2's "Every cell follows from rules 1–6" overstates it.
Taken from outside the rules: *turning*'s "direction flips after two steps (today's rule)" (the controller's `#toward`);
*resting*'s "nearest first both sides" (today's `wantFrom`); *jump*'s "the skipped path is not fetched" (idea 5, no
rule); *outrun*'s "passed frames not painted late" (O1, an owner's choice); and the tail of the drawing's rank 2, which
cites rules 3 and 4 though neither says "tail". Either a rule carries each (the tail and the jump's refill fit in rule 4
or 5) or the sentence says which cells are today's behaviour kept.

**Can the smallest step ship alone? Yes.** Step 1 is a page change: the worker's `shown` event already carries the
painted frame's `i` (`controller.js` `repaint`), while `status()` prints `view.current`, which `View.show` sets before any
paint (`viewer.js` `status()`, `view.js` `show`). One more case for it: a frame lost twice is painted as nothing
(`paint(null)`, then `withheld`), where the label must name none, not the frame asked. No timing path is touched, so
the queue's interleaved timing has no cell to move; a page test that the label follows `shown`, mutated, suffices.
Steps 2–4 and 6 also stand alone; 8 needs 7 (said in §13.4); 9 needs READER's rule, which §13.5 predicts may not pass on
the relay.

**Are the owner's choices open and fairly put?** O2 and O3 yes. O1 no (B1). Also:

* **O3 and rule 1's rank 0.** The exact frame comes on its own WebTransport session (`connectExact` →
  `DownloaderClient.connect`, no pooling asked), so no stream rank orders it against the view's streams: they share the
  link's queue and its bandwidth under two congestion controllers. Rule 1's "nothing of a lower rank written to the
  transport stands in front of a higher one" holds for ranks 1–3 only; for rank 0 the honest bound is Q plus a share of
  the link (T). O3's cost, "0.78 s of the link" at 22 Mbit/s, assumes the whole link: with the keep run sending it is
  longer, up to about twice (T, equal shares). Step 8's "ranked 0 > 1 > 2 > 3" should read 1 > 2 > 3.
* **O4** gives the benefit and not the cost: a server planner that resumes runs and tells a keep run from a decode run,
  and the one measured try of a stream a frame (PR 473) failed its rule. COMMIT's account of that failure (the
  duplicates, which step 7 removes) is a fit, not a run; say so beside the recommendation.
* **O5** is a question the owner cannot read from §13: write it as §12.12 R4 put it, "keep a slice downloaded ahead in
  the cache before its first decode, checked at that decode, so nothing ahead is fetched twice?", with what refusing
  it costs (§12.1 rule 4: the keep part decoded and its picture dropped).

**Not designed, and should say so**: the WebSocket client (`?client=ws`, in the release) has one ordered byte stream,
so rules 1 and 2 cannot act there; COMMIT's lever 2 (a send cap following cwnd) is its only bound. One line in §13.8.

**Smaller points.**

* §13.6 idea 10's open check is answered by the code: several series of one host do **not** share a cache directory.
  `scripts/series-root.sh` writes each id's `wt_url` as `$WT_URL/id/<the id in hex>`, and the cache's key is that URL
  (`viewer.js` `cacheOf`), so each series has its own directory (read, not run).
* §13.3's tail is justified by the phone's decode *rate* (~21 a second); a turn's first frame waits one decode's
  *latency*, 133–135 ms on that phone (READER §3's d), above the 100 ms line. That is the better argument for a tail at
  G 1; the rate is not.
* §13.4 step 4, "J2 from the cache ×0.67 of today": the ×0.67 is H against P, the wire path (KEPT-READ); against
  today's cache arm V it is ×0.45 (170 ÷ 376 ms, derived). Name the denominator.

**What the fix changes**: §13.1 rule 4 and §13.2 *outrun*, or §3.4/§4 corrected in place; §13.7 O1 with S1's option, O3,
O4, O5 as above; §13.3/§13.4 step 5 against both baselines; §13.5's J and B; §13.2's last sentence; rule 7 folded into
O3; §13.8 one line on the WebSocket; §13.6 idea 10 closed. No new evidence is needed: each item rests on rows and code
already in the repository.

### 13.11 · Fixed (WINDOW-V1-DESIGN-FIX, 2026-12-03)

*By a session that wrote neither §13 nor §13.10. Theory only, nothing built or run; code read at `claude/eval-release`
`dee246400` (the code paths cited are unchanged since `759e4a11a`). One line an item of §13.10.*

* **B1**: §3.4 and §4 stand (S1 quoted, nothing contradicts it); rule 4 no longer drops slices on a DBT scroll; O1 gains
  (d), S1's own option, with its cost; (a)–(c) said not to meet S1 for DBT; recommended (d) for a DBT scroll, (a) for a
  jump and clips; step 3b added; *outrun* and the drawing follow.
* **B2, step 5**: predicted against today's centred default (a re-split, ~7 → 5 behind) and against v0 (a tail added).
* **B2, J**: a tie within tolerance, as COMMIT §6 and step 8 say; "much earlier" struck.
* **B2, B**: its tolerance written as G·T bytes over today's.
* Rule 7 folded into O3; the rules are six.
* §13.2's last sentence names the cells taken from today's behaviour, idea 5 and O1.
* Rank 0: rule 1 and step 8 rank 1 > 2 > 3; the exact frame's bound is Q plus a share of the link; O3's cost up to ~2×.
* O4: its cost written; the PR 473 account named a fit.
* O5: written as §12.12 R4's question, with what refusing it costs.
* §13.8: the WebSocket client, one line.
* Idea 10: closed, several series of one host have separate cache keys (read, not run).
* The tail's argument: one decode's latency (133–135 ms, above 100 ms), not the decode rate.
* Step 4: both denominators, ×0.67 of P (wire) and ×0.45 of V (cache, D).

### 13.12 · Re-review (WINDOW-V1-DESIGN-FIX-REVIEW, 2026-12-03)

*By a session that wrote neither §13, §13.10 nor §13.11. Read: §13.10's items against §13.11 and the fixed §13 at
`claude/window-v1` `4356f3f82`; §3.4 and §4; WINDOW-V1-READER's and -KEPT-READ's `answer.md`; the code at
`claude/eval-release` `dee246400`. Nothing run; every code claim read, not seen in a browser. No fixture opened.*

**Verdict: no blocker.** Every item of §13.10 is closed or stated, and the fix changed nothing outside §13 (§3.4 and §4
are untouched, as it says).

| §13.10 item | closed? | checked against |
| --- | --- | --- |
| B1, rule 4 and O1 | yes | rule 4 now drops no slice on a DBT scroll; O1 (d) quotes S1's note word for word as §3.4 does; (a)–(c) said not to meet S1; *outrun*, the drawing, §13.5 and §13.9 follow |
| B2, step 5 | yes | today's default at G 1 holds 7 of W 15 behind, exactly (below, N1); v0's `windowOrder` puts the whole decode part ahead (its test: groups `2,3,4,5,6,1,0` forward) |
| B2, J | yes | a tie within tolerance, as COMMIT §6 and step 8 |
| B2, B | yes | B's tolerance written as G·T over today's |
| rule 7 | yes | six rules; O3 carries the rest |
| §13.2's sentence | yes | names the cells kept from today, idea 5 and O1 |
| rank 0 | yes | rule 1 and step 8 rank 1 > 2 > 3; O3 up to about twice |
| O4, O5, the WebSocket line, idea 10 | yes | idea 10 read: `series-root.sh` writes `$WT_URL/id/<hex>`, `cacheOf` keys by `wt_url` |
| the tail's argument | yes | READER: d 133–135 ms a decode over three decoders, ~45 ms a frame (M, one phone): one decode's latency is above 100 ms, and ~21–22 a second is the same row's rate |
| step 4's denominators | yes | KEPT-READ: H 170, P 254, V 376 ms (M, `dbts_c1`, one host): ×0.67 and ×0.45 |

**Nothing the fix asserts is contradicted by a row or the code.** Two imprecisions, neither changing a conclusion:

* **N1.** Step 5 and §13.3 attribute today's centred window at G 1 to `nearestGroups` and its bonus toward the reader. At
  G 1 `wantFrom` never calls it (that branch is `g > 1`): it alternates c, c + 1, c − 1, … and ignores the direction, so a
  moving reader holds ⌊(W − 1) ÷ 2⌋ = 7 behind and 7 ahead exactly, not about. Step 5's "ahead ~7 → 10" also counts the
  reader's frame on one side only: 7 → 9 beside it, or 8 → 10 with it.
* **N2.** §13.5's phone bullet credits R3 and R5 to "the backlog (steps 3, 4)"; under O1 (d), the recommendation, a
  scroll has no backlog by step 3b, and step 3 acts on jumps (step 3's own row says so). Read "(steps 3b, 4; 3 under (a))".
  Similarly *outrun*'s column 2, "frames passed on the wire land in the cache", holds under (a)–(c) only.

*Plain words.* The two problems the review found are fixed in the text, and the fix claims nothing that our measurements
or the code contradict. Two small wordings are imprecise and named above; neither changes a recommendation. The proposal
is ready for the owner's choices O1 to O5.

### 13.13 · The path rule for clips, and the earlier notes placed (WINDOW-V1-PATH, 2026-12-03)

*By a session that wrote none of §13 to §13.12. Theory only, nothing built or run, no default moved; code read at
`claude/eval-release` `c5b811b9b`; S1 fetched again (the same sha256) and S8 read in it.*

* O1: the clip half of the recommendation changed in place from (a) to (d), with where the two differ on a clip held
  whole, what each costs, S8 and what no source says, the code it removes and the other side; step 3b, §13.1's drawing
  and §13.9 follow.
* §13.6: ideas 11 to 15 placed (two refused, two adopted, one adopted in part); idea 15 added to §13.5's measures.
* §13.12's N1 (step 5, §13.3, idea 2: 7 behind exactly, 7 → 9 ahead beside the reader's frame) and N2 (§13.5's phone
  bullet, *outrun*'s column 2) corrected in place.


### 13.14 · Re-review (WINDOW-V1-PATH-REVIEW, 2026-12-03)

*Blind: by a session that wrote none of §13 to §13.13. Read: §13.7 O1's clip half, §13.6 ideas 11 to 15, §13.13 and the
N1/N2 corrections at `claude/window-v1` `6816c3371`; S1 and S8 in the IHE volume fetched again (the same sha256,
`23b6e028…`); WINDOW-V1-GROUPS' `answer.md`; the code at `claude/eval-release` `c5b811b9b`. Nothing run, no fixture opened;
every code claim read, not seen in a browser.*

**Verdict: no blocker.** The clip recommendation follows from what is cited, the other side is stated, no placed idea
contradicts a row of ours, and N1 and N2 are right in the code and corrected where they stood.

| question | answer | checked against |
| --- | --- | --- |
| the quotes | verbatim | S8, volume lines 6790–6800: "between frames when multiple frames are present in a single image", "acceleration of the rate of scrolling by a keyboard modifier or detection of the rate of mouse movement", "Unaccelerated scrolling shall not skip frames."; Table 4.16.4.1.3.3.1.2-1 lists "Ultrasound Multi-frame Image Storage", 1.2.840.10008.5.1.4.1.1.3.1; S1's note, lines 6184–6186, as §3.4 |
| where (a) and (d) differ on a clip held whole | only the opening and a hand faster than the paints, as written | `repaint` (`controller.js`) paints `this.current` with one paint in flight and one waiting; the wheel handler steps by `Math.sign(e.deltaY)` (`viewer.js`); cine's `tick` skips late frames (`clock.js`); the controller reads no series kind |
| the numbers | right (D) | 0.3 MB × 8 ÷ 20 Mbit/s = 0.12 s; 28 ÷ 60 Hz = 0.47 s; one refresh < 17 ms; idea 12's 0.9–1.1 MB = 0.3 + GROUPS' "0.3 → 0.6–0.8 MB" |
| ideas 11–15 against our rows | none contradicted | 13: `serveKept` drops a cache-read frame outside the decoders' take, bytes kept (`downloader.js`, PR 478); 14: the wire asks only `!cache.has(i)`; 11, 12: GROUPS ×1.96–2.10 at Q 8; §13.13's tally (two refused, two adopted, one in part) matches the table |
| N1 | right, corrected | at G 1 `wantFrom` alternates c, c + 1, c − 1, … and never reads `toward` (`nearestGroups` only for g > 1): ⌊(15 − 1) ÷ 2⌋ = 7 each side; step 5 reads 7 → 5 behind, 7 → 9 ahead; §13.3 and idea 2 "exactly" |
| N2 | right, corrected | §13.5's phone bullet "steps 3b, 4; step 3 under O1 (a)–(c)"; *outrun*'s column 2 "under (a)–(c)"; step 3's row "acts on jumps only" under (d) |

Two minors, neither changing the recommendation (both for WINDOW-V1-FAST, which takes up O1 next):

* **M1, S8 held whole.** S8 is cited for (d) by its last sentence, but the same list says the support "shall include"
  acceleration; this viewer has none, so it meets S8's no-skip sentence and not S8. And "S8 lets an accelerated scroll
  skip" is a reading of the contrast, not S8's words: label it (D). Read whole, S8 is as much a case for a fast mode
  beside the unaccelerated one as for (d) alone, which is WINDOW-V1-FAST's question.
* **M2, the slider is not one step an event.** `sliceSlider`'s `oninput` calls `show(Number(el.value))`, so a fast thumb
  drag moves several slices an event, which §13.2 defines as a *jump* ("any step over more than one frame"). Under (d)
  as written the thumb therefore does not trail: it jumps. "The picture trails the thumb by up to 0.47 s" holds only if
  step 3b also turns a drag's value change into single steps when the owner reads a drag as a scroll; step 3b should say so.

*Plain words.* The change of recommendation for ultrasound clips is sound: on a clip already in memory the two behaviours
differ only for a moment, the standard's quotes are exact, the numbers add up, and the code does what the text says. Two
small things to carry into the next row: the general review profile that asks clips not to skip frames also asks for a
faster, accelerated scroll this viewer does not have; and the phone's slider today moves several slices per event, so it
behaves as a jump unless the build changes it, which is where your choice on the slider lands.

### 13.15 · Two speeds weighed (WINDOW-V1-FAST, 2026-12-03)

*By a session that wrote none of §13 to §13.14. Theory only, nothing built or run, no default moved; code read at
`claude/eval-release` `c5b811b9b`; S1 and S8 fetched again (the same sha256, `23b6e028…`).*

* O1: (e) added beside (a) to (d), with what tells the two speeds apart, the sources each held to its profile, what is
  fetched, decoded, painted and labelled past V, the slowdown, its cost against (d) and the slider; **not recommended**,
  the other side stated; the choice stays the owner's.
* §13.6 idea 11 kept refused, by name.
* §13.14's M1 (S8 held whole, the contrast labelled D) and M2 (step 3b says what a thumb drag does) corrected in place.
  *M1's correction credited (e) with S8's acceleration; corrected by WINDOW-V1-FAST-FIX, §13.17.*

*Plain words.* The owner asked whether, past some speed of the hand, the viewer should stop holding you to every slice
and just move. Three speeds could mark the line: the device's own painting speed (that is exactly what the DBT standard
forbids: when the screen cannot keep up, it must show every slice rather than scroll faster), the screen's refresh (on
the phone it would change almost nothing, since the phone paints about 21 slices a second, far below 60), or the
fastest reading speed anyone measured, 25 to 30 a second. That last one cuts the other way: it is the speed at which
radiologists were seen to find things, and the standard asks for fast scrolling because motion helps the eye catch
subtle findings. No source we read says there is a speed past which a slice cannot be seen, so any line would be a
guess. For DBT the standard's words are plain, so a second speed would depart from it. For ultrasound clips the general
review profile does ask for an accelerated scroll, one where a fast hand moves further; a second speed does not give
that (it only stops holding you, and on a device that cannot keep up it skips the frames that profile asks not to
skip), and a modifier key is the way to give it. The reader
who just wants the other end of the stack already has a jump (End, or a tap on the slider), about 0.3 s on the phone
against 2.4 s of scrolling every slice. The one place your point really bites is the phone's slider. Today's viewer treats a drag as a jump only when the thumb
moves more than one slice between two screen refreshes, about 60 slices a second; a drag between ~21 and ~60 a second
still waits, the picture up to about a second behind the thumb on `dbts_b1`. Keeping today's slider is still the
recommendation, with that cost. *(Corrected by WINDOW-V1-FAST-FIX, §13.17.)*

### 13.16 · Re-review (WINDOW-V1-FAST-REVIEW, 2026-12-03)

*Blind: by a session that wrote none of §13 to §13.15. Read: §13.7 O1 (e), the O1 clip half's M1 and M2 edits, §13.6 idea
11, the step 3b row and §13.15 at `claude/window-v1` `bf97d8e55`; the IHE volume fetched again (the same sha256,
`23b6e028…`; S1 lines 6176–6186, S8 lines 6790–6800, the basic review profile's sentence at line 5633–5636); S4's abstract
fetched again (PubMed 26127046, the sentence verbatim); S-T and S-W as `claude/work-ledger:docs/queue/WINDOW-V1-READER/answer.md` §2 quotes them;
the stride ADR; the code at `claude/eval-release` `c5b811b9b`. Nothing run, no fixture opened; every code claim read, not
seen in a browser.*

**Verdict: two blockers.** The quotes are exact and each is held to its profile; the numbers add up; the DBT half
("(e) departs from S1, whatever V is") is right. But (e) is credited with an S8 item it does not provide, and the
recommended slider rule is costed as if it removed the wait it leaves on the phone.

| question | answer | checked against |
| --- | --- | --- |
| the quotes | verbatim | S1 6184–6186 and its earlier note 6177–6180 ("a maximum scrolling rate of at least 25 frames per second for an entire 5 MP display is desirable"); S8 6793–6800; "There is no explicit requirement … (e.g., mammography)" 5633–5636, under Table 4.16.4.1.3.3.1.2-1; S4 "25-30 fps" (PubMed); S-T "(9, 14 and 25 fps)" and "ruled out as inefficient" (READER §2); the ADR's *Deceleration is a real gap* |
| the code | right | `sliceSlider`'s `oninput` calls `show(Number(el.value))`; the wheel steps by `Math.sign(e.deltaY)`; a primary drag on the canvas moves window and level; `Home`/`End` call `show(0)`/`show(n - 1)`; `repaint` one paint in flight, one waiting; the controller's `show` reads the step's sign only, no clock |
| the numbers | right (D) | 50 ÷ 21 = 2.4 s; 23.2 MB × 8 ÷ 22 Mbit/s = 8.4 s; 23.2 ÷ 50 = 0.46 MB, × 8 ÷ 22 = 0.17 s, + 0.13 s decode ≈ 0.3 s; 1 ÷ 60 Hz < 17 ms; 0.15 s × 30 = 4.5 |
| the threshold | every candidate V labelled A or refused, as the brief asks | — |

* **B1, (e) is not S8's acceleration, and for a clip it meets less of S8 than (d), not more.** S8 asks for "acceleration
  of the rate of scrolling by a keyboard modifier or detection of the rate of mouse movement": a fast hand moves *more*
  frames than the same hand slow (the rate is detected in order to raise the gain). (e) raises no gain: past V the reader
  moves one frame a step at the hand's own rate, and only the hold is dropped. On a device that keeps up (e) is (d)
  exactly; on one that does not it is (a), an unaccelerated scroll that passes frames, which S8's last sentence forbids
  ("Unaccelerated scrolling shall not skip frames."). So "(e) … is S8's 'detection of the rate of mouse movement', so for
  a clip it meets S8 whole where (d) meets only its last sentence" and the other side's "for a clip it is S8's
  acceleration as written" are wrong: past V on the phone (e) departs from S8's last sentence as it departs from S1, and
  meets no item (d) misses. Nor does any option here meet S8 whole: its list also "shall include" "a Scroll tool that
  selects scrolling by mouse movement with the left (or only) mouse button held down", and this viewer's primary drag
  moves window and level. The recommendation's own clip line (a modifier held, several frames a step) *is* acceleration
  and stands. The O1 clip half's "(§13.14 M1; (e) below)" pointer and §13.15's bullet carry the same reading. (§13.14's
  M1, "S8 is as much a case for a fast mode", invited it; a fast mode in S8's sense is a gain, not a dropped hold.)
* **B2, the recommended slider rule splits at the input's event rate, not at the paint rate, and leaves the phone's wait
  where the owner's point bites.** Steps an event = the hand's speed ÷ the input's event rate (D; pixels a slice matter
  only on a slider shorter than the stack). The range's `input` events come at most one a displayed frame (A: pointer
  events aligned to the display, 60 a second, 120 on a 120 Hz phone; not checked). So "a drag of one slice an event a
  scroll, a faster one a jump" holds a drag between the phone's ~21 paints a second and ~60 (or ~120) slices a second at
  the paint rate, as (d) does: a 50-slice drag of `dbts_b1` at 40 a second takes the hand 1.25 s and the picture 2.4 s,
  trailing ~1.1 s at the end (D, from the cache; more on a first pass). Only a hand above the event rate (the whole stack
  in under ~0.8 s at 60) jumps. Near the event rate a drag mixes one- and two-slice events and flips between held and
  jump event by event: the flipping §13.7 counts against (e)'s one-interval reading. So "keeps step 3b's drag half
  unbuilt" holds, but the recommendation's cost, its other side and §13.15's last sentence ("today's viewer already treats
  a fast drag as a jump; keeping that is the recommendation") must say that the band from the paint rate to the event
  rate still waits on the phone, and give its size. Whether that band is acceptable is the owner's (O1 with §9's reading).

Minors, for the fix to take or leave:

* **M1, the typical pace.** S-W's "On average, scrolling speed was 6 (SD=2) slices per second" (READER §2, volumetric
  reading) puts the usual hand far below the phone's ~21: (d) holds a reader only in the tail §13.7 weighs. Worth a
  clause on (d)'s side; the brief's list ("the fastest measured reading pace") is met without it.
* **M2, the wheel.** The handler discards the wheel's delta (`Math.sign`), so a wheel's speed is its event rate; §13.7's
  "not even there if the browser merges wheel events to one a displayed frame (not checked, above)" is right to leave it
  unchecked, but "above" reads as "above V": "(not checked here)".
* **M3, a link.** §13.7's "(S-T, `docs/queue/WINDOW-V1-READER/answer.md` §2)" names a file of the ledger branch, not of
  this one: `scripts/check_links.py` reports it unresolved (the one unresolved link at `bf97d8e55`); name the branch.

*Plain words.* The sources are quoted exactly and the DBT answer is right: past any speed, passing slices unshown is what
the tomosynthesis standard forbids. Two things need correcting before you choose. First, the general review standard's
"acceleration" means a fast hand moves *further* (more frames a flick), which the second speed does not do: it only stops
holding you, so for an ultrasound clip it breaks that standard's no-skip sentence instead of meeting it; only the
modifier key really is acceleration. Second, on the phone today's slider becomes a jump only when the thumb moves more
than one slice between two screen refreshes, about 60 slices a second; a drag between ~21 and ~60 a second would still
be held under the recommendation, the picture up to about a second behind the thumb on `dbts_b1`. The text should say so,
so that you choose O1 knowing that cost.

### 13.17 · Fixed (WINDOW-V1-FAST-FIX, 2026-12-03)

*By a session that wrote none of §13 to §13.16. Docs only, nothing built or run; code read at `claude/eval-release`
`c5b811b9b` (`slider.js`, `viewer.js`); the IHE volume fetched again (the same sha256, `23b6e028…`), S8 at lines
6790–6800 read whole. Each change is marked in place. One line an item of §13.16.*

* **B1**: §13.7 O1 (e)'s sources bullet now says (e) raises no gain, is (d) where the device keeps up and (a) where it does
  not, so past V on the phone it departs from S8's last sentence for a clip, and that no option meets S8 whole (its left-drag
  Scroll tool is this viewer's window and level); the clip half's pointer and the other side follow; §13.15's bullet and
  plain words follow.
* **B2**: the slider's split is at the input's event rate (A, ~60 a second, ~120 on a 120 Hz phone); the band from ~21 to
  ~60 slices a second is held, ~1.1 s behind on a 50-slice `dbts_b1` drag at 40 a second (D), the flip near the event rate
  named; in the recommendation's cost, its other side, *Where it lands* and §13.15's plain words.
* **The recommendation**: unchanged, no (e); the corrected costs do not move it (the band is released only by dropping
  S1's hold for DBT). Amendment 9's decision on O1 noted beside it.
* **M1** taken (S-W's 6 slices a second, on (d)'s side); **M2** taken ("not checked here"); **M3** taken (the branch
  named); `scripts/check_links.py` clean on the file.

*Plain words.* Two corrections, no change of advice. A second speed would not give the "faster scroll" the general review
standard asks for: that standard means a fast hand moving further, while a second speed only stops holding you, which on
a slow device skips frames that standard asks not to skip. And today's phone slider becomes a jump only above about 60
slices a second, so a drag between about 21 and 60 a second still waits, up to about a second on `dbts_b1`; the text now
says so where it recommends keeping the slider as it is.

### 13.18 · Re-review (WINDOW-V1-FAST-FIX-REVIEW, 2026-12-03)

*Blind: by a session that wrote none of §13 to §13.17. Read: the fix's three commits (`2eb7190d2`, `504ecd76c`, `3c9b25302`)
against `be9fc5031`, word by word; the IHE volume fetched again (the same sha256, `23b6e028…`), S8 at lines 6790–6800 read
whole; S-W as `claude/work-ledger:docs/queue/WINDOW-V1-READER/answer.md` quotes it; the code at `claude/eval-release`
`c5b811b9b` (`client/viewer/slider.js`, `client/viewer/viewer.js`, `client/view/controller.js`). Nothing run, no fixture opened.*

**Verdict: no blocker. B1 and B2 closed; nothing changed beyond what §13.17 names.**

| item | closed | checked against |
| --- | --- | --- |
| B1, (e) is no S8 acceleration | yes | S8 6793–6800 verbatim, the Scroll tool's quote included (6794–6795, one line break joined); (e)'s sources bullet now reads acceleration as a gain (D), (e) as (d) where the device keeps up and (a) where it does not, against "Unaccelerated scrolling shall not skip frames." for a clip; the clip half's pointer, the other side and §13.15's bullet and plain words follow; the modifier-key line, real acceleration, stands |
| B2, the slider's band | yes | `sliceSlider`'s `oninput` calls `show(Number(el.value))`; the controller's `show` keeps the step's sign only; the band from ~21 to ~60 slices a second, its size (50 ÷ 40 = 1.25 s, 50 ÷ 21 = 2.38 s, ~1.1 s behind, D) and the flip near the event rate are in the recommendation's cost, its other side, *Where it lands* and §13.15's plain words; the event rate kept an assumption (A, not checked in a browser) |
| the recommendation | unchanged, rightly | the band is released only by dropping S1's hold for DBT; the corrected costs do not make that cheaper |
| M1 to M3 | taken | S-W's sentence verbatim; "(not checked here)"; the branch named, `scripts/check_links.py` 0 unresolved on the tree |
| nothing else | yes | the diff touches only the passages §13.17 lists, the Amendment 9 note it names, and `docs/lines/client.md`'s date line |

Minors, for whoever next edits §13.7:

* **N1, the Scroll tool.** "this viewer's primary drag moves window and level" is true, but S8 does not forbid that: the same
  profile makes the left-button tools modal: "The Modal Tools that affect the function of the left (or only) mouse are
  mutually exclusive" (§4.16.4.2.2.6.13, lines 7025–7029), and its windowing tool
  is a left-button drag too (§4.16.4.2.2.6.4, lines 6732–6733). What the viewer lacks is a *selectable* Scroll tool, not a free left button. The
  conclusion (no option meets S8 whole) stands.
* **N2, Amendment 10.** The note beside the recommendation quotes Amendment 9's "One scroll rule for every series."; the
  owner's Amendment 10 (about 14:05) makes it provisional ("simple, and good enough for most uses until something shows a
  kind of series that needs its own"). Worth a clause where the note sits.

*Plain words.* The fix says what the review asked for, and only that. The extra "second speed" is no longer described as
the faster scroll the general standard wants: that standard means a fast hand moving further, and a second speed only stops
holding you, which on a slow phone skips frames. And the cost of keeping today's slider is now written where it is
recommended: a thumb dragging between about 21 and 60 slices a second still waits, up to about a second behind on `dbts_b1`.
The advice is unchanged; your open choice is still whether a thumb drag counts as a scroll or a jump.
