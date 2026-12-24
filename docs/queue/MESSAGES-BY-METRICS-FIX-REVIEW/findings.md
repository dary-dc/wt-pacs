# MESSAGES-BY-METRICS-FIX-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-24, of `docs/design/protocol-metrics.md` on
`claude/messages-by-metrics` at `26fc4090f` (PR 826 into `claude/ideal-protocol`), against B1–B3 and m1–m5 of
`docs/queue/MESSAGES-BY-METRICS-REVIEW/findings.md` and the fix row's plan. Nothing was measured. Labels: **read** (code
or a page), **source** (quoted from the crate's published source), **derived** (arithmetic, or a run of the product's own
pure function), **theory**.

## What was checked and holds

* **Only the page and its line doc changed** (`git diff --stat 7efe36686 26fc4090f`: those two files). Merged in a scratch
  tree onto `claude/ideal-protocol` at `68db0d66a`: no conflict, every line doc within 12 288 B.
* **The quote.** quinn 0.11.11 (`Cargo.lock`) `SendStream::stopped()`'s doc comment, read in the published crate's
  `src/send_stream.rs`: the sentence quoted in §3.1 is verbatim (source). `link.rs` `Media::send` at `26fc4090f`:
  `finish()`, then `stopped().await`, in the anonymous `JoinSet` `acks` (read).
* **B2 closed.** Every slowest step, step over 3 s and sum in the top table, §1 and the plain words is
  `python3 lab/want-message/summary.py lab/want-message/rows/best.jsonl` at `26fc4090f` (A 2 734 · 3 114, A+ 1 178 · 1 230,
  C+ 1 157 · 1 796 on r150; r40 as quoted; derived). The ratios: 2 734 ÷ 1 178 = 2.32, 3 114 ÷ 1 230 = 2.53, 1 796 ÷
  1 230 = 1.46; the sums held against A: +5.7 %, +3.0 %, −1.0 %, +14.5 % for A+ and +5.7 %, +3.0 %, −0.7 %, +20.2 % for C+
  (r40 RETURN, r40 SCROLL, r150 RETURN, r150 SCROLL): "three cells of four ... r150's RETURN within 1 %" holds. The choice
  of the slowest step is labelled post hoc, as it was; no D/T moved.
* **B3 closed.** The cap and the refill threshold are apart; T = rate × (RTT + 16 ms) and K = ⌈T ÷ f⌉ + 1 recomputed in all
  18 cells, and the phone's +40 kB and +618 kB a 16 ms (derived). `wantOrder` and `ranges` copied from `26fc4090f`, run on
  node: 1 · 64 · 24, 1 · 298 · 102, 1 · 998 · 334, 1 · 1 998 · 668 ranges; the largest still-middle series within 1 024
  entries is 1 026 frames; 2 lists at 2 000 frames for K 2 and 7, 3 for K 54, frames landing in the list's order (derived).
* **B1's mechanism.** A frame buffered, unsent or in flight is open under "finished and not yet acknowledged" and is not
  written again (theory, from the source); the duplicates left are the ones named. No frame is lost for good.
* m1, m2, m4, m5 taken. m3 taken as "not measured" (see n2).

## Blockers

**B1. The rescue the page names for a frame skipped as open is the stall, which in the product moves the session to
the WebSocket (read; theory for when it happens).** §3.1's third bullet: a frame the page held whole, let go and named
again before its acknowledgement reached the server "is skipped as open. The next want after the acknowledgement writes
it; if none comes, the page's 3 s silence re-dial (`stallMs`) does". Read at `26fc4090f`: `watch()` in
`client/transport/downloader.js` calls `lost(true)` after `quietMs` (3 000 ms) with a frame owed and no byte; `lost`,
with the network unmoved and `cfg.fallback` set, sends `{ kind: "carrier", overWebSocket: true }` ("A silent session the
network did not move is what Safari's stalled WebTransport looks like: the page finishes on the WebSocket") and doubles
`quietMs`. `fallback` is set for the product's `ts` client (`client/viewer/head.js`). So the case costs at least 3 s and,
on the product's default client, the rest of the session on the WebSocket, not "a wait". When no next want comes: §6's
page loop sends one on a gesture, or on land when "owed frames lie past it"; a still reader whose last owed frame is the
one let go (`again` asks the wire when neither its copy nor the cache has it) sends none (theory, from §6's loop). The
page's guard ("named again no sooner than a round trip after it landed") does not bound the acknowledgement's way back:
quinn's own comment on `stopped()` goes on "the peer may not send acknowledgements immediately upon receiving data"
(source), and a lost acknowledgement waits for the next one. Metric 5 is "D, must be 0" ("a frame named is never sent"):
on that session it is never sent. *Needs:* the case's cost stated from the code, and the simplest rule that removes it
in the design (on the page's side, the server's, or why neither), with what it does not cover; §6's refutation counting
any carrier change or stall the skip causes.

**B2. The recommendation did not move with its own evidence (read, derived).** After B2's fix, §1 scores metric 2, a
deciding metric, by a cell's slowest step. On that score the measured best on r150 is A held (A+: 1 178 · 1 230 ms), 2.3
and 2.5 × better than A unheld, with A unheld the only arm with steps over 3 s; on r40 A+ is better on RETURN (992 against
1 160) and worse on SCROLL (990 against 856). The recommendation and the owner decision still keep "today's messages at
their best" unheld as what runs, and do not say why A+, a lever that exists and was measured, is not it (its +14 % sum on
r150's SCROLL is the reason the page could give; it does not give it there). And the one argument for the list,
"the one candidate theory gives both the held step and the unheld x" (the top), contradicts §3.2's last sentence: A's
slow unheld steps "are not explained by this page's theory ... whatever causes them may reach an unheld list too". With
no mechanism for the slow step, theory gives I the unheld x, not the held step. *Needs:* the recommendation restated
from the chosen score (A unheld, A+, or neither, with the reason), the claim for I cut to what theory gives, and the
owner decision listing A+ as an option if it is one.

## Minors (for the gathering row)

* n1. §3.1's quote stops before quinn's next paragraph (the acknowledgement may come late; "relying on `stopped` to know
  when the peer has read a stream to completion may introduce more latency than using an application-level response of
  some sort"), which is the case B1 turns on.
* n2. m3: "the owner's form is not measured here". `summary.py` prints *x taken* (written ÷ the downloader's arrivals):
  A 1.031–1.094 on RETURN, C+ 1.000, confounded by frames still on their way when the tally was read (want-on-the-wire.md
  §Measured, each visit). One clause: a near-measure exists and why it is not used.
* n3. The top table's "ways to lose a frame" row for L reads "0 if each list names what the page lacks"; after B1 it holds
  only with B1's rule.

## Verdict

Not merged (the row's rule). B2 and B3 of the first review are closed and their numbers recompute; B1's mechanism holds
and leaves no frame lost for good. Two blockers remain: the rescue for a frame skipped as open is the stall that moves
the product to the WebSocket, and the recommendation, rescored by the slowest step, still keeps today's messages unheld
without saying why A held is not chosen, while claiming for the unbuilt list a held step its own §3.2 cannot explain.
Fix rows appended: MESSAGES-BY-METRICS-FIX-2 and its review. MESSAGES-LIST-OR-RANGES (the message's form) is not
affected and may start.
