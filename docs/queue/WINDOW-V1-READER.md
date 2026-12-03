state: done
started: 2026-12-03 01:34 UTC
heartbeat: 2026-12-03 01:39 UTC
by: dd4VRw1z
outputs: docs/queue/WINDOW-V1-READER/answer.md and paces.py (claude/work-ledger); docs/lines/client.md §Open 2
## Resume
Done. Nothing left: the answer and the model are pushed; WINDOW-V1-DESIGN (held) takes them.
## Result
* **Answer** (sources, answer.md §2, quoted): readers scroll stacks at 6 slices/s (CT, 50 readers), 5.4-9.4 (MR, by
  device), **~9.4 on DBT, derived** (3.8 slices a 405 ms fixation); bursts at 25-30; two passes on average; 24-44 s a
  DBT volume, 66 s a two-view case. The "3.8 slices" and "sawtooth" ask-model.md §11 marked unverified are verified.
* **§12.6's scroll cell ran at 3.3 slices/s**, below every published mean. At a reader's pace today's window dries
  (D, paces.py): `dbts_b1` view above ~6 slices/s on LTE 22 and LOSS 20 (first pass at 9.4: 0.4 s and 1.0 s waited),
  exact above ~5 on CLEAN and ~1.3 on LTE 22; `dbts_c1` nowhere (W 54 of 69). Consistent with §12.14's two scroll rows.
* **Only the first pass is link-bound**: the cache keeps every coded frame, so turns and later passes are decode-bound.
* **Cells and rule** (answer.md §4): goals R1 one pass at 9.4 (weight 3), R2 two passes (3), R3 drilling bursts at 25
  with 405 ms dwells (2), R4 at 6 (1), R5 at 25 (1); guards: cine at 9/14/25, the open, a far jump (J1), bytes at 30 s.
  Adopt only if no guard regresses and the weighted wait ratio beats the A/A spread. Predictions for today written.
* **A far jump is a guard, not a goal** (no source measures one; IHE forbids skipping). **T = 10 s becomes ~30 s**,
  a reader's time on a DBT volume (D); for DBT it costs little, every slice is shown on a read-through.
* **Refuted by**: a DBT study measuring under 5 slices/s or far jumps as common navigation; today's arm at R1 on LTE 22
  waiting under 0.1 s; a second pass waiting on the link; a phone decoding the view slower than ~106 ms a frame.
* Fixtures and limits: `dbts_b1` (view and 107 MB exact), `dbts_c1` view; `dbts_a1` and clips held whole, named only;
  one phone's decode, two decodes assumed, the relay's nominal rates, a fluid model; no ultrasound reading study found;
  the DBT pace derived from two means. Nothing run.
* Owner: nothing to decide now; WINDOW-V1-DESIGN (held) takes the cells, the rule and T.

*For the owner:* radiologists move through a tomosynthesis volume at about nine to ten slices a second, in quick bursts,
and go through it at least twice. Our window's test scrolled at three a second, slower than any reader studied, so it
looked fine. At a reader's real speed on a ~20 Mbit/s mobile link the viewer keeps up for a couple of seconds, then
makes them wait about half a second to a second per pass of the compressed view, far more for exact images. Only the
first pass waits: what arrived stays cached, so going back costs decoding alone. So the next window should be judged on
first passes at nine to ten slices a second (plus slower, faster and bursty readers), far jumps only checked not to
worsen, and its "read ahead 10 seconds" limit should become about 30, a reader's time on one volume.
