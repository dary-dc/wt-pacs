state: done
started: 2026-12-23 15:38 UTC
heartbeat: 2026-12-23 15:48 UTC
by: G7NohuBT
outputs: claude/native-load-baseline 3f569f04e, draft PR 755; ledger b481f7f5a (rows appended)

## Resume

2026-12-23 15:43 UTC: 2026-12-23 15:43 UTC: page pushed, claude/native-load-baseline fe27cb84a (docs/server/evidence/load-by-transport.md, §1-§6). Next: three advocates (subagents, wrote nothing here) amend §5.6 with each arm's best settings; push; then append the driver/run rows and their reviews to docs/queue-measure-2026-12-22.md; line doc; draft PR into claude/release-v0.
2026-12-23 15:41 UTC: 2026-12-23 15:41 UTC: claimed; sources read (session-cost, transport-waste, sent-bytes, tcp-controllers §10/§12, admission, host-ceiling, BBR-COST). Writing docs/server/evidence/load-by-transport.md on claude/native-load-baseline (from claude/release-v0 987a442d2): table, cost list, the point, the run pre-registered. This session builds nothing (CLAUDE.md: the pre-registering session builds nothing); the driver and the run go to appended rows.
2026-12-23 15:38 UTC: claimed. Next: the brief.

## Result

1. **Page**: `docs/server/evidence/load-by-transport.md` on `claude/native-load-baseline` (`3f569f04e`, draft PR 755 into `claude/release-v0`). Docs only; nothing measured by this row.
2. **The point (source + theory)**: `--raw-quic` serves the native client through the WebTransport code. It therefore inherits that path's CPU per MB (4.1–5.3 × the WebSocket's, measured), its memory per session (8.8–16.3 MiB, measured), and the 41.0 MB resent behind the policer (measured). Those are the server's to fix. The client's own levers are its windows and how it leaves.
3. **What we have**: one table from session-cost, transport-waste, sent-bytes, tcp-controllers §10/§12.1, admission and host-ceiling, each with its fixtures. Every figure is one session at a time. No page has ever measured the WebSocket's kernel socket memory, so its 0.1–0.2 MiB RSS flatters it.
4. **Costs**: 15, each with its method, its baseline or "unmeasured", WebTransport's value, and inherit or lever.
5. **Found**:
   * `claude/release-v0`'s WebSocket is not on BBR (PR 724 is open). The run takes PR 724's commit.
   * Every earlier WS row set `tcp_notsent_lowat` 16384, which the product does not. Copy WS-lowat added.
   * quinn's receiver acknowledges every 2nd packet (source). That lever is the server's ACK_FREQUENCY request.
   * `native-fill` exits without `wait_idle`, so its close may never leave and the server holds the place 30 s (source). Fix row appended.
6. **Run pre-registered** at `16bb20e46` (§5 + §A1, from three advocate sessions): 6 arms plus lean and ACK copies; N 1/16/64; links clean, r1, bursts, police on the kernel link; P1–P6; the rule and the saturation rule. Not run: NATIVE-LOAD-RUN builds and runs it after the review and the close fix. Queued with its review: NATIVE-FILL-CLOSE-FIX (+ review), NATIVE-LOAD-RUN (+ review), ledger `b481f7f5a`.
7. **Fixtures and limits**: theory and earlier rows only; GitHub 4-core runners planned; no phone, no lab host.
*For the owner, in plain words*: the phone app on QUIC gets the same server as the browser, so it costs the server what WebTransport costs today, which is more processor work and memory than the WebSocket. Fixing that is the server's job, and the fix helps both clients. The WebSocket's memory has been undercounted, because TCP keeps its buffers in the kernel. The planned run counts both, with up to 64 readers at once. No owner decision needed.
