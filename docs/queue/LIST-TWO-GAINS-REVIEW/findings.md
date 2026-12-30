# LIST-TWO-GAINS-REVIEW: findings

Blind (this session wrote none of the work). Reviewed `claude/list-two-gains` `51e380da1` (PR 1100, draft into
`claude/list-finish-or-cancel`) and `docs/queue/LIST-TWO-GAINS/page.md` (the branch's `docs/design/evidence/list-two-gains.md`),
by `docs/queue-measure-2026-12-22.md` §Reviews, the brief and its four steps. 2026-12-30. **Verdict: fix rows** (B1, m1–m4).

## What holds (checked here)

* **Pushed before the run:** theory and predictions at `8912d8c77` (19:29); the arms' code at `22aa3cf01` (19:30); the first
  rows at `be92a6ed4` (19:35). §1 and §2 differ from `8912d8c77` at the tip only by three pointers made exact.
* **The rows are the code's output:** at `51e380da1`, `run.mjs ARMS=T,T+shallow,list+4,S,S+deep,L LINKS=r40,r150,c725,c725q`
  gives `two-gains.jsonl` byte for byte and `two_gains.py` gives `two-gains.txt`; the six `SEEN`/`ACKDELAY` runs of
  `ARMS=S,S+acked,list+4,list+4+acked` give 864 rows whose `acked.py` output equals `acked.txt`; `ARMS=S WINDOW=2000000|4000000`
  gives `send-window-S.txt`'s figures (c725 FLICK 400/569, JUMPS 337/450, BURST 217/274; r40, r150, c725q unmoved).
  The model is deterministic: this shows the files come from the code, not that the model is right.
* **The numbers recomputed from the rows:** every stop of §4's table; S off T 1 311–2 624 ms at r40 and r150, 114–338 ms at
  c725q; c725 S over T by 170 and 113 ms; list+4 under T by 291–873 ms on JUMPS, BURST, r150 FLICK; the prediction scores
  (1: 17 of 18, refuted at r150 FLICK by 873 ms against 860; 2, 4, 5 as written); *acknowledged*'s extra frames twice
  13–95 over `again`'s 10.
* **Mutants:** reading eight messages in hand again (`inHand = CHANNEL`) gives back S+deep FLICK 4 976 and 5 086 and moves
  no S, T+shallow or OPEN-SCROLL cell checked; `forgetEnded` emptied takes T and T+shallow's SMALL frames twice to 0 (the
  claim of §3, 2). Both killed by the rows.
* **Sources, read:** quinn 0.11.11 `send_stream.rs` 232–237, the `stopped` doc, verbatim but for its link markup
  (`[finish()](Self::finish)es`); quinn-proto 0.11.19 `streams/state.rs` 729 `StreamEvent::Finished` after the last range's
  ack; quiche `main` `quic_received_packet_manager.cc` 452–454 and 379–382, `kDefaultRetransmittablePacketsBeforeAck = 2`,
  `quic_max_retransmittable_packets_before_ack` 10. The lock pins quinn 0.11.11 and quinn-proto 0.11.19.
* **Scope:** only `lab/want-message/model/`, the two evidence pages and `docs/lines/transport.md` changed. The gate stops at
  its prerequisites here too (no `transport_wasm_bg.wasm`, no wasm-pack); by hand: comment budget ok, 6 unresolved links
  (the parent's 6), no personal path, line docs within size. CI did not run.

## Findings

**B1 · "The list alone is never slower than today on a 2 MB gesture" is false in the page's own table.** r150 OPEN-SCROLL:
T 3 524 ms, list+4 4 022 (+498), the unbounded list 4 022. The claim stands in the Result, §7, the owner's prose ("never
slower than today in the simulation") and the first proposed `LIST-DESIGN` §5 line; §4 explains T+shallow's OPEN-SCROLL
cost but not this one. From the rows (`two-gains.jsonl`, *read*): list+4 writes the opening's 0, 1, 2 at 75 ms and finishes
them (§4: first written first sent), so 0, 1, 2, 3, 7 land before 8 (1 572–4 969, 8 at 5 827); T's asks outrank its own
fill (`model.mjs` `next`, asks before fill), so 1 and 2 asked again land first and 1, 2, 3, 4 are ahead of 8 (8 at 5 329),
while the fill's copies of 0, 1, 2 land at 17 053–18 747 ms. Within prediction 1's tolerance (0.58 frame), so the score
stands; the verdict's words do not. *Fix:* the claim says where the list alone is slower and why, in each place it
appears; whether it moves "they go in together" (theory: it does not, S is 1 479 there) is said.

**m1 · A new figure did not reach the old pages.** With `forgetEnded`, T sends 115 and 110 frames twice on SMALL at r40 and
r150 (1.192, 1.183). `list-losses-traced.md` §2 still says "the model sends none twice in SMALL" (75–77) and §5 "a frame
landed twice only at c725 TURN-CLOCK … in T, L and S alike" (134); §3 here says no change "moves a figure of T or S that an
earlier page gives". `arms.jsonl` and `finish-rows.jsonl` no longer come from the tip's model (T SMALL r40, r150; S+deep
FLICK r40, r150), so the corrected `list-finish-or-cancel.md` §4 cells have no committed rows. *Fix:* correct both lines in
place as `disk-access.md` §2 does, correct §3's sentence, and either commit the rerun's rows or name its command beside the
corrected cells.

**m2 · The 2 MB send window is under one frame of the fixture.** The scope says "a send window under one frame … was not
modelled", but 2 MB is under `dbts_b1`'s 2.08–2.20 MB, and that is the run the owner's recommendation rests on. "2 MB gives
… what c725q gives" holds for FLICK and JUMPS, not BURST (217 against 160). *Fix:* the scope says the 2 MB run is under one
frame here and what that does in the model, and BURST's figure is given.

**m3 · Two figure ranges have no rows.** §3, 4: "79 to 444" (judged at the write) and "19 to 119" (at the loop's read) come
from runs kept out of the repository, and the second matches no table (§5 gives 23–105 with `again`'s 10). *Fix:* label
both as unrowed intermediate runs and say which judgment the table uses, or drop the figures.

**m4 · The opening's own frame lands 16–17 s late under T+shallow (and under T at r150), unreported.** OPEN-SCROLL, frame 0:
T+shallow r40 16 449 ms, r150 17 053; T r150 17 053; list+4 and S 968–1 572. The fill's last bytes under L wait behind every
ask (`model.mjs` `next`). The page's T+shallow verdict gives its cost as 0.5 s on the stop only. *Fix:* §4 and §7 name it and
say, from `planner.rs` `next`, whether today's server with a shallow buffer would do it (then it is a cost of T+shallow) or
the model's fill priority is not today's.

Nothing here changes the decision the page reaches (S beats T on every cell but c725 under Cubic); the fixes are to its words
and two old pages. No run is owed.
