state: done
started: 2026-12-25 21:12 UTC
heartbeat: 2026-12-25 21:44 UTC
by: K3EMqvx2
outputs: claude/copies-socket-to-screen b68f3234c, PR 931

## Resume

2026-12-25 21:33 UTC: setup run 51849803788: copy-short mutant not caught, replaced by copy-shifted at 922998be9; CI rerunning; next: read artifact into §Results
2026-12-25 21:21 UTC: protocol 8a67d1a43, bench+workflow a798d2190 pushed; CI run on claude/copies-socket-to-screen running; next: read its artifact into §Results, verdict, line doc, draft PR into claude/app-docs-gather
2026-12-25 21:14 UTC: claimed; branch claude/copies-socket-to-screen from claude/app-docs-gather aa62b4f8d, nothing pushed yet; next: source table, copy-price bench page + CI job
2026-12-25 21:12 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/copies-socket-to-screen.md` on `claude/copies-socket-to-screen` b68f3234c, draft PR 931 into `claude/app-docs-gather`; workflow `copies-socket-to-screen`.
Read (source at Chromium 162.0.8239.0, ANGLE b96aa213, WebKit-7626.1.17.10.8, OpenJPH 0.33.0, client aa62b4f8d): every copy socket to texture, 18 rows; OpenJPH copies each code-block once more (bb_read_chunk), the frame check copies the pixels in 16 KiB pieces, the upload is 2 processor copies in Chromium.
Measured (protocol 8a67d1a43 pushed first; run 51851180616 at 922998be9; one ubuntu-24.04 runner, Chromium 141 headless on SwiftShader, dbts_a1, 5 rounds, 280/280 exact, both mutants caught; ratios only, never a phone's): D 0.99 x a plain copy, 1.1 % of the decode a GiB; the copy out's plain copy 2.7 %; the hash's copies 1.4 %; upload a floor, 3.1 %.
Verdict: no copy shows; the hunt for D closes at one copy after our QUIC (shared memory); zero needs memory control (phase 1) or a Memory over a given buffer (none); multi-memory (phase 5, no Safari) does not help. BYOB into WebAssembly memory refused by the engine. The links' extra (2.3-4.6 s a GiB) is 24-47 copies' worth: it is in the hand-overs.
What shows is an allocation: the fresh frame buffer a decode, 12 % of the decode. Action: the existing ring of frame slots (proposed to the owner, not built); no second pool. Upload from the decoder's memory exact, same price; saves only an unkept frame's copy out.
Setup found the copy-short mutant blind on a frame ending in 0 (replaced, noted). Gate stops at prerequisites (WASM client not built); docs steps by hand green; CI's gate did not run.
In plain words: copies are cheap, about a hundredth of decoding each; what costs is taking fresh memory for every picture, about an eighth of decoding, which the ring of frame slots already proposed to you would remove.
Owner's decision: none new; the ring of frame slots now has a processor reason as well as a memory one.
