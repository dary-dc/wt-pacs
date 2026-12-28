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

## Owed past the re-dials (opened 2026-12-26)

**The defect** (*measured* elsewhere, `docs/native/evidence/reconnect-after-a-loss.md` §9 on `claude/reconnect-move-by-case`,
run 51906920666, kind `silent`): Wi-Fi drops every packet for 20 s, the system says nothing, mobile data is up. The page
re-dialled six times about a second apart, each to the silent Wi-Fi ("Opening handshake failed"), then failed every frame
owed, "the session was lost and could not be re-dialled": 17 of 28 tries lost frames or did not finish in 120 s. That page
is the lab's (`lab/session-survival/page.js`), which does not ask a lost frame again. The product's viewer does (shape A
above, `controller.js` `refused`), so on the viewer the loss is a re-want 1 s later and one dial per want, not a frame
gone for good (*by reading*; not measured here).

**The fix** (`client/transport/downloader.js` `resume`, on `claude/quiet-wifi-page-keeps-asks`): what is owed is dialled
for until it comes and is never failed by the re-dials. Two forms were weighed, simplest first:

1. When the tries are spent the asks stay owed, and the next network event or ask dials again. Ruled out: at a silent
   Wi-Fi no event comes when the drop ends, and a fill sends no ask, so a fill would wait with nothing to wake it.
2. Keep dialling past the tries, `redialMs` apart. **Chosen**: it removes the failure path and the shared re-dial count
   (`redials`), and it is the only form that passes the test below. `tries` now bounds only a first dial and an idle
   re-dial (a network change with nothing owed). The dials keep `redialMs` apart until a frame arrives, so a server that
   takes each dial and drops it before a frame is dialled once a second, not in a loop (the count did that before).

Tests (`downloader.test.mjs`): *frames owed through failing dials all arrive* (dials fail for 15 × `redialMs` with 6
tries, an ask and a fill all arrive once, none failed; fails with the failure path restored); *sessions dying before a
frame are dialled apart* (fails with the wait only after a failed dial: 77 dials in 400 ms against 5–12); *a frame ends
the spacing* (fails with the spacing kept across a frame).

**What a reader sees on a network that is truly dead** (*theory*, from the code and the throttle above): the frames not
yet here stay not ready, the last picture stays, and nothing is failed. The page dials once every `redialMs` plus the
browser's throttle delay, which grows with the failed handshakes to 60 s × [0.5, 1.5); a dial the throttle holds past
`dialMs` is closed unpenalised and the next gets twice as long, up to 120 s. **No deadline in the downloader ends the
wait now**; the reader's leaving (the consumer's `close`) ends it, and a want that drops a frame stops its dialling once
nothing else is owed. The dial rate is the one shape A already paid while the view wanted frames.

### Protocol (pre-registered 2026-12-26, before any counted run)

**Decides**: the fix merges if the page ends every fill and read once a network carries again; if it does not, the line
that stops it is named and fixed first.

**Run**: `.github/workflows/owed-past-redials.yml` on this branch, `lab/owed-past-redials/pages.py`, which drives each try
through `lab/reconnect-by-case/by_case.py`'s page try (at `claude/reconnect-move-by-case` `e7ea56ac5`) unchanged: kind
`silent` (Wi-Fi drops every packet 3 s into a fill or 7.9 s into a read, for 20 s; mobile data up), the read of 40 frames
paced 1 s and the fill of 60. Two variants: the release `2c2fc1849` and this branch, each with
`page-dials-on-release.patch` applied, served from two static hosts (ports 8792 and 8793) to the same app shell probe and
the release's server. 15 rounds; each round tries both variants in both cycles once, in an order the seed `20261226`
draws. Fixtures and limits as §9 there: the Android 16 emulator on a GitHub `ubuntu-24.04` runner with KVM, WebView
162.0.8232.0, 60 frames of 607 232 B, 20 Mbit/s server to client; one emulator, one runner; behaviour, no phone time.

**Counted**: a try is void when its start is not Wi-Fi in 90 s, the page is never ready, or a cut is missing (by_case.py's
rules). A try **fails** when the page has fewer frames whole than its cycle or is not done in 120 s.

**Predictions**:

* The fix: **0 failed tries** in both cycles. Any failed fix try refutes it. Its wait at the change (by_case.py's
  `wait_at_change`) is about the drop, 15–45 s (*theory*: the drop's 20 s less what Android's own move to cellular cuts,
  plus the throttle's delay after about 20 refused dials, up to about 20 s), so done well inside 120 s.
* The release: fails as in §9 there, most fills and some reads (12 of 14 and 5 of 14 then). Fewer failures do not refute
  the fix; they would say Android moved the default to cellular sooner in this run.

### Results, 2026-12-26 (*measured*)

Run 51922837107 at `9416ca18a`, as registered at `85aae7fb3` (a dry run of two rounds, 51920366687, ran first and
changed nothing). Fixtures as the protocol names them: WebView 162.0.8232.0 on `sdk_gphone64_x86_64`
`BE2A.250530.026.F3`, the probe `d35418e5…`, the cutter `c73a9c50…`, the series `96c8bf86…`. Rows:
[`raw/a-frame-lost-in-an-outage/owed-past-redials-51922837107-9416ca18a/`](raw/a-frame-lost-in-an-outage/owed-past-redials-51922837107-9416ca18a/)
(`tries.jsonl`, `read.jsonl` from `pages.py read`, `rows/`); logcat and the emulator's log are in the run's artifact.

**Voids**: 9 of 60 (*corrected 2026-12-26*, was 10: `read.jsonl` counts 9), each "start not WIFI in 90 s" (rounds 8 and 9 whole, one try of round 10): Android kept Wi-Fi off
the default after a drop, as in §9 there.

| cycle | variant | tries | failed | why | wait at the change, median (range), s |
| --- | --- | --- | --- | --- | --- |
| read | release | 13 | **6** | 22–37 of 40 frames whole | 20.1 (20.1–20.1) |
| read | fix | 13 | **0** | — | 20.1 (17.9–22.5) |
| fill | release | 13 | **10** | not done in 120 s | 20.2 (13.4–20.4) |
| fill | fix | 12 | **0** | — | 18.1 (17.5–23.3) |

**Verdict** (scope: this emulator, one runner, the lab's page, a silent Wi-Fi of 20 s with mobile data up): **the fix
ends every try**, 0 of 25 failed where the release failed 16 of 26. Both predictions hold: the release failed as it did
in §9 there (12 of 14 fills and 5 of 14 reads then, 10 of 13 and 6 of 13 now), and every fix try finished with every
frame, its wait within the predicted 15–45 s. The waits of the release's tries that finished are not a comparison: they
are only the tries Android or the drop's end rescued before the sixth dial.

**How the fix got through** (*measured*, from the page's events): 6 to 11 dials a try (median 10). In a fill, the
first two to four re-dials took up to 4 s each, the browser ending a handshake into the silent path itself. After that, dials were
refused within 0.05–0.46 s and started 1 s apart, until one opened when Wi-Fi came back or Android moved the default:
1 or 2 resumes a try. The release stopped after the sixth re-dial. The throttle's delay did not show at these counts.

**Where the host saturates**: not read; the runner's CPU was not sampled. The shaped 20 Mbit/s link binds every fill.
Nothing here is claimed for a phone, a real radio, an outage longer than 20 s (the dials' cost there is the theory
above), or the product's viewer. The viewer already asked a lost frame again (shape A), so its reader lost no frame
for good before this change either. What changes for that reader is that nothing is failed and re-wanted, and the
downloader dials on its own (*by reading*).

**For the owner, in plain words**: when Wi-Fi goes quiet without the phone noticing and mobile data is still there, the
page used to try six times in about ten seconds and then give up on every image it was still fetching. The lab's page
then never got them, even after Wi-Fi came back. Now it keeps trying about once a second, and it gets every image
within a few seconds of a network working again. On this emulator it lost nothing in 25 tries, where the old page
lost images in 16 of 26. On a network that never comes back, the page now waits, showing what it already has, and
keeps trying until the reader leaves. The browser itself slows the tries down the longer the outage lasts.
