# When the hand moves faster than the pictures

Row SCROLL-UX, 2026-12-03, for Amendment 11's open question: *what should the reader feel on a very fast scroll, before its
mechanism*. One page; the sources are below it, quoted. Labels: **source** (quoted), **measured** (a row of this project timed
it), **derived** (arithmetic or the model [`feel.py`](feel.py) on measured inputs; its output [`feel-out.md`](feel-out.md)),
**theory**, **assumed**. Nothing was built, run in a browser or timed for this page. SCROLL-FEEL's build (`claude/scroll-feel`)
is where these candidates are tried by hand.

## The answer, short

* **Recommended: every slice, held, at every speed** (IHE's own note, `ask-model.md` §13.7 O1 (d), SCROLL-FEEL's `every` with the
  hand's extra steps not taken): the picture shows each slice in turn as fast as the device paints them; a step the hand makes
  before the next slice is on screen is not taken; the label, the slider and the picture never part; when the hand stops, the
  picture is already there.
* **Its other side**: on a flick faster than the device paints, the hand covers less ground than it asked: half of a 40-slice
  flick at 60 a second on the phone (derived). Every field outside breast imaging, and Cornerstone3D (with OHIF on it), follow the
  hand instead and skip. If the owner's trial finds held flicks sticky, the candidate is `close` past a hand speed of about
  30 a second (the fastest reading pace measured, S4), not `newest`.
* **The four promises** below decide it; **when it matters at all**: on the phone reading from the device, never at a reader's
  pace and not in a burst (every candidate paints the same, derived); only a hand held past ~22 a second, or a first pass over a
  slow link, tells them apart.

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

* **On the phone, from the device's cache.** The three decoders paint about 22 view slices a second (measured, one phone).
  Readers read at 5.4 to 9.4 slices a second by hand (S-A, measured on nine radiologists, MR), 6 ± 2 (S-W, chest CT), and DBT's
  fixations give 3.8 slices in 405 ms, about 9.4 a second (derived from S-Z). A burst at S4's detection pace, 25 a second for 8
  slices, is absorbed by the 7 slices decoded ahead: **every candidate paints every slice at a reading pace and in a burst**
  (derived, the model's first two tables). They part only when the hand stays above ~22 a second for longer than the window
  ahead lasts, or flicks.
* **On a first pass over a slow link.** A view slice is 0.464 MB coded (`dbts_b1`): 20 Mbit/s brings about 5.4 a second, below a
  reading pace (derived). Here every candidate but *held* either skips at a reading pace (`newest`, `nearest`, `close`), which
  Amendment 11 rules out, or trails (`every, trailing`). This is the case IHE's note answers: "show all slices rather than
  scrolling faster".
* **On a desktop**: its decode rate from the cache is not measured. If it paints at the display's 60 a second, the candidates
  coincide for every hand but a wheel spun past 60 steps a second (theory).
* **Ultrasound clips** that fit in memory paint from the store with no decode: the candidates differ only while the clip opens
  and for a hand faster than the display (`ask-model.md` §13.7, *O1 on an ultrasound clip*).

## What others paint when the picture is late

| where | what is painted while the target is late | slices in between | when the hand stops |
| --- | --- | --- | --- |
| Cornerstone3D (the web library under OHIF) | the last picture; a frame that lands after the reader moved on is not drawn: "in case the user has already scrolled away to another image. In that case, do not render this image." | skipped: an uncached target waits on a 40 ms timer each step resets, "to avoid firing multiple scroll events for the images that might happen to be passing by (as a result of infinite scrolling)" | the target loads 40 ms after the last step |
| OHIF | as Cornerstone3D, and after 50 ms the old picture is veiled half black with "Loading..." | skipped | the slice number and scrollbar follow the painted frame (`STACK_NEW_IMAGE`), not the target |
| Weasis (desktop) | each step decodes before the next is handled (`future.get(45, TimeUnit.SECONDS)`): the picture and the slider stay in step, late | none skipped | the picture is where the slider is |
| dwv | a step past the loaded slices is refused: "do no send invalid positionchange event: avoid empty repaint" | none skipped; the hand's step is lost | the picture is where the index is |
| three commercial viewers' public help (names withheld: the repository is public) | one "temporarily pauses stacking to wait for tomosynthesis images to load"; one: "Scrolling quickly can result in some images not being displayed or skipped", the wheel, keys and cine listed as "Should not skip images", drag modes and the slider "Can skip images"; one skips "in order to keep up with the drag of the mouse" by default, with a setting "forcing every image slice to appear" | split, by input | not said |
| the browser's `<video>` (WHATWG HTML) | "the last frame of the video to have been rendered"; a new seek aborts the one in flight | skipped; `fastSeek` may "snap to a nearby key frame" | a precise seek on release (shaka-player's seek bar: a seek 125 ms after the drag rests, at once on release) |
| HLS (RFC 8216) | a keyframe-only rendition "for trick play, such as fast forward, rapid reverse, and scrubbing" | skipped by design | the full stream |
| map tiles (Leaflet, OpenLayers, MapLibre) | loaded tiles of coarser or finer levels, scaled into place; OpenLayers fades the real tile in "so the fade reads as a coarse-to-fine sharpen" | requests for levels passed are cancelled | the exact tiles, faded in |

**What they agree on**: outside medicine, the picture follows the hand with whatever is cheap, intermediate pictures are dropped,
and the exact target lands at the stop (players and maps, source). **Where medicine differs**: IHE's DBT profile forbids the skip
during a scroll (S1, "shall"); its basic review profile forbids it to an unaccelerated scroll, so only an accelerated one may skip (S8; read from the
contrast, derived); the two open viewers that
hold every slice (Weasis, dwv) do it by blocking or refusing the step, which is *held*; the one that skips (Cornerstone3D) does it
to avoid fetching what passes by. The commercial helps split by input: the wheel and keys should not skip, drags may. And the
reason DBT forbids it: readers find lesions by what changes between adjacent slices: nodules "'pop' in and out of visibility"
and "Drilling behavior was associated with better accuracy than scanning behavior" (Drew 2013, CT); "Most masses were found at
fast frame rates, whereas microcalcification clusters in general were better discerned at medium frame rates" (S-T, DBT). A
skipped slice removes the change it would have shown.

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


reading pace, 30 slices at 9.4 a second (S-A's click and drag)
| mode | painted share | hand's slices kept | stop -> hand's slice (s) | longest still (s) | backwards |
| --- | --- | --- | --- | --- | --- |
| newest | 1.00 | 1.00 | 0.01 | 0.12 | 0 |
| every, held | 1.00 | 1.00 | 0.01 | 0.12 | 0 |
| every, trailing | 1.00 | 1.00 | 0.01 | 0.12 | 0 |
| close | 1.00 | 1.00 | 0.01 | 0.12 | 0 |
| nearest | 1.00 | 1.00 | 0.01 | 0.12 | 0 |

a burst, 8 slices at 25 a second (S4's detection pace)
| mode | painted share | hand's slices kept | stop -> hand's slice (s) | longest still (s) | backwards |
| --- | --- | --- | --- | --- | --- |
| newest | 1.00 | 1.00 | 0.01 | 0.05 | 0 |
| every, held | 1.00 | 1.00 | 0.01 | 0.05 | 0 |
| every, trailing | 1.00 | 1.00 | 0.01 | 0.05 | 0 |
| close | 1.00 | 1.00 | 0.01 | 0.05 | 0 |
| nearest | 1.00 | 1.00 | 0.01 | 0.05 | 0 |

held at 25 a second for 40 slices
| mode | painted share | hand's slices kept | stop -> hand's slice (s) | longest still (s) | backwards |
| --- | --- | --- | --- | --- | --- |
| newest | 0.65 | 1.00 | 0.18 | 0.75 | 0 |
| every, held | 1.00 | 0.95 | 0.07 | 0.08 | 0 |
| every, trailing | 1.00 | 1.00 | 0.13 | 0.08 | 0 |
| close | 1.00 | 1.00 | 0.13 | 0.08 | 0 |
| nearest | 1.00 | 1.00 | 0.18 | 0.07 | 0 |

far past it, a flick of 40 slices at 60 a second
| mode | painted share | hand's slices kept | stop -> hand's slice (s) | longest still (s) | backwards |
| --- | --- | --- | --- | --- | --- |
| newest | 0.17 | 1.00 | 0.25 | 0.80 | 0 |
| every, held | 1.00 | 0.50 | 0.10 | 0.12 | 0 |
| every, trailing | 1.00 | 1.00 | 1.03 | 0.12 | 0 |
| close | 0.47 | 1.00 | 0.25 | 0.27 | 0 |
| nearest | 0.57 | 1.00 | 0.25 | 0.12 | 0 |


*Painted share*: slices the reader passed that were painted. *Hand's slices kept*: the steps taken (only *held* drops any).
*Stop → hand's slice*: from the hand's last step to the slice under it painted (for *held*, the reader's own slice).
*Longest still*: the longest the picture stood while the hand moved. None of the candidates paints backwards on a forward scroll
in the model; `nearest` can on a turn.

## The drawing

A flick of 40 slices at 60 a second on the phone (derived, the model above); time runs right, one character about 50 ms.

```
time (s)      0.0  0.1  0.2  0.3  0.4  0.5  0.6  0.7  0.8  0.9  1.0  1.1
hand            0    6   12   18   24   30   36   40   40   40   40   40
newest          0    5    6    6    6    6    6    6    6    6   40   40
every,held      0    5    9   10   13   16   16   19   20   20   20   20
every,trail     0    5   10   10   13   16   16   19   21   22   25   27
close           0    5   10   10   13   21   21   21   39   39   40   40
nearest         0    5   10   10   13   21   21   29   38   39   40   40

 hand: the slice under the hand.   newest: frozen on 6 for 0.8 s, then lands.   every,held: moves all the way, stops at 20
 when the hand stops (the steps past it not taken).   every,trail: moves all the way and keeps moving a second after the hand.
 close: moves in skips, lands 0.25 s after the stop.   nearest: moves in skips, lands 0.25 s after.
```

## Recommended, and its other side

**Every slice, held, for every scroll** (theory, on the sources and the model above):

* It keeps promise 1 by construction: the reader's place *is* the slice painted, so the label, the slider and the picture name one
  slice. It keeps 2 (Amendment 11) and 3: nothing is left to catch up when the hand stops (0.10 s after a flick, the last paint in
  flight; derived). It keeps 4 in part: the picture moves at the device's pace and never freezes (longest still 0.12 s against
  `newest`'s 0.80 s on the flick, derived), but it covers less ground than the hand asked.
* It is IHE's DBT rule and its own note, the behaviour of the two open viewers that never skip, and what the commercial helps ask
  of the wheel and the keys. The sources give no speed past which a slice goes unseen: at 13 ms a picture, "performance was
  significantly above chance at all durations" (Potter 2014, abstract), and at 21 images a second CT readers "performed
  significantly better ... than would be expected by chance" (Gur 1994, abstract). The hand-set pace beat every fixed one
  (Gur: "The reader-selectable mode was better than any fixed-rate cine mode"): holding the reader keeps the pace the reader's,
  only bounded by the device.
* It needs no clock of the hand's speed and no second rule: one condition in the controller (take a step only when the slice
  before it is painted). `close` needs the hand's times and a lag; `nearest` a search of the store; both a second number on the
  label.
* **A slider drag**: under *held* the thumb runs ahead of the picture while the finger moves and returns to the picture's slice
  when it lets go. Whether a thumb drag is a scroll or a jump is the owner's reading (`ask-model.md` §9); read as a jump, it is
  not held.

**The other side.** A reader who flicks to go somewhere gets half the way on the phone (derived), and must flick again or use the
slider; every field outside breast imaging (players, maps) and Cornerstone3D would follow the hand instead. The perception
sources measure lag for a picture that answers the hand, not for one held to the device: dragging lag is noticed from 11 ms on
touch and 55 ms with indirect input (Deber 2015), mouse lag measurably slows pointing at 75 ms (MacKenzie and Ware 1993);
whether a held scroll reads as *lag* or as a *slower gain* is not studied (none found). If SCROLL-FEEL's trial finds held
flicks sticky, take **`close` above a hand speed of about 30 a second** (S4's top; assumed, no source gives a speed past which a
slice is unseen): every slice below it, and above it the picture within 150 ms of the hand, skipping evenly, labelled as itself,
landing 0.25 s after the stop on the phone (derived). It departs from IHE's DBT "shall" exactly there, the release claims no
IHE profile, and it adds the hand's clock. Not `newest` (it freezes for most of a flick) and not `every, trailing` (it moves on
its own a second after the hand, breaking promise 3). **For SCROLL-FEEL's trial**: its `every` line keeps the hand's place
(trailing); *held* is one condition more, and is the mode this page recommends trying beside it.

## Fixtures and limits

* **Nothing here was run in a browser or timed.** The model (`feel.py`) takes three inputs measured on one phone (three
  decoders, 134 ms a slice alone, ~22 a second) on one fixture's view, `dbts_b1` (50 slices, 0.464 MB a slice coded, the
  largest fixture, 107 MB exact); it assumes a 60 Hz display, the 7 slices ahead already decoded from the cache, a hand at an
  even pace, and no paint cost. Desktops are not modelled (decode rate not measured).
* **The reading paces are from other modalities** but one: MR (S-A), chest CT (S-W), lung CT abstract (S4); DBT only through
  fixations (S-Z, derived 9.4 a second) and cine rates (S-T). No measured DBT scroll rate, no study of ultrasound clips by hand,
  no study of detection lost to skipped slices (IHE's rule rests on its own note), no study of wheel or key scroll latency.
* Ng 2012 was not reached; its numbers reach this page only through the two papers that cite it, and they disagree (2.38 ms,
  6.04 ms): not used. Abstract-only sources are marked. Viewers read from source at the commits below, nothing of them run.
* Commercial help pages are quoted without their names or addresses, which the public repository does not carry; the row's
  scratch notes held them and are not pushed.

## Sources

Fetched or cloned 2026-12-03.

* **S1** IHE RAD TF-2 Rev. 23.0 Final Text (2025-08-08) §4.16.4.2.2.1.3.9, p. 254, DBT Image Display,
  `https://www.ihe.net/uploadedFiles/Documents/Radiology/IHE_RAD_TF_Vol2.pdf`: "Two modes of scrolling, manual and automatic
  (cine), shall be provided." "Note: It is recommended that the maximum speed of scrolling be rapid so as to take advantage of
  the human visual system's sensitivity to motion in order to detect subtle abnormalities. It is beyond the scope of this
  transaction to specify a hardware performance target, but a maximum scrolling rate of at least 25 frames per second for an
  entire 5 MP display is desirable." "The Image Display shall not skip slices during manual or automatic scrolling. Note: I.e.,
  if the Image Display is unable to keep up with the user's requested frame rate, then the display will show all slices rather
  than scrolling faster."
* **S8** the same volume, Basic Image Review §4.16.4.2.2.6.5, pp. 273–274, any modality: "This support shall include: • a
  Scroll tool that selects scrolling by mouse movement with the left (or only) mouse button held down • acceleration of the rate
  of scrolling by a keyboard modifier or detection of the rate of mouse movement • scrolling via the middle scroll wheel on a
  mouse if present on the hardware, regardless of the left mouse button tool selection. Unaccelerated scrolling shall not skip
  frames."
* **S4** Diaz et al., Med Phys 2015;42(6):2925, lung CT, abstract only, `https://pubmed.ncbi.nlm.nih.gov/26127046/`: "The
  scrolling speed of the naïve observers and the radiologists at the moment the signal was detected was measured at 25-30 fps."
* **S-Z** Aizenman et al., J Med Imaging 2017;4(4):045501, `https://pmc.ncbi.nlm.nih.gov/articles/PMC5658515/`: "radiologists
  make significantly longer fixations while searching DBT cases (mean: 405 ms)"; "On average, radiologists scrolled through 3.8
  image slices during a single fixation while reading DBT."
* **S-T** Timberg et al., Eur Radiol 2013;23(4):997–1005, `https://pmc.ncbi.nlm.nih.gov/articles/PMC3599177/`: "Most masses
  were found at fast frame rates, whereas microcalcification clusters in general were better discerned at medium frame rates."
* **S-A** Atkins et al., J Digit Imaging 2009;22(4):369–382, `https://www2.cs.sfu.ca/~stella/papers/2009/jdi.pdf`: "scroll
  wheel 5.4 slices/s, click and drag 9.4, and jog wheel 6.9" (as `WINDOW-V1-READER/answer.md` §2 quotes it).
* **S-W** Williams et al., J Med Imaging 2021;8(4):041208: "On average, scrolling speed was 6 (SD=2) slices per second." (as
  `WINDOW-V1-READER/answer.md` §2 quotes it).
* Drew et al., J Vision 2013;13(10):3, `https://pmc.ncbi.nlm.nih.gov/articles/PMC3736761/`: "When moving in depth, nodules will
  tend to "pop" in and out of visibility while vessels, which are essentially tubes, persist across many slices"; "Drilling
  behavior was associated with better accuracy than scanning behavior when controlling for observer experience."
* Gur et al., Radiology 1994;191(1):119–122, abstract only, `https://pubmed.ncbi.nlm.nih.gov/8134556/`: "Even at extremely fast
  viewing rates (21 images per second), radiologists performed significantly better (P < .05) than would be expected by chance
  alone"; "The reader-selectable mode was better than any fixed-rate cine mode (average Az = 0.93)."
* Potter et al. 2014, Atten Percept Psychophys, abstract only: "using rapid serial visual presentation (RSVP) of a series of six
  or 12 pictures presented at between 13 and 80 ms per picture ... performance was significantly above chance at all durations".
* Lago et al., Curr Biol 2021;31(5):1099–1106, abstract only, `https://pubmed.ncbi.nlm.nih.gov/33472051/`: "3D search by humans
  leads to high miss rates for small targets easily detected in 2D search". Balta et al., J Med Imaging 2023;10(S1):S11915,
  abstract only, the other way: "For the detection of low-contrast lesions, there is no inherent visual perception benefit to
  reviewing the entire DBT or bCT stack."
* MacKenzie and Ware, INTERCHI '93, 488–493, `https://www.yorku.ca/mack/CHI93b.html`: "At 75 ms lag, the effect is easily
  measured, and at 225 ms performance is degraded substantially."
* Deber et al., CHI 2015, `https://www.tactuallabs.com/papers/howMuchFasterIsFastEnoughCHI15.pdf`: "the detectable thresholds
  for dragging (direct: 11 ms, indirect: 55 ms) are lower than for tapping (direct: 69 ms, indirect: 96 ms)".
* Nielsen, *Response times: the 3 important limits* (citing Miller 1968, Card et al. 1991; the originals not read),
  `https://www.nngroup.com/articles/response-times-3-important-limits/`: "0.1 second is about the limit for
  having the user feel that the system is reacting instantaneously"; between 0.1 and 1.0 s "the user does lose the feeling of
  operating directly on the data".
* web.dev, *Measure performance with the RAIL model*, `https://web.dev/articles/rail` (a guideline, not a study): "0 to 100 ms — Respond to user actions within this time window and users feel like the result is immediate.
  Any longer, and the connection between action and reaction is broken."; scrolling counted as animation, "16 ms per frame".
* WHATWG HTML, media elements: "The video element represents the last frame of the video to have been rendered."; `fastSeek`:
  "Seeks to near the given time as fast as possible, trading precision for speed."; "user agents are encouraged to use the
  approximate-for-speed flag when seeking in response to the user manipulating an approximate position interface such as a seek
  bar." RFC 8216 §4.3.3.6: "I-frame Playlists can be used for trick play, such as fast forward, rapid reverse, and scrubbing."
* Code, read not run: Cornerstone3D `ab3071816a77525f893a3d987d67a76bb224eefa` (`packages/core/src/RenderingEngine/StackViewport.ts`
  :2482–2487 the not-rendered late frame, :3380–3390 the 40 ms debounce; `packages/tools/src/tools/StackScrollTool.ts`:24
  `debounceIfNotLoaded: true`); OHIF Viewers `61ada6d68cf4dec3e0b7587f7fd3dd079befdff1`
  (`extensions/cornerstone/src/Viewport/Overlays/ViewportImageSliceLoadingIndicator.tsx`:20–22, 74–76); Weasis
  `41f5d3efda1579be490431273e18ddae48ad1218` (`weasis-core/.../ImageElement.java`:535–541); dwv
  `350340f749387de0aca6839a670cf67ef53ef785` (`src/image/view.js`:924–936); shaka-player `f4e8482` (the seek bar's 125 ms);
  Leaflet `6ec56c4`, OpenLayers `3738995`, MapLibre GL JS `5664da2` (tiles of other levels while loading).
* This repository: `docs/client/evidence/how-viewers-and-readers-ask.md` and `scroll-rate-and-skipping.md` on
  `claude/eval-release` `c5b811b9b`; `ask-model.md` §13.7 O1 and `docs/design/window.md` on `claude/window-v1`;
  `docs/queue/WINDOW-V1-READER/answer.md` §2 on this branch.

## In plain words, for the owner

When you scroll faster than the phone can decode, something has to give. There are only three things that can: the picture
can freeze and jump (today), it can skip slices to keep up with your hand (what video players, maps and some viewers do), or it
can show every slice and let your hand cover less ground (what the breast-imaging profile asks). At the speeds readers actually
read, and in a short fast burst, the phone keeps up from its own store, so all of these look the same; they differ only on a long
fast sweep or on a first pass over a slow link. Readers find lesions by what changes from one slice to the next, so a skipped slice
can hide one, and nobody has shown a speed past which slices stop mattering. That is why this page recommends showing every slice
and holding the scroll to the device's pace: the number on screen is always the picture, and when you stop you are already there.
The price is a flick that goes only half as far on the phone. If that feels wrong when you try it in SCROLL-FEEL's build, the next
choice is to keep every slice up to about 30 a second and, above that, let the picture skip evenly while staying within 150 ms
of your hand.
