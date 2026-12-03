# When the hand moves faster than the pictures

Row SCROLL-UX, 2026-12-03, for Amendment 11's open question: *what should the reader feel on a very fast scroll, before its
mechanism*. One page; the sources are below it, quoted. Labels: **source** (quoted), **measured** (a row of this project timed
it), **derived** (arithmetic or the model [`feel.py`](feel.py) on measured inputs; its output [`feel-out.md`](feel-out.md)),
**theory**, **assumed**. Nothing was built, run in a browser or timed for this page. SCROLL-FEEL's build (`claude/scroll-feel`)
is where these candidates are tried by hand.

## The answer, short

__ANSWER__

## What a reader should be able to say, most important first

1. **"The number is the picture."** Whatever is on the screen is the slice the label names; a slice is never shown under
   another's number, and the slider's thumb never claims a place the picture has not reached without saying so.
2. **"At my reading pace I see every slice."** Already decided (Amendment 11): no slice is passed unseen while a reader reads.
3. **"When I stop, I am there."** The slice under the hand is on the screen a moment after the hand stops, not after a backlog
   drains, and nothing moves afterwards on its own.
4. **"The picture moves with my hand."** In a burst the picture keeps moving and does not freeze; on a flick it does not trail
   far behind, and it never runs backwards.

Why this order: 1 is safety, a wrong label is a wrong reading; 2 is decided; 3 is where every outside field converges (below);
4 is comfort, and the only promise a very fast scroll can break without harm to a reading.

## When the hand outruns the pictures at all

__WHEN__

## What others paint when the picture is late

__OTHERS__

## The candidates

SCROLL-FEEL's four modes, each read against the promises at a reader's pace, in a burst and far past it. *Every* has two
readings, both shown: **held** (IHE's own note: input taken at the rate slices are painted, the hand loses distance) and
**trailing** (SCROLL-FEEL's line: the hand's place kept, the picture catching up after).

| candidate | what the reader sees when late | label | promise 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- | --- |
| **newest** (today's controller) | the last slice painted stays until the slice under the hand is ready; slices passed are never painted | today names the slice asked, not the one painted (a bug, step 1 of `ask-model.md` §13.4 fixes it under every option) | after step 1 | yes at a reading pace; fails once the decoders fall behind | yes, about one decode | no: the picture freezes for most of a flick |
| **every, held** | every slice in order, at the pace they are ready; steps the hand makes beyond the next slice are not taken | the slice painted | yes | yes | yes, by construction: the reader is where the picture is | the picture moves; the hand covers less ground than it asked |
| **every, trailing** | every slice in order; the hand's place runs ahead and the picture catches up after the stop | the slice painted, the hand's place beside it | yes, if both are shown | yes | **no**: the picture goes on moving after the hand stops, a second after a flick | moves, but trails |
| **close** (`?lag=`, 150 ms) | every slice while the picture is within the lag of the hand; past it, the fewest slices skipped, evenly, to stay within it; at a stop, the slice under the hand | the slice painted, the hand's place beside it | yes | yes on a device that keeps a reader's pace; on a first pass over a slow link it would skip at a reading pace (below) | yes, within about the lag | yes |
| **nearest** | at each moment the held slice nearest the hand, replaced as nearer ones come | the slice painted, its own number | yes, if every number follows the picture | yes at a reading pace | yes, about one decode | moves, in uneven jumps; it can step backwards where a nearer slice behind the hand is held |

The model, on the phone's measured decoders (three, 134 ms a slice alone, about 22 a second together; derived, `feel.py`,
the 7 slices ahead already decoded from the device's cache, a 60 Hz display assumed):

__TABLE__

## The drawing

A flick of 40 slices at 60 a second on the phone (derived, the model above); time runs right, one character about 50 ms.

```
__DRAWING__
```

## Recommended, and its other side

__RECOMMENDED__

## Fixtures and limits

__LIMITS__

## Sources

__SOURCES__

## In plain words, for the owner

__PLAIN__
