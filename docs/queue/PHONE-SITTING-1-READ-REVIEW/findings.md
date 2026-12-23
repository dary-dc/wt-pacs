# PHONE-SITTING-1-READ-REVIEW: findings

Blind review, 2026-12-23, of PHONE-SITTING-1-READ: `docs/queue/PHONE-SITTING-1-READ/read.md` (ledger `3832251af`, with its
`tools/` and `recomputed.txt`), the sitting page's corrections in the same commit, and the design lines on
`claude/phone-sitting-1-read` `34ad0db15` (draft PR 708 into `claude/release-v0`). Rows: `docs/phone-rows/raw/2026-12-22/phone-sitting-1/`.

## What was checked, and holds

* **Rules fixed before the run.** The rules are read at ledger `d63efa482` (2026-12-22 22:05 UTC); the first switch in the
  rows is 2026-12-23 00:27:44 UTC (`checks/step2-times.txt`), cell S's first counted open 00:38 UTC. The links rule restated
  2026-12-21 22:40 UTC. Arms alternate within each pair (nearby/on-demand order varies by pair); the links rotate by round.
* **The tools rerun.** `tools/cell_s.py`, `tools/net.py`, `tools/links.py` on the rows give `recomputed.txt` byte for byte.
* **Recomputed with a parser of my own** (not the read's tools), from the rows: cell S *nearby* longest wait after Wi-Fi off
  16-21 ms, none unpainted, 10/10; before it 16-32 ms. *On demand*: frame 16 unpainted 10/10, frame 17 426-854 ms, frame 24
  189-283 ms, frame 32 514-920 ms in 8 and unpainted in 2, frames 40 and 48 156-301 ms; group heads before the switch
  188-235 ms and one 775 ms. Network, seconds from Wi-Fi's IPv4 removed (cell S / step 2): cellular address 0.03-0.17 / 0.16;
  last "Switching" 0.08-0.20 / 0.23; Wi-Fi address 15.15-15.39 / 24.37; first "Switching" after it 15.35-15.66 / 25.60;
  cellular address removed 17.39-17.71 / 27.30; default back to cellular gone 2.01-2.08 / 1.70; Wi-Fi address to cellular
  gone 2.23-2.43 / 2.93. Links: medians, fills, `b` from the probe's own `summary.clockBracketMedianMs`, the first-frame count
  23 of 25 and "three inside 0.87": all as the read has them. Every rule verdict on cell S, step 2's 30 s and the links stands.
* **Brief items (1)-(4)** are each answered; the WebSocket gets no word; the probe's faults have their row (PROBE-LOOPBACK-FIX).
* **PR 708** changes docs only, eight files, no queue-row name added. By hand on the branch: comment budget passes, line docs
  under 12 288 B, no personal path, links check 3 unresolved, the same 3 as on `claude/release-v0` (none new). The full gate
  stops at its prerequisites here (no WASM build: `gate.log`); no CI ran on `34ad0db15` (the branch is not `claude/release-*`).

## Blockers

**B1. The design lines say more than the rows about `S` and `D`.** `docs/transport/design.md` now reads "the phone's own
switch is at most about 0.2 s (measured 2026-12-22, 21 switches ...), so the rest is the browser's noticing", and
`network-change.md` §5 "(*split 2026-12-22*, §8: the OS's part `S` is at most about 0.2 s, so `D` is most of it)". What the
rows measure is the OS's `ip` and `ConnectivityService` events; the read itself (§3) and §8 say "whether mobile carries packets
that early is not in the rows", and the 1.6-2.7 s wait it is set against is another evening's (2026-12-10, Chrome 158).
So "the rest is the browser's noticing" is *derived across two evenings, on the assumption that mobile carries packets at the
OS's move*, and the design line drops that assumption and labels the whole "measured". Fix: both lines carry the
assumption and the label (one clause each), as §8 already does.

**B2. The third reading is bent to "seen", and §7 is "explained".** The rule fixed before the run (`PHONE-SHORT-SITTING/page.md`
step 2 at `d63efa482`): "A third reading (5.4-5.5 s as in §7's rows, or none) is reported as found." Measured from
`svc wifi enable`, the cellular network went 7.6 s after it in step 2 (*measured*) and 5.7-6.1 s in cell S (*derived*, through
a lag measured once, in step 2, with battery saver on). None is 5.4-5.5 s. The read's table gives "**seen**", the sitting
page "that is 5.7-7.6 s, the third reading", `network-change.md` §7 "*explained 2026-12-22*" and §8 "measured from
`svc wifi enable` the cellular network goes 5.7-7.6 s after it". As written the reading is **not seen**; that 2026-12-10's
5.4-5.5 s was the OS removing the cellular network is a *derived* identification, consistent with both evenings and not
shown by either (another evening, another Chrome, Wi-Fi's own attach 3.5-4.7 s varying). Fix: the verdict "not seen as
written; consistent with (derived)"; §7 "consistent with", not "explained"; §8's 5.7-6.1 marked derived; the page likewise.

## Minor (none blocks)

* **m1.** The lag is 0.31 s, not 0.33: `step2-times.txt` "returned" 1797985664.765, Wi-Fi's IPv4 removed 1797985665.076 (the
  driver's switch `s` is the command's return, `viewer_cells.py` `switching`). The derived times move by 0.02 s; no verdict moves.
* **m2.** "`CALLBACK_LOST` for the cellular network within 0.05 s" of its address removed: in step 2 it is 0.08 s before it.
* **m3.** The capture's "Switching to new default network for" lines name no network (the line is cut at "for"). That the
  default moved *to mobile* and *back to Wi-Fi* is read from their order against `CONNECTED` and the addresses; say so where
  the table names the target.
* **m4.** The fill rates 26.9-37.6 Mbit/s and the 3.4-4.7 s for the rest reproduce only from the driver's `fillMs` (the report's
  own gives 31.0-44.2 Mbit/s, so the read's is the cautious one); no tool prints them: add the line to `tools/cell_s.py`. The
  derivation also assumes *nearby* keeps fetching at the fill's rate after it (the walk's end shows `cached` 50, not when).
  The report's `allViewableMs` (38.3-38.9 s, 48.8 s in pair 0) tracks decodes near the cursor (`client/view/controller.js`
  `#delivered`), not arrivals, so the rows hold no arrival time: "most likely" is the right word.
* **m5.** The owner's paragraph says "your phone's maker sets it shorter"; §3 labels that *theory* until the `getprop`.
* **m6.** "*on-demand* ... the other steps 11-12 ms" before the switch: the per-open medians are 11.5-14.5 ms, the range 5-36 ms.

## Verdict

Not ready to merge: B1 and B2 are labels on design lines, one clause each; no number and no rule verdict on cell S, the 30 s
or the links changes. PHONE-SITTING-1-READ-FIX (B1, B2, m1-m6 on `claude/phone-sitting-1-read` and the ledger's read and page)
and its review PHONE-SITTING-1-READ-FIX-REVIEW appended to `docs/queue-measure-2026-12-22.md`.
