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
| T6 | a jump (from rest or mid-scroll) | the same from rest. Mid-scroll the browser's direction stays set, so its order after the jump is the directional one: **differs** | the same |
| T7 | a step past either end | **differs**: the browser wraps to the other end and plans there, the Rust stays at the end | **differs**: the browser shows frame 0 after n−1 |
| T8 | a lost link and its return | the planners do not see the link: the same as without it, with the arrivals moved later. The re-ask is each downloader's (§2) | the same |
| T9 | little memory (B of a few frames) | as T3 to T6. Eviction differs when a direction is set: the browser drops what is outside its asymmetric want first | follows from the asked |
| T10 | B ≥ n (the series fits) | both want the whole series. The order differs in direction as T3 until the fill ends, then nothing is asked | the same once filled |

**Whole behaviours the Rust plan lacks** (*read*, nothing to run): the presets (*on demand* asks only the frame shown;
*wider* and *whole series* keep coded frames past the memory window), grouped series (a group held and let go whole),
level pictures (the resolution preview before the whole frame), the optimal-quality slice asked exact, and the withheld set
(the browser never asks again for a frame refused or failing its check; the Rust's next want asks for it again, and
it keeps the last picture where the browser clears the canvas).

**Predicted verdict** (*theory*): the second outcome (it differs in cases a reader meets: T3–T7, T9) and the third
(it lacks whole behaviours: presets, groups, levels, exact on request, withheld).
