# Previewing a multi-gigabyte series: a v0 in theory

Row LARGE-PREVIEW-THEORY (`docs/queue-2026-11-30.md`), 2026-12-03, a cloud session. **Nothing was run but
[`model.py`](model.py)** (arithmetic; its output is [`model.out`](model.out)). No build. Every number carries its label:
**measured** (a row timed or read it), **source** (quoted or read from a document), **derived** (computed here from
labelled inputs), **theory** (a model's assumption, untested), **assumed** (a shape chosen for the arithmetic).

The question (Amendment 3, the owner, as the queue quotes them): "it might also depend on how much it is needed to
be downloaded compared with the link, not only on the link"; the amendment records large series as a main use case
and a multi-gigabyte series' preview of the whole as expected to matter on any link. The brief: which
preview (the AV1 view or the resolution preview), whole series or a window of it, the bytes and times by link profile
and series size, what it wastes when the reader does not look.

## 0 · The answer, in short (theory)

1. **No separate mechanism.** The preview of the whole is the window's keep part reaching the series' end: fetch the
   preview ahead of the reader in the scroll's direction, the whole of it when its bytes fit what the link carries in
   *T* (~30 s, WINDOW-V1-DESIGN rule 5), else *G*·*T* of it. Decoding follows the reader (rule 4), never the fill.
2. **Which preview:** the resolution preview (R) where the frame is about two times the screen or more and the link
   carries R at the reader's pace; the AV1 view (V) elsewhere, and always on a link below that pace. The rule is
   Amendment 3's and `delivery.md` §1's crossovers, unchanged in shape; what changes for a large series is the measure
   (the reader's pace, not the whole fill's time), §3.
3. **What ends exact follows the reader too.** Under `?delivery=level` today the rest of *every* frame follows its
   level; on a 4 GB series that is 2.9 GB fetched whether looked at or not (derived, §5). For a large series the rest
   should be asked like V's exact frame: for the frames the reader rests on.
4. **A study is opened series by series.** Previewing every series of a multi-gigabyte study on open costs each
   unopened series' preview (about 175 MB of V for the 8.45 GB study's eight volumes, derived); the list (Amendment 7)
   already makes the reader pick one.

## 1 · What "multi-gigabyte" is, once coded

A DBT volume is published uncompressed; the store holds it coded exactly (HTJ2K). `dbts_b1`: **852 MB as DICOM, 107 MB
coded exact** (measured; ratio ×0.126), view 0.2161 of that (source, `docs/server/session-cost.md` §3).

| series | as published | coded exact *B* | view (V) | level 1 (R) | frames, matrix | label |
| --- | --- | --- | --- | --- | --- | --- |
| `dbts_b1` (our largest fixture) | 852 MB | 107.4 MB | 23.2 MB | 29.1 MB | 50 × 2560×3328 | measured; R source |
| the largest open DBT volume (LARGE-SERIES-FIND rank 1) | 1 445 MB | ~182 MB | ~39 MB | ~49 MB | 53 × 4096×3328 | derived at `dbts_b1`'s ratios |
| the 8.45 GB study (rank 3), its 8 DBT volumes | 6 406 MB | ~807 MB | ~175 MB | ~219 MB | 8 series | derived |
| 1 GB, `dbts_b1`'s frames | — | 1 000 MB | 216 MB | 271 MB | 466 | assumed shape (`link-profiles.md` §5's) |
| 4 GB, `dbts_b1`'s frames | — | 4 000 MB | 864 MB | 1 084 MB | 1 862 | assumed shape |

**So no open single DBT volume is multi-gigabyte once coded** (derived: the largest codes to ~182 MB, if the ratio
holds; its 12-bit kin compress worse, LARGE-SERIES-FIND). Multi-gigabyte arrives as a **study** (many series), a
**long cine** (BUVFM's clips run to 1 109 frames, source, lossy-sourced), or a modality outside this week's scope. The
1 GB and 4 GB rows stand for those; a 4 GB series of DBT frames is 1 862 slices, about 37 volumes' worth.

## 2 · Inputs

| input | value | label, where |
| --- | --- | --- |
| *v*, *ℓ* (view, level-1 share of *B*) | 0.2161, 0.271 | source, `session-cost.md` §3; the same shares assumed for every series |
| *d* effective a frame, phone: V, E, L | 48 ms, ≤ 34.8 ms, 8.7 ms | measured (round 2; the exact fill, an upper bound); L **theory** (E ÷ 4), `link-profiles.md` §5 |
| *d*, desktop stand-in: V, E, L | 103.6, 23.1, 5.8 ms | measured (4-core container, no GPU); L theory |
| *d* on 13.6 Mpx frames | × 1.6 (pixels) | theory: decode scales with pixels |
| *G* per profile (low · mid · high) | `link-profiles.md` §5's table | source (sources there); hospital assumed |
| reader's pace | 9.4 slices/s, bursts 25, two passes | derived from sources, WINDOW-V1-READER |
| *T*, the keep part | ~30 s | WINDOW-V1-DESIGN rule 5 (theory; today's v0 uses 10 s) |
| decoded window | 16 frames (256 MiB) | source, `docs/design/client.md` §3 |
| R's level | level 1 on every series here | derived: 4096×3328 on a 1080×2100 canvas is ×3.1 the screen, its level 2 (832×1024) is smaller than the screen, so the rule picks level 1; the same on a 2560×1440 desktop (×2.8) |

## 3 · Which preview: V or R

For a fill, `delivery.md` §1 compares *T* = max(bytes ÷ *G*, *N*·*d*). For a large series nothing should decode the
whole (rule 4: decoding follows the reader), so the measure is **whether the reader's pace is met**: the wire must
carry a frame per slice and the decoders must decode one. Table B (derived, `model.out`):

| series | MB a frame V · R · E | Mbit/s for 9.4 slices/s V · R · E | for bursts of 25/s | phone decode pace V · R · E, slices/s |
| --- | --- | --- | --- | --- |
| `dbts_b1`'s frames (also 1 and 4 GB) | 0.46 · 0.58 · 2.15 | 35 · 44 · 162 | 93 · 116 · 430 | 21 · 115 · 29 |
| the largest open volume | 0.74 · 0.93 · 3.44 | 56 · 70 · 258 | 148 · 186 · 687 | 13 · 72 · 18 |

What it says (derived):

* **Below ~35 Mbit/s (56 on the large frames) no preview keeps a first pass at reading pace**: V is the fewest
  bytes, so V. That is LTE's middle (27) and every profile's p10 (`link-profiles.md` §5). Only bytes fetched before
  the pass help there (WINDOW-V1-DESIGN, "What no window can do").
* **Between ~44 and ~116 Mbit/s** both meet 9.4/s; V waits less on the wire, R on bursts. On the phone **V's decode
  is the limit on bursts** (21 slices/s on `dbts_b1`'s frames, **13 on the large volume's**, below the 25 of a burst
  and, for the large volume, near the 9.4 of a plain read); R's decode is not (115 and 72, theory).
* **Above ~116 Mbit/s (186 on the large frames)** R meets bursts on the wire and the decoder, V does not on the
  phone: R, where it applies. That is the home Wi-Fi measured, 5G sub-6's middle and mmWave's 8-stream high.
* **Where R does not apply** (a frame under twice the screen: `dbts_a1`, ultrasound, a large desktop screen), V, and
  E only above its own crossover (`delivery.md` §1).

So the large volume moves the phone toward R: its V frame takes ~77 ms to decode (theory, ×1.6), which a burst
outruns. This is the one place size changes the answer: **frame size, not series length** (length moves no crossover,
`link-profiles.md` §3).

## 4 · Whole series or a window of it

Table A (derived): the whole preview's wire time, decoding left to the reader, at each profile's middle goodput.

| profile, *G* mid (Mbit/s) | `dbts_b1` V · R | largest volume V · R | 1 GB V · R | 4 GB V · R |
| --- | --- | --- | --- | --- |
| home Wi-Fi, measured, 600 | 0.3 · 0.4 s | 0.5 · 0.7 | 2.9 · 3.6 | 11.5 · 14.5 |
| home Wi-Fi, world, 218 | 0.9 · 1.1 | 1.4 · 1.8 | 7.9 · 9.9 | 31.7 · 39.8 |
| hospital Wi-Fi (assumed), 100 | 1.9 · 2.3 | 3.1 · 3.9 | 17.3 · 21.7 | 69.2 · 86.7 |
| 4G/LTE, 27 | 6.9 · 8.6 | 11.7 · 14.6 | 64.0 · 80.3 | 256 · 321 |
| 5G sub-6, 218 | 0.9 · 1.1 | 1.4 · 1.8 | 7.9 · 9.9 | 31.7 · 39.8 |
| 5G mmWave, 167 | 1.1 · 1.4 | 1.9 · 2.4 | 10.4 · 13.0 | 41.4 · 51.9 |

The window's rule, *share*·*B* ≤ *G*·*T* (`ask-model.md` §12.3), sorts them with *T* = 30 s: every single DBT volume,
real or derived, previews whole on every profile's middle, LTE's included (the large one in 11.7 s of V, 14.6 of R);
a 1 GB series previews whole from ~58 Mbit/s (V) and ~72 (R); a 4 GB series only from ~230 (V) and ~289 (R), so on
most profiles it is a window. **One rule covers both**; the whole preview is its large-*G* case.

The reader reaches far less than a 4 GB series in *T*: 282 slices at 9.4/s, 750 in bursts, of 1 862 (table D). On a
fast link *G*·*T* outruns the reader: at 218 Mbit/s, 30 s carries 818 MB, nearly the whole V of a 4 GB series. A
cap by what the reader can reach (burst pace × *T* frames) would bound that; **not recommended for v0** (one more
quantity; it bounds only bytes on fast links where they are cheapest), named as the first refinement.

## 5 · What it wastes when the reader does not look

Table C (derived): the bytes an open costs a reader who leaves at once, the whole preview against the window (16
decoded frames + *G*·*T*, *T* 30 s).

| series | whole V · R | window V at *G* 27 · 218 · 600 | window R at the same |
| --- | --- | --- | --- |
| `dbts_b1` | 23 · 29 MB | 23 · 23 · 23 | 29 · 29 · 29 |
| largest open volume | 39 · 49 | 39 · 39 · 39 | 49 · 49 · 49 |
| 1 GB | 216 · 271 | 109 · 216 · 216 | 111 · 271 · 271 |
| 4 GB | 864 · 1 084 | 109 · 825 · 864 | 111 · 827 · 1 084 |

* **For a single DBT volume the waste is the whole preview whatever is done**, 23–49 MB, and a DBT reader reads the
  volume through ("a vigorous drilling strategy", `ask-model.md` §12.3), so it is rarely waste at all.
* **For 1–4 GB the window saves only on slow links** (109 MB at LTE against 216–864); on fast links *G*·*T* fetches
  almost the whole preview anyway (§4's cap would change that).
* **The larger waste is what ends exact.** Table E (derived): if the reader rests on 10 frames of a 4 GB series, V
  then those 10 exact costs **886 MB**; R then the rest of those 10, **1 100 MB**; R as built today (the rest of every
  frame follows) **4 000 MB**, E 4 000 MB. On `dbts_b1` R as built costs 107 MB against V's 45 MB at 10 frames
  rested on, and ties V+E (131 MB) only when all 50 end exact. So **R's rest should follow the reader** (asked on a
  rest, as V's exact frame is) once a series is too large to fill: that is the window's keep part applied to the rest,
  no new mechanism.
* **A study:** preview the series opened, nothing of the others. Previewing the 8.45 GB study's eight volumes on
  open: ~175 MB of V (~219 of R), most of it unread if the reader reads one view (derived).
* **The server**: every byte above is a byte it reads and sends. V also costs storage, +0.216 *B* a series (source:
  `delivery.md` §1, V is a separate stream); R costs none (a prefix of the exact codestream, "nothing sent twice").
  For a multi-gigabyte store that is ~0.86 GB more per 4 GB series (derived).

## 6 · Where it is refuted, and what lies outside

Refuted by: a phone decoding a 13.6 Mpx V frame in under 40 ms effective (then V keeps bursts and §3's shift to R on
large frames goes); the level's decode measured near E's (then R's burst edge goes, `delivery.md` §1 already marks
*d*_L theory); readers of large series resting on most frames (then R's rest following the series is no waste); a
public coded series whose view share differs much from 0.216 (every byte here scales with it).

Outside: what is shown before the first frame of a far part arrives (WINDOW-V1-DESIGN rule 6); a stretched level
(the owner: "will add complexity that we don't want for now"); a lower-than-screen level (not proposed: the
project's settled direction, `coordination.md` §How the coordinator works); persistence of a multi-gigabyte store
(CACHE-INV-QUOTA: `persist()` the owner's call, next week); several viewports of a desktop at once.

## 7 · Fixtures and limits

One measured series (`dbts_b1`, 50 frames, 107 MB exact) gives every share and decode; the large volume, the study and
the 1 and 4 GB series are derived or assumed from it, nothing of them fetched or coded. Decode times: one premium
phone (round 2) and a 4-core cloud container standing in for a desktop; the level's decode is theory on every device.
Goodputs are `link-profiles.md` §5's, from published measurements of capacity, not one session (its §2 *Goodput is
not nominal bandwidth*: loss under Cubic can put mmWave with LTE). The reader's pace is derived from published
reading studies of DBT, CT and MR; none of a multi-gigabyte series. A fluid model: no slow start, no handover, no
queueing; the window's group granularity (G 8) ignored. Nothing here was run in a browser.

## 8 · For the owner

A very large series raises two questions: what to send first so the reader can scroll it, and how much to send
before knowing they will look. Once our images are stored compressed without loss, even the largest public
tomosynthesis volume we found (1.4 GB as the scanner wrote it) is about 180 MB, so a "multi-gigabyte series" really
means a whole study or a very long clip. For those, the answer is the window we already have: send the preview ahead
of the reader in the direction they scroll, all of it when the link can carry it in about half a minute, and only
that much when it cannot; decode only what the reader is about to see. Which preview is the same rule as for small
series: the AV1 view on slower links (it is the fewest bytes), the resolution preview on fast links when the image is
at least twice the screen, because a phone cannot decode the AV1 view of a very large slice fast enough for quick
scrolling. One change matters for large series: today the resolution preview always fetches the rest of every slice
to make it exact; on a 4 GB series that is about 3 GB fetched whether the reader looks or not, so the rest should
come only for the slices the reader stops on, as the exact frame already does for the AV1 view. Everything here is
arithmetic on one measured series, to be tested on the large public volumes next week.

**Owner decisions (none for Friday; recommendations for next week's queue):** (1) the resolution preview's rest
follows the reader on a series too large to fill: recommended yes; (2) cap the keep part by the slices a reader can
reach in *T*: recommended not yet; (3) fetch and code LARGE-SERIES-FIND's top three to test this: recommended yes.
