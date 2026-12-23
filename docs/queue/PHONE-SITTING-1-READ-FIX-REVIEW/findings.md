# PHONE-SITTING-1-READ-FIX-REVIEW: findings

Blind review, 2026-12-23, of PHONE-SITTING-1-READ-FIX against `PHONE-SITTING-1-READ-REVIEW/findings.md`: branch
`claude/phone-sitting-1-read` `34ad0db15..23fe366c6` (draft PR 708, one commit, three files) and ledger `3832251af..84cffbe13`
(`PHONE-SITTING-1-READ/read.md`, `recomputed.txt`, `tools/cell_s.py`, `PHONE-SHORT-SITTING/page.md`). Rows:
`docs/phone-rows/raw/2026-12-22/phone-sitting-1/`.

## Each finding

* **B1 closed.** `docs/transport/design.md`: "the OS's default moves within about 0.2 s (measured 2026-12-22 ...), so the rest
  is the browser's noticing (derived across two evenings, if mobile carries packets at the OS's move, which the rows do not
  show)". `network-change.md` §5: "*measured*; that `D` is most of it is *derived* across two evenings and holds only if mobile
  carries packets at the OS's move, not in the rows". §8 and the read carry the same clause.
* **B2 closed.** Read's table: **not seen** as written, "consistent with both evenings, shown by neither"; §3's heading
  "consistent with this event, not shown"; the sitting page step 2 likewise; §7 "*consistent with*, 2026-12-22, §8, *derived*";
  §8 "7.6 s ... (*measured*) and 5.7–6.1 s in the viewer's opens (*derived*, through a 0.31 s lag measured once)".
* **m1 closed.** Lag recomputed: Wi-Fi's IPv4 removed 1797985665.076 less `returned` 1797985664.765 = 0.311 s. Derived times
  recomputed by my own script with it, opens paired with Wi-Fi removals in time order (`at` monotonic): from `svc wifi enable`
  to the cellular address removed, 5.71–6.06 s in cell S, so 5.7–6.1 stands; step 2 7.6 s; frame 16's ask 5.7 s after the
  address went and 5.5–5.6 s after the OS's last default move.
* **m2 closed.** `CALLBACK_LOST` for the cellular network against its address removed: cell S −0.062 to +0.021 s (within 0.06),
  step 2 −0.077 s (0.08 before), as the read now says.
* **m3 closed.** The read's table and §3, and `network-change.md` §8's table: the target read from order, said so.
* **m4 closed.** `tools/cell_s.py` prints the fill rates (driver's 26.9–37.6, report's 31.0–44.2 Mbit/s in pairs 1–9; rest
  3.4–4.7 s); the read names the source, the assumption and that the rows hold no arrival time.
* **m5 closed.** The owner's paragraph: "most likely ... a guess until one command at the next sitting checks it".
* **m6 closed.** On-demand per-open medians of the steps before the switch, group heads left out: 11.5–14.5 ms, range 5–36 ms
  (my own script).

## Nothing else changed

* The three tools rerun on the rows give `recomputed.txt` byte for byte, the new fill-rate line included (`links.py` on
  `app-shell-probe/2026-12-23T01-17-36.210333Z.json`).
* The branch's diff touches only the three lines' clauses and `docs/lines/native.md`'s date note; no number, no rule verdict,
  no queue-row name, no personal path. The ledger's diff touches only the corrected clauses, the dated correction note and
  the one tool line.
* Scratch merge of `23fe366c6` onto `claude/release-v0` (`--no-ff`, no conflict): line docs within 12 288 B; links 3
  unresolved, the same 3 as on `claude/release-v0`; comment budget ok. `scripts/gate.sh --quick` stops at its prerequisites
  (no WASM build in this container: `gate.log`); the change is docs only. No CI runs on this branch (not `claude/release-*`).

## Verdict

No blocker, no minor. Ready to merge: `claude/phone-sitting-1-read`, `23fe366c6` (PR 708). Not merged here (the brief).
