# What *nearby* holds, against what it was designed to hold

**Question** (the owner, 2026-12-24): what *nearby* holds in memory, seen with `?strip=1`, does not follow what was
designed. **Decides:** the window's rule at its edges, what keeps the frames ahead decoded, and its fix. Written by the
session that built the fix, 2026-12-24; nothing here was pre-registered, and every number is *derived* (node 22, the real
controller, store and downloader over `client/view/window.test.mjs`'s stand-in transport and decoders), none *measured*.

## 1 · The promise

Written first (`30a0ae86c`, before the fix), from [`ask-model.md`](ask-model.md) §15 and [`../../adr/asking-policy.md`](../../adr/asking-policy.md) §4,
for a window of W frames (the memory window, `?held=N` on `claude/nearby-small-window`) over a series of n:

* W ≥ n: every frame, the last partial group's included.
* W < n: exactly W frames, in one run around the reader; none outside it.
* Once two steps agree on a direction: ⌊(W + 1)/4⌋ behind, the rest ahead, a side the series ends giving its share to the
  other (W 15: 4 behind, 10 ahead). Before that, and after a one-step turn: the run and its length only.

*Corrected 2026-12-24:* this page's first version added, with the fix, a fourth line, "in groups, reading toward the lower
frames: the run, its length, and the next frame ahead; its split is not promised", and `window.test.mjs` was relaxed to
it, so §2 read "every place matches". That line was not written first: it described what the fix does. The test holds
the promise above, as written first, and names the downward split in groups **design** (§2, *the one design left*).

`window.test.mjs`, *the window held at every frame is the one promised*, checks that at rest at every frame of a 50-frame
series, read up, then down, then End, Home, a jump to 30 and End, for every W from 4 to 50, at g 1 and g 8 (9 588 places).
`WINDOW_ROWS=1` prints each place with its `?strip=1` cells. Each mismatch is named **fault** or **design**; a design
mismatch is an expected list whose count the test asserts, so a change in it fails.

## 2 · The release against it, and the fix

**The release** (`claude/release-v0` `8d8f81d40`; rows [`raw/nearby-window/release-8d8f81d40.jsonl`](raw/nearby-window/release-8d8f81d40.jsonl)).
At g 1 every place matches. At g 8, of 4 794 places:

| mismatch | places | what | named |
| --- | ---: | --- | --- |
| over | 1 224 | W < 16: the store's floor of two groups holds 16 (W 4: 12 frames past the window) | design, against the memory window |
| split | 1 582 | the window counted in groups: on a group's first frame nothing behind, on its last 8 ahead (W 15) | design (the question's (c)) |
| short | 394 | W 17–23: two groups, 16 frames; W 49–50: frames 48, 49 never wanted (the latent fault `design.md` named) | fault |
| strays | 48 | at the series' end the last group is 2 frames, so the window is 10; 6 frames of the place before stay held | fault (the question's (a)) |

The strip at End after Home, W 15, g 8 (`3` held): release `00000000003333330000000000000000000000003333333333` (10 to 15
and 40 to 49), the fix `00000000000000000000000000000000000333333333333333` (35 to 49).

**The fix** (`claude/nearby-strip-design`): the window is counted in frames at every group length, one rule for g 1 and
g 8. `wantOrder` orders frames (its group branch goes); `windowOf` (in place of `decodedCount`) takes the order's first W,
and in groups, where the frames below the reader are ahead or no side is, rests the run's lowest frame on a keyframe: its
group's, the frames above giving their places, or where too few can, the next group's when the order fills W from there.
The downloader decodes a group from its keyframe only up to its last frame wanted (`wholeGroups(…, true)` for the want and
the fill; an ask still takes its whole group). The store's budget is W: the floor of two groups goes. After a one-step turn
the frames held stay as they are (rounded again, a rock over a group's edge fetched at every step).

Why the keyframe: a group is decoded upward from its keyframe, so reading up the run's top grows a frame a step on the
decoder's chain, and reading down a group entered at its top is decoded whole; a run that cut it would let go frames it
must decode again a step later (*derived*: without the rounding, a pass down at W 15 put 30 frames on the wire again).

**After it** (rows [`raw/nearby-window/window-in-frames.jsonl`](raw/nearby-window/window-in-frames.jsonl), recorded
against the promise of §1): at g 1 every place matches; at g 8 every place but **split at 1 153**, every one reading down
(the first, W 4 at frame 47), named design below; no over, short, strays or not-here; never more than W held.
*Corrected 2026-12-24:* the first version said "every place matches at g 1 and g 8", against the relaxed promise (§1). Frames decoded and on the wire, a pass up then down from frame 0, release
→ fix: g 8 W 15, 34 + 40 → 35 + 36; W 24, 26 + 32 → 26 + 26; W 50, 2 + 0 → 0 + 0; g 1 W 15, 35 + 35 both.

**The one design left: the split reading down in groups** (1 153 places at g 8, asserted). Reading down in groups the
frames ahead start on a keyframe, so the split is not three ahead for one behind: at W 15, g 8, from a
group's top frame to its keyframe 14, 13, …, 8 and 7 ahead (10 promised), 10.5 on average. Reading up it is exactly 4
behind and 10 ahead. Whether reading down should hold 3:1 instead (cutting a group, so a frame let go is decoded again a
step later, from the device's cache) is the owner's (*In plain words*).

**The one cost.** Near the series' top, reading down, a window that cannot reach its keyframe within W decodes fewer than
g frames it lets go, once a pass: at W 15, frame 32 at frame 47 (*derived*; `window.test.mjs`'s pass test holds it under g).

**Mutants** (each against `window.test.mjs`, `controller.test.mjs`, `presets.test.mjs`; all killed): no keyframe rounding;
round up always; round up past the reader's next frame; round up to a short window; rounded after a one-step turn; the
want decoded to the group's end; the fill to the group's end; the store's floor of two groups back. `windowOf` rounds only
where the frames below are ahead (`toward < 0`): with no direction yet the 9 588 places are the same either way.
The promise test's design list, each assertion against a mutant (the promise test alone): rounding reading up too gives
2 857 split places (the count fails; with the count set to 2 857, *reading down only* fails); no rounding gives 0 (the count
fails); two ahead for one behind gives 2 110 split places at g 1 (the fault list fails). Rerecorded against the promise of §1
on 2026-12-24, the rows' `held` and `strip` are those of the first version at all 9 588 places; `promised` and `kinds` moved.

**The scripted session's reference.** `controller.test.mjs`'s scripted session in groups (g 4) was recorded on the fix.
Its claim is that computing the order on a want gives what computing it on every frame landed gives; its reference is
re-derived from a variant of the fixed controller whose `#filling()` calls `want()` on every frame landed: at g 1 and g 4
the variant gives the recorded wants and progress exactly, and fails *frames landing compute no want order*, as it must.

## 3 · A play outrunning the decoded frames (the question's (b))

**Stand-in** (`lab/nearby-window/play.mjs`, rows [`raw/nearby-window/play.jsonl`](raw/nearby-window/play.jsonl)): frames
1 to 39 at 100 ms a step, W 15, g 8 and g 1, each decode a timer of 10 to 400 ms, two outstanding a decoder, the wire
instant, both trees. Where the decoders' rate (2 × decoders ÷ decode time) is above the play's 10 a second, every step's
frame was held and none decoded behind the reader, in all 14 such runs. At 400 ms and one decoder (5 a second) the reader
outran: 17 to 18 of 39 steps not held, 8 to 9 frames decoded after the reader passed them, the same on both trees and at g 1:
those frames were dispatched while ahead (two outstanding a decoder). Putting the decode part's frames ahead first in its
order changed nothing there (tried, not kept).

**Verdict, with its scope:** in the stand-in, the want's order and the downloader's queue keep the frames ahead decoded
whenever decode outpaces the play; the lag the owner saw is not reproduced without a slower decode. The stand-in lacks what
the product's play pays: the cache's reads, the hand-over to the view worker, a real decoder's chain, the ack, the paint.
Where the time goes on the product is **owed**, on a machine whose decode outpaces the play (§4).

## 4 · Owed

* *Measured since* ([`play-outruns-decode.md`](play-outruns-decode.md)): decode-bound. The product's play, timed per frame (cache read, hand-over, decode, ack, paint, and the order owed groups are asked),
  `?strip=1` with `?held=15`, a 50-frame tomosynthesis series at g 8, a row appended to the work ledger.
* The strip in the viewer after the fix (here the strip is the node stand-in's `strip()`, the same function the page reads).

## Limits

One series length (50), two group lengths (1, 8), every W from 4 to 50; stand-in transport and decoders, no cache, no link,
no paint; node 22 on a 4-core cloud container. Times in §3 are timers chosen, not decodes: they order events, they are
not a phone's or a browser's.

## In plain words, for the owner

With frames grouped in eights, *nearby* held its frames by whole groups: two groups at least, so sometimes more than its
memory, a lopsided share around you, and at the series' end a short window with frames from where you were before. It
now holds exactly the frames the memory allows, three ahead for one behind when you read upward; reading downward the
frames ahead begin at a group's first frame, because that is where its decoding begins, so the share swings between 7 and
14 ahead. That is a mismatch with the design, kept as a design choice for you: holding three ahead for one behind reading
down would cut a group, and the frames it lets go would be decoded again a step later. It decodes no more than before,
and fewer reading down. The play that fell behind was not reproduced here
unless decoding is slower than the play; it needs the real viewer to say where its time goes.
