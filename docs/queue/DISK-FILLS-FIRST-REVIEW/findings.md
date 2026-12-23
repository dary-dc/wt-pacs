# DISK-FILLS-FIRST-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews), 2026-12-23, of draft PR 678: `claude/disk-fills-first` at
`1062edaf6` against `claude/disk-readers`. The reviewer wrote none of it. The work is a theory page
(`docs/disk-access/evidence/what-binds-first.md`), one corrected ADR row and its summary, and a script change
(`lab/disk-readers/run.sh --fills`, `summary.py fills`). Nothing in it is timed.

## What was checked, and how

* **Every number on the page recomputed** from its stated inputs (scratch arithmetic, not committed). §1's 18 table
  cells, the memory counts (~1 400–1 800, ~220 at 3 GiB), the operations (805 / 79 / 6.4 a second, 3 190 reads,
  98 Mbit/s), §2's *f\** values, all 8 rows × 5 columns of its table, the ×2.2–3.9 range, 1.5 GB and 12 MB held, §3's
  10 MB window, 4 / 0.78 / 0.27 s, 1.9 and 5.4 MB, 63 / 184 kB, 4–66×, §4's 1.1 / 4.4 GB and 0.33 / 1.7 s: **every
  one follows from its inputs** within the page's rounding. What is wrong is in two of the inputs and one reading,
  below.
* **Quotes verbatim.** quinn-proto 0.11.19 (the crate from crates.io, the version in `Cargo.lock`):
  `src/config/transport.rs` lines 366–379 and `src/connection/streams/state.rs` `write_limit` lines 841–846 match the
  page's quotes character for character. Linux v6.12 `mm/workingset.c`, its header comment: the three quoted phrases
  each found once. posix_fadvise(2)'s line is as `asked-frame-readers.md` quotes it.
* **Measured inputs against their sources.** 840 MB/s at ~64 in flight (ADR §2 table, line 100); 51–53 MB/s and
  1.3 / 4.9 ms (ADR §11 *A series past RAM*); ~400 MB/s a send core (ADR line 2010); 10.1–12.1 MB peak RSS
  (`session-cost.md` line 370). All as cited.
* **The code claims.** `FILL_WINDOW` = 4 MiB, advised a quarter at a time (`read_path.rs:28`, test at `:741–752`);
  `--send-window-bytes` unset by default (`tuning.rs:91`, `TransportConfig::default()` otherwise). As stated.
* **The script.** Read whole; `bash -n` clean; `comment_budget.sh` ok on both files; `--plan` rerun; the page's smoke
  rerun (§Smoke below). The two pre-existing fixes (series path, whole-disk device) read and exercised by the rerun.
* **Outside the brief:** nothing; the diff is the page, the ADR row and its pointer, the line doc, the two lab files.

## Blockers

**B1. The network card does not carry a cold byte "twice" (§1, the ADR's summary, the Result's line (1)).** An
Ethernet card is full duplex: the filer's bytes arrive on receive, the served bytes leave on transmit, and neither
direction carries both. So on a shared network volume the card's limit is *NIC* ÷ *L* on transmit, as on every other
row (500 / 97 / 33 sessions at 20 / 103 / 300 Mbit/s, not 250 / 49 / 17), and *NIC* ÷ (*m* · *L*) on receive, never
lower. Whether the card or the filer binds first there is then unknown (the filer's limit is not known, as the page
says). *Fix:* the shared-volume rows and the sentence "because it carries the bytes twice" in §1, the ADR's *What binds
first* paragraph and the line doc's bullet; if a half-duplex or shared-uplink case is meant, name it as an assumption.

**B2. §2's model splits the volume's measured latency wrongly, and reverses the verdict after its burst.** The page
takes *t* ≈ *t*<sub>lat</sub> + *f* ÷ *B* with *t*<sub>lat</sub> = 1.3 ms (burst) or 4.9 ms (after) and *B* = 51 MB/s.
But 1.3 and 4.9 ms are the p50 of a **whole random 256 KiB read** at depth 1 (ADR §11, line 1592), transfer included.
The model predicts that read at 1.3 + 5.1 = 6.4 ms in burst against the 1.3 measured, so in burst the bandwidth is at
least 262 144 B ÷ 1.3 ms ≈ 200 MB/s and the split of 1.3 ms into latency and transfer is not known from one size.
After the burst, 262 144 B ÷ 4.9 ms ≈ 53 MB/s, the sequential figure: that read is **all transfer** at the volume's
cap, *t*<sub>lat</sub> ≈ 0, so by the page's own rule more reads at once gain nothing there at any frame size — the
table's −45 % and −8 % after the burst, and *f\** ≈ 250 kB, come from counting the transfer twice. The same reading
makes §1's "one read at a time cannot feed one session there (16 kB in 1.3 ms)" unsupported: 1.3 ms is a 256 KiB
read's time, an upper bound for 16 kB. The NVMe's 71 µs has the same flaw at small size (16 KiB at 840 MB/s is 19.5 µs
of it; *f\** ≈ 43 kB, not 60). *Fix:* derive *t*<sub>lat</sub> only where two sizes or depths were measured, otherwise
label the volume's crossing **not derivable from the rows held** and say what a run at two frame sizes and depths 1
and 4 would give; recompute the after-burst rows as no gain under a bandwidth cap (**D**, if the cap holds at depth 4);
correct §1's 98 Mbit/s sentence, the ADR summary's "~60–250 kB" and the Result's (2).

**B3. "Above either, it gains under ~10 %" contradicts the page's own table.** By the page's model the gain of four
at once over eight asks is 0.75 × *t*<sub>lat</sub> ÷ (*t*<sub>lat</sub> + *f* ÷ *B*): 37.5 % at *f* = *f\**, and
under 10 % only past ~6.5 *f\** (~390 kB on the NVMe's 60 kB). The table shows it: 164 kB, above both *f\** of
60 and 66 kB, gains 20 % (NVMe) and 22 % (volume in burst). 164 kB is the frame size the script runs by default.
*Fix:* state the crossing as the page's own formula gives it (the frame size at which the gain falls below what the
memory is worth, with that bar named), and correct the ADR summary and the Result's (2) to match. B2's fix changes the
volume's inputs; B3 is the reading of whatever inputs remain.

## Major

**M1. The send window's memory was already measured, and is not cited (§3, "repeat nothing").** Row 171
(`docs/transport/link-conditions.md` §ASKAHEAD, lines 243–262) ran `series-server --send-window-follows-cwnd` (the
send window = cwnd + two largest frames, a lab lever already in `lab_levers.rs`): **RSS a session 9.1 → 4.6 MB** at 18
Mbit/s, 9.4 → 6.0 and 9.5 → 7.9 behind deeper queues, with the fill worse beyond its spread in 8 of 16 cells
(+0.7 to +0.9 %), "a trade-off, not adopted". That is measured support for §3's claim that the send window is the
memory a filling session holds, and a measured cost of shrinking it. *Fix:* cite it in §3 (it also answers
`session-cost.md`'s m3 "not checked" on the send window, in part), and say why the run's arm is a fixed 2 MB
(`--send-window-bytes`, a product flag) rather than, or beside, the existing lever.

## Minor

* **m1.** §1's frame-size axis is a paragraph, not the "one table" the brief asks for by frame size; acceptable since
  frame size moves only operations and memory there, but say so at the table.
* **m2.** A series made by a pre-registered run is too small for `--fills` (`NEED` grows by `FILL_NEED`); the script
  refuses cleanly ("needs N unread frames"), so the hosts must make the series with `--fills --plan`'s size first or
  run `--fills` first. One line in §What the runs add.
* **m3.** `F2`'s 2 MB is at the page's own least for 103 Mbit/s (1.9 MB) and under it for 300 (5.4 MB): on loopback
  with ~0 RTT that holds, but name it so a 300 Mbit/s cell is not read as the window's verdict.
* **m4.** `warm_p99_ns` is the maximum of each asker run's p99, not a p99 of the warm asks; the column's name should
  say so, or `summary.py` label it.

## Smoke rerun

See the next section (filled once the rerun ends).

## Verdict

Not ready to merge: three blockers in the theory page (B1–B3), each changing a figure the ADR summary and the Result
carry to the owner. The script change itself is sound as read and rerun; its fix row needs touch only the page, the
ADR's paragraph, the line doc and M1's arm note. Fix row DISK-FILLS-FIRST-FIX and its review appended.
