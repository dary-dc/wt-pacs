# LIST-UNDER-WAY-LIMIT-FIX-REVIEW: findings

Blind: this session wrote none of the work. Reviewed `claude/list-under-way-limit` `c07d78497` (PR 1103, draft into
`claude/list-two-gains`) against `fd01909a5`, and `docs/queue/LIST-UNDER-WAY-LIMIT-REVIEW/findings.md` B1, B2, m1–m3, by
`docs/queue-measure-2026-12-22.md` §Reviews and the brief. Done 2026-12-30.
**Verdict: holds.** B1, B2 and m1–m3 are closed by the findings' words. No blocker. Six minors (n1–n6), none of which moves
a figure or the verdict. n1 is a cleanup owed before PR 1103 merges.

## B1: closed (the count read against quinn-proto 0.11.19's source)

The source was read from the crates.io tarball of quinn-proto 0.11.19, which is `Cargo.lock`'s version.
* **The quotes are verbatim.** `config/transport.rs` `send_window`: "Maximum number of bytes retained from application
  writes across all streams of a connection [...] Acknowledged data continues to count against this limit until its
  storage is released. This can keep writes blocked while earlier data is awaiting acknowledgment or only part of a buffer
  has been acknowledged." `send_buffer.rs` `buffered()`: "Bytes still retained from application writes, including
  acknowledged data". quinn 0.11.11 `set_send_window`: "See [`proto::TransportConfig::send_window()`]".
* **The model counts what quinn counts.** In quinn, `buffered()` is `unacked_len + front_trimmed`. `ack` inserts the range,
  then advances only while `acks.min()` equals the base. It pops whole segments, and the cut segment's acknowledged part
  goes into `front_trimmed`. So what quinn retains is the bytes written less the end of the last segment freed whole. The
  model computes the same quantity, `s.written - s.freed`: its prefix grows only from the base, and `freed` moves only to a
  segment's end. The room is `send_window.saturating_sub(buffered_data)` (`state.rs:845`). A reset gives back
  `pending.buffered()` (`streams/mod.rs:347`), and acknowledgements on a reset stream are ignored (`state.rs:713`). The
  model matches both. A chunk over the room is `split_to(limit)`, one segment for each write the room accepts
  (`send.rs:191`), which the model's `write` also does.
* **The pieces arm.** A piece the room cuts short is finished up to the piece's boundary. A `Bytes::slice` behaves the same
  way under `split_to`.

## The predictions came before the rows

* The theory and predictions of §7 were pushed at `016b72471` (21:46:46). The first rows, `under-way-window.jsonl`, were
  pushed at `6bb86d5f9` (21:51:49).
* At the tip, §7's theory and predictions differ from `016b72471` in one word only: the row name in line 3 was replaced by
  "the page's review", per §Names.
* §1 was corrected in that same `016b72471`, as B1's fix asked.

## B2: closed (the rows recomputed)

* **Rows rerun at `c07d78497`.** Four slices of `under-way-window.jsonl` came back byte for byte, 2 080 rows in all:
  * 2.1 MB loss, c725 and c725q, a = 0 and a = 25 ms;
  * 4.8 MB with the round trip × 3, a = 25 ms;
  * 50 kB after the drop, a = 0.
* **§4 still reproduces under the changed model.** Two slices of `under-way.jsonl` (loss, drop; 288 rows) came back byte
  for byte, so the count leaves every arm without `count` untouched.
* **The summary file.** `under_way_window.py` gives `under-way-window.txt` identical to the committed one.
* **Figures recomputed from the rows by a script of this review.** Each matches the page:
  * the stops at c725 with 2.1 MB frames, in all four conditions and all six arms of §7's second table;
  * the idle and behind counts of §7's first table;
  * prediction 1's 136 and 168 of 168 cells, and none of the 336 cells at 50 and 250 kB;
  * the idle cells of `S+p2MB`: under loss at c725 only, 6 at a = 0 and 12 at a = 25 ms, none at c725q, none outside loss;
  * the extra idle under loss, 0.73 s and 1.72 s;
  * the summed loss stops: 23.3 / 23.5 s, and 43.3 / 39.0 s (T's 88.0 s excludes its unfinished visit);
  * the size scan's 1 MB (4 and 31 cells), 0.75 MB (32 and 36) and 0.5 MB (36), each net of the list's three own cells;
  * `S+p2MB` behind today in no gesture cell where S is not.
* **The wording.** "The model's best" is gone, and 2 MB is restated as the smallest size that never idles, for §7's
  inequality.

**Mutants rerun** (the model, c725, the seven gestures, `S+q2MB` and `S+p2MB`, 14 rows; as is / loss):
* holes ignored (the prefix taken as the acknowledged count): 0 / 12 rows changed, as the page says;
* a segment freed at the prefix, byte for byte inside it: 13 / 13 changed;
* the same freed only when a segment's end passes: 9 / 10 changed.
The count is live either way (n3).

## m1–m3: closed

* m1: §6 cites the +17.8 % CPU per MB of `docs/rig-limits.md`, labels its bearing on 2 MB **not known**, and names CPU per
  MB through `--send-window-bytes`, with the pieces, as owed to the trial.
* m2: the page now reads "the model's fitted 8 MB window; quinn's own 10 MB" everywhere.
* m3: one paragraph names the earlier figures and says none changes.

## Nothing else changed, but for n1

`fd01909a5..c07d78497` touches only:
* the evidence page;
* `model.mjs` and `run.mjs`;
* the new rows, the reader script and its summary file;
* `docs/lines/transport.md`, whose net change is nil;
* the 40 files of n1.

Checked here by hand on the tip:
* the comment budget is ok;
* the line docs are within 12 288 bytes;
* `check_links.py` gives the same 6 unresolved as at `fd01909a5`.
The gate's other steps were not run: this review pushed no code.

## Minors

* **n1 · 40 stray files, 11 MB.** `lab/want-message/model/0.args.jsonl` to `39.args.jsonl` are 40 identical copies, 720
  rows each, of one base slice. They came in with `45d0365a3`, and nothing names them. They must be `git rm`'d before
  PR 1103 merges.
* **n2 · a miss not reported, and two counts that disagree.**
  * Prediction 4 named `S+q2MB` too. Under loss at c725 it idles over `S+w2MB` in 13 and 14 of 28 cells, which is not
    "most", and that half of the miss is not reported.
  * Prediction 4's result gives "7 and 12 of 28", which is the reader's *off w* count. §6 and the Result give 6, the idle
    count.
* **n3 · a mutant's count cannot be reproduced.** The page says freeing at the prefix changes "7 of 14" rows as is and "13
  of 14" under loss. The mutant's form is not committed, and neither form tried here gives 7. The rows kill it in every
  form.
  The reset clause in `room()` is reached by no `S+q`/`S+p` row: the grid has no resets in those arms, and the spec takes
  no written frame back. It stands untested by the rows. Its reading of quinn is above.
* **n4 · the owner's prose understates 4 MB's gain.** "4 MB would, at about a third of the gain on a jump" (the line was
  carried over from the first version). The rows give about half: at c725 with 2.1 MB frames and a = 0, JUMPS gains 113 ms
  against 226. Over FLICK, JUMPS and BURST it gains 283 ms against 622, 45 %.
* **n5 · the head is a separate segment.** §1 says the server writes "one write of `[head, body]` [...] a frame [...] is
  counted until it is acknowledged whole". In fact `write_all_chunks` makes head and body two segments: `pop_chunk`
  returns one chunk per pass (`send.rs:174`). The body, the part that matters, is one segment. No figure moves, and the
  scope already leaves the head out.
* **n6 · the line doc is stale.** `docs/lines/transport.md` still reads "[under way](…): quinn's window.", without the
  pieces. The fix's update was reverted to stay within the size limit.

Scope: a deterministic model, one visit per cell. Reproducing it shows the rows come from the code and that the count is
quinn-proto 0.11.19's, not that the model's links are real links. The links go up to 103 Mbit/s. No CPU was measured, and
no time here is a reader's.

## For the owner, in plain words

The fix stands. The way the simulation now counts the network library's cap was checked line by line against the version
the server ships, and it matches. The predictions were published before the runs. Every number checked comes back
exactly when the simulation is rerun. The recommendation is the 2 MB cap, with each image handed to the library in 64 kB
pieces. That is the smallest cap tried that never leaves the connection idle without packet loss, and it brings a jump on
the fast cellular test link from 0.56 s to 0.34 s.

Six small things remain, none of which changes that:
* 40 copies of a scratch file (11 MB) were committed by mistake and must be removed before the branch merges.
* One half-missed prediction is not reported as missed.
* Two counts of the loss cases disagree, 6 against 7.
* The page says 4 MB keeps "a third" of the gain; it keeps about half.
* One sentence about how the image is written is slightly off.
* The line doc still omits the pieces.

Still the owner's call, after the trial: the size (2 or 4 MB) and its CPU cost.
