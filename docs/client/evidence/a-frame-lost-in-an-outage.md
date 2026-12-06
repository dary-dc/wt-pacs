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

## Results

*Pending*: the test, its mutants, and cell O (10, 60, 300 s) and H1 on parent and fix, interleaved, on the kit's rig.
