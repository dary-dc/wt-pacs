# Does the native client's plan ask for and show what the browser's does

**Question.** Given the same gestures and the same arrivals, does the Rust client's plan (`client/native/src/view.rs`
and the view loop of `client/native/src/window.rs`) ask for the same frames in the same order, and show the same
frames, as the release's planner (`client/view/controller.js`, `store.js`, `presets.js`)?

**Decides.** If the same: the script-engine route and React Native lose what sets them apart (the planner kept), and an
app with no web page needs no script engine. If it differs in cases a reader meets: the list of those cases, each
with the Rust lines it would take, is the price, set against an engine's. If it lacks a whole behaviour of the
release: named as such.

*Compared at `claude/release-v0` `2b7610d05` (2026-12-25), which does not hold the one downloader (PR 861, open): the
browser's side here is the release's downloader as it stands, not PR 861's.* No plan is changed by this row.

## 1. Theory, written before any run (2026-12-25)

Read from the code at that commit. "Browser" is the controller and its frame store; "Rust" is `Store::want`,
`Store::put` and the view loop that calls them (`Viewer::run`, `Viewer::ask`, `Look::apply`).

**What each plan is.**

* *Browser.* On every `show(i)` the controller builds one order (`wantOrder`): the frame shown, then the rest nearest
  first. At rest (`toward = 0`) the later of two frames at equal distance goes first. Two steps the same way set a
  direction: from then on the order holds three frames ahead for each one behind (`AHEAD_PER_BEHIND = 3`). A one-frame
  turn puts the frames already held first, so a rock fetches nothing twice. The order is cut to the preset's `decode`,
  and at most the memory window in frames. The store sends its misses (not held, not withheld) to the downloader only when
  they differ from those last sent. Over budget it drops a frame outside the want first, then the farthest, and the
  earlier one at equal distance. `show` wraps: past the last frame is frame 0.
* *Rust.* On every gesture that moves the frame, `Store::want(near, count, frame_bytes)` lists the frames
  nearest first, the later first at equal distance, as many as the budget holds, less those held. There is no
  direction, no preset, no withheld set. A step is clamped at both ends. Over budget the store drops the farthest
  frame that has been written to the cache, never the one shown, and the earlier one at equal distance.

**Expected, gesture by gesture** (*theory*; a series of `n` frames, a memory window of `B` frames, the default
preset *nearby*, one frame a group, no level pictures):

| # | gesture | asked | shown |
| --- | --- | --- | --- |
| T1 | open at frame 0 | the same: 0, 1, …, B−1 | the same |
| T2 | one step forward from rest | the same: the order is still the rest order | the same |
| T3 | steady scroll forward, B < n | **differs from the second step**: the browser's window is three ahead to one behind, the Rust window is symmetric, so the browser asks further ahead and the Rust asks frames behind that the browser leaves out | the same while each frame shown is already held. Where the reader outruns the arrivals, the browser shows more frames ahead on time |
| T4 | fast scroll (steps faster than arrivals) | as T3, and both re-plan on every step | the same frames painted on arrival when current. Which frames are already held when reached differs as in T3 |
| T5 | reverse after a scroll | **differs**: on the turn the browser keeps the held frames first and its old direction for one step, then takes the new direction. The Rust is symmetric throughout | the same while held |
| T6 | a jump (from rest or mid-scroll) | the same from rest (*corrected 2026-12-25, by the review*: true for one jump only. The browser counts a jump as a step of its sign, so two jumps the same way set a direction, and a wrap past the last frame as a step of −(n−1); measured in §6's two slices compared). Mid-scroll the browser's direction stays set, so its order after the jump is the directional one: **differs** | the same |
| T7 | a step past either end | **differs**: the browser wraps to the other end and plans there, the Rust stays at the end | **differs**: the browser shows frame 0 after n−1 |
| T8 | a lost link and its return | *Corrected 2026-12-25, by the review*: this said "the planners do not see the link: the same as without it". That holds for a loss one dial mends, the rig's case: the arrivals move later and the re-ask is each downloader's (§2). A loss longer than one dial the browser's controller sees and the Rust window does not survive (§4, *read*) | the same for a loss one dial mends |
| T9 | little memory (B of a few frames) | as T3 to T6. Eviction differs when a direction is set: the browser drops what is outside its asymmetric want first | follows from the asked |
| T10 | B ≥ n (the series fits) | both want the whole series. The order differs in direction as T3 until the fill ends, then nothing is asked | the same once filled |

**Whole behaviours the Rust plan lacks** (*read*, nothing to run): the presets (*on demand* asks only the frame shown;
*wider* and *whole series* keep coded frames past the memory window), grouped series (a group held and let go whole),
level pictures (the resolution preview before the whole frame), the optimal-quality slice asked exact, and the withheld set
(the browser never asks again for a frame refused or failing its check; the Rust's next want asks for it again, and
it keeps the last picture where the browser clears the canvas).

**Predicted verdict** (*theory*): the second outcome (it differs in cases a reader meets: T3–T7, T9) and the third
(it lacks whole behaviours: presets, groups, levels, exact on request, withheld).

## 2. The rig (2026-12-25)

[`lab/plan-parity/`](../../../lab/plan-parity/): one gesture list as data ([`gestures.json`](../../../lab/plan-parity/gestures.json),
16 cases), run through both plans by [`rig.mjs`](../../../lab/plan-parity/rig.mjs). The browser's side is the release's
`Controller` and `FrameStore` in Node, with a recording paint, and the store's misses caught where its downloader would
get them. The Rust's side is `view::Store` behind `plan-probe` (a lab crate, one command a line), which re-states the
window's view loop: clamp the step, ask on a move, paint the frame if it is held, put an arrival and paint it if it is current.
Both run over **one stand-in downloader** in virtual time. It asks the want's frames in its order, four at a time, each
arriving 10 ms after its ask (40 ms in two cases). A replacing want leaves the asks in flight to land. A lost link loses them
and asks nothing until it is back. The two lists for each case: frames asked, in order, and frames shown, with their times. Rows:
[`rows.json`](../../../lab/plan-parity/rows.json).

[`wire.mjs`](../../../lab/plan-parity/wire.mjs) then runs one want sequence through each **downloader's records**: the
release's `client/transport/downloader.js` in Node over a stand-in transport, as its own tests run it, against the
Rust's `view::Asking` (`plan-probe --asking 4`). The server model is the same for both: asks and fill frames are sent
in the order asked, and an ask ends a running fill. The lists are the wire messages and the frames delivered, eight cases. Rows:
[`wire-rows.json`](../../../lab/plan-parity/wire-rows.json).

*Run:* `INGEST_BUILD=… cargo build -p plan-parity` from `lab/` (needs `ingest/tools.sh`'s build, as the native
client's `decode` feature does), then `node lab/plan-parity/rig.mjs --expect lab/plan-parity/rows.json` and
`node lab/plan-parity/wire.mjs --expect lab/plan-parity/wire-rows.json`. Each exits 1 when either plan's lists move.

*Checked by mutation* (each reverted, 2026-12-25): browser `AHEAD_PER_BEHIND` 3 → 2 turns seven cases red. Rust
`Store::put` evicting the later frame at equal distance turns four red. Rust `Store::want` taking the earlier frame
first turns eight red. In the wire: browser `inRun >= askDepth` → `>` turns one red, and Rust `Asking::next` allowing
`depth + 1` asks turns one red. A first browser mutant (`at < askDepth` in the regrouping of a replaced want) left every
case green: that path is not covered.

**Fixtures and limits.** Synthetic series of 60 frames (20 in one case), every frame the same size, one frame a group, no
level pictures, no optimal-quality series. The memory window is set in frames, the same on both sides (16, 8, 3 or 32). The
defaults differ: the Rust window's 64 MiB against the browser's 256 MiB, and 8 asks against 4 (§4). Nothing here is timed:
the clock is virtual, so a "ms" is a step of the stand-in, never a reader's wait. The stand-in downloader has no cache and
no keep part, so the *wider* preset's asked count (184) is the stand-in asking again what the browser would keep coded:
it is not the browser's. The Rust's view loop is re-stated in `plan-probe`, so a change to `window.rs` alone does not turn the rig red;
`view.rs` is run as built. No decoder, paint or real link: the stand-in loses and restores the link itself, so neither
side's re-dial runs, and a loss longer than one dial is *read* only (§4). The brief's gesture list named a preset
change; the rig runs two presets from the open and changes none mid-session. The Rust has no preset, so such a case
could part no further than *on demand* and *wider* do. The browser side does not hold the one downloader (PR 861).

## 3. Results (2026-12-25, *measured* on the rig, at `2b7610d05`)

**The planner** (`rig.mjs`; *asked*: count, and the first place the lists part; *shown*: the frames painted):

| case | asked, browser / Rust | first difference in asked | shown | theory |
| --- | --- | --- | --- | --- |
| open | 16 / 16 | none | same | T1 held |
| step at rest | 16 / 16 | none | same | T2 held |
| steady scroll, 16 frames | 42 / 39 | at 39: the browser asks 39–41, three more ahead | same | T3 held. Not shown: 3 frames more fetched |
| fast scroll, 40 ms | 48 / 46 | at 28: the browser asks 28–31, the Rust 31–34 | **browser 25 painted, Rust 21**: the browser had 20–23 when the reader reached them; on the landing frame the Rust painted 20 ms sooner | T4 held |
| reverse | 32 / 26 | at 21: the browser asks 21–23 ahead, then turns; the Rust goes for 4…0 | same | T5 held |
| rock | 18 / 16 | at 16 | same | T5 held |
| jump from rest | 32 / 32 | none | same | T6 held |
| jump mid-scroll | 33 / 32 | at 16 | same | T6 held |
| past the last frame | 48 / 32 | at 32: the browser wraps to 0 and asks around it | **browser shows 0, 1; the Rust stays on 59** | T7 held |
| before the first frame | 32 / 16 | at 16: the browser wraps to 59 | **browser shows 59; the Rust stays on 0** | T7 held |
| lost link and return | 33 / 29 | at 17: the browser asks 16 again, which was in flight at the loss | same | T8 held for a loss one dial mends (*corrected 2026-12-25*: this said "the loss adds nothing of its own", which a loss longer than one dial refutes, §4) |
| 3 frames of memory | 21 / 21 | none | same frames; **the browser shows 8 one arrival later** (the turn keeps 9–11 first, so 8 is not asked until the next step) | T9: not predicted for this case |
| 8 frames of memory | 24 / 22 | at 15 | same | T9 held |
| 20 frames, window 32, scrolled during the fill | 20 / 20 | none | same | **T10 missed**: the order from frame 0 has one side, and the frames behind are held, so the direction changes nothing |
| *on demand* | 6 / 16 | at 6 | same frames; the browser's each painted on arrival | whole behaviour, as read |
| *wider* | (stand-in) / 16 | at 16 | same | whole behaviour, as read |

**The wire** (`wire.mjs`, at four asks each): the two downloaders send the **same messages and deliver the same frames** in
six of the eight cases: an ascending want (one fill), a nearest-first want, a jump during a fill, an ascending want after
a nearest-first one, a want with holes, and a descending want. They part in two, every frame delivered in the same order:
a short ascending want (`0,1,2`: three asks in the browser, one fill in the Rust, which fills any ascending want of two or
more) and an ascending head and then a gap (`0–7, 20–23`: two fills in the browser, twelve asks in the Rust, which fills
only a want ascending all through). The second is the shape of the browser's directional want (§1). The Rust's symmetric
want never takes it.

## 4. Verdict, scope and price (2026-12-25)

**The second outcome and the third.** The Rust's records take the browser's wants to the wire as the browser does,
apart from when a run becomes a fill. Its **planner differs in cases a reader meets**, and it **lacks whole behaviours
of the release**. *Scope:* the rig's synthetic series, a window set in frames, a virtual clock, one stand-in downloader;
the release without PR 861.

What it differs in, with the Rust it would take (*estimate*: the browser's own lines for each, measured by count, as a
guide to the Rust; nothing written):

| difference a reader meets | found by | the Rust it would take |
| --- | --- | --- |
| no reading direction: a symmetric window, so a fast reader outruns it sooner (in the fast scroll, 23 of the 39 frames passed painted by the browser, 19 by the Rust; *corrected 2026-12-25*: this said "4 of 24 frames") and a turn asks again | rig, fast scroll, reverse | `wantOrder`'s direction and turn rule, 23 lines of JavaScript, and 8 in `show`: about 30 lines in `Store::want` and the view loop |
| the ends clamp where the browser wraps | rig, both end cases | one line in `Look::apply`, if wrapping is wanted on a phone. That is a choice for the screens, not a defect |
| eviction ignores the want | read (`#farthest`); no case parts on it alone, but it shapes the asked lists of 5 of the 16 cases, each with a direction set (the review's mutant, `#farthest` ignoring the want) | about 6 lines: `Store::put` given the want |
| a fill only for a want ascending all through | wire, two cases | about 5 lines in `Asking::next`; without a direction it is not reached |
| a loss longer than one dial: the browser re-dials six times, a second apart, then fails the frames as lost and its controller asks them again a second later for as long as it wants them. The Rust window dials once; a failed dial ends its downloader with an error, and that ends the process: the app closes on a reader in a lift | read at `2b7610d05` (`downloader.js` `resume` and `live`, `controller.js` `refused`, `view.rs` `redialling`, `window.rs` `on_thread`); the rig's stand-in runs neither | the browser's: `resume` (25 lines), `live` and `DialError` (15), `refused`'s lost branch (6). The Rust: about 8 lines in `redialling`, the dial tried again a second apart while the want is not empty. Its want lives on in its `watch`, so no re-want path is needed (*theory*). Not read: how long a dial on a dark path takes to fail there |
| defaults: 64 MiB and 8 asks against 256 MiB and 4 | read (`window.rs` arguments, `controller.js`, `downloader.js`) | two constants, or the memory rule (`design.md` Open 6) |

What it lacks whole (*read*, no case can run them): the **presets** (*on demand* in about 5 lines; the keep part of
*wider* and *whole series* needs a keep kind in the downloader and the cache to hold coded frames, about 29 lines of
`downloader.js` touch it today); **grouped series** (whole groups held and let go; whether the Rust decoder decodes a
group's chain is not read); **level pictures** (17 lines of the controller; the decoder side not read); the
**optimal-quality slice asked exact** (68 lines of the controller); the **withheld set** (a frame refused or failing its
check is asked again by the Rust's next want, and its last picture stays where the browser clears the canvas). The
**one downloader** (PR 861) is not in either side compared.

*How it serves the value statement:* it puts a number of lines on keeping the reader's frames coming in a no-web-page app:
about 60 for the reader-facing differences (*corrected 2026-12-25*: about 50 before the loss's row) and a few hundred for the whole behaviours, against carrying a script engine.

## 5. For the owner, in plain words

We ran the same scroll, jump, turn, lost link and small-memory cases through the browser's planner and through the Rust
client's, over one fake network. The part that turns a list of wanted frames into network messages is a near copy. It
agrees in six of eight cases and delivers the same frames in all eight. The planner itself is not a copy. It has no sense of
reading direction, so a fast reader gets ahead of it sooner (of the 39 frames our fast scroll passed, the browser had 23
ready and the Rust 19). When the network is gone for longer than one reconnect, as in a lift, the browser keeps trying and
the Rust app closes. It stops at the first and last frame where the browser wraps around. It has none of the
data presets, grouped series, preview levels or "show this slice lossless". So it is not true today that a no-web-page app
gets the browser's behaviour for free. The reader-facing differences are small to close (about 60 lines of Rust by our
estimate). The missing behaviours are larger (a few hundred lines). That is the price to set against putting a script
engine in the app. Nothing here measures speed on a phone. Your decision is only whether that price is worth paying instead
of an engine, when the app routes are ordered again.

## 6. Review's three cases (2026-12-25, *measured* on the rig, at `2b7610d05`)

Added by the blind review, cases 17 to 19 of [`gestures.json`](../../../lab/plan-parity/gestures.json), its predictions
pushed before the run (the review's findings, in the work ledger).
Same rig, fixtures and limits as §2; the first 16 rows reproduce unchanged.

| case | asked, browser / Rust | first difference in asked | shown | covered by §4 |
| --- | --- | --- | --- | --- |
| a jump during a lost link (scroll to 8, lost at 700, jump to 45 at 800, back at 1300) | 35 / 32 | at 16: the scroll's window ahead (as the steady scroll), then the directional order at 45 | same; 45 painted at 1310 in both | yes: no reading direction |
| fast scroll backward from the last frame (40 ms) | 64 / 60 | at 44 | **browser 23 frames painted on the way, Rust 19**, as forward; the Rust painted the landing frame 20 ms sooner | yes: no reading direction, no worse going down |
| two slices compared (jumps 10, 50, 10, 50, then two steps; 8 frames of memory) | 41 / 41 | at 19: two jumps the same way set the browser's direction, kept through the jumps back | same | yes: no reading direction |

Not run by the rig, *read*: a loss longer than one dial. The browser's downloader re-dials up to six times, a second
apart, then tells the controller the frames are lost, and the controller asks them again a second later for as long as it
wants them (`controller.js` `refused`). The Rust window dials once when a session ends; a failed dial ends its downloader
with an error, which ends the process (`view.rs` `redialling`, `window.rs` `on_thread`). §1's T8 ("the planners do not
see the link") does not hold for the browser's: corrected in place, and the difference is in §4's table.
