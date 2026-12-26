state: done
started: 2026-12-26 22:08 UTC
heartbeat: 2026-12-26 22:15 UTC
by: afffdrGh
outputs: claude/exact-decoder-hang, cd98efd2e, PR 1037

## Resume

2026-12-26 22:13 UTC: 2e30d989e tests fixed, three mutants fail; next: all client suites, gate, docs/lines/client.md, draft PR
2026-12-26 22:10 UTC: 93c14a434 fix + three tests pushed, suite green; next: mutants (m1, F1, m2), docs/lines/client.md, gate, draft PR into claude/release-gather-13
2026-12-26 22:08 UTC: claimed. Next: the brief.

## Result

Done: `claude/exact-decoder-hang` `cd98efd2e`, draft PR 1037 into `claude/release-gather-13`; its review owed.
F1: `askExact` arms the decode deadline at its first outstanding frame (`if (++d.outstanding === 1) arm(d);`), so a hung exact decoder is replaced and its frame failed as lost.
m2: one line after `await d.up`: a decoder that never came up fails the frame by name, not lost (a lost frame is asked again into the same dead decoder).
m1: the review's probe, as written.
Measured (Node 22, stand-in transport and decoders; no browser, real decoder or timing): the suite exit 0; all 30 client suites exit 0; each mutant fails its test (`mutants.txt`).
Found on the way: the review's m2 probe passed without the lost check once F1 landed, because the stand-in posts `ready` after the test's crash; the test now drops that `ready`. Two older exact tests left a frame owed, which the armed deadline reports; they now answer it.
Gate: `--quick --brief` stops at its prerequisites (`transport_wasm_bg.wasm`, no `wasm-pack` here; nothing installed): CI's run on PR 1037 is the gate.
For the owner: a stuck exact (lossless) decoder used to leave its slice waiting forever; now it is replaced after the decode deadline, and a decoder that never started says so instead of swallowing the frame.
