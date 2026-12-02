state: done
started: 2026-12-02 23:33 UTC
heartbeat: 2026-12-02 23:41 UTC
by: PiqP9ywG
outputs: docs/queue/WINDOW-V1-COMMIT/answer.md on claude/work-ledger (d35f4e4c6 and the commit after it); docs/lines/client.md §Open 2
## Resume
Done. Theory only, nothing built or run. Read at claude/eval-release 8233112a7 and claude/release-asks-first 370d55caa.
## Result
* **Answer** (theory on the repository's rows): an ask waits behind every byte that reaches the link before its own:
  S, written to quinn and unsent (shared stream: min(Chromium's 6 MiB credit, quinn's 10 MB send window, the run's
  remainder); asks first: 0), Q, the link's queue (~0 on LTE and LOSS, loss-bound; up to 0.36 s DEEP103, 0.8 s DEEP18),
  one RTT, the asked group's bytes, and the client's decode (~0.7 s on this host, derived, not stamped).
* **Rows fit** (derived): asks first's jump gains are S ÷ G (LTE −0.69 s ≈ 4.3 MB, LOSS −8.5 s ≈ 6 MiB at 6 Mbit/s;
  DEEP103 a tie because the run is all in flight); window v0's J1 cost is one keep group (LOSS +5.5 s ≈ 4.1 MB).
* **Slower fill after a jump** (theory, fitted): the client re-asks fill frames the ask overtook and the server, which
  never cancels a written stream, sends them twice: 605 packets ≈ 0.88 MB ≈ 0.39 s at 18 Mbit/s, against +0.40 s measured.
* **Ranked**: (1) the stream rank, with a run an ask does not end and a third tier (ask > decode part > keep part, a
  wire change); (2) a send cap following cwnd (also the fallback's lever); (3) a smaller keep run (one frame: LTE
  −1.3 s, LOSS −4.3 s, at 44-95 % of the rate); (4) a paced keep part, deep FIFOs only; (5) the ended run, already in.
* **Design change**: §12's rule 2 bound becomes Q instead of a group; v0's J1 cost predicted to vanish on LTE and LOSS.
* **Refuted by**: v0 timed with the rank on J1; the relay's queue on LTE; cwnd at the ask on DEEP103; duplicate writes
  logged on DEEP18 J1, or the +0.4 s surviving refill "none".
* Fixtures and limits: dbts_b1-q8-g8 (one DBT volume) and dbts_c1-q8-g8-cut; one 4-vCPU container, headless
  Chromium, software decode; the relay's five forms, DEEP103 at its edge; no ultrasound, phone, real link or WebSocket;
  bytes ahead and cwnd at the ask not in the rows, so every byte count is a fit.
* Owner: nothing to decide here; WINDOW-V1-DESIGN (held) takes the ranking.

*For the owner:* a jump made during a download waits behind what the server already handed to the network. Today one
ordered pipe makes it wait behind up to 6 MiB (about a second on the mobile profile, eight on the lossy one); the
download-ahead experiment cut that to one group of eight slices, still five seconds on a lossy link, which is why it
failed. Giving the request its own pipe, first in line, removes that wait; what is left is the network's own queue,
near zero on these profiles except deep-buffer links (up to 0.8 s). The one measured cost of that change is explained:
the viewer asked again for two slices already on their way, and they came twice. Keeping the download running behind
the request, instead of stopping and restarting it, removes that cost. Full reasoning: docs/queue/WINDOW-V1-COMMIT/answer.md.
