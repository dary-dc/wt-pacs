# PHONE-SITTING-3-SHEET-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of `docs/queue/PHONE-SITTING-3-SHEET/page.md` at ledger
`0795528b1`, 2026-12-23, by a session that wrote none of it. A reading: nothing was run. Pins read as the page cites them:
the short-sitting page, the run sheet, PHONE-OWED-CELLS and its review, PHONE-SITTING-1 and its read (ledger `25df11850`);
`claude/fetch-fill-phone-tools` `6572aa4cc`; `claude/switch-best-designs` `5b6df4623`; `claude/release-gather-2`
`9b067f95b`; `claude/release-v0` (tip of 12-23); `claude/hardware-table` `bc30ac817`; `claude/switch-wait-first-ask`
(tip of 12-23); CI run 51259735160 read by `gh api`.

**Verdict: two blockers (B1, B2), one major (M1), four minors.** Fix rows appended: PHONE-SITTING-3-SHEET-FIX and its
review. The page lives on the ledger; nothing to merge.

## What holds

* The brief's list: six sittings, each with its decision, minutes, mobile data, build and steps; the release's check
  first; the product's viewer in R and in D's lock step; nothing run. All five named sources are carried.
* Every sum recomputed (*derived*): minutes 415–470 (7–8 h); GB 0.4+3.5+0.09+0+0.05+2.4 = 6.44; still owed 0.3+1.8+5.0
  = 7.1 (the short-sitting page's table); 13.54; one rerun of each but C and sitting 5, 5.04; 18.58; 24.5 − 18.6 = 5.9;
  H at 23 rounds 87 × 23 ⁄ 8 − 87 = 163 MB. Sitting 1's 0.46 GB is the sitting's own line (`PHONE-SITTING-1-2026-12-22.md`:89).
* C, N, sittings 2–6: minutes, GB, arms, conditions and rounds as the short-sitting page states them. `phone.py
  --conditions --arms` is in `claude/release-v0` (`524e57ed0` an ancestor). Ports 4435–4436 are its B12.
* P: run 51259735160 built `claude/probe-loopback-fix` `c369e52a9`, success; the commit its review passed, `9f616db92`,
  differs from it only in `docs/lines/native.md` (git diff), so the APKs are the reviewed code's.
* R: `viewer_cells.py` at `9b067f95b` takes every flag the step gives; cell D is `view`, `exact`, `level` at `f106`; the
  four presets are `client/view/presets.js`'s.
* H: arms, Williams square, switch times, the one flag, the stop rules and both commands as *FH* §The phone cell states
  them; `GET_PORT=4435` labelled proposed (the script's default is 4443).
* PHONE-OWED-CELLS-REVIEW's M1 is carried into D's step 4, and D14 is named.

## Blockers

**B1. H's place and the owner's paragraph give a stand-in's number as the reader's wait, against a product measurement
the sheet itself read.** "a reader now waits 1.6–2.7 s at a Wi-Fi loss (*measured* 2026-12-10)" and "could shorten the
1.6–2.7 s wait readers see today". That range is the lab page's, against the server of 2026-12-10 (`cubic-restart`):
`network-change.md` at `6572aa4cc`, l. 144, "WebTransport as it is (the lab page) | 1.6–2.7 s". The product's viewer
across Wi-Fi lost was measured on 2026-12-22 (`PHONE-SITTING-1-READ/read.md` l. 27–30): *nearby*, the default, "10 of 10:
longest wait 16–21 ms, none unpainted"; *on demand* "frame 16 unpainted in every open; no painted wait reached 1 000 ms",
a second wait 514–920 ms after the return. This file's rule (*The real thing*): a stand-in's "number is never given as
the reader's wait". The reason given for H third ("it can change today's browser product, and a reader now waits…")
therefore rests on a wait the default reader was not seen to pay. Fix: state what the product's viewer showed (scope:
one phone, reading pace, the release of 12-22), what H's gain is for (*on demand*, a fill in flight: *theory*), and
re-weigh H against D in the order with that reason, or say why it stays.

**B2. D's step 3 runs §23.2 on the charger; the protocol says on battery.** `decode/hardware.md` §23.2 at `bc30ac817`
(l. 1532): "on battery, after five minutes idle". The sheet's start (the short-sitting page §Every sitting) puts the phone
"on USB and the charger", and step 3 runs §23.2 "through `adb reverse`" with no word on charging. PHONE-OWED-CELLS-REVIEW m3
asked the sheet to say how both hold. An existing protocol is run as written: as the sheet stands, Q14's speed would be
read off-protocol. Fix: one line in step 3 saying how the phone is on battery while `adb reverse` serves (for example adb
over Wi-Fi, the cable out, as §24.4's cell does; or another way the source supports), not changing the protocol.

## Major

**M1. N's reader is not "not checked": it is missing, and that needs its row.** Read at `claude/switch-wait-first-ask`
(code, not run): `emulated_rows.py` takes directories each holding a run's `rows.tsv`, with `switch.tsv`, `server.log`
and `cpu.tsv` beside it (`main`, l. 279–290); `phone.py` writes `rounds.jsonl` and flat files
`rows/<cycle>-<ask>-<setting>-<arm>.tsv` (l. 110–143) and stamps its switches in `rounds.jsonl`, not in a `switch.tsv`.
No file under `lab/` but `phone.py`, its test, its README and `emulator_switch.sh` names `rounds.jsonl`. So no tool reads
sitting N's rows by *SD* §7's change 1. Change 3 (`f/F` at the loss): the client's rows carry a frame's part only in a
`broken` row (README's event table), which a reconnect arm writes and a moved session does not (*read*). Under this
file's first rule the finding gets its action: the fix row appends a build row for the reader of `phone.py`'s rows (the
wait from the frame's first ask; `f/F` where the rows can give it) and its review, before N is read.

## Minors (for the gathering row)

* **m1.** R's 0.4 GB is not what its own terms sum to: hand visit under 0.15 + `--most-mb 300` = 0.45, before the page
  loads it says are missed. Derive the driver's part from its opens (two warm-ups and one pair of three, each about one
  23.2 MB view, plus the exact frame), or write 0.5.
* **m2.** H's minutes: *FH* gives "with setup and the reach check about 1 to 1.25 h"; with the 15–25 min start and end
  that is 75–100, not 75–90.
* **m3.** R's step 2 does not say how each preset is chosen (`&preset=on-demand|nearby|wider|whole-series`, or the
  page's setting).
* **m4.** PHONE-OWED-CELLS-REVIEW M2 asked the sheet to mark where Q31, N45, C12, C49 and R1, R2, R13 wait; only D14 is
  carried.

## For the owner, in plain words

The sheet is sound in its sums, its sources and its steps for five of the six evenings. Two things must change before
you use it. First, it tells you readers wait 1.6–2.7 s when Wi-Fi drops; that number came from a lab page in early
December. Your own phone evening on 12-22, on the real viewer, showed the default setting not waiting at all at the
drop (under 0.03 s), and *on demand* waiting under a second. So the HTTP/3 evening's case is weaker than the sheet says,
and its place in the order needs a second look. Second, the decode evening's hardware test is meant to run on battery,
and the sheet runs it on the charger; one line fixes it. Separately, the native-app evening has no tool yet to read its
results the way its design asks; a row to build it is owed, and the fix row adds it.
