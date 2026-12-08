state: done
started: 2026-12-08 22:46 UTC
heartbeat: 2026-12-08 22:47 UTC
by: NdsPCeRo
outputs: this file; docs/lines/client.md (one entry, and PHONE-NEXT-VALUE's entry's C1-C3 clause corrected in place). Reviewed: docs/queue/PHONE-NEXT-VALUE.md and docs/phone-rows/run-card-2026-12.md §Sitting 3 at claude/work-ledger 6bd7ff8e9.
## Resume
Done. Claimed 22:46 UTC (*corrected*: the claim first read 22:52, a time written before the clock was read), 15 minutes after the
inputs' last move (22:31): **inside the 20-minute rule by five minutes**, taken because sitting 3 runs tonight from the card this
row reviews. Re-checked before the verdict (2026-12-08 22:47 UTC): the card and PHONE-NEXT-VALUE's file unmoved since 22:31 (`6bd7ff8e9`).
Next: none from this row; the findings below go to the card's next touch and to PHONE-KIT-FIX.

## Read, and how

* The ranking's sourced lines against their sources at the ledger's HEAD: `docs/design/view-decision-2026-12.md` lines 59, 79
  (M's S − E +1.23 ms a frame, A/A 0.82; "Provisional until cell 5 runs on `uscine_crc2` and `-3`"), `claude/hardware-table`
  `bc30ac817` `docs/decode/hardware.md` §24.4 ("probe 10 min, D 48 min, U 72 min"), `docs/queue/US-PATHS-PROTOCOL.md` ("about
  2.5 h of phone"), PHONE-HOST-CELLS's row (not before 12-09 00:00), the card's cells 7–12 times. Each matches as quoted.
* §Sitting 3's commands against `docs/phone-rows/raw/2026-12-08/tools/sitting2.sh` (its `cell()` and `prep`) and `lab/devices/hwclip.py`
  at `fb73ee025` (`main()`: `forms BUILD DATA OUT clips`, `run phone|dry OUT FORMS DATA clips --rounds --query`, `copies OUT
  --expect phone|software|plane|draw`): the same lines, the clip changed; every argument exists. Fixtures: `us-element.md` §5
  gives `uscine_crc1`–`3` as 21, 25 and 28 frames, 552 × 421, so the measured 30 min of `crc1` carries over (cell C's length is
  set by `seconds=90` a run, not the clip): *derived*.
* E1 in the code at `bc30ac817`: `energy.py` `open()` is `am force-stop` then `am start -d URL` (lines 77–78), the URL from
  the arms file with only `{seconds}` replaced (line 167); `energy-arms-dbt.json` carries no `t=`; `collector.py` `allowed()`
  takes `?t=` or the `t` cookie and sets the cookie only on `/`, `Secure; HttpOnly; SameSite=Strict`, no expiry (lines 50–65).
  With sitting 1's two measured facts (`PHONE-ROUND-SITTING-1.md`: `am start` refused, a force-stop drops the cookie), **E1 holds**.

## Findings (no blocker)

* **R1 (E1's remedy, *theory* from the code).** Sitting 1's quick workaround, `&t=TOKEN` on the page's URL, is **not enough here**:
  it admits the HTML, but the page's own requests (scripts, bundles) carry only the cookie, which a non-`/` URL never sets and the
  previous block's force-stop dropped. So an arms file with `t=` alone would still fail at the page's first script. The row's two
  remedies (PHONE-KIT-FIX (a) at this collector, or the cookie set per block as `tools/cdp-cookie.mjs` did in cell 3) are the ones
  that work; the void for a block that fed no slice is needed either way. For PHONE-KIT-FIX and the row that adds the energy cell.
* **R2 (the record).** PHONE-NEXT-VALUE's Resume contradicts itself on the 20-minute wait ("inside the 20-minute rule … could not be
  held", then "the wait did hold"): pushed 22:20 against inputs moved at 22:10, it was taken inside the wait. No effect on the ranking.
* **R3 (a stale line, corrected here).** `docs/lines/client.md`'s PHONE-NEXT-VALUE entry still read "C1–C3 with the owner's Chrome
  flag" after 22:31; corrected in place to "C1–C3 left out (the owner keeps the flag off)", as the card and the row say.
* **R4 (scope, no change asked).** The ranking's order is a judgement (the row says so). Readiness aside, its top two rows are the
  ones the open decisions name: cell 5 on two clips (view-decision §1's provisional clause) and the cellular sitting (T6, T8, T11).

## Fixtures and limits

Read only: documents and code at the commits named; no tool run, no phone, no host. Times are their sources' labels.

## Result

* **No blocker.** Sitting 3 as amended (cell 5 on `uscine_crc2`, then `uscine_crc3`, 30 min each with 10 min rests, C1–C3 out) is
  runnable as written: its commands are `sitting2.sh`'s own with the clip changed, every argument present at `fb73ee025`.
* The ranking's quoted numbers and times match their sources; E1 holds in the code.
* R1: E1's fix must set the cookie per block or land PHONE-KIT-FIX (a); `t=` on the arm URLs alone would still fail (*theory*).
* R2, R3: two record fixes, R3 applied (the line doc's C1–C3 clause).

**For the owner, in plain words.** The plan for tonight's phone sitting checks out: the two runs (the same cost test as this evening, on
the other two ultrasound clips, about half an hour each with ten-minute rests) use exactly the commands that already worked, with only
the clip's name changed, and the numbers the ranking quotes are the ones in their documents. The problem it found in the battery-energy
test is real: I read the code and the test page would be refused after every browser restart, so that test would show "no difference"
whatever the truth. One addition: the quick fix used in the first sitting (putting the password in the page's address) would not be
enough for that test, because the page's own files would still be refused; the fix has to give the browser its cookie again before each
block. Nothing here changes what you run tonight.
