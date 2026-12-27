# Route A's cost on the S23, 2026-12-27

Written before the first counted visit. Protocol: `docs/app/evidence/page-whole-phone-cost.md` at `1458f17e7d` on `claude/page-whole-phone-results`
(`f5e9c9d84` plus one step, below). Kit: `page-whole-phone-apks` of run 51986699115, its digest and all 8 sums checked. Seven rounds, four arms,
seeded orders; the decision table is that page's, unchanged. Data only: nothing decided here.

* **Uncounted first pass** (15:08 UTC, one visit an arm): the arm64 libraries' first run on a device. 4 of 4 exact, each arm proved, none killed.
* **The one change after it, before any count**: Compose's Android compatibility dialog stayed over the next arm's visit; `run.sh` now closes it
  before each visit. Tried first in one uncounted pair, Compose then route A.
* **Known before the count**: route A's arm uses the loopback WebSocket. On this S23 that link costs more processor and less peak memory than
  `journal` ([`PHONE-LINKS-2026-12-26.md`](PHONE-LINKS-2026-12-26.md)), so it is no upper bound for route A on memory.
* **The path**: the phone on Wi-Fi (5 GHz); the laptop answers on its Wi-Fi address but its frames leave by its Ethernet port. The same for every arm.

# Results (added after the run)

**Done.** 15:32 to 15:44 UTC, 12 minutes; **28 of 28 visits counted**, every visit exact and its arm proved, none void, none killed. The page's own
decision table reads **"stands"**: route A is refuted by none of its three bounds on this phone. *Measured*, median (range) of seven rounds:

| arm | peak memory (PSS), MiB | after 15 s, MiB | processor, s | first picture, ms | bytes over Wi-Fi ÷ the series |
| --- | --- | --- | --- | --- | --- |
| (a) route A, **over the loopback WebSocket** | 751 (745–781) | 642 (621–667) | 7.75 (7.63–8.18) | 393 (360–458) | 1.05 |
| (b) the same app, the page's own WebTransport | 739 (659–751) | 627 (613–645) | 7.85 (7.50–8.21) | 396 (325–547) | 1.04 |
| (c) Chrome | 853 (829–881) | 735 (723–769) | 8.30 (7.93–9.03) | 435 (374–487) | 1.14 |
| (d) Compose | 568 (557–576) | 561 (552–572) | 4.28 (4.05–4.47) | not in the kit's rows | 1.33 (1.22–1.56) |

| ratio, paired by round | peak memory | processor | the bound | predicted |
| --- | --- | --- | --- | --- |
| (a) ÷ (c) | 0.90 (0.85–0.93) | 0.93 (0.88–0.99) at the visit's end; **1.05 (0.98–1.09) at the fill's end** (below) | 1.5 | 0.9–1.2: processor holds, memory at its lower edge (0.897) |
| (a) ÷ (d) | 1.33 (1.31–1.37) | 1.83 (1.71–1.91) | 2.5, memory | memory at most 2.05: holds |
| (a) ÷ (b) | 1.01 (0.99–1.18) | 1.01 (0.94–1.06) | none | processor 1.00–1.25: holds |

(a) − (b) at peak, by round: 121, 53, 2, −7, 6, 10, 47 MiB. *Corrected 12-27, after review* (it read "the median, 10, is under the predicted 20,
three rounds are over it"): this sampling neither meets nor refutes the 20 MB prediction, nor places 0.897 inside or below the predicted 0.9; both are
inside the sampler's error (the second bullet below). The resolved reading is the one after 15 s: (a) − (b) median 7 MiB, −2.7 to 48.4 by round.

## What a reader of these numbers needs

* **Route A's arm uses the loopback WebSocket**, not the link that leads. On this S23, in the links sitting, that socket cost more processor and less
  peak memory than `journal` ([`PHONE-LINKS-2026-12-26.md`](PHONE-LINKS-2026-12-26.md)): this is no upper bound for route A on memory.
* **The peak is a sampled one.** Memory is read about every 2.2 s and the 56 frames arrive in 1.3 to 2.1 s (the arms' medians 1.5 to 1.9 s). *Corrected
  12-27, after review* (it read "so a visit has at most one reading inside its fill and a short peak can be missed, in any arm. This may be part of
  (a) − (b)'s spread; not tested"): *measured*, the peak quoted is a transient after the fill, not inside it, in 27 of 28 visits read 0.8 to 4.0 s after
  the fill's end and gone by the next reading; it stands 90–127 MiB above the 15 s reading in every (a), (b) and Chrome visit but (b)'s round 1, whose
  readings fell either side of it (22 MiB), so that round's 121 MiB is (b)'s missed transient. A peak read once resolves a transient of about 100 MiB by
  one reading: it cannot judge (a) − (b) at peak or the 0.9 edge. *Derived*, it carries the two bounds: a sampled peak only under-reads, so only
  (a)'s own miss could hide a breach, and (a)'s true peak would have to exceed its highest reading by 474–576 MiB by round for 1.5 × Chrome, or
  633–684 MiB for 2.5 × Compose, against a largest rise of 267 MiB between two readings of any (a) visit.
* **The dialog.** It was closed before seven visits, each the one after a Compose visit: route A's in rounds 1, 4, 5 and 7, (b)'s in 3, Chrome's in 3
  and 7 (across a round's end). It stayed over Compose's own visits, its cost there not measured.
* **Compose is a trial, not a whole viewer**: no tools, no study list. Chrome Beta is 161, the web view 159.
* Processor time is the arm's own processes', start-up included, over the visit and its 15 s linger; the system's share is not in it.
  *Corrected 12-27* (the processor cell of (a) ÷ (c) read "0.93 (0.88–0.99)" alone, and the app's page took it as route A costing "a little less"
  processor than Chrome): that ratio is read at the visit's last sample, about 15 s after the fill. *Measured*, recomputed by sample from
  `visits.tar.gz` with [`tools/idle.py`](ROUTE-A-PHONE-COST-IDLE/tools/idle.py) (output [`by-sample.txt`](ROUTE-A-PHONE-COST-IDLE/by-sample.txt)), ticks
  counted as `costs.py` counts them (its last sample equals `cpu_ticks` in all 28 visits). At the second sample after the launch, 4.3–4.4 s from it and
  1.2–3.3 s after the fill's end in every visit, **(a) costs 7.70 s against Chrome's 7.31: (a) ÷ (c) 1.05 (0.98–1.09)**, by round 1.01, 1.06, 1.08, 0.98,
  1.02, 1.09, 1.05. In the 13 s after, (a) adds 0.09 s (0.04–0.24) and Chrome 0.97 (0.81–1.14), in its browser process (0.76) and its other
  processes (0.19), not its page's renderer (0.01). So Chrome's lead at the end is its own idle work after the fill; up to the fill's end (a) costs a
  few per cent more. Seconds by process, median (range) of seven rounds:

  | arm | at the fill's end: app or browser | page's renderer | other | total | at the visit's end: app or browser | renderer | other | total |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | (a) route A | 4.19 (4.13–4.46) | 3.46 (3.44–3.63) | — | 7.70 (7.57–7.94) | 4.27 (4.17–4.59) | 3.47 (3.46–3.68) | — | 7.75 (7.63–8.18) |
  | (b) the page's own WebTransport | 4.11 (3.97–4.33) | 3.58 (3.46–3.80) | — | 7.76 (7.43–8.13) | 4.24 (4.02–4.40) | 3.59 (3.46–3.81) | — | 7.85 (7.50–8.21) |
  | (c) Chrome | 3.27 (3.10–3.61) | 3.55 (3.48–3.86) | 0.49 (0.41–0.56) | 7.31 (7.12–7.89) | 4.14 (3.82–4.35) | 3.56 (3.49–3.88) | 0.63 (0.60–0.80) | 8.30 (7.93–9.03) |
  | (d) Compose | 4.28 (4.03–4.46) | — | — | 4.28 (4.03–4.46) | 4.28 (4.05–4.47) | — | — | 4.28 (4.05–4.47) |

  "App or browser" is the arm's main process (for (a) and (b) the app, the relay inside it in (a); for (c) `com.chrome.beta`); "other" is Chrome's
  privileged process and its zygote. The other ratios move little: (a) ÷ (d) 1.82 (1.71–1.90) at the fill's end, (a) ÷ (b) 1.01 (0.94–1.05). Every bound
  still holds at both moments. *What this run cannot say*: which of the seconds up to the fill's end are start-up, the page and its paint (the samples
  are 2.2 s apart and the first falls before the fill); nor whether the link explains (a)'s cost: *derived*, the links sitting's loopback
  WebSocket over `journal`, 10.2 and 12.4 s a GiB decode off and on, times (a)'s about 0.065 GiB over loopback, is 0.66 to 0.81 s, near the spread
  between rounds here (0.37 s for (a) and 0.77 for Chrome at the fill's end, 0.55 and 1.10 at the visit's end), and that sitting ran client and server
  on the phone.
* **The path**: 2.16 GB left the laptop by Ethernet, 25 kB by its Wi-Fi. The phone's Wi-Fi was the only radio in the way.

**Fixtures and limits.** One S23 (SM-S911B, Android 16, 4 KB pages) on its USB cable at 100 % charge, 32.7 to 37.4 °C; one series, `dbts_a1`; one 5 GHz
home Wi-Fi at close range; one day; cold visits, each app's data cleared. It says nothing of a slow or lossy link, a long session or a phone with less memory.

**Raw**: [`docs/phone-rows/raw/2026-12-27/route-a-cost/`](../phone-rows/raw/2026-12-27/route-a-cost/), the uncounted visits included in `visits.tar.gz`. Left
out: the certificate's key, screenshots, Compose's pixel files, 3 047 log lines naming none of the arms' packages; the two home addresses are written PHONE and LAPTOP.

**The phone given back**: both lab apps removed, the screen's setting as it was, mobile data and Wi-Fi not touched. Chrome Beta's data was cleared
at each of its visits; the owner's own Chrome was never opened, stopped or
cleared (the wrapper only reads whether it runs).
