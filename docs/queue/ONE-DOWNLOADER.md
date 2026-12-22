state: done
started: 2026-12-22 22:13 UTC
heartbeat: 2026-12-22 22:18 UTC
by: zdVP3rJT
outputs: claude/one-downloader 0166a665e, PR 672

## Resume

2026-12-22 22:17 UTC: page pushed 0166a665e (docs/client/evidence/one-downloader.md, design.md Open, lines/client.md); next: gate --quick to ledger log, draft PR into claude/release-v0, done
2026-12-22 22:15 UTC: sources read; next: page docs/client/evidence/one-downloader.md on claude/one-downloader, push, draft PR into claude/release-v0
2026-12-22 22:14 UTC: 22:30 sources read (view.js, viewer.js connectExact, downloader.js module state, WIRE §Naming, ARCHITECTURE §exact, design exact-behind-fill 050087d5b, api-v0 §6, deploy pair/EVERY_SERIES); next: page docs/client/evidence/one-downloader.md on claude/one-downloader, push, draft PR
2026-12-22 22:13 UTC: claimed. Next: the brief.

## Result

Done: `docs/client/evidence/one-downloader.md` on `claude/one-downloader` `0166a665e`, draft PR 672 into `claude/release-v0`; design.md Open line and `docs/lines/client.md` owed run in the same commit. Nothing built or run.
Why two (read): the wire names one series a session (WIRE §Naming the series, §The envelope) — holds; two addresses are the deploy's `pair` profile, not a reason (`EVERY_SERIES` serves both from one `--root` server); decoders and caches are per series but need no second worker (downloader.js keeps one series in 51 module-level bindings); "the exact ask not waiting behind a fill" is the opposite of what is measured (×2.3-2.8 the floor during the fill on LOSS, DEEP18, link-ceiling run); D4 (api-v0 §6) chose two on C's Cubic-era loss cost, unknown under BBR.
Options (theory): (a) one worker, two sessions: most of 963 lines touched, one worker's heap (not measured), the press unchanged. (b) one session naming the series: one controller, exact stream ranked first; wire, envelope, server and every client change; worse over the WebSocket (one ordered stream); measured under Cubic −39 to −50 % clean, +28/+32 % under 1 % loss. (c) second session on the first press: ~10 lines, but a dial behind the fill's queue on the press (derived 0.15-0.68 s on DEEP18 at BBR's standing queue, up to 1.7 s full). (d) today, tuned by P/B/R (pause measurement running).
Verdict (provisional on the pause measurement): (a) and (c) not worth building; (b) the only reader-visible gain. Smallest trial: the lab's C (`claude/exact-race-run` `6941f78f6`, a relay stand-in) re-run under BBR against A and A with the pause's winner on LOSS, DEEP18, LTE, CLEAN; refuted if not faster beyond its interval on two of LOSS, DEEP18, LTE, or slower on any cell, first picture or jump.
No fix row appended: no defect found; the action is the trial above, owed after the pause measurement's verdict (a row for the coordinator, not appended here since it needs that verdict).
Fixtures and limits: none run; numbers quoted from the link-ceiling run, the one-connection race (dbts_b1, Cubic, relay, one host) and the lazy exact decoder (dbts_a1, loopback); no phone or radio; a worker's memory and the dial's round trips are theory.
Gate: `--quick` stops at the WASM prerequisite (not in this container, not installed by rule); comment budget green; docs only. Log `docs/queue/ONE-DOWNLOADER/gate.log`.
For the owner: there are two downloaders because the wire names one series per connection and the code put each connection in its own worker. Merging the workers saves a thread and changes nothing you see; opening the lossless connection only on the first press adds a setup to that press. Only one connection carrying both series could make Lossless faster on a busy link, at a wire, server and client cost, and it lost on lossy links when last measured under the old controller. Nothing to build now; after the pause measurement, one lab re-run decides. It serves the value statement by aiming at the lossless wait, only if measured.
Owner decision (later): whether (b)'s trial runs once the pause measurement has its verdict.
