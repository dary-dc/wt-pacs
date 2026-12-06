state: done
started: 2026-12-06 13:12 UTC
heartbeat: 2026-12-06 13:19 UTC
by: GpjkeXoB
outputs: findings here; claude/cell-profiles f47b55ef7 (docs/lines/codecs.md, one entry); raw rows, analysis scripts, the rerun's harness diff and its per-run traces in docs/queue/IW-REAL-RTT-REVIEW/; nothing merged; rows IW-REAL-RTT-FIX and IW-REAL-RTT-FIX-REVIEW appended (blocker B1)
## Resume
Done. Read claude/cell-profiles 0ab8469f0..9eaaaa724. Next is IW-REAL-RTT-FIX (its brief in the queue).
## Result

Verdict: **one blocker (B1)**; the rest holds. Read at `9eaaaa724`.

1. **Protocol against the run: holds.** The protocol is in `17b41f26e` (11:28 UTC), before the first rows (`bab988e03`, 11:33), and unchanged
   after. Its stamp "11:50 UTC" (the page and the status file) is wrong; 11:28 is the commit's (nit N1). The 15-round follow-up is labelled not pre-registered.
2. **Summary recomputed from the raw rows** (own code, `recompute.py`, numpy bootstrap): every median, paired difference, interval (within
   bootstrap noise), win count and loss rate of both jsonl files matches the page; 425 rows, 0 `transport=` mismatches, 45 VOIDs, no fresh run lost a packet.
3. **`iwdeep` after the cut: runs as before.** One cell (103 000 kbit, 46 ms, 50 kB, three queues, 2 rounds) on `0ab8469f0` and on `9eaaaa724`:
   the same 24 rows, every config field equal row by row, the same arm order; only the JSON keys' order changed (no reader depends on it).
4. **B1: the `lte-trace` push cost is the trace's phase, not the window** (*measured*, this host). The cell rerun, push 12 000 against push 38 400,
   ABBA, 12 rounds, with the server's congestion trace (`telemetry` build), its path lines and the relay's drop log kept per run: **+45.0 ms
   [+27.4, +48.2], 0/7** with the relay's seed fixed as the run had it, **+39.7 [+22.0, +64.8], 1/9** with a new seed every round, and still
   +40 ms in runs that lost nothing (12 000: 167-200 ms, 38 400: 207-286 ms). So loss does not cause it. The traces show why: the relay restarts
   every run, so the trace's clock starts with each session; the 38 400 push finishes about 136 ms sooner (ask at ~745 against ~881 ms) and its
   ask meets the trace's slow stretch (7.9 Mbit/s over the ask against 13.0; the trace reads 10, 5, 11 Mbit/s at 700-1000 ms). **The whole
   session, push and ask, ends 81 ms [79, 86] sooner with 38 400, 12/12 rounds (seed fixed), 95 ms [70, 101] sooner, 12/12 (seeds varied)**
   (*derived*, first to last congestion-trace sample). The page's "+22 %" and "it does not pay" for the push rest on this artefact.
5. **M1, loss is one fixed draw.** `link_impair.py` seeds its loss with `--seed 1` and the relay restarts every run, so on a lossy form every
   session meets the same draw: lost = 1 in every push session at 250 kB, 0 at 50 kB. Rounds repeat one loss placement, not a sample of them;
   the page should say so (the fix varies the seed by round).
6. **Scope of the verdict.** "The default stays 12 000 B" holds (nothing adopted, and the push's ask is a few % on fixed-rate forms). "38 400 B
   costs +22 % with the push on the LTE trace" does not: on that cell the measured whole session favours 38 400, and the ask alone is set by
   where the trace's slow stretch falls. The fresh arms and `--initial-rtt-ms` stand as written.
7. Fixtures and limits: one 4-core cloud container (server, relay and client on it), the quinn `first_ask` client, random 250 kB frames, the
   Verizon-LTE-short trace (mahimahi `f1346c38`, sha256 c918436f...), a telemetry build (its fixed-seed arm reproduces the page's +43/+47 ms,
   so the tracing does not change the effect); 12 pairs a seed mode, 7-9 after VOIDs. No browser, no phone, no real link.

For the owner, in plain words. The worker found that a bigger first burst made the viewer's first request after opening 47 ms slower on the
recorded LTE drive, and could not say why. I reran it with the server's own log of its sending and the relay's log of every dropped packet.
The loss is not it: the same slowdown shows in runs that lost nothing. What happens is that the recorded drive is replayed from its start on
every run, so the link is slow at the same moment each time, about 0.7 to 1 s in. The bigger burst finishes the opening pictures sooner,
so its next request lands right in that slow moment, while the smaller burst's request arrives after it. Counted from the start, the bigger
burst's session is done about 80 to 95 ms sooner, every round. So the "+22 % cost" is a timing coincidence with the recording, not a cost of
the bigger burst. Nothing in the product changes either way today; the fix row corrects the page and reruns the cell with the drive started
at varied points, so the push's reading is not tied to one moment of one recording.
