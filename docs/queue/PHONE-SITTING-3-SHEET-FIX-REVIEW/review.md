# PHONE-SITTING-3-SHEET-FIX-REVIEW

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of PHONE-SITTING-3-SHEET-FIX, 2026-12-23, by a session that
wrote none of it: ledger `b31a30905` (`docs/queue/PHONE-SITTING-3-SHEET/page.md`, the whole diff read against
`PHONE-SITTING-3-SHEET-REVIEW/findings.md`), `ca46a260d` (the two appended rows) and `911ecd46d` (the coordination line).
A reading: nothing was run. Pins read: `claude/fetch-fill-phone-tools` `6572aa4cc`; `claude/hardware-table` `bc30ac817`;
`claude/release-gather-2` `9b067f95b`; `claude/switch-wait-first-ask` `cfcae20f6` (its tip of 12-23); ledger
`docs/queue/PHONE-SITTING-1-READ/read.md`.

**Verdict: B1, B2 and M1 closed as the findings ask; nothing else changed; no blocker. Four minors, none a fix row's
(this file's rule: wording only, for the gathering row).** The page lives on the ledger: nothing to merge.

## The findings

* **B1 closed.** The 1.6–2.7 s is now the lab page's: `network-change.md` at `6572aa4cc` l. 144 reads "WebTransport as it
  is (the lab page) | 1.6–2.7 s (*measured*, §5)". The viewer's 12-22 rows are quoted as `read.md` §1 has them: "10 of 10:
  longest wait 16–21 ms, none unpainted"; "10 of 10: frame 16 unpainted in every open; no painted wait reached 1 000 ms";
  the second wait 514–920 ms. The scope (one phone, reading pace, the release of 12-22) and §2 (a)'s "the whole series
  was most likely on the phone before the switch" in nine opens are carried. H's gain is given as for a fill in flight,
  0.1–0.5 s, and *FH* l. 292's "may well read 'not decided'" is reflected. H re-weighed: D third, H fourth, with that
  reason; the owner's paragraph and the decisions' order match.
* **B2 closed.** §23.2's "on battery, after five minutes idle" (`hardware.md` l. 1532) is quoted; the way on battery is
  §24.4's own: "the cable out, adb over Wi-Fi" (l. 1808), `adb pair … adb connect … export ANDROID_SERIAL=… # then the
  cable out` (l. 1855), and its stop "if it does not open, adb reverse is not served over Wi-Fi: stop here" (l. 1860).
  `dumpsys battery`'s `status: 3` is Android's discharging (`BatteryManager.BATTERY_STATUS_DISCHARGING`, *stated* from
  the platform's API, not checked on the phone). The protocol's commands are unchanged.
* **M1 closed.** N's *Owed* line now names the missing reader and the row. Read at `cfcae20f6`: `emulated_rows.py`'s
  `one(run, server_log)` opens `run / "rows.tsv"` and `run / "switch.tsv"` (l. 164–166), `main` lists directories
  holding `rows.tsv` (l. 282); `phone.py` writes `rounds.jsonl` (l. 110) and `rows/<cycle>-<ask>-<always_on>-<arm>.tsv`
  (l. 143), its switches in each round's `switches` field. PHONE-ROWS-READER's brief says exactly that, its options are
  simplest first, change 3 is "written as absent where they do not … never estimated", and it is checked by a
  hand-computed test, mutation, the existing test unchanged, the gate and the README. Its review's brief and both table
  lines (not-before at their push, needs, latest inside the file's close) are sound.
* **Minors m1–m4 of the review closed**, each recomputed (*derived*): R 0.15 + 0.30 = 0.45 → 0.5; the six 0.5 + 3.5 +
  0.09 + 0 + 0.05 + 2.4 = 6.54; with the owed 7.1, 13.64 → 13.6; reruns (all but C and sitting 5) 0.5 + 0.09 + 0 + 0.05
  + 2.4 + 0.3 + 1.8 = 5.14 → 5.1; 18.78 → 18.8; 24.5 − 18.78 = 5.72 → 5.7. H 60–75 + 15–25 = 75–100 min; the six
  415–480 min, "about 7–8 h". `&preset=` and the four names are `presets.js`'s at `9b067f95b` (`q.get("preset")`,
  `"on-demand"`, `nearby`, `wider`, `"whole-series"`). Q31, N45, C12, C49, R1, R2, R13 each have their line.

Nothing else changed: every hunk of `b31a30905` maps to one of the seven findings or the dated note.

## Minors (for the gathering row)

* **m1.** §23.2's own *Commands* line says "the owner's machine, the phone on USB" (l. 1558) while its phone line says
  "on battery". The sheet follows the condition, as B2 asked, but says "§23.2's commands as written" without naming that
  it drops "on USB"; one clause would say so.
* **m2.** H's 0.1–0.5 s is labelled *theory* here; *FH* l. 286 labels it *derived* (from §4's theory terms). Either
  label states that nothing measured it; *FH*'s would match the source.
* **m3.** The *on demand* second wait is quoted as 514–920 ms; `read.md` gives it "in 8 opens, unpainted in 2", and the
  owner's paragraph's "waited up to about a second" drops the two unpainted. It does not move H's place (a fill at the
  return, not at the drop), but the quote should be whole.
* **m4.** The m4 line was inserted into §Still owed's paragraph so that "Sitting 6 (HTTP/3 `fetch` …" runs on in the
  same over-long source line; a line break.

## For the owner, in plain words

The fixed sheet now says what your phone actually showed on 12-22: with the viewer's default setting, a Wi-Fi drop
cost no visible wait, most likely because the series was already on the phone; the 1.6–2.7 s figure is named as a lab
page's. With that, the decode evening now comes before the HTTP/3 one, and the sheet's reasons and your summary agree.
The decode hardware test now runs off the cable, over Wi-Fi debugging, as its protocol's battery rule asks, and stops
if that does not work rather than falling back to the charger. The native-app evening's results now have a row to build
their reader. Every total was rechecked: about 7–8 hours and 6.5 GB for these six evenings, 18.8 GB with one rerun
each, inside the 24.5 GB left. Four small wording points are left for a later tidy-up; none changes what you would do.
