state: done
started: 2026-12-22 17:14 UTC
heartbeat: 2026-12-22 17:37 UTC
by: rgfx9UsQ
outputs: claude/idle-decoders cf833b696, draft PR 646; page docs/client/evidence/idle-decoders.md; rows lab/idle-decoders/rows.jsonl; appended EXACT-DECODER-ON-ASK(-REVIEW)

## Resume

2026-12-22 17:35 UTC: Results pushed (0c3f8211e + docs). Next: line doc, gate --quick, draft PR into claude/release-v0, append exact-decoder row, done.
2026-12-22 17:30 UTC: Run in progress (rounds 0-2 pushed in lab/idle-decoders/rows.jsonl). If stopped: rerun only the missing rounds is NOT allowed in place; report what landed. Next: summary.py, results in the page, design/ARCHITECTURE line, PR.
2026-12-22 17:26 UTC: 116739af4: page docs/client/evidence/idle-decoders.md + harness lab/idle-decoders pushed before the run. Running: lab/idle-decoders/run.sh lab/idle-decoders/rows.jsonl dbts_a1=FX/dbts_a1.sbnd dbts_b1=FX/dbts_b1.sbnd (FX from from_dicom.py --codec htj2k). Next: summary.py, results in the page, PR.
2026-12-22 17:21 UTC: 544b52fa5 on claude/idle-decoders: settings decodersAtStart, idleDecoderMs, tests mutated. Next: page docs/client/evidence/idle-decoders.md pushed before any counted run; fixture dbts_a1 via ingest/tools.sh + from_dicom.py; harness lab/idle-decoders/ from claude/waste-decode count.mjs.
2026-12-22 17:14 UTC: claimed. Next: the brief.

## Result

Built on `claude/idle-decoders` (draft PR 646 into `claude/release-v0`, not merged): lab settings `idleDecoderMs` (the pool ended once nothing is queued, decoding or unacknowledged for T ms, started again by the next frame queued) and `decodersAtStart: false`, both off; two tests, five mutants killed (`544b52fa5`).
Page `docs/client/evidence/idle-decoders.md` pushed at `116739af4` before the run; rows `lab/idle-decoders/rows.jsonl`, 24 sessions (6 rounds x dbts_a1, dbts_b1 x today, idle T = 5 s; seed 20261222), no misses; `summary.py` recomputes them.
Measured: 8 s after the fill, today holds 3 decoders and 38.7 MB (dbts_a1) / 95.2 MB (dbts_b1) of WASM heap, idle 0 and 0 (P1 held). A jump to the last slice: dbts_a1 alike, no decode (P2 held); dbts_b1 idle slower in 5 of 6 pairs, median +89 ms, under the page's noise bar (half today's 102-359 ms range): P3 refuted as registered. The jump restarts 3 decoders and their heaps return to 95.2 MB (P4 held).
Verdict: option (2) proposed as the default at T = 5 s, not made. Option (1), the exact decoder on its first ask: built, not run; EXACT-DECODER-ON-ASK and its review appended.
Fixtures and limits: two DBT volumes of one dataset, exact HTJ2K; one 4-core container, SwiftShader, software decode, loopback, headless Chromium (1243); times only between interleaved arms on that host; one session shape; no phone, Firefox, WebKit or real link.
Gate: `--quick` stops at its prerequisites here (`client/transport/wasm/pkg` unbuilt, wasm-pack absent: docs/queue/IDLE-DECODERS-FIX/gate.log); client node tests and the comment budget pass; CI's gate on PR 646 is the check.
In plain words: after a series has loaded, the viewer keeps three decoders alive that hold 39 to 95 MB and will do nothing more unless the reader jumps far. Ending them after 5 quiet seconds frees all of it; on this machine, jumping somewhere that needs new decoding then took about a tenth of a second longer in most rounds, which is within how much this rig's jumps vary anyway. On a phone, starting a decoder is slower, so the extra wait would be larger there.
Owner decision: make `idleDecoderMs: 5000` the default, after the same session on a phone with both arms interleaved (nothing here runs on a phone).
