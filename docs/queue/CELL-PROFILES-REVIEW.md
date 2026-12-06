state: done
started: 2026-12-06 10:37 UTC
heartbeat: 2026-12-06 10:43 UTC
by: R7eEEFQh
outputs: findings here; raw rows `docs/queue/CELL-PROFILES-REVIEW/readback.txt`; nothing merged, nothing pushed to `claude/cell-profiles`
## Result (2026-12-06 10:43 UTC)

Read `claude/cell-profiles` at `0ab8469f0` whole (`lab/links/forms.json`, `lab/links/check_forms.py`, `link-profiles.md` §5 and its
sources, `design.md`'s line). **No blocker.** IW-REAL-RTT can use the forms as they are, under the three conditions of M3.

1. **Quotations: all twelve verbatim** (*checked*: the four PDFs and the trace fetched today from the URLs §5 gives, `pdftotext`):
   Huang 3 (§4.3, "October 2012" in the paper), Xu 7 (§4.1, §4.2, §4.4, §5.2; "1/2" is a stacked fraction in the PDF), Das 1 (and
   "119,789 video calls from the period Dec 9-16, 2016"), Sui 1 (in the Introduction, so §1 is right). Trace sha256 matches.
2. **Arithmetic (D), each form against its source**: `lte` 38/2 = 19, 825 - 26 = 799 -> 800; `lte-weak` 52/2 = 26, up 4.3 p10;
   `5g` 21.8 -> 22, 800 x 2.5 / 5 = 400; `wifi-weak` 26/2 = 13, 526 - 26 = 500, p10 40/20. Ookla rows match `link-conditions.md`
   line 31-32; `--loss` is in percent (`link_impair.py` help), so 0.06 means 0.06 %. Correct, with M1.
3. Rerun (*measured*, one 4-core cloud container, UDP plane, all five forms then 5g and lte twice more): fixed-rate forms match the
   branch's `readback.txt` within 0.1 ms idle and 0.1 % of rate; `lte` 838 ms loaded in three runs of three; `wifi-weak` 526; `lte-weak`
   1 852. Differences: M2, M3.

**Minor (none blocks; for the next row that touches §5):**

* **M1. Two picks not named.** `lte-weak`'s queue is 1 879 - 52 = 1 827 (D), written 1 800 as "less the idle (D)": a rounding
  pick. `lte`'s delay takes Walelgne's idle 38 ms while its queue subtracts Ookla's idle 26, so its loaded round trip is 838 against
  the source's 825 (+1.6 %). `lte-weak`'s 7 000 is the lowest country's lower quartile, also a pick.
* **M2. "Loaded round trip within 2 ms" holds in the runs shown, not always at 100 Mbit/s.** `5g` read 426 ms against 445 in one
  run of three here (p99 0.86 ms, not `VOID`), 444 in the other two. Scope the sentence to its runs, or say `5g` varies by ~4 %.
* **M3. `lte-trace`'s rate depends on when the load starts.** The trace's epoch is the relay's start (`link_impair.py` line 790),
  and the rate is taken over the load's second half, about 4.4-6.8 s into the trace, not "its first 10 s": 3 904 kbit/s on the
  branch, 3 671 here. For IW-REAL-RTT: (a) restart the relay, or fix the delay from its start, so both arms of a pair meet the same
  phase; (b) keep `--self-timing` and drop `VOID` runs (the relay at 100 Mbit/s shares four cores with a server and a browser);
  (c) read `5g` as a 44 ms, 100 Mbit/s link, not as 5G.
* **M4. The check verifies the relay against the form, not the form against its source**: its "asked" column is read from
  `forms.json`. Mutant (*measured*): `wifi-weak`'s rate 40 000 -> 30 000 read back as 30 005 "of 30000", faithfully, as designed.
  The source-to-form step is checked only by a reading like this one; the script also prints no pass or fail. Worth one line in §5.
* **M5.** §1's table cites Sui et al. §3.1 "as read 2026-10-13"; §5 cites §1 "read 2026-12-06": both hold (the Introduction states
  the percentiles); one citation would do.

Fixtures and limits: one cloud container, the UDP plane only, five forms, three runs of `5g` and `lte`, one of the rest; loss not read
back (as §5 says); no phone. The sources are read, not re-measured.

No owner decision is asked.

**For the owner, in plain words.** The previous row wrote five settings for our link emulator that imitate real phone and Wi-Fi
links, each number taken from a published study. I opened every study and checked that each quoted sentence is really there,
word for word (all twelve are), redid every small calculation (all right, with two roundings that should say they are roundings),
and ran the emulator again with each setting: it behaves as the settings say, within a tenth of a percent of the speeds and a
millisecond of the delays, except once on the 5G setting, whose loaded delay came out 4 % low. The next row, which tests a larger
first burst of data on these links, can use them; it should restart the emulator before each run on the recorded-drive setting so
both variants see the same moment of the drive, and remember the "5G" setting is a slowed 100 Mbit/s link.

## Resume
Claimed 2026-12-06 10:37 UTC. Done 10:43 UTC: sources fetched and quotations checked, arithmetic checked, `check_forms.py` rerun
(raw rows in `docs/queue/CELL-PROFILES-REVIEW/readback.txt`), one mutant on the form. Nothing left.
