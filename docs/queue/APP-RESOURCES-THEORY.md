state: done
started: 2026-12-24 21:20 UTC
heartbeat: 2026-12-24 21:32 UTC
by: hek6h4yW
outputs: claude/app-resources-theory, 94bb98bb9, PR 832

## Resume

2026-12-24 21:31 UTC: Page pushed 9e02f9659 (docs/app/evidence/resources-by-route.md, README, line doc). Next: gate --quick, append the fix row and review to the queue file, draft PR into claude/app-options, done.
2026-12-24 21:27 UTC: Sources read (client-cost rows per process, store/decoder/cache code, decode README, memory pages). Found: costs.py subtracts a cold app's launch ticks when it is in the first sample (C's two values); K's QUIC runs in the relay on the runner. Next: write docs/app/evidence/resources-by-route.md, push.
2026-12-24 21:21 UTC: Branch made from release-v0 c5089e005 + app-options + app-client-cost (0c5f878ac). Next: read the sources and write docs/app/evidence/resources-by-route.md.
2026-12-24 21:20 UTC: claimed. Next: the brief.

## Result

Theory, nothing built or run: docs/app/evidence/resources-by-route.md on claude/app-resources-theory 94bb98bb9, draft PR 832 into claude/app-options.
Memory by part (dbts_a1, the emulator run's per-process rows and the code): both arms hold the same 217.7 MiB of frames; the page's extra is the web engine's renderer (~271 MiB beside the frames at peak: ~99 + <=32 fill transient, <=48 three WASM heaps never shrunk, ~13 workers, ~79 engine at rest) and the provider's 24; parts sum to the run's totals within 5 MiB. Outside the frames K is 4.1 x C at peak.
Processor: decode is under a tenth of the 1.71 x gap; the second engine is the rest. On Arm native OpenJPH has no SIMD, WASM has it. At rest ~0 for every arm (measured).
Battery: the radio follows the transport and its sender (bytes sent a byte needed 1.04-2.76, measured at the server), not the family; the family differs by a few CPU-seconds a study opened.
Kills: iOS gives no readable or raisable limit for WKWebView's process, where the page's frames live; Android may kill the renderer, and the app with it unless handled. Sourced verbatim.
Removable with the page kept: decoders ended after a fill (<=48 MiB + workers), the cache written as frames land (<=32 MiB at peak), the budget from the host; each a few lines.
Predictions for the phone's app cell (R1-R6): memory outside the frames 2-5 x, page ruled out on Android over 6 x or 600 MiB; on the largest series the ratio falls below 1 because the trial's Compose store holds the whole series.
Defects of the unreviewed emulator run: D1 costs.py drops a launch caught by the first sample (K/C 1.71 x (1.65-1.80), not 1.73 x (1.65-3.56)); D2 K's QUIC ran in the relay on the runner; D3 the trial's store is unbounded. Action: APP-COST-PARITY-FIX and its review appended.
Fixtures and limits: one series, one emulator, sources read 2026-12-24; no phone number; no iOS number. Gate: --quick stops at prerequisites (transport_wasm_bg.wasm not built in the container); line-doc size, comment budget, check_links (3 unresolved, as base) pass on the merged tree.
For the owner: on the emulator the page-in-an-app's extra memory is the web engine, not our decoders, and some of it can go in a few lines; on iPhone the risk is a kill we cannot see coming, which only a phone can test.
