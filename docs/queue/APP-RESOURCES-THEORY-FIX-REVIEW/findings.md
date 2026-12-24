# APP-RESOURCES-THEORY-FIX-REVIEW: findings (2026-12-24)

Blind review of `526796124` on `claude/app-resources-theory` (PR 832), the fix of
`docs/queue/APP-RESOURCES-THEORY-REVIEW/findings.md`, against `94bb98bb9`. Nothing built or run; the run's served bundle
read, the run's committed samples recomputed. This session wrote none of the page or its fix.

## The coded size, from the bundle the run served (M1)

* Run 51510052099 (`.github/workflows/app-client-cost.yml` at `4faf52b55`) builds `demo/dbts_a1.sbnd` in its `series`
  job, uploads it as `demo-series` (artifact 17737702882), and its measuring job downloads it and passes
  `demo/dbts_a1.sbnd` to `lab/app-client-cost/run.sh` (*read*, the workflow's lines 39–52, 77–79, 165).
* That artifact's `dbts_a1.sbnd` (67 815 143 B; header `SBND`, version 1, metadata 2 012 B, 56 frames, as
  `docs/FIXTURES.md` §SBND lays out): the frame table sums to **67 812 443 B = 64.67 MiB**, frames 1 060 862 to
  1 263 767 B, mean 1 210 936 B, the 8 largest 9.64 MiB; the table is contiguous and ends at the file's end (*read*, a
  script over the table). `docs/av1/snr-preview.md` §3 gives the same 67 812 443 B. **M1 closed.**

## Every changed number, recomputed (*derived*)

From the committed samples (`client-cost-emulated/run-51510052099-4faf52b55/*/samples.jsonl`, 7 rounds):
K peak 627.9, after 496.2; at the peak sample app 110.3, renderer 489.0, provider 23.8; renderer after 357.4; C 317.9 /
317.7. Ticks counted from launch (the provider's first sample subtracted, the launched processes not): K 766, C 443,
K ÷ C 1.707 (1.649–1.802). Then:

| page's number | recomputed | holds |
| --- | --- | --- |
| ring 8 × 1.21 MB ≈ 9.2 MiB, ≤ 9.6 | 9.24; 9.64 | yes |
| C's ~17.0 | 9.2 + 7.8 | yes |
| transient ≥ ~57 | 131.6 − 64.7 − 9.6 = 57.3, with 131.6 = 489.0 − 357.4 | yes, a floor |
| engine at rest ≥ ~79 | 357.4 − 217.7 − 48 − 13 = 78.7 | yes |
| renderer's parts 353.0, other 136.0 | 217.7 + 64.7 + 48 + 9.6 + 13; 489.0 − 353.0 = 57.3 + 78.7 | yes |
| R1 2.78–5.56 × | 278.6 ÷ 100.2 = 2.780; 556.8 ÷ 100.2 = 5.557 | yes |
| 2.44 × with frames; A3 trips at 5.76 × | 774.5 ÷ 317.9 = 2.436; (794.75 − 217.7) ÷ 100.2 = 5.759 | yes |
| native decode 0.87–1.82 ×, 71–149 ticks | 1.3 ÷ 1.5, 2.0 ÷ 1.1; × 82.3 | yes |
| Arm adds 16–75 ticks | 82 × 0.3 ÷ 1.5 = 16.4; 82 × 1.0 ÷ 1.1 = 74.5 | yes |
| QUIC adds 33–272 ticks | 67.812 × 0.84 × 5.8 = 330 ms; 67.812 × 2.75 × 14.6 = 2 723 ms (`routes-compared.md` §3's 0.84–2.75 ms/MB and 5.8–14.6 ×, quoted right) | yes |
| R3 1.48–2.33 × | 1.7235 ÷ 1.1682 = 1.475; 2.4167 ÷ 1.0370 = 2.330 | yes |
| m1 2.78 ×, m3 10.6 / 174.1, m5 405.4 | 278.5 ÷ 100.0; 110.6 − 100.0, 139.7 + 23.8 + 10.6; 271.3 + 23.8 + 110.3 | yes |

## Each finding

* **B1 closed.** One range, 2.78–5.56 ×, refuted outside it, with the rule-out at its top end stated as a choice with
  its reason; no gap between predicted and refuting. Beside A3: R1 is the stricter bound (5.56 against 5.76).
* **M1 closed** (above); §1's cache, ring, transient and §6's saving redone from it; `dbts_b1`'s 107 MB now cited.
* **M2 closed**, with n1 below.
* **M3 closed.** One derived range, 1.48–2.33 ×, every input named and labelled (*theory*, QUIC "an order only").
* **m1–m5 closed**, each in place and in §Corrected.
* **Nothing else changed**: the diff touches only `resources-by-route.md` and `docs/lines/app.md`. One change goes past the
  findings' letter: §4's QUIC row now says K ÷ C rises. That is answered, not a defect: the old direction contradicted
  the page's own D2 (K's counted processes pay no QUIC; C does), R3's new derivation needs it, and the commit and
  §Corrected name it.
* The scratch merge onto `claude/app-options` is clean; every line doc is within 12 288 B (`docs/lines/app.md` 4 103 B).

## Minors (none blocks; for the row that gathers minors)

* n1. The sources' sentence names 1a, 1b, 1d′, 2a and 3l′ as also in `memory-window-by-device-sources.md` §8–§9; 3j′
  ("the system stops the renderer to reclaim necessary memory") is there too (§9), so six, not five.
* n2. R2's "1.6–2.5 × at peak" was not re-derived; R1's new band with the frames is 1.56–2.44 ×. A phone at 1.57 × sits
  inside R1 and below R2. Outside the fix's scope (R2 was not a finding); R2 should take R1's band or say why not.
* n3. §Corrected says `switch-designs.md`'s 34 MB is "not this series". It is `dbts_a1` by name there, "the run sheet's
  per-cycle size": a different bundle of the same series is as likely as an error. "Not the bundle this run served"
  says what is known; `switch-designs.md` line 56 itself is still to be checked against its run sheet.

## Verdict

No blocker. B1, M1–M3 and m1–m5 closed; every changed number recomputes from the run's rows and the served bundle.
Not merged (the row's brief). Ready to merge: `claude/app-resources-theory`, `526796124` (into `claude/app-options`, at
the coordinator's and the owner's word).

**For the owner, in plain words.** The corrections hold. The series really weighs 68 MB on the wire in the run (read from
the file the run itself served), and every number that follows from it, and the two new lines at which a phone would
rule the page out or refute it, come out of the page's own arithmetic. Three small wording points remain, none of which
changes a conclusion.
