# LIST-UNDER-WAY-LIMIT-REVIEW: findings

Blind (this session wrote none of the work). Reviewed `claude/list-under-way-limit` `fd01909a5` (PR 1103, draft into
`claude/list-two-gains`) and `docs/queue/LIST-UNDER-WAY-LIMIT/page.md` (the branch's
`docs/design/evidence/list-under-way-limit.md`), by `docs/queue-measure-2026-12-22.md` §Reviews, the brief and the row's plan.
2026-12-30. **Verdict: fix rows** (B1, B2, m1–m3). The page's model is reproduced exactly, but its window arm counts what quinn
0.11.19, the product's, does not: the verdict's "never idles the link" rests on it, and what picks the size does not
stand as written.

## What holds (checked here)

* **Pushed before the run:** theory and predictions at `0cef06e49` (21:18); the model's arms at `98a30f45b` (21:20); the
  first kept rows at `ee3bf954e` (21:23). §1 and §2 at the tip equal `0cef06e49`'s.
* **The rows are the code's output:** the 17 slices of `under-way.jsonl` rerun at `fd01909a5` give its 2 842 rows byte for
  byte; `under_way.py` gives `under-way.txt` and `under-way-cells.txt` unchanged. Deterministic: this shows the files come
  from the code, not that the model is right.
* **The numbers recomputed:** §4's table at c725 and c725q for 2.1 and 4.8 MB, every condition; the counts behind today
  (S+w2MB 12, S+rate 23, S+1MB 15) and idle (S+1MB 199, S+rate 209, S+w2MB 3, all three the list's own); prediction 3's
  "0 of 290 cells" moved.
* **Mutants:** the window ignored in `Quic.room()` makes S+w2MB equal S (c725 FLICK and JUMPS); the `bytes` clause of
  `Server.bound()` removed makes S+1MB equal S. Both arms are live.
* **Reachable without a patch (read):** the server already sets the window, `lab_levers.rs:140,157`
  (`--send-window-bytes`), and on a live connection, `:123` (`set_send_window`).
* **The claim stays in the fixtures** but for B1 and B2: model only, links to 103 Mbit/s, the ceiling labelled theory.

## B1 · quinn 0.11.19 does not count the window byte for byte

The page (§1, **read**): "The count is byte-exact over each stream's acknowledged prefix (`send_buffer.rs` `ack`:
`unacked_len` falls ...)", and it quotes `TransportConfig::send_window` as "Maximum number of bytes to transmit to a peer
without acknowledgment". Neither is quinn-proto 0.11.19 (`Cargo.lock`'s), read here from the crate:

* `config/transport.rs`, `send_window`: "Maximum number of bytes retained from application writes across all streams of a
  connection [...] Acknowledged data continues to count against this limit until its storage is released. This can keep
  writes blocked while earlier data is awaiting acknowledgment or only part of a buffer has been acknowledged." The
  page's sentence is in neither quinn-proto 0.11.19 nor quinn 0.11.11.
* `connection/send_buffer.rs`: `buffered()`, "Bytes still retained from application writes, including acknowledged data",
  is `unacked_len + front_trimmed`; `ack` moves an acknowledged prefix inside the first segment into `front_trimmed`, and
  only popping the whole segment frees it. `streams/state.rs:845` limits writes by `send_window - buffered_data`.
* `streams/send.rs:191`: a chunk over the room is `split_to(limit)`: one segment per accepted write. The server writes a
  frame as `write_all_chunks(&mut [head, body])` (`server/src/transport/link.rs:305`), so a frame, or the part of it the
  window took, is **one segment, counted until it is acknowledged whole**: the window behaves as "counted by frames",
  the form the page rejects for idling.

Rerun here with the model's `Quic.room()` counting so ([`quinn-count.patch`](quinn-count.patch), model, a = 0, the seven
gesture cells, base, rtt and drop, 252 cells): S+w2MB idles the link over its byte-exact self by more than 50 ms in
**136 of 252 cells** (51–417 ms as is, up to 1.08 s at r150 with the round trip × 3), S+w4MB in 29; its c725 stops fall
(FLICK / JUMPS / BURST 270 / 237 / 167 ms, like S+1MB's), bought as S+1MB's were. *Approximate:* the acknowledged prefix
is the model's per-stream count, holes from loss not kept; loss not run.
*Fix:* the window modelled as 0.11.19 counts it, and beside it the same window with the frame written in pieces
(`Bytes::slice`, zero-copy; the piece size from theory, `window − piece ≥ R × (m + a)`), both in the page's grid; the
quotes replaced by 0.11.19's, verbatim; §1, §6, the Result, the owner's prose and the proposed lines restated from the
rows. If neither form keeps the link full, say what each gives up, as the brief's step 3 asks.

## B2 · the window's size was not scanned, and the condition that picks it was not run

The page and its Result give 2 MB as "the model's best at 103 Mbit/s and below" and "gives the short queue's stops on the
model's links"; 2 MB was inherited from LIST-TWO-GAINS, and the grid ran with no acknowledgement delay (a = 0). Rerun here
([`size-scan.md`](size-scan.md), model): **in the page's own grid a 1 MB window ties or beats 2 MB** (under it in 17 cells,
over it in 4, a tie in 385; never idle; behind today in the same 12 cells), e.g. c725 4.8 MB FLICK 468 against 841 ms,
2.1 MB JUMPS after the drop 1 258 against 1 541. **With a = 25 ms**, the Chromium figure §1 itself uses, 1 MB idles the
link in 16 of 252 cells (c725, round trip × 3, up to 1.8 s), 0.75 and 0.5 MB in more, 2 and 4 MB in none. So 2 MB
survives as the smallest size tried that never idles, but for the reason §1's theory gives (R × (3m + a) = 1.33 MB at
c725), not by the rows the page cites, and the owner's choice "2 or 4 MB" is framed without the smaller side.
*Fix:* with B1's count, the size scan (0.5, 0.75, 1, 2, 4 MB) at a = 0 and 25 ms in the page's grid, rows committed; §6, the Result, the
owner's prose and the proposed §2.5/§4 lines restated from it (2 MB as the smallest that keeps the model's links full with
the acknowledgement delay, if the rows say so); "the model's best" dropped.

## m1 · the measured cost of a smaller send window is not weighed

`docs/rig-limits.md` §1 and `docs/levers.md:116`: a 768 KB send window "at depth 4 cost the server +17.8 % CPU per MB
(6/6)"; the page's verdict says "nothing new to measure or remember". *Fix:* cite it beside the verdict, say whether it
bears on 2 MB (theory, or not known), and name CPU per MB at the chosen size as owed to the trial, through the existing
`--send-window-bytes` lever.

## m2 · "quinn's 8 MB"

§1's table, the *None* bullet and §6's scope call c725's 8 MB "quinn's"; it is the model's window fitted to the rows
(`model.mjs` `LINKS`: "quinn's own is 10 MB"). *Fix:* "the model's fitted 8 MB (quinn's own 10 MB)".

## m3 · the earlier figures' grep not reported

The plan's rule 3 (`docs/app`, `docs/native`, `docs/client`) has no line in the page. The hits read here agree with it
(`docs/client/evidence/exact-frame-behind-the-fill.md` "B alone costs jumps", `ask-model.md`'s window that follows cwnd).
*Fix:* one line naming them and that none changes.

## For the owner, in plain words

Every number on the page comes back when the simulation is rerun, but the simulation's version of the network
library's cap is not the one the server uses. The page assumes the library frees room byte by byte as the viewer
confirms data; the library version the server ships frees it only when a whole written piece is confirmed, and the server
writes each image as one piece. Simulated that way, the 2 MB cap leaves the connection idle in about half the cases, the
very fault the page held against the other caps. The likely remedy is small (write each image in smaller pieces), but it
has to be simulated before the spec's step is fixed. Separately, why the cap is 2 MB rather than 1 MB rests on the
viewer's confirmation delay, which the runs left out; the fix row reruns the sizes with it.
