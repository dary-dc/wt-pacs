# dav1d fetched only where WebCodecs refuses

**The question:** every AV1 page fetches dav1d-WASM whether or not it decodes a frame with it. Can a page that
WebCodecs serves skip those bytes without making a refusing device slower to its first picture?

*Folded 2026-11-14 from `claude/dav1d-lazy:docs/lines/proposals.md` §P6 (`7cf46ef7`, theory and protocol, 2026-11-11),
`claude/proposals:docs/lines/proposals.md` (`5b4c3341`) §Red team *Corrections to §P6*, §R0, §R5 and §Consolidated,
`claude/direction:docs/lines/client.md` §4 item 7 and `claude/reviews-2026-11-13:docs/reviews-2026-11-13.md` §4. Not
built on this branch.*

## Theory (2026-11-11, by a session that measured none of it)

Today dav1d is fetched three ways: `client/viewer/head.js` preloads `av1-dav1d.js`, `dav1d.js` and `dav1d.wasm` once
the metadata says `codec: "av1"`; each decoder worker's `av1.js` `init` fetches the glue and WASM again; dav1d is
instantiated only on first use, so a page WebCodecs serves pays bytes, not compile or heap. The preload warms only the
HTTP cache for the workers (Fetch consumes a preloaded response only for a Window client; HTML keys the map to the
Document). Bytes: **636 484 B raw, 243 481 B gzipped** (level 6, the deploy template's); `dev-server.py` does not
compress. Per accepting page that is **−0.24 to −0.64 MB** (an assumption: which one a page pays depends on the host's
compression). Who needs it: a ≤ 10-bit unit goes to WebCodecs once its layouts' probe passes, to dav1d after a refusal
or a failure; Firefox 157 refused every grey payload and WebKit takes 8-bit 4:2:0 only (every AV1 frame on an iPhone
goes to dav1d); **no phone's WebCodecs AV1 has been probed here**.

The forms: **(a)** today; **(b)** on refusal: no preload or fetch at start, dav1d fetched at the first refusal or
failure, so a refusing device waits about 4 more round trips after its first payload (cold-open measurement: 11.93
against 7.96 round trips to the first frame); **(c)** probe at start: no preload; each worker's `init` probes the
layouts the metadata implies while the session dials and fetches dav1d at once on a refusal, when `VideoDecoder` is
absent or the series is over 10 bits. (c) is the form proposed. A failure inside a group costs the same in every form
(dav1d refuses a unit whose predecessor it did not decode).

**Correction before the run (red team, 2026-11-11):** the registered bars (first picture ≤ 10 ms above (a), fill
≤ 1.02×) sat under the measured spread of two builds that change nothing (+1 to +30 ms,
[`measurement-noise-floor.md`](measurement-noise-floor.md)); so an A/A arm (a′) joined the rotation and each
tolerance became the larger of the registered value and the A/A spread, read on the cells pooled.

## Measured (2026-11-12, by another session; amendments written before any counted run)

**Fixtures:** the demo commit `157b7109`; `dbts_a1-q8-g8-cut`, `dbts_b1-q8-g8`, `dbts_c1-q8-g16-cut`; one 4-core cloud
host without a GPU, headless Chromium; two static hosts (nginx with gzip 6, and `dev-server.py`), clean and 1 % loss
links, 20 Mbit/s. **Cut to 5 rounds of the registered 9** (the host ran 1.07 rows a minute; nine rounds were 14 h).
The static host's TCP is not on the sessions' UDP queue, so dav1d's bytes never competed with the fill: **this
understates any gain of (b) and (c)**. 507 rows.

* **Route taken (WebCodecs accepts):** no cold load of (b) or (c) asks for dav1d; (a) and (a′) ask three times
  (636 484 B raw, 243 779 B gzipped). First picture pooled against (a): (a′) +1.0 ms, (b) −104 ms, **(c) −128.5 ms**
  (tolerance 10 ms); fill 0.975× and 0.976× (tolerance 1.02×); one cell of 12 over the first-picture tolerance in each.
* **Route refused (lever on in every arm):** every load all on `av1-dav1d`. First picture pooled: (a′) −12 ms,
  **(b) +192.5 ms**, 11 of 12 cells over the 50 ms tolerance: **(b) fails**; **(c) −128 ms**, 0 of 12 over: holds.
* **Route failed mid-group** (3 rounds × 3 series × 3 arms, clean, dev host, cold): every arm received the same frame
  count with the same routes. The frames that fail differ between arms by one to five in 6 of 9 rounds, and (a) varies
  the same way between its own rounds (`dbts_a1` 28–32 then 28–31). By its letter ("the frames that fail … are those of
  (a)") rule (3) is **not met**; the variation is not shown to be the arm's.
* Warm loads asked for nothing on either host (no heuristic-cache question left).

## Verdict, scope

Form (c) meets rules (1) and (2) on the rig; rule (3) is open on its letter, since the reference arm itself varies.
Form (b) fails. Three DBT volumes, one host, 5 rounds, an understated gain; no phone. *Decides:* rule (3) re-read
against arm (a)'s own round-to-round spread (a registered reading of outcome sets and an A/A pair, 9 rounds), then the
owner's yes to build (c), about 13 lines of `av1.js`, `head.js` and `viewer.js`; and a phone's WebCodecs AV1 probe on
record.

Raw rows: `claude/proposals:lab/proposals/rows/` (`r5-summary.txt`).

*Re-read 2026-12-22 (below):* rule (3) holds against an A/A pair, and (c), built, meets all three rules on the
product's viewer of `claude/release-v0`; the phone's probe is still owed.

## 2026-12-22: form (c) built, run on the product's viewer

### Protocol (written and pushed before any counted run, by the session that built (c))

**Decides:** whether form (c), as built on `claude/dav1d-on-need` (`820c2d031`: `client/decode/av1.js` `init`,
`client/viewer/head.js`, `client/viewer/viewer.js`, and the list's preload in `client/viewer/list.js`), goes to review for
the release in place of (a).

**What (c) does as built.** The page and the list preload no dav1d file. A decoder worker whose series is optimal
quality (grey, unsplit, at most 10 bits: the metadata's `lossy.depth`, which a dialling link carries too) probes
WebCodecs with `g<depth>` at start, beside the dial, and fetches dav1d's module, glue and WASM only on a refusal (no
`VideoDecoder`, the lab's `refuseWebCodecs`, a failed load or probe). A series that names no layout (an exact AV1 series)
fetches dav1d at start, as (a) does. A refusal later, on a payload, imports dav1d then, as in every form.

**Arms**, each a worktree served by its own `scripts/demo-pair.sh`: **a**, `claude/release-v0` at `55da266aa`; **aa**,
the same commit in a second worktree (the A/A pair); **c**, `820c2d031` (`55da266aa` plus the change alone).

**Fixtures and rig:** `dbts_a1-q8-g8-cut` (56 frames, 1142×1785, 12-bit cut to 10) and `dbts_b1-q8-g8` (50 frames,
2560×3328, 10-bit), from `scripts/demo-series.sh`; one 4-core cloud container without a GPU (SwiftShader), Playwright's
headless Chromium, a fresh browser each load (cold). Both sessions and the static host's TCP through one
`lab/scripts/link_impair.py` at 20 Mbit/s, 30 ms one way, a 1000-packet queue, TCP sharing the rate (so dav1d's bytes
compete with the fill, which the 2026-11-12 run did not do); the dev host (`dev-server.py`, no compression). No phone:
no time here is a phone's, and the routes are Chromium's.

**Routes:** *accepted* (WebCodecs takes every frame); *refused* (the lab's `refuseWebCodecs`); *failed* (WebCodecs
fails the top unit of frame index 3 once, by the same response rewrite of `av1-webcodecs.js` in every arm,
`lab/dav1d-fetch/cells.mjs`). **Order:** 9 rounds; in each, the routes, the series and the three arms each in an order
drawn from seed 20261222 and the round (`lab/dav1d-fetch/run.sh`). 162 loads. Misses (a load with no first picture, a
driver error) are reported and not replaced.

**Measures:** first picture (the overlay's first write, ms from navigation, the page's clock); the dav1d files asked
(Playwright's requests of the page and its workers, cache hits included) and their bytes on disk, each file once;
on *failed*, the frames the page could not show (stepped to each after a 30 s wait; overlay empty).

**Rules, and what each outcome leads to:**

1. *accepted*: (c) asks no dav1d file in any load, and its first picture, as the median over rounds of the paired
   (c − a), is not above the tolerance T = the larger of 10 ms and the A/A spread (the 90th percentile over rounds and
   both series of |aa − a| on that route).
2. *refused*: the same with 50 ms in place of 10 ms; every load's frames on `av1-dav1d`.
3. *failed* (the open rule of 2026-11-12, re-read): per series, the median over rounds of |F(c) △ F(a)| (the frames
   unshown in one arm and not the other, same round) is at most the median of |F(aa) △ F(a)| plus one.

All three hold: (c) goes to review as built. Rule 1 or 2 fails: not adopted; the page says by how much and on which
series. Rule 3 fails: not adopted until the difference is explained from the code.

**Predictions (theory, before the run).** *accepted:* (a) asks dav1d's three files (636 450 B on disk at `55da266aa`:
`av1-dav1d.js`, `dav1d.js`, `dav1d.wasm`), (c) none; at 20 Mbit/s those bytes are about 255 ms of the link, and the
page's preload puts them ahead of the first frames, so (c) − (a) is predicted between −50 and −260 ms. A (c) that asks
any dav1d file, or a median (c) − (a) above T, refutes it. *refused:* (c) fetches dav1d once the worker's start refuses
(at once with the lab's lever), (a) from the page's preload once the metadata lands, earlier; predicted (c) − (a) between
−50 and +50 ms; above +50 ms refutes "no cost to a refusing device". *failed:* the same frames in every arm (the
failure costs the same in every form, the dav1d route refusing a unit whose predecessor it did not decode).

Pilots (uncounted, not reported as results) ran the driver on `dbts_a1-q8-g1-cut` and `dbts_a1-q8-g8-cut` to fix how an
unshown frame is read.

### Results (measured, 2026-12-22 16:41–17:28 UTC, the protocol above at `c4d370904`)

162 loads, none missed. Raw rows: [`lab/dav1d-fetch/rows/2026-12-22.jsonl`](../../../lab/dav1d-fetch/rows/2026-12-22.jsonl);
the reading: `python3 lab/dav1d-fetch/summary.py` over them. First picture, median of 9 rounds, ms from navigation:

| route | series | a | aa | c | c − a, median of pairs | aa − a | T | over T | dav1d asked (a / c) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| accepted | `dbts_a1-q8-g8-cut` | 1771 | 1774 | 1508 | **−263** | +2 | 33 | 0 of 9 | 12 asks, 636 450 B / none |
| accepted | `dbts_b1-q8-g8` | 2065 | 2087 | 1834 | **−253** | +20 | 33 | 0 of 9 | 12 asks, 636 450 B / none |
| refused | `dbts_a1-q8-g8-cut` | 2221 | 2222 | 2154 | **−67** | +10 | 63 | 0 of 9 | 18 / 15 asks, 636 450 B each |
| refused | `dbts_b1-q8-g8` | 2567 | 2561 | 2324 | **−195** | +10 | 63 | 0 of 9 | 14–16 / 11–13 asks, 636 450 B each |

* **Rule 1 holds:** no (c) load asked a dav1d file; every first picture on `av1-webcodecs`; (c) − (a) −253 and
  −263 ms against a tolerance of 33 ms (the A/A spread, over the registered 10).
* **Rule 2 holds:** every first picture on `av1-dav1d` in every arm; (c) − (a) −67 and −195 ms against 63 ms. The
  prediction (−50 to +50 ms) is **refuted on the good side** for `dbts_b1`: a refusing load was not slower but faster.
  Why is not shown; (c) asks dav1d's files fewer times than (a), and (a)'s page preload shares the link with the first
  frames' asks. Theory, not measured.
* **Rule 3 holds:** in every arm and round, the forced failure of frame 3 left frames 3 to 7 unshown (the rest of its
  group of 8), `|F(c) △ F(a)|` = `|F(aa) △ F(a)|` = 0 on both series. The 2026-11-12 variation did not recur on this
  build. That a failure withholds the rest of its group in every form is the open question of a decoder lost
  mid-group, not this one's.
* Not registered, read for scope: the status line's fill, (c) / (a) 0.90 and 0.95 accepted, 0.93 and 0.98 refused
  (A/A 0.98–1.03).

**Verdict, scope.** Form (c) as built meets the three registered rules on the product's viewer: **−253 to −263 ms to
the first picture where WebCodecs takes the series, 636 450 B not fetched, and no cost where it refuses**, on two DBT
volumes (10-bit and a 12-bit depth cut), one 4-core cloud container with software rendering, headless Chromium, one
link (20 Mbit/s, 60 ms round trip, the page's TCP sharing it), the dev host uncompressed (gzip would leave about 244 kB
to save, by the 2026-11-12 count), cold loads only. The host was not shown to saturate, nor shown not to: each load
decodes on the same 4 cores the servers and the relay run on, the same for every arm. Not claimed: a phone's time, a
phone's WebCodecs AV1 (no phone has been probed here; a phone that refuses gains nothing from (c) and, by rule 2's
result, loses nothing), other engines, warm loads, and two paths that keep dav1d fetched as before: an exact AV1 series (its worker fetches dav1d
at start) and a view opened from the series list (the list's warm-up still fetches dav1d's three files while it is read,
§The review's fix). A series ingested with `--grey8 420` is coded `g8f` but hinted `g8`: an engine that passes one probe
and fails the other fetches dav1d where unused, or at the first payload; no served series is so coded (*theory*).

## 2026-12-22: the review's fix

The blind review found that (c) as run also took dav1d's three files out of the series list's warm-up
([`list-preload.md`](list-preload.md) §1), so a reader whose WebCodecs refuses, and every exact AV1 series, would fetch
dav1d cold after a click from the list where it had been cached (*theory*; the run opened each view directly, cold, and
did not cover the list path). The fix puts the three files back in `client/viewer/list.js` and its test as on
`55da266aa`; `av1.js` and `head.js` stay as run, so the view's cold path, the one measured above, is unchanged and not
rerun. The hint now names `g<depth>` for any optimal-quality depth: a depth with no probe (12 bits and over) fails its
probe and fetches dav1d once `av1-webcodecs.js` has loaded, where the dropped `<= 10` guard fetched it at `init`
(*theory*; no served series is lossy over 10 bits). Cutting the list's dav1d bytes too would be a new measured
question (the list path, a refusing engine), not this change. `client/viewer/list.test.mjs` holds both halves: the
list fetches dav1d's three files (fails with any one of them removed, or the glue and WASM together), and the view preloads none of them for any series (fails with `head.js`'s dav1d module or glue and WASM preloaded again).
