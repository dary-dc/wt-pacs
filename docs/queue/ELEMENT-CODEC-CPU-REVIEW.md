# ELEMENT-CODEC-CPU-REVIEW

state: done
started: 2026-12-09 22:16 UTC
heartbeat: 2026-12-09 22:31 UTC
by: fUszH9FG
outputs: claude/work-ledger: this file, docs/queue/ELEMENT-CODEC-CPU-REVIEW/ (mutants.txt, gate-0c63e4350.txt); nothing changed on claude/element-codec-cpu or in the doc (no blocker); no PR, nothing merged
## Resume
2026-12-09 22:16 UTC: claimed (`docs/queue-client-2026-12-09.md`; the three earlier files have no due row: HOST-OUTAGE-REVIEW waits on HOST-OUTAGE, blocked). Next: read `claude/element-codec-cpu` 7365d4546 and 0c63e4350, mutate `hwclip_test.py`, check `lab/element/phone_play.py`, read `view-decision-2026-12.md` at 4839b5586 and f96ccf3ce against `docs/adr/disk-access.md` §2, re-run the gate on 0c63e4350.
2026-12-09 22:19 UTC: read 7365d4546 and the doc commits; the test holds on the tip and fails on the old pattern; 6 more mutants run (2 survive: no fixture for a plain `media.codec` or a `codec2`-only name); phone_play.py shares the match (imports `Phone`, `Sampler` calls `processes()`); the 12-08 logcat puts `c2.qti.av1.decoder` in pid 2209, the one codec pid read is 2696. Next: `scripts/gate.sh --quick --no-browser` on 0c63e4350 in `../ecc` (worktree of `origin/claude/element-codec-cpu`), then the Result.
2026-12-09 22:20 UTC: findings drafted (no blocker; m1-m4, n1); the WASM client built (`client/transport/wasm/build.sh`, it was missing), gate running. To resume: `scripts/gate.sh --quick --no-browser` on `origin/claude/element-codec-cpu` 0c63e4350, then write the Result.
2026-12-09 22:31 UTC: gate `--quick --no-browser` green on 0c63e4350 in 520 s; done. Nothing left to resume.
## Result
Read at `claude/element-codec-cpu` 0c63e4350 and the ledger's `4839b5586`, `f96ccf3ce`, by a session that wrote none of them. **No blocker.**

1. **The fix** (read, measured on the test): `CODEC` is searched (not anchored) in each `ps -A -o PID,NAME` name, before Chrome's.
   It now also takes `media.hwcodec`; it takes nothing new from Chrome's names (none contains the alternatives). The test holds on
   the tip and fails with the old pattern (204 missing), and fails on three more mutants; **m1**: two mutants survive, dropping plain
   `media.codec` and dropping `codec2`, both alternatives already in the old pattern and never fixtured (`mutants.txt`). Still
   missed (theory): service names on other vendors' phones holding none of the five spellings; only the S23 was ever read.
2. **`phone_play.py` shares the match** (read): it imports `Phone` and `Sampler` from `hwclip`; `Sampler.kinds` and `.threads` both
   call `processes()`. Confirmed.
3. **The miss in the rows** (*measured*, re-read): in cell M's logcat the decoder `c2.qti.av1.decoder` is served by pid 2209
   (`QC2Registry`, `QC2Comp`); across every 12-08 `rows.jsonl` the only codec-kind thread with ticks is `HwBinder` of pid 2696
   (cells 5, 0.02-0.03 s a run); cell M has none. So the decoder's process was never read; the name `media.hwcodec` stays the
   owner's local run's, not shown here. Pid 2696 was readable from the adb shell, so a vendor service's thread stats are
   (*derived*); pid 2209's readability is not checked (no phone here).
4. **The doc's correction** against `docs/adr/disk-access.md` §2: dated, old numbers kept and marked *(undercounted)*, the lower-bound
   logic right (software arms read whole, so S < W and software < frame < copy only widen; S − E and E − W unknown), the owner's
   705 against 782 ms labelled measured with its harness and clip. **m2**: two claims left unmarked: cell M's rule column ("in CPU and
   memory ... the order is E, then S (+1.2 ms), then W") and §Where the rules stand's "within 1.2 ms a frame of the player".
   **m3**: the clause now "fires on memory" while the doc says no A/A spread was read for memory, and §5.5 reads "beyond the A/A
   spread"; the runs do separate: PSS growth E 32.8-39.2 against W 98.1-120.4 MiB, 6 runs each, disjoint by 58.9 MiB
   (*derived*, `sitting-2/cell-M/run/summary.json`); the doc should cite that and say the A/A test itself is unread.
   **m4** (pre-existing, scope): every memory number is Chrome's alone by design (`chrome_kb` drops the codec kind), so the hardware
   decoder's own memory is outside both E's and W's, before and after the fix; "about 50 MiB less memory growth" for E against S
   compares S with its decoder inside Chrome to E with its decoder outside. **n1**: the header says "about 18:40 UTC"; its commits are
   18:19.
5. **`docs/lines/codecs.md`** (0c63e4350) names the owed re-runs: cells 5 and M, local, on `uscine_crc1`. Yes.
6. **Gate** `--quick --no-browser` green on 0c63e4350 in 520 s, `hwclip: every claim holds` (`gate-0c63e4350.txt`); skipped: every
   browser step, nginx, the ingest and native builds, pydicom and numpy, the frame check's hasher, the decoders' rebuild. The
   container needed `wasm-pack`, the WASM client built and `xxhash`.

Fixtures and limits: no phone; the fix is checked on a synthetic `ps` listing only; the rows re-read are the 12-08 sittings 2 and 3
on one S23; the owner's 12-09 run is local and not re-read. m1-m4, n1 are minors for whoever next edits the page or the kit.

**In plain words for the owner.** The repair to the measuring tool is correct: the phone's hardware-decoder service is now counted,
and the test catches the old mistake. I checked the 12-08 phone logs and they back it up: the decoder ran in a process the tool never
read. The correction to the decision page is honest and keeps the old numbers, marked. Four small things should still be tidied: two
sentences in the page still say the player is cheapest on processor without a mark; the page now rests the "choose the player over
the chip through our code" rule on memory, where the runs do separate clearly (about 34 against 102 MiB) but the rule's own noise test
was never measured, which the page should say with the run ranges; memory was only ever counted inside Chrome, so the chip paths'
decoder memory is uncounted on both sides (comparing the player with our software path on memory is therefore uneven); and the
tool's test does not cover two of the older process names. None changes a verdict. Re-running cells 5 and M on the phone gives the
true processor numbers.
