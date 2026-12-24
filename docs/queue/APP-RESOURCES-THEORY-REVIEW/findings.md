# APP-RESOURCES-THEORY-REVIEW: findings (2026-12-24)

Blind review of `docs/app/evidence/resources-by-route.md` on `claude/app-resources-theory` at `94bb98bb9` (PR 832), against
its brief and its plan. Nothing built or run; the run's committed samples recomputed, the code reads redone, sources fetched.

## What holds

* **Every per-process median** of §1 and §2 recomputes from `client-cost-emulated/run-51510052099-4faf52b55/*/samples.jsonl`
  (*derived*, a script over the 21 visits): K 627.9 / 496.2 MiB (app 110.3 / 110.6, renderer 489.0 / 357.4, provider 23.8),
  C 317.9 / 317.7; K ÷ C PSS 1.978 (1.783–2.122) at peak, 1.563 after; outside the frames 4.11 × at peak.
* **D1 holds exactly.** `costs.py`'s `cost()` subtracts every pid's first-sample ticks; the Compose app sits in round 1's
  and round 5's first sample with 207 and 219 ticks, Chrome in round 2's with 99. Counted from the launch: K ÷ C 1.707
  (1.649–1.802), B ÷ C 1.730 (1.681–1.751); as the script counts: 1.727 (1.649–3.557).
* **D2 holds**: `lab/viewer-shell/android/run.sh` `adb reverse` to the relay, `README.md` "through `lab/loopback-relay` on
  the host", `Carrier.kt` imports `okhttp3.WebSocket`. **D3 holds**: `Store::new(frame_bytes * count as usize)` in
  `lab/compose-app/core/src/lib.rs` at `91cd4ac4e`.
* **Code reads hold**: `VIEW_MEMORY = 256 * 2 ** 20` (`controller.js`); `decoders: Math.min(3, …)`, `perDecoder: 2`
  (`downloader.js`); the cache's writes wait on `quiet()`, "never during a fill"; `DEPTH` 8 and `mpsc::channel(2)` in the
  trial; quinn `Windows` default `connection: 15 << 20`. The paint keeps one `texStorage2D` texture, so no GPU copy of the
  series on a phone (*read*; the page could say so in §4).
* **Heap growth and worker cost** are quoted correctly from `docs/decode/README.md` §What decoding actually demands and
  §What a decoder worker costs (2.6 MB before the first decode).
* **Sources, fetched 2026-12-24**: 3h, 3h′, 8b′, 3i, 3j, 3j′, 3l′ (with the default `RENDERER_PRIORITY_IMPORTANT`), 3g′
  and the 4 GB row (2 048 / 1 024 MiB), 2b (`didComputeAvailableMemory`, threshold `3 * GB`), 7a (the 3G state machine),
  7b, 7b″ (table cells, joined), 6c: all verbatim. The memory-limiter page names no isolated process or renderer, so
  "not found" on the renderer's ceiling is right.

## Blocker

* **B1. R1's bound that rules the page out does not follow from its own derivation.** §7: "rules the page out on Android
  if over 6 × (*derived*: past the emulator by the whole of the fill's transient again), or if K's non-frame part is
  over 600 MiB". The emulator's non-frame part is 410.2 MiB over C's 100.2; adding the whole transient again (131.6 MiB)
  gives 541.8 MiB, **5.4 ×**, not 6 × nor 600 MiB (*derived*). The prediction is 2–5 ×, so 5–6 × is neither predicted
  nor refuting. This bound is the brief's item 7, the one line on which a route falls. *Fix:* re-derive the bound or
  state it as a choice with its reason (a kill, a ceiling's headroom), and leave no gap between the predicted range and
  the refuting one; say how it sits beside A3's 2.5 × on the ratio with frames.

## Majors

* **M1. The coded size of `dbts_a1` is not settled, and two sources disagree by 2 ×.** The page takes "about 34 MB"
  from `switch-designs.md` (its "run sheet's per-cycle size"), but `docs/av1/snr-preview.md` §3 gives the volume's HTJ2K
  bytes as 67 812 443 B for `dbts_a1` and 107 407 602 B for `dbts_b1`, and §6 uses that second source's 107 MB for
  `dbts_b1` (where `switch-designs.md` says 23.2 MB). With 67.8 MB the cache's wait is ≤ 64.7 MiB, the ring ~9.2, and
  the "~99 not known by part" ~67 (*derived*). The run's rows record no bytes. *Fix:* one coded size per series from
  the bundle the run served (its `series-server` input), the rows of §1 and §6 that follow it redone.
* **M2. "Those for iOS and Android memory are also in `raw/memory-window-by-device-sources.md` §8–§9" is untrue for
  most.** Of the 26 quotes, only 1a, 1b, 1d′, 2a and 3l′ are there; the rest are nowhere else in the repository. Those
  fetched hold (above). *Fix:* the sentence names the five; the page stays their home.
* **M3. R3 contradicts itself**: "K ÷ C at most the emulator's 1.71 ×, and 1.3–1.9 ×", refuted only "over 2.2 ×", the
  2.2 with no derivation. *Fix:* one predicted range, a refuting bound derived from it.

## Minors

* m1. Outside the frames after the visit: 278.5 ÷ 100.0 = **2.78 ×**, written 2.7 × (§4).
* m2. §2 has native Arm decode 1.3–2.0 × the SSSE3 arm; §4 "C's decode rises 1.2–1.8 ×". And `docs/decode/README.md`
  states P-ARM two ways (its table: "1.3–2.0× the browser's on the same phone"; §P-ARM: "scalar 1.3–2.0× the SSSE3
  arm"); the page derives 0.87–1.8 × from the second without naming the first.
* m3. The after-visit check: K's app less C's non-frame is 110.6 − 100.0 = 10.6, not 10.4; 174.1 against 178.5.
* m4. The renderer at rest (~79) and the transient (~99) are found by subtracting upper bounds (≤ 48, ≤ 32.4), so each
  is a lower bound; "≥ ~79" and §6's 100–210 MiB "price of the family" inherit it.
* m5. §4's K non-frame "renderer's 271.3, provider's 23.8 and app's 110.3" sums to 405.4, not the 410.2 used (a median
  of sums); say which.

## Verdict

One blocker (B1), three majors; the parts, the defects D1–D3 and the sources hold. Not merged (the row's brief).
APP-RESOURCES-THEORY-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.

**For the owner, in plain words.** The page's account of where the app's memory goes checks out against the emulator's
own rows: the extra cost of keeping our page is the web engine, not our decoders, and the faults it found in the
emulator run are real. What does not hold yet is the line it draws for a phone: the number at which the page would be
ruled out is not what its own arithmetic gives, and one input, how many megabytes the series weighs on the wire, comes
from two pages of ours that disagree. Both are corrections to the page, not new measurements.
