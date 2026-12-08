state: done
started: 2026-12-08 15:16 UTC
heartbeat: 2026-12-08 16:17 UTC
by: RudAbrwN
outputs: this file; docs/phone-rows/raw/card-review-2026-12-08/ (logs, rows, the blocks as run); docs/lines/client.md. Reviewed: docs/phone-rows/run-card-2026-12.md at claude/work-ledger 09bcc4cc5.
## Resume
Done. Next: the six findings below go to the card's next touch (the coordinator's, or a -FIX row if it appends one); none stops sitting 2.
## Log
2026-12-08 15:17 UTC: the card's §Before the day block running whole from a fresh clone (one 4-core cloud container; meson installed by pip, adb a stub that exits 0, since no phone). Next: §Before sitting 2's block; then the new cells' dry commands; the times against their sources.
2026-12-08 15:24 UTC: day-before block: tool check ok, coders 2 min 31 s, dbts_b1's series 4 min 10 s, the four server builds running (/tmp/claude-0/round/R). Sources read: ports, the cells' times against us-element.md §5.1/§6 and hardware.md §23.4, the pins on their branches.
2026-12-08 15:45 UTC: day-before block green whole, 20 min (15:17-15:37). Before-sitting-2 block: stopped at range.py (no $DATA/uscine_crc1 in a fresh clone: it relies on sitting 1's cell 4 having fetched it); green in 3 min 53 s after fetch_data.py uscine_crc1. Running: phone.sh dry, hwclip.sh dry, gpu_depth.sh dry at fb73ee025. Next: hwdbt.test.mjs at bff4f67a0, the sliding arm dry at 72819d6cd, C2/C3 headless.
2026-12-08 16:01 UTC: phone.sh dry green (2 min 46 s); gpu_depth.sh dry green (17 s, planted run failed its control as it must); hwclip.sh dry FAILED its first attempt on protocol A's software 'no paced frame fed late' (2 fed late; 2 min 49 s), re-run going, then hwdbt.test.mjs in its own worktree.
## Result
**Verdict: no blocker for sitting 2.** Six should-fix findings for the card, one nit. *Measured* (M) = this cloud container
(4 cores, headless Chromium 158, software decode, no phone, `adb` a stub, `meson` added by pip); *source* (S) = read at the pin;
*derived* (D). No number here is a phone's.

1. **The Before-sitting-2 block stops in a fresh clone** (M): `range.py` reads `$DATA/uscine_crc1`, which only sitting 1's cell 4
   fetches; green (3 min 53 s) after `python lab/av1/fetch_data.py lab/av1/data.json "$DATA" uscine_crc1`. Sitting 1 has fetched it
   (its status file), so this evening is not stopped; the block should carry the fetch line before `range.py`.
2. **§Before the day puts the worktrees at branch tips, not the pins** (M, S): `hardware-table` `bc30ac817` (pin `85e4ea1d8`),
   `cache-cold-read` `03080234a` (pin `f0a48b5ff`), `us-element` `fb73ee025` (pin `bbcc5f7c5`); its hardware units are made at
   the tip. Sitting 1 detached by hand. Sitting 4's four branches equal their pins today; a push before sitting 4 would move them
   silently. Fix: `git worktree add --detach "$R/wt-$b" <pin>` from a branch-to-pin list.
3. **The tool check omits `ffmpeg` with libaom-av1** (S): `phone.sh` and `gpu_depth.sh` say they need it; `range.py` and
   `play_forms.mjs` call it. The sittings' container has it.
4. **The energy cell's review is done** (S): HW-ENERGY-PROTOCOL-FIX-REVIEW closed 14:49 UTC with no blocker, before the card's
   14:57 commit; §Not in this round and the owner's paragraph still say it is open. It can enter sitting 3 or 4 (on battery throughout).
5. **Cell 12: the review's proposed reading did not reproduce** (M): S-shared's mean of passes 8–10 over 1–3 read **0.61** here
   (peak 3 544 MB mid-run, then collected), against the card's 1.12; S-transfer 0.88 and 0.98. Only the peak saw S-shared's growth in
   both runs (3 544 and 1 715 MB against S-transfer's 1 035–1 098). The card's "the peak and the review's mean both see it" is one run;
   §4's amendment, owed before sitting 4, should not rest on the mean.
6. **Cell 5's dry is not green every attempt** (M): the first failed protocol A's "no paced frame fed late" (2 fed late, the
   container's timer, as on 12-07's first attempt); the second green, 5 min 20 s. `hwclip.sh copies` on the phone does not run that
   check, so sitting 2 is not affected; the card's "green on the first attempt" is one sample.
7. *Nit* (D): sitting 4's "about 3 h 15 min" is the midpoint of 2 h 53 min to 3 h 38 min (133–178 min of cells, four rests).

**Re-run and matching the card** (M): §Before the day whole, 20 min; P, F, M green 2 min 46 s (planted drop 6 of 63; F's delay
moved E − W 72.9 ms, passing its bound of 100 less both A/A spreads, 69.3; the card's run 100.6: the dry's F moves run to run);
GPU green 17 s; 2 at G 8 24 of 24, G 8 over G 1 4.80 × `full` and 3.99 × `crop`, inside 3–6 × (card 4.21, 4.25); cell 12 three
visits whole, 7 min 48 s. **Times re-derived** (S, D): sitting 2's cells 95–110 min plus 35 min of rests, as the card says; each
cell's time matches its source (§5.1 30 min a clip and M 30 min, §6 P 4 and F 6 min, §23.4's 30–60 min halved for G 8 alone,
GPU 2 min a round); ports: 4, 5, P, F, M, GPU on 8791/9223 (`hwclip.py`), C1–C3 on 8723, one cell at a time. Not run: cells 1–4, 6
and 7–11 (unchanged, sitting 1's or sitting 4's), C1–C3's phone arms, anything on a phone.

**For the owner, in plain words.** I ran the card's own commands from scratch on a cloud machine, the way you will on the laptop.
Everything sitting 2 needs works, and the times add up. Three things in the card's set-up text are not quite right and should be
fixed before the next sitting: the step before sitting 2 assumes a clip that sitting 1 already downloaded (it has, so tonight is
fine); the first set-up step checks out the newest version of each branch instead of the pinned one; and it does not check for
ffmpeg. The battery-energy test is ready to go on a later sitting now. One reading proposed for the window's memory test (an
average over the last passes) missed a memory growth this time that the peak caught, so the peak is the reading to trust there.
No decision is asked.
