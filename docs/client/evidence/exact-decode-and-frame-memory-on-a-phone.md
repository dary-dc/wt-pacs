# The exact frame's decode, and shared against transferred frame memory, on a phone

**Status: pre-registered, not run.** Written 2026-12-22 by a session that will not run it; every number below is
*theory* or *derived* from files on record unless it says *measured*. The page is pushed before the first counted
open, and the result cites this commit.

**Changed 2026-12-22, before any run**, after the protocol's blind review; the predictions and C9's rule are not
changed. §3: the phone's PSS counts Chrome's own renderers only (another app's WebView renderers were matched too, and
the low-memory killer would have moved their sum between arms); the battery pause is the driver's, written as a row; the
crossover's frames are the ones the bytes brought; `--read` prints §2's three refutation tests and the sampling gaps.

## 1. What it decides

**Q1, the exact frame's decode on a phone.** Which links bind the exact series' fill by the wire, and which by the
phone's decode: `docs/transport/design.md` §Open, *The target links*, "HTJ2K wire-bound almost everywhere if its phone
decode keeps the cloud's ratio (unmeasured)".

* The rule (*derived*, `claude/link-targets:docs/transport/link-profiles.md` §The rule): a fill is bound by max(wire,
  decode) a frame, so with *b* a frame's bits and *d* the effective decode a frame (the per-decoder time ÷ the
  decoders), the wire binds below the **crossover goodput** *b* ÷ *d* and the decode above it.
* Outcomes. **(a)** `dbts_b1`'s crossover ≥ 470 Mbit/s: the record's placement stands, HTJ2K wire-bound on every
  profile but 5G mmWave and the measured home Wi-Fi; the transport rows keep every profile. **(b)** Between 212 and
  470 Mbit/s: the decode binds on the good Wi-Fi and the fast 5G sub-6 sessions too; those profiles' transport rows
  cannot move a phone's exact fill, and the HTJ2K decode (the decoder count, the codestream's layout) becomes the
  phone's lever there. **(c)** Below 212 Mbit/s (the US median cellular goodput the profiles cite): the phone's exact
  fill is decode-bound on most profiles, as the AV1 view's already is above ~83 Mbit/s; the transport page says so per
  profile. The transport stays a main investment either way (the queue's standing rule): this places profiles, it
  lowers no row.

**Q2, C9 of `docs/paths-inventory.md` §Proposals** (on `claude/paths-inventory`): pixels cross from the decoders in a
transferred `ArrayBuffer` (the default since 2026-12-03) or, under the lab's `pixels: "shared"`, a
`SharedArrayBuffer`. One of the two paths goes.

* **The rule, as C9 proposes it, read here before any row.** Shared stays only if, on every series below, (i) its
  renderer peak is lower than transferred's in **every** pair, and (ii) the pairs' 95 % interval of the difference
  (transferred − shared) lies wholly above zero, and (iii) its fill is no slower: the 95 % interval of the difference
  in `report.fillMs` (shared − transferred) does not lie wholly above zero. Otherwise the shared path is removed
  (C9's *Deletes*: `frame-buffer.js`'s shared branch, the decoder's shared path, the lab's refusal, the lab arms; and
  one reason for cross-origin isolation, X1, goes with it).
* **The interval.** Distribution-free, for the median difference: from the *k*-th smallest to the *k*-th largest of
  the *n* differences, *k* the largest whose coverage is at least 95 %. With 6 or 7 pairs that is the extremes (96.9 %,
  98.4 %), so (i) and (ii) are one test; fewer than 6 pairs rule nothing.
* **A renderer killed** (the tab crashed or was discarded during the open) loses its pair on memory for its arm: its
  peak was at least what the phone allowed. Both arms killed in a pair: the pair is void, and reported.

## 2. Predictions, and what refutes each

**Q1** (*theory*). The profiles page assumed the cloud's ratio holds on the phone: the AV1 view's frame decodes in
1.24–1.74 HTJ2K frames' time (containers, 1×), and the phone's view frame took 133–135 ms at three decoders
(`fill-bound-on-phone.md`), so an HTJ2K `dbts_b1` frame should take **78–109 ms a decoder at three decoders** (26–36
ms effective) and the crossover sit at **~470–660 Mbit/s**: outcome (a). Scaled by samples (HTJ2K's block decode
grows with the samples coded; *theory*), `dbts_a1` 18–25 ms and `dbts_c1` 22–31 ms a decoder.
*Refuted* if `dbts_b1`'s median cached decode a frame lies outside 78–109 ms; the per-sample time is *refuted as
constant* if the three volumes' medians a megapixel differ by more than 25 %. The cold opens over the radio
should be wire-bound on every size (decode floor ÷ fill under 0.5, below), the radio's goodput being under the
crossover; *refuted* by a cold `dbts_b1` open whose floor is over 0.8 of its fill.

**Q2** (*theory*, from the desktop rows of [`navigation-memory.md`](navigation-memory.md) §7.1: with shared frames
every decode past the memory window added 16.5–16.8 MiB of PSS until a collection that came ~31 s in; transferred
frames stayed at 0.85–1.0 GB through 90 s of cine). On `dbts_b1` and `dbts_c1`, past the window, **shared's peak is
higher than transferred's in every pair**, by about 10 decodes a second × 16.25 MiB × the 30 s cine, up to what the
phone allows (a killed renderer is likely); on `dbts_a1`, held whole, a tie within 64 MiB (the desktop A/A bar).
Fills: a tie (the transfer is a handle's move, and a phone's fill is decode-bound by 0.76–0.94). So **C9's rule removes
the shared path**. *Refuted* if shared's peak is lower in every pair on every series (the rule then keeps it), or if
transferred's fill is slower with its interval wholly above zero on any series.

## 3. The cells

Both run with `lab/phone/viewer_cells.py` (its §The viewer's cells in `lab/phone/README.md`), on one origin that
serves `lab/` and is cross-origin isolated (`server/dev-server.py` sends COOP and COEP; the web image refuses the
lab's parameters, so neither cell runs on a deployed host), the phone on USB with Chrome open once, nothing else open.

| cell | arms | series | per open | pairs |
| --- | --- | --- | --- | --- |
| **E**, the exact frame's decode | `cold` (the origin's storage wiped: the frames over the radio), then `cached` (the same series reopened at once, nothing wiped: every frame from the downloader's cache, so the decode, not the wire, binds) | `dbts_a1`, `dbts_c1`, `dbts_b1`, `?delivery=exact` | the fill of the memory window, then the report | 4 |
| **M**, frame memory | `transferred` (`?opts={}`) and `shared` (`?opts={"pixels":"shared"}`), both through the lab's parameters so only `pixels` differs | the same three, the default delivery (the AV1 view) | the fill, then 30 s of cine by the page's own button, paused, 5 s; the renderers' PSS sampled throughout | 6 |

**Frame sizes** (`docs/FIXTURES.md`, `docs/av1/payload-format.md` §Bytes; *derived*): `dbts_a1` 1142 × 1785, 12 bits in
16, 3.89 MiB decoded, 1.21 MB coded exact, held whole by the 256 MiB memory window (65 frames ≥ 56); `dbts_c1`
976 × 2513, 4.68 MiB, 1.02 MB, 54 of 69 frames held; `dbts_b1` 2560 × 3328, 10 bits in 16, 16.25 MiB, 2.15 MB, 15 of 50
held. So M's cine decodes again on `dbts_c1` and `dbts_b1`, the case the desktop rows saw, and not on `dbts_a1`, the
control.

**Order.** E's two arms run in that order (the cached arm needs the cold one's frames); the series rotate through
each pair. M's arms and series interleave as the driver's other cells do: each block of two pairs puts each arm first
once, in an order the seed shuffles, the series taking turns leading. The seed is drawn at the start and written in the
rows' first line. Two warm-ups lead, as the driver's other cells.

**Read from each row** (all the page's own, read by the driver; nothing timed from the host):

* E: `report.view.decodeMs.exact`, the mean decode a frame (the decoder worker's `decodeStart` to `decodeEnd`, after its
  queue); `report.device.cores`, so the decoders are min(3, cores) (`client/transport/downloader.js`);
  `report.view.fromCache` (a `cached` open with fewer cached frames than its fill is a failed open);
  `report.fillMs`; the frames received. *Derived:* the effective decode *d* = the mean ÷ the decoders; the crossover =
  8 × (the cold open's bytes ÷ the frames they brought, `view.linkFrames`) ÷ *d*; a cold open's **decode floor** = the mean × the frames ÷ the
  decoders, over its `fillMs`.
* M: `pss`, the summed PSS of Chrome's renderer processes (`adb shell dumpsys meminfo <pid>` for each
  `com.android.chrome:sandboxed_process`, by the process name, so no other app's WebView renderer; on the desktop dry run `/proc/<pid>/smaps_rollup` of each `--type=renderer`) about once a
  second from before the navigation to the open's end; its **peak**; `report.fillMs`; whether the renderer survived;
  the gaps between samples, whose median and longest `--read` prints for checking §4's limit.

`--read` prints the crossover, §2's three refutation tests for Q1 and C9's rule for Q2. The series run under the fixtures'
names (`--series dbts_a1,dbts_c1,dbts_b1`), which the Q1 tests read the frame sizes by.

**Stop rules.** The driver's own: 4 failed opens in a row; the data budget (`--most-mb`). Battery over 40 °C at a pair's
start: pause until under 38 °C; the driver does it and writes the pause as a row (`"kind": "pause"`). A run cut short reports the pairs it has; M rules nothing on a series with
fewer than 6 whole pairs.

**Time and data** (*derived*, not run): E 4 pairs × 3 series × 2 opens of ~20 s, ~8 min, and the cold opens' windows
over the radio, ~150 MB a pair, ~0.6 GB; M 6 × 3 × 2 opens of ~55 s, ~35 min, the AV1 view's bytes (~50 MB a pair,
~0.3 GB). About 45 minutes with the warm-ups.

## 4. Fixtures and limits

One phone, one evening, the Chrome version the rows' first line records; three DBT volumes of one dataset; the lab's
origin on one host, over the phone's radio; software decode (OpenJPH in WebAssembly for the exact series, the
product's WebCodecs request for the view). Limits named before the run:

* E's mean is the report's: no per-frame spread. The `cached` arm's decode runs at the product's decoder count with
  no wire, so it is the decode-bound *d*; a cold open's own mean, with decoders idling on the wire, is likely lower.
* M's PSS is sampled about once a second, so a peak between samples is missed by up to a second's growth (on
  `dbts_b1` up to ~160 MiB, *derived*), alike in both arms; `dumpsys` itself costs the phone CPU in both arms. It
  sums every renderer of Chrome, so another tab's renderer adds a constant: the run starts with no other tab.
* No time from the desktop dry run is quoted (the queue's *Behaviour or time*): it checks the driver and its rows.

## 5. Results

None yet.
