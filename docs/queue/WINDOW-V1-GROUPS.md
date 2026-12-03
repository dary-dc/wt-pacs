state: done
started: 2026-12-02 23:46 UTC
heartbeat: 2026-12-03 00:27 UTC
by: cwhJ6MZc
outputs: claude/work-ledger docs/queue/WINDOW-V1-GROUPS/ (answer.md; sizes.jsonl, sizes.sh, table.py, table.txt; noise.jsonl, noise.py)
## Resume
Done. Sizes by the product's ingest on claude/eval-release 8233112a7 (libaom 3.15.1 built by ingest/tools.sh), a
container restart at ~00:15 lost only a runner (rows had landed; resumed, sizes.sh skips done rows).
Prediction written 00:18 UTC before b4, b5, c2-c5 at Q 8 are read (noise.jsonl's rho_lap: b2, b3 0.22-0.24
gained x1.06-1.07; b1 0.14 x1.012; A and C <= 0.08 x1.000-1.025): b4 (0.135) and b5 (0.115) between x1.005 and x1.04;
c2-c5 (<= 0.08) at most x1.03.
Held: b4 x1.017, b5 x1.027; c2-c5 x0.999-1.016.
## Result
* **Answer** (answer.md): DBT views at G 1, yes at Q 8: G 1 costs x1.012 median, x0.999-1.068 over fifteen volumes
  of three systems, x1.026 pooled (M); decode a frame no slower (groups study, cloud: G 16 +6 % WebCodecs, +12 % dav1d).
  Two system-B volumes cost x1.06-1.07; the gain ranks with neighbour noise correlation (Spearman 0.78), not with sigma.
* **Quality decides it**: x1.03-1.08 at Q 10, x1.07-1.29 at Q 12, x1.58-2.09 at Q 24 (M). Turn: Q 8-10 on A and C,
  Q 10-12 on B, where the quantizer's step (15.3 -> 24.4 units at 10 bits, S) starts to discard each slice's own noise,
  which the previous slice cannot predict; at Q 24 only shared anatomy is left and inter predicts it (K/P 1.8-2.6).
* **Clips are the opposite**: x1.96-2.10 at Q 8 on three sound liver cines, x1.27 on two prostate sweeps (M); speckle
  carries over between frames (rho 0.64 on the breast cine, groups study). Keep groups for clips.
* **What leaves at G 1** (code read): wholeGroups, decoderFor's chain, holdsAGroup, orphaned, the two-group floor,
  the decoders' group state, v0's rule 1 and the group half of rule 2 (~110 lines mention groups) - but only once no
  series uses G > 1, so the code stays while clips keep groups; DBT at G 1 removes the cost, not the code.
* **Cells** (D/T, predictions): J3 -4 frames of wire and -4 chained decodes (~-0.7 s LTE at 22 Mbit/s); v0's J1 cost
  one frame, not one group; a phone's turn ~1.1 s -> ~0.13 s; the decode part's fill up to x0.63 on three decoders;
  backward waits spread per frame (the link's deficit stays). First picture at frame 0: a tie.
* **Refuted by**: a phone where intra decodes slower; a DBT system costing >5 % as a rule; the cells timed
  interleaved (-q8-g1 vs -q8-g8, demo-series.sh makes both) showing no earlier J3 or fill.
* Fixtures and limits: 15 DBT volumes (Q 6-24 on a1, b1, c1; Q 8 on the rest), 3 sound liver cines, 2 prostate
  sweeps; no breast cine coded (lossy-sourced usb_cine's download cut by a restart; groups study cited); bytes only, one
  4-core cloud host; no decode, phone or browser timing here.
* Owner: nothing to decide now; WINDOW-V1-DESIGN (held) takes the recommendation (DBT at G 1, clips in groups).

*For the owner:* the view codes slices in groups of eight, each later slice stored as "what changed since the one
before". At the quality the view uses, each slice keeps its own fine noise, which the slice before cannot predict, so
groups save only about 1 % on DBT (6 % on two volumes of one scanner). Their price comes on every jump, turn or
backward scroll: to show slice 7 of a group, slices 0 to 6 must arrive and decode first, about a second on the phone.
One slice at a time costs about 1 % more data and makes every slice stand alone. At a coarser quality the noise is gone
and groups halve the bytes; in ultrasound clips the speckle carries over between frames, so groups halve their bytes at
any quality. So: DBT views in groups of one, clips kept in groups, and the group-handling code stays while clips use it.
