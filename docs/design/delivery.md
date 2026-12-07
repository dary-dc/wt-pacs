# What is sent, and what it may claim

Three decisions about the bytes a reader receives, one screen each: **which delivery comes first** (§1), **why a
phone on a fast link waits for its decoder, not the network** (§2), and **what the *Lossless* mark proves and the AV1
view may claim** (§3). Written 2026-12-02 by row DESIGN-PAGES-DELIVERY from pushed results only; nothing was run for
it. Every number keeps its label: **measured** (a row timed it), **derived** (computed from measured inputs),
**theory** (from a model or a source, untested here), **source** (quoted). Fixtures and limits close the page (§4).
Words are the [glossary](../glossary.md)'s; the map of all decisions is [`README.md`](README.md). Corrected
2026-12-02 by DESIGN-PAGES-FIX against the state of 15:10 UTC.

## 1 · Which delivery comes first

**What it is.** Three ways to send a series, chosen from the page's URL (`?delivery=`), the owner's three candidates
([Amendment 3](https://github.com/dary-dc/wt-pacs/blob/91e6b81369947feba2d93e1ef333c2de4ea1ee7a/docs/queue-2026-11-30.md#amendment-3-the-owner-2026-12-01-about-1600-utc-on-the-decision-inventory)):

| `?delivery=` | sent first | then | ends exact? | bytes, `dbts_b1` (**source**, `session-cost.md` §3) |
| --- | --- | --- | --- | --- |
| `view` (**this release's default**) | **V**: the AV1 view of every frame, lossy | the exact frame on request | only the frames asked | 0.216 of the exact series |
| `exact` | **E**: the exact series, whole frames | — | every frame | 1 |
| `level` | **R**: the *resolution preview*, a smaller level of each exact frame's own HTJ2K codestream | the rest of the same codestream; nothing sent twice | every frame | 0.271 first (level 1), 1 in all |

**The owner's rule**, as Amendment 3 records it (12-01 16:40): R is shown "where the frame is about two times the screen or more,
at the smallest level still at least the screen's size, so the painter only scales down"; elsewhere the exact frames
come whole. **The build departs from it in one way**: it makes one level a series, level 1 (each side halved once,
0.271 of the bytes), and uses it where the frame shrinks onto the screen by 2 or more; elsewhere the page delivers E
and says so. A frame four or more times the screen still gets level 1, not the smaller level the rule names
([its PR body](https://github.com/dary-dc/wt-pacs/blob/91e6b81369947feba2d93e1ef333c2de4ea1ee7a/docs/queue/FIT-SWITCH/pr-body.md):
"One level per series"). It is in the release behind `?delivery=level` (PR 474, merged 12-03); `view` stays the
default.

**The mechanism.** Each delivery is bound by the slower of two things: its bytes over the link, or the client's
decoders. `T = max(bytes ÷ G, N · d)`, with *G* the link's goodput, *N* frames, *d* one frame's decode spread over
the decoders (**theory**, [link profiles §5](https://github.com/dary-dc/wt-pacs/blob/1d237ba9513e444f75a8d687a82b6e789f40b44a/docs/transport/link-profiles.md#5--the-three-deliveries-per-profile-device-and-size-2026-12-02-derived)).
So each crossover is a goodput, and none depends on the series' length:

```mermaid
flowchart LR
  S{"frame at least<br/>2x the screen?"} -- yes --> R1{"G above G_R?"}
  S -- no --> E1{"G above G*?"}
  R1 -- yes --> R["R first:<br/>decoders bind V,<br/>R has 0.27 of the bytes<br/>and a cheaper decode"]
  R1 -- no --> V["V first:<br/>the link binds,<br/>fewest bytes win"]
  E1 -- yes --> E["E: the exact decode<br/>is cheaper than the view's"]
  E1 -- no --> V
```

**The numbers** (`dbts_b1`, crossovers **derived** from **measured** decode times; *d*_L, the level's decode, is
**theory**, a quarter of the exact one):

| | V turns decode-bound | R beats V (*G*_R) | E beats V (*G*\*) |
| --- | --- | --- | --- |
| the round's phone | 77 Mbit/s | 97 | 357 |
| desktop stand-in (4-core cloud host, no GPU) | 36 | 45 | 166 |

* `dbts_a1` (no R on a phone-sized screen): E beats V from 791 Mbit/s on the phone, 368 on the stand-in (**derived**);
  the 11-22 phone round **measured** the opposite at ≥ 568 Mbit/s (E ÷ V 0.771), so that row is the least trusted.
* FIT-SWITCH, interleaved ABBA, 6 rounds, 1080 × 2100 canvas (**measured**, medians counted from the navigation, which
  round 2 found inflates a relaunch's first picture; a harness fix is open): on `dbts_b1` R's first picture ×0.59
  of V's on a clean relay, ×0.92 on emulated LTE; its fill of exact frames ×1.58 and ×5.18 of V's lossy fill.
* Quality of the first picture (**measured**): R on `dbts_b1` at the phone's canvas PSNR 46.1 dB, SSIM 0.990, e_N ÷ σ
  2.67 (above the noise rule's bar, partly the reference's own aliasing: **theory**); V at Q 8 on `dbts_b1` PSNR
  52.05 dB over all samples, 47.43 in the window ([`docs/av1/README.md`](../av1/README.md)); V's SSIM at Q 8 is not
  in the repository's docs and was not measured for this page. The two are **not comparable**: R's PSNR is taken at
  the phone's canvas, V's at full size.
* **Size moves no crossover; it decides whether a whole fill can arrive at all.** At 218 Mbit/s and 5 s given to a
  fill (an example, not a target): E fits 136 MB, R 503 MB, V 630 MB of exact series (**derived**, wire only). A 1 GB
  series misses every one, so a large series is read through the window ([the client page](client.md) §3), on every
  link; window v0 is built behind `?window=v0` and its timing kept it off in this release.

**Alternatives, and why not in this release.** A route picked per device class: no readable key orders phones by decode
speed (**source**, [`phone-decode-route.md` §3](https://github.com/dary-dc/wt-pacs/blob/aabe77bf8793d94854e15a3ee40a4210ad88e427/docs/decisions/phone-decode-route.md#3--the-options)).
A probe before the fill: every load pays a start and one exact frame. The fill measuring itself and switching once:
a margin to choose, not built. A split fill (each group in its cheaper form): 1.4–1.8 s on the phone (**derived**, on
the assumption that decode times add), but structural. A stretched (enlarged) level: "will add complexity that we
don't want for now" (the owner, 12-01). So this release keeps V by default and the other two a URL away.

**Open.** Every crossover is from one phone and a stand-in, on relays; eight predictions (P1–P8) wait for real
links (link profiles §7). The level's decode is unmeasured on any device. The deploy image serves no level series.
What the level path would give a later tile or zoom path, and what removing it costs (theory): [`../htj2k-tiles.md`](../htj2k-tiles.md)
§Beyond the preview.

**If the end must be lossless, why not always send the exact series?** Because on
a slow link it is 4.6–14.6× the bytes of the view (**derived**, `dbts_b1` to `dbts_a1`): at LTE's 27–85 Mbit/s the
exact fill of `dbts_b1` takes 10–32 s against the view's 2.4–6.9 s (**derived**, link profiles §5, the phone). On a fast link it is the better
choice where the frame is small, and R is where the frame is large: that is why all three are kept switchable.

## 2 · On a fast link, the phone waits for its decoder

**What it is.** On home Wi-Fi the round's phone filled `dbts_b1` from the **exact** series in **1.74 s** and from the
**view** in **3.68 s** (**measured**, 11-22, [`phone-decode-route.md` §3](https://github.com/dary-dc/wt-pacs/blob/aabe77bf8793d94854e15a3ee40a4210ad88e427/docs/decisions/phone-decode-route.md#3--the-options)):
the smaller download was the slower fill. (The diagnosis's medians of its counted loads read 1.84 s and 3.75 s.)

**The mechanism** ([the diagnosis](https://github.com/dary-dc/wt-pacs/blob/a9424daca11e556b663e7a2f0c71fa0089238f0d/docs/decode/README.md#the-views-fill-on-a-phone-diagnosed)):

```mermaid
flowchart LR
  W["wire: 22.66 MB of view<br/>at ≥ 568 Mbit/s<br/>≤ 0.32 s (derived)"] --> D["three AV1 decoders<br/>busy 83 % of the fill<br/>(measured)"]
  D --> C["read-back: 25.6 MB copied,<br/>17 MB packed a frame<br/>(measured)"]
  C --> P["painter"]
```

A view frame, 8.5 megapixels at 10 bits, took 173 ms on its decoder against 79 ms for an exact frame (**measured**,
11-22, read-back included), and the browser hands a monochrome frame back as three planes (**source**), hence the
copies. The link finishes in a third of a second; the decoders take the rest. A fourth decoder gave nothing (**measured**, bench).

**The numbers.** 11-22: 3.75 s a view fill (8 loads); 12-01's round 2, with a copy overlapped with the next decode:
**2.41 s** (32 loads, **measured**; different days, not interleaved, so the drop is likely, not proven). Cloud check
of one lever: the read-back 34.9 ms a frame, 20.7 ms with its buffer reused (−41 %, **measured**, x86, synthetic
frame).

**Alternatives.** Three cheap levers, each wanting one timed phone cell; none is a row yet, and none is in this release
([the diagnosis](https://github.com/dary-dc/wt-pacs/blob/a9424daca11e556b663e7a2f0c71fa0089238f0d/docs/decode/README.md#the-views-fill-on-a-phone-diagnosed)
§The levers): reuse one copy buffer; code the view in 2–4 tiles so one frame can use several cores (**theory**);
single-frame groups instead of 8, +1.1–1.2 % view bytes (**derived**, on the assumption that an all-intra frame is the
size of today's keyframe), which would make the window and the cache simpler but lose PR 447's overlap, which stops at
a keyframe.

**Open.** Why a frame takes 173 ms inside the fill against 113 ms on the bench (×1.5) is not known. No per-thread
CPU or wire time was recorded on the phone.

**So is the view wrong for phones?** Not on the links we target. Below about
77 Mbit/s (**derived** with round 2's decode, 48 ms a frame; ~83 in `phone-decode-route` §4) the link binds and the view, the
smallest download, wins (§1). Above it the phone's decode binds the view, yet the view still wins until another
delivery's bytes and decode beat it: R from about 97 Mbit/s where it applies, E only from about 357 (**derived**,
`dbts_b1`, one phone, link profiles §5). Where R does not apply, V wins at every profile's middle goodput on the phone.

## 3 · The *Lossless* mark, and what the AV1 view may claim

**What it is.** A frame the reader asks to see exactly is marked *Lossless* only when its check proves it the
original, bit for bit. The AV1 view
claims nothing: it is labelled *AV1 view*, a neutral name (the owner, 11-30: "we'll prefer 'av1 view' or
something neutral ... it's terrible for marketing ... something with 'lossy'"), and the exact frame's *✓ Lossless* is what tells the two
apart ([`client/viewer/screen.js`](../../client/viewer/screen.js)).

**The mechanism** ([`client/decode/decoder.js`](../../client/decode/decoder.js) `checked`, [`frame-integrity` §5](https://github.com/dary-dc/wt-pacs/blob/aabe77bf8793d94854e15a3ee40a4210ad88e427/docs/decisions/frame-integrity.md#5--the-mechanism)):

```mermaid
flowchart TD
  A["exact frame decoded"] --> H{"XXH3-64 of its samples<br/>= the ingest's digest?"}
  H -- yes --> L["painted, marked ✓ Lossless"]
  H -- no --> R2["decoded once more<br/>on another route"]
  R2 --> H2{"matches now?"}
  H2 -- yes --> L
  H2 -- no --> F["'Lossless check failed · AV1 view shown'"]
  N["no digest for the frame"] --> U["never marked Lossless"]
```

A frame the downloader could not deliver is asked once more, then withheld and painted as nothing, never as the
previous frame (PR 452, in the release). Under `?delivery=level` (PR 474) each whole frame is checked the
same way before it replaces its preview.

**What the check proves, and where it stops.** It catches everything in front of it: the store, the server, the
wire, the receive code, the decoder. It cannot see what is behind it: the held frame, the texture, the window and
level parameters, the label (**theory**, the fault model; `frame-integrity` §5), nor the glass (`frame-integrity` §4). A view frame
decoded in hardware is shown unchecked, because "A hardware decoder hands the browser an image, not samples"
(**source**, `frame-integrity` §5); in the one browser measured, a 10-bit view came back from hardware as 8-bit
`RGBA` (**measured**, the phone's cell 4, [the diagnosis](https://github.com/dary-dc/wt-pacs/blob/a9424daca11e556b663e7a2f0c71fa0089238f0d/docs/decode/README.md#the-views-fill-on-a-phone-diagnosed) §The levers). The owner's word of 11-23 decided that such a
view goes unchecked; it is not the source of the fact.

**Why the view claims nothing.** No reader study chose its quality, and the US mammography rule reads lossy images as
not original. The 2023 MQSA final rule, 88 FR 15126, Response 100 (**source**, quoted in
[`docs/av1/visually-lossless.md`](../av1/visually-lossless.md) §1):

> "images that have undergone lossy compression, which does not maintain all of the data related to the mammogram
> image files, would generally not be considered to be ''original'' mammograms for the purposes of § 900.12(c)(4)."

**Alternatives.** A ✓ on the view (not recommended, `frame-integrity` item 1: one mark meaning integrity on one line and fidelity on the other); the
view's reconstruction digest on software decodes (PR 368, not in the release: +1.9–3.7 % on the fill, **measured**);
a digest of the view's coded bytes from the ingest (later, Amendment 2 (a)).

**Open.** The metadata digest and the coded-bytes digest are designed, not built. Whether one re-ask is enough after
a silence longer than an ask and its re-ask ride out (about 57 s, **derived**: 28 + 1 + 28, `frame-integrity`
§3.6, which recommends once) stays open: no source gives an outage distribution in seconds on a real wireless link. The check's cost on a phone is
1–10 % of a decode (**theory**).

**Can a radiologist read from the AV1 view?** The product does not say so. The view
is for scrolling and finding; the exact frame is one press away and its mark is earned by a check, not by a setting.

## 4 · Fixtures and limits

Three timed DBT volumes of one dataset (`dbts_a1`, `dbts_b1`, `dbts_c1`); the largest, `dbts_b1`, 107 MB exact, 50
frames of 2560 × 3328 at 10 bits, the only one with frames about twice a phone screen, so R is measured on one
volume. Larger public volumes exist (1.44 GB, 8.45 GB studies; [LARGE-SERIES-FIND](https://github.com/dary-dc/wt-pacs/blob/91e6b81369947feba2d93e1ef333c2de4ea1ee7a/docs/queue/LARGE-SERIES-FIND.md)), not fetched.
One premium phone on one home Wi-Fi link (≥ 568 Mbit/s, a lower bound), software decode, the view at Q 8 G 8 in one
tile. Desktops are stood in for by a 4-core cloud container without a GPU, headless Chromium, SwiftShader; FIT-SWITCH's
links were a Python relay, its LTE reaching about 12 of 50 Mbit/s offered, unexplained. No Safari, no radio link, no
5G, no lossless-sourced breast ultrasound clip, no reader study.
