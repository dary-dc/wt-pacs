state: done
started: 2026-12-26 18:38 UTC
heartbeat: 2026-12-26 18:47 UTC
by: 2djcAYL6
outputs: claude/cubic-on-a-deep-queue 60fde01df, PR 1019

## Resume

2026-12-26 18:45 UTC: page pushed 9d739cbff on claude/cubic-on-a-deep-queue; next: design.md Open line, line doc transport.md, gate, draft PR into claude/release-gather-13, append lab-trial rows, done
2026-12-26 18:38 UTC: claimed 18:40; reading inputs (CONTROLLER-DECISION §5, links-and-needs, write-ahead at f7602318a); next: page docs/transport/cubic-on-a-deep-queue.md on claude/cubic-on-a-deep-queue from claude/release-gather-13 f85ee6319
2026-12-26 18:38 UTC: claimed. Next: the brief.

## Result

Done, theory only: `docs/transport/cubic-on-a-deep-queue.md` on `claude/cubic-on-a-deep-queue` 60fde01df, draft PR 1019 into `claude/release-gather-13`; one line in `design.md` §Open, the line doc kept at 12 285 bytes on the merged tree.
One candidate (theory): `cubic-restart` with its window capped at 2 × delivery rate × least RTT (BBRv1's flight bound, quinn's public trait, ~90 lines), let go after 20 rounds of an RTT above twice the least, so a neighbour's queue or a stale minimum falls back to today's Cubic rather than spiralling down as the retired bounded BBR did (17.6 % and 2.5 %, measured on file).
Derived: a 2.1 MB jump 914 → 215 ms at the cellular median, 1 710 → 1 037 at the slow tail; Wi-Fi 327 → 97 only where the queue is ours; wired with an assumed 100 ms buffer 456 → 376; fill unchanged (theory); a ×10 rate rise a tie for a jump (250 vs 262 ms, fluid model).
Second, each by a sourced or read reason: the client's receive window (IMC 2012's DRWA, quoted; no browser can set it; same estimate a round trip later); the asks (the window, not the bytes owed, sets the queue; fewer asked slows the fill); L4S (few operators; quinn sends ECT(0) and Cubic halves on CE; RFC 9330 §6.3 quoted).
Action appended: CUBIC-QUEUE-CAP-PROTOCOL, -BUILD, -RUN after the page's review; five predictions in §5, two of which retire the candidate.
Gate not run: it stops at its prerequisites (no `wasm-pack` in the container, not installed by rule); CI did not run; docs only.
For the owner: a mobile network keeps a deep line of packets per phone and Cubic fills it, so a jump waits for the line. The fix keeps Cubic but never lets more than two round trips' worth of what the link is delivering be in flight, which keeps the line short and the link full; when the delay plainly isn't ours, it steps aside and the server acts as today. Nothing has been run yet.
