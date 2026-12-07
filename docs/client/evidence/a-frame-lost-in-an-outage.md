# A view frame lost in an outage: withheld, or asked again while wanted?

Opened 2026-12-06 by the queue row that fixes it (`claude/outage-withheld`, from `claude/release-2026-12-07` `972b5fe3b`).
The defect was read from the code by the survival protocol's review and **measured** on loopback by the survival kit
(`claude/device-round-mobile` `docs/phone-rows/raw/survival-loopback-2026-12-06/README.md`, cell O: 60 s and 300 s outages,
40 of 50 frames withheld for the session, 4 runs; one more run by its review, the same 40).

## The defect, in the code at `972b5fe3b`

1. Silence for 3 s with frames owed: the downloader's `resume` re-dials five times, a 1 s pause after each failure.
2. All five fail: every wanted frame is failed with `lost: true` (`downloader.js` `resume`).
3. The view (`controller.js` `refused`): a `lost` frame not yet in `#lostOnce` is added and the want sent again at once.
4. That want reaches the downloader's `live()`: **one** dial; it fails (4.0 s on the kit's rig: Chromium ends a handshake
   into a dropped path itself), and every frame of the want is failed `lost` again.
5. Now in `#lostOnce`: `store.withhold(i)`. Nothing clears `withheld`: the slice is blank until the page is reloaded.

So the once-more ask is spent within one dial of the give-up (*measured*: 4.2 s) and guards nothing during an outage.
An exact (lossless) ask does not have the defect: a lost one waits and is asked again every second while near
(`#fetchExact`, `#wait`; the owner's rule of 2026-12-03, queue 2026-11-30 Amendments 13 and 21).

## The outside fact: Chromium's handshake throttle (*source*)

`content/browser/webtransport/web_transport_throttle_context.{h,cc}`, chromium/src `main`, read 2026-12-06:

> `static constexpr int kMaxPendingSessions = 64;`

> ```
>   const int milliseconds_delay =
>       penalty_mgr_.PendingHandshakes() > 13
>           ? 60000
>           : std::min(10 * (1 << (penalty_mgr_.PendingHandshakes() - 1)), 60000);
> ```

> `// We multiply the timeout by a random factor so that when a server falls over`
> `// and the client code starts to accidentally DoS it, all the clients don't`
> `// arrive at the same time when it recovers.`
> `const double random_multiplier = base::RandDouble() + 0.5;`

> ```
>   if (should_queue_handshake_failure_penalty_) {
>     auto penalty = base::Minutes(5);
>     if (IsFineGrainedThrottlingEnabled()) {
> ```

and `net/base/features.cc`: `BASE_FEATURE(kWebTransportFineGrainedThrottling, base::FEATURE_DISABLED_BY_DEFAULT);`.
A handshake cancelled while still throttled is not penalised (`Tracker::~Tracker`: "The request was cancelled during the
throttling stage, before any network activity was performed … no need to penalize it").

*Derived*: by default every failed handshake counts as pending for 5 minutes, and a new dial from the same page waits
10 ms × 2^(P−1) × [0.5, 1.5) before it starts, P the handshakes pending: 160 ms at P = 5, 5.1 s at 10, 41 s at 13, 60 s
from 14. Today's give-up alone leaves P = 6. The browser, not the page, bounds how often a page can dial a dead path, and
a page that keeps dialling pays for it in its recovery: once P is above about 12, the dial after the link returns can wait
up to 90 s. The downloader's own `dialMs` (5 s, doubled after each dial that does not settle, reset on a session) closes a
dial held longer in the throttle, unpenalised, so its doubling follows the throttle.

## Two shapes (*theory*)

**A. A lost view frame stays owed and is wanted again after a pause, while the want names it.** As the exact ask already
does. `refused(i, reason, lost)` never withholds a lost frame: it marks it no longer owed (`store.lost`) and, one timer for
all of them, sends the want again 1 s later. A frame the reader has left is not in the want and is not asked; a frame
refused by the server or failing its decode is withheld as before. Removes `#lostOnce` and the once-more rule; adds one
timer. The slice is *not ready*: the last picture stays (nothing is painted for a frame neither held nor withheld) and a
cine waits on it as it waits on any frame not here, where today it skips a blank.

Cost: a dial every (throttle delay + dial + 1 s) while frames are wanted and the path is dead; P climbs to the cap in about
70 s of a drop-mode outage (*derived*: cycles of 4 s dial + 1 s pause + the delay), then one dial a minute or so. Recovery
after the link returns: the next dial, so from ~0 s (short outage, small P) to 90 s (long outage, P at the cap).
Prediction on the kit's rig: O-60 recovers within ~10 s of the link's return and completes the fill, 0 withheld; O-300
recovers within ≤ 90 s and completes, 0 withheld; O-10 and H1 unchanged.

**B. `#lostOnce` cleared when the downloader reports `resumed`.** `resumed` is posted only by `resume()`, which has already
ended at the give-up; after it, a dial happens only when a command arrives (the reader moves, the exact retry), and its
success posts nothing. And `withheld` is never cleared, so clearing `#lostOnce` gives back nothing already withheld. B
therefore needs three more pieces: a `resumed` from `live()`'s dial, `withheld` entries un-withheld by kind, and something to
dial while the reader is still (else a reader resting on a blank slice never recovers). With those it is A with a different
trigger and more state.

**Chosen: A.** It meets the owner's rule as written for exact asks (a slice asked once is asked again while near, not
failed), it is smaller than B, and its one cost, dials during an outage, is bounded by the browser itself. What decides it
against B would be a measured cost of the dials: a recovery after the link returns slower than B's would be, which needs a
reader action under B anyway.

## Results (*measured*, 2026-12-06)

**Rig and fixtures.** One 4-core cloud container; Chrome for Testing 158.0.8127.88 headless, SwiftShader, a fresh profile and the
site's storage emptied before every open, the browser closed after every run (so Chromium's throttle starts empty each run);
loopback through `lab/scripts/link_impair.py` at 8 Mbit/s each way, 10 ms; outages in the relay's drop mode (every datagram
dropped, Chromium ends each dial at 4.0 s). Series: synthetic `g1024`, 50 frames of 1024 × 1024 at 16 bits, packed to
82 006 814 B, opened exact (no AV1 view, so no Lossless button). Driver: `lab/devices/survival.py loopback`, from
`claude/device-round-mobile` `6e3df3bbb`, copied over two worktrees: the parent `972b5fe3b` and the fix `c4737b49c`.
**Not** a phone, a real link, `dbts_b1`, an AV1 view, a dial that fails at once, or the cells O-press, I, L, S.

**Order**: parent and fix alternated by run (parent 1, fix 1, parent 2, parent 3, fix 2, fix 3: two of the fix's steps were
re-run after the server's port was still held, so the order is not ABBA). One run of each outage length a variant, three of H1.

| cell | parent `972b5fe3b` | fix `c4737b49c` |
| --- | --- | --- |
| O, 60 s | give-up 28.3 s; **40 of 50 withheld**, fill never completed | back 8.4 s after the link returned, **0 withheld**, fill completed |
| O, 300 s | give-up 28.3 s; **40 withheld**, fill never completed | back 18.9 s after the link returned, **0 withheld**, fill completed |
| O, 10 s | back 2.0 s after the link, 0 withheld (the second re-dial in flight) | the same, 2.0 s |
| H1 (×3) | noticed 3.053–3.060 s, back 4.754–4.766 s, 0 failed | noticed 3.057–3.059 s, back 4.753–4.759 s, 0 failed |

**The dials during an outage, against the theory.** After the give-up the fix fails the 40 owed frames once a dial: the
parent's 1 640 refusals a run (40, then 40 wants × 40 frames within 4.2 s) become 40 a wave. The waves, seconds after the cut:

* O-60: 28.3, 33.5, 38.8, 44.6, 50.6, 58.7, then a session. The gaps 5.2, 5.3, 5.8, 6.0, 8.1 s against the *derived*
  4 s dial + 1 s pause + 10 ms × 2^(P−1) at P = 5 … 9: 5.2, 5.3, 5.6, 6.3, 7.6 s (the throttle's random factor 0.5–1.5).
* O-300: 13 waves at 28.3, 33.4, 38.8, 44.5, 50.5, 59.0, 70.0, 83.7, 99.4, 120.4, 161.5, 215.6, 292.4 s: the gaps grow to
  41, 54, 77 s, the browser spacing the page's dials as its source says. The link returned at 300 s; the session at 318.9 s.

So the cost of asking again is bounded by the browser: 13 failed dials in five minutes, and a recovery 18.9 s after a
five-minute outage (one run; the theory's bound is about 90 s). **Verdict** (scope as above): shape A ends the defect on
this rig, 0 of 50 withheld where the parent withholds 40 in both long outages, and changes nothing measurable in a
handover (H1) or a short outage (O-10). Not shown: a phone, where a dial with no network fails at once (the waves would
start about 1 s apart and the throttle would space them sooner), nor an AV1 view (the view's want, not the exact series').

**What it removes**: `#lostOnce`, `#askAgain` and the once-more rule; the burst of a want a lost frame (1 600 refusals in
4 s). **What it adds**: one timer (`#rewant`); a slice lost in an outage now waits as not here, so a cine waits on it rather
than skipping a blank.

Tests: `controller.test.mjs` *a lost fill frame is wanted again after each loss, never withheld*, *a lost frame out of the
want is not asked again*, *a refused frame is withheld at once*; the first fails on the parent; six mutants, five killed and
one equivalent replaced by one killed ([`raw/a-frame-lost-in-an-outage/mutants.txt`](raw/a-frame-lost-in-an-outage/mutants.txt)).
Raw: [`raw/a-frame-lost-in-an-outage/`](raw/a-frame-lost-in-an-outage/) (`rows-P.jsonl.gz`, `rows-F.jsonl.gz`, every run whole;
`read.txt`; `printed.txt`, the driver's lines and the two port collisions).
