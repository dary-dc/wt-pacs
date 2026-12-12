# A slice asked exact: what one exact decoder keeps up with

**Question.** A slice asked lossless keeps its exact frame from then on (`client/README.md` §Optimal quality, exact on
request; queue 2026-11-30 Amendment 13). Near it again, its exact frame is decoded ahead like any neighbour, on the
exact series' one decoder. How many exact slices in a row can a reader pass before that decoder falls behind, at a
reading pace (9.4 a second) and in a fast scroll (25 a second), and what is seen past that?

*Written 2026-12-03 by row LOSSLESS-STAYS. Nothing here was timed: every number is **measured** by another row and
named, or **derived** from those. The phone's exact decode is not measured anywhere: it is a cloud ratio carried to a
phone, so no band is claimed for it.*

## 1 · The inputs

| what | value | label | source |
| --- | --- | --- | --- |
| a `dbts_b1` view frame's decode on the phone, a decoder | 133–135 ms; 122–178 ms in VIEW-FEEL's opens (the later ones warm) | measured, one Android phone | [`fill-bound-on-phone.md`](fill-bound-on-phone.md); `claude/view-feel:docs/phone-rows/view-feel.md` §5 |
| the view's decode against HTJ2K's, Q 8 | ×1.24–1.74 of HTJ2K's (three DBT volumes) | measured, cloud | [`decode-speed-of-the-optimal-quality-picture.md`](decode-speed-of-the-optimal-quality-picture.md) |
| an exact `dbts_b1` frame's decode on the phone | 70–144 ms (122 ÷ 1.74 to 178 ÷ 1.24) | derived | the two rows above |
| the memory window on `dbts_b1` (2560×3328, two bytes a sample) | 15 frames: 256 MiB ÷ 17.0 MB | derived | `controller.js` `memoryWindow` |
| how far ahead the want reaches | about half the window, 7.5 frames: it alternates ahead and behind | derived | `controller.js` `wantFrom` |
| *corrected 2026-12-11 (VIEW-DK-BUILD-FIX)*: how far ahead the want reaches | at rest, as above; while the reader moves, the window less one, 14 frames: every frame ahead before any behind | derived | `controller.js` `wantOrder` |

## 2 · The bound

One decoder clears 1000 ÷ *d* exact slices a second: **7–14** at *d* = 70–144 ms (derived). A run of *k* exact slices
none of which is held (the reader comes back to them from beyond the window) is kept up with when the decoder has
finished the last before the reader reaches it. Asked as they enter the want, about 7.5 slices ahead, at *r* steps a
second, that is *k* · *d* ≤ (7.5 + *k*) · 1000 ÷ *r*:

| pace | step | *d* = 76 ms (cool, the 133 ms view) | *d* = 109 ms | *d* = 144 ms (warm, the 178 ms view) |
| --- | --- | --- | --- | --- |
| 9.4 a second | 106 ms | every run | a run of up to about 300 | a run of up to 21 |
| 25 a second | 40 ms | a run of up to 8 | up to 4 | up to 2 |

All **derived**. Exact slices already held cost nothing, at any pace: they are in the store like any decoded frame.

**Past that**, a slice whose exact frame is not here yet is a slice not ready: the last picture stays and the status
line names the new slice, as for any frame not yet decoded. The viewer keeps **one exact ask of its own in flight**: the
slice under the hand, else the nearest the want still holds; a press goes out at once, beside it. No ask can be
withdrawn. So when the hand stops on a slice not held, it waits for at most the viewer's ask in flight and its own,
plus any pressed ask still in flight: at most 140–290 ms of decode with no press (derived), where the device holds the
exact bytes. Where it does not (its cache full or off), add the wire time of the asks ahead of it: about 2 MB an exact
`dbts_b1` frame (derived, 107 MB ÷ 50). The ask in flight may be for a slice the reader has passed, so at most that
one is decoded for nothing.

*Corrected 2026-12-04, twice.* This paragraph said the passed slices were never decoded for nothing and the hand
waited for at most the decode in flight; neither held as built. First, an ask went out only once the one in flight
had ended, wire time included, so a far slice's ask on a slow link held the hand's slice back by its whole time (the
review of 2026-12-03, its unit probe E). The row that fixed it asked the slice under the hand at once whatever was in
flight; then a fast scroll back over six dropped exact slices put six asks in flight and served the hand's sixth (its
review's unit probe; the earlier rule served it second). As fixed after that review, a pressed slice's ask no longer
holds the hand back; **a passed slice's ask still does, wire time included**, as before 12-04: only withdrawing an ask,
or a second decoder, would change that (not built).

**One decoder is enough at a reading pace** on the cool phone and for runs of up to about twenty on the warm one. **A fast
scroll over more than 2 to 8 exact slices in a row that are not held calls for a second exact decoder** (with two, *k* ≤
300 ÷ (*d*/2 − 40): every run at 76 ms, 9 at 144 ms; derived). Not built: the row stops here, as its brief asks.

## 3 · Left out, and why

* **A reopened series shown exact from the start.** The exact series' downloader keeps the exact bytes on the device, and
  its cache lists them, so the slices asked in an earlier visit could be marked asked as the exact series connects,
  after the view's first picture, which it would not delay. But the cache lists every exact frame it holds, not the ones
  a reader asked: the exact series opened as its own delivery (`client/README.md` §Deliveries) fills it whole, and
  would then mark every slice. Telling them apart needs a record of the slices asked, which is new stored state: left out.
* **The view's coded bytes of an exact slice** stay in the view's cache. In groups, the later slices of its group decode
  from them. In single frames, dropping them would save 0.07–0.22 of that slice's exact bytes on the device (the view's
  share of HTJ2K's bytes at Q 8, G 1, *measured*, [`docs/av1/README.md`](../../av1/README.md) §State under *The optimal-quality view*), about 0.1–0.5 MB a slice (derived).
