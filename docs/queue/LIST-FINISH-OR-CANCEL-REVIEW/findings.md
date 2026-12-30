# LIST-FINISH-OR-CANCEL-REVIEW: findings

Blind (this session wrote none of the work). Reviewed `claude/list-finish-or-cancel` `a3f56f996` (PR 1099, draft into
`claude/list-losses-traced`) and `docs/queue/LIST-FINISH-OR-CANCEL/page.md` (the evidence file plus one header line), by
`docs/queue-measure-2026-12-22.md` §Reviews and the brief's plan. 2026-12-30.

## What holds (checked here)

* **Pushed before the run:** the predictions and the rule are at `3df52648f` (17:48); the rows first appear at `b9da22a24`.
  Between them the model changed only by the `pause-listed` arm, the labelled re-check.
* **The rows are the code's output:** `run.mjs` at `3df52648f`, `ARMS=T,S,S+pause,S+cancel,S+deep,S+deep+cancel`, plain,
  `FRAME=500000` and `FRAME=164000`, gives `finish-rows.jsonl`, `finish-500k.jsonl` and `finish-164k.jsonl` byte for byte;
  `finish.py` gives the three `.txt`; at `a3f56f996` the seven arms give `recheck-rows.jsonl` byte for byte. The model is
  deterministic, so this shows the files come from the code. It does not show the model is right.
* **T and S unchanged:** stops, waits, landings and bytes of T and S match `arms.jsonl` on 42 of 42 cells.
* **§4's numbers** match the `.txt`: every stop in the table, the bytes (cancel 1.03–1.16, 1.47 and 1.64, c725 1.10–1.32),
  the amount held (S 2.5–2.8, pause 5.6–6.0, 8 MB at c725), the 0.5 MB and 164 kB lines, the prediction scores, and the share
  0.726 / 0.756.
* **§1 and §2 theory** recomputed: *F*/2*R* and *F*/*R* in every cell; 1.25 *R* *t* in every cell.
* **Sources, read:** quinn-proto 0.11.19 from crates.io: `self.app_limited = buf.is_empty() && !congestion_blocked;`
  (`connection/mod.rs` 947); `stream.priority = priority;` (`streams/mod.rs` 368); "Restore the portion of the send window
  consumed by the data that we aren't about to send" (344–345); Cubic `on_ack` returns on `app_limited` (102); `send_window:
  (8 * STREAM_RWND)`; "retained from application writes". Also read: `disk-access.md` 48.4 and 60.9 µs and 1.5–4.2 ms; the
  sizes 164 kB, 499 kB and 4 808 kB; `series.md` ≈ 9.3 MB; CAR 15–25:1. The reset-stream path is silent as claimed: the
  read's throw falls into `catch { /* stream ended */ }` and no waiter fails.
* Comment budget ok on the branch. The line doc is at 12 288 bytes, exactly the limit.

## B1 — the verdict applies its own rule across frame sizes without saying so, and the rule passes at 0.5 MB

§3's rule says: "pause or cancel replaces finish only if … it saves ≥ 100 ms on the mean stop of a gesture **on a link and
frame size** the repository serves, and costs no other cell over 20 ms". The brief asks for "a link, a frame size and a
gesture". At 0.5 MB (`finish-500k.txt`, model), **pause** saves 221 ms on FLICK r40 (536 → 315) and 122 ms on JUMPS r40
(413 → 291). No other 0.5 MB cell is slower than S (every one ≤ S), and bytes are 1.000 everywhere. **Cancel** is also
nowhere slower at 0.5 MB, but it sends 1.009–1.225 bytes for each byte. So the rule's tie-break (fewer bytes for each byte
needed) names pause. The cost is memory: pause holds 4.40–6.00 MB against S's 0.85–1.09 MB.

The page reaches "Neither passes the pre-registered rule" (§5, the Result) only by counting pause's 2 MB losses against its
0.5 MB gains. It never says it reads "no other cell" across sizes, and it does not weigh a pause that acts only below a frame
size. Such a pause would be finish on the 2 MB cells, so it would lose none of them by construction. That is **derived**: no
fixture mixes frame sizes. The owner's prose says "Everywhere else the gain is under a fifth of a second", but 0.221 s is over
a fifth.

*Effect:* the decision the brief asks for ("named with the case that pays and how common it is") may be wrong as written.
At the least, the case that pays under the rule's own words is hidden from the owner.

## Minors

* **m1.** `pumpFramedStream` is in `client/transport/ts/frame-session.ts` (191), not `session.ts`, which only calls it.
* **m2.** §4 says "SMALL moves under 30 ms in any arm but S+deep", but r150 SMALL moves 32 ms (264 → 232).
* **m3.** Pause's loss is shown at the fitted 6 MB window and its win at 20 MB. Reviewer's run, model: at quinn's own 10 MB
  default, `WINDOW=10000000`, pause still loses RUN by +493 (r40) and +589 ms (r150). Worth one line, since §1 cites 10 MB.
  "×5–8 the memory" is against S's 2.5–2.8 MB; state that base.
* **m4.** The re-check addressed cancel's losses, not pause's. Two more forms were run here, with the reviewer's arms in
  [`review-arms.patch`](review-arms.patch) (not pre-registered, model, 2 MB rows):
  * *cancel only what the new list does not name; listed frames finish*: FLICK +317 (r40) and +304 ms (r150), so it fails
    the rule;
  * *pause while the paused frames' unsent bytes stay under a cap* (`CAP=` 0.5, 1, 2.2, 4.4 MB): worst cell +265 to
    +1 286 ms, so it fails.

  Both support finish at 2 MB and could be cited, labelled.
* **m5.** "~840 MB/s" in `disk-access.md` is where the workstation's ~64 reads in flight saturate, not a cold read's rate.
  The derived 2.6 ms rests on it, so it should be labelled that way.

## Verdict

Not "holds": one blocker (B1), fix rows appended. Not merged.
