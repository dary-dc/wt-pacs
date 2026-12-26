state: done
started: 2026-12-26 14:55 UTC
heartbeat: 2026-12-26 15:03 UTC
by: UzjCScoB
outputs: claude/app-page-by-theory df27685b6, PR 997

## Resume

2026-12-26 15:02 UTC: 15:50 pushed df27685b6: README by route, results table, corrections. Next: gate (--quick), line-doc size on merged scratch tree, draft PR into claude/app-studies-gather, done.
2026-12-26 14:58 UTC: 15:20 pushed 2948f75b3: client-cost-emulated.md and 5 quoting pages corrected in place. Next: rewrite docs/app/README.md by route (theory frames, then one results table); a subagent checks each kept result's device processes and network.
2026-12-26 14:55 UTC: 14:58 claimed; branch claude/app-page-by-theory from 789a547ae (local). Next: read client-cost-emulated.md and evidence, rewrite docs/app/README.md by route, correct ratio quotes (git grep 1.90/1.73/1.98).
2026-12-26 14:55 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26, read only, nothing run. `claude/app-page-by-theory` df27685b6, draft PR 997 into `claude/app-studies-gather`.
- `docs/app/README.md` by route: a table of what an app adds over a page (network choice, noticing, moving, background, memory signals, decoders, paint, gestures, stores); one frame per route (works, ours, gives, cost by reasoning, refuted by, Android and iPhone viability, each sourced) for the baseline, A and its six links, B, eight C toolkits, the routes ruled out; 15 gaps as questions; then one results table (claim, what ran, what did not run, counts).
- Found (read at the run commits): client-cost-emulated's page-kept arm had no QUIC client (Carrier.kt at 63d2333c8, OkHttp to a relay on the runner); the S23 twin also ran on USB against Wi-Fi. Corrected in place there and in decision.md (3), routes-compared, resources-by-route §4, routes-without-a-link: not route A's cost anywhere.
- Same check on every kept result: page-kept-whole §8's frozen-app result had the relay on the runner (scoped in place; gap 15); the link totals, the ring's memory and the 21.4 ms lone frame used a relay process on the device, the network-change rows a command-line client: kept with that limit. The rest counts as stated.
- No fix row: the measurement that replaces the wrong arm is already queued (the phone kit with our QUIC in the app); the frozen in-app relay is listed as a gap, not a defect the reader pays.
- Gate: stopped at prerequisites (no wasm-pack; nothing installed); line-doc size checked by hand, app.md 12 251 bytes. CI did not run.
Plain words for the owner: the page now starts from what each way of building the app is and whether it can work on each phone; the test that said keeping our page costs twice the memory never ran our network code on the phone, so the cost of the way you want first is still unknown, and a test that measures it is queued.
