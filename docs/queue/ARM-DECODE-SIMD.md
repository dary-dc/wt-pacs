state: done
started: 2026-12-25 13:41 UTC
heartbeat: 2026-12-25 14:15 UTC
by: KuCAavJi
outputs: claude/arm-decode-simd, 9e9f221c0, PR 879

## Resume

2026-12-25 14:05 UTC: Result pushed 525e58547 (evidence Results, P-ARM lines, native line doc); scratch merge onto release-v0 851d5130c clean, line docs in size. The push re-ran arm-decode (rows path): reading it as a dated rerun. Then ledger.py done.
2026-12-25 14:03 UTC: Run 51795715302 at a0162c351 green on both runners, 7536/7536 exact each, broken kernel 0/157; rows copied to lab/arm-decode/raw/ (local). Next: Results in docs/decode/evidence/arm-native-simd.md, P-ARM line in docs/decode/README.md, codecs row 7, native line doc; push; PR 879 open (draft).
2026-12-25 13:55 UTC: Protocol pushed 936db2cb7 (docs/decode/evidence/arm-native-simd.md), workflow pushed a0162c351. Next: read the arm-decode workflow run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/arm-decode-simd), copy artifacts rows-* into lab/arm-decode/raw/<runner>/, summary.py, write Results, open draft PR into claude/release-v0.
2026-12-25 13:44 UTC: Claimed 13:41. Upstream read: OpenJPH 0.33.0 and main 27f647d (2026-11-29) still have an empty OJPH_ARCH_ARM dispatch; OpenHTJ2K 7a370ab has NEON (another decoder). Next: SIMDe build of 0.31.0's *_wasm.cpp, bench in lab/arm-decode, workflow on branch claude/arm-decode-simd (local, not pushed yet).
2026-12-25 13:41 UTC: claimed. Next: the brief.

## Result

Done. Upstream: OpenJPH 0.33.0 and main 27f647d still have no Arm kernels; OpenHTJ2K keeps NEON (another decoder, named, not run). Built: OpenJPH 0.31.0 as the app trials build it (a, A/A pair), the same with its unchanged *_wasm.cpp kernels over SIMDe 0.8.4 (b), the product's WebAssembly in Node (c); protocol pushed 936db2cb7 before the first counted run.
Measured (run 51795715302 at a0162c351; rerun 51796829270 agrees; 7536/7536 exact on each runner, a broken kernel 0/157):
- Neoverse-N2 (ubuntu-24.04-arm): a ÷ b 0.79 / 1.02 / 1.03 (MR, ultrasound, tomosynthesis): no gain; c ÷ a 1.79 / 1.43 / 1.38: native today is faster than the WebAssembly.
- Apple M1 (macos-15): a ÷ b 1.17 / 1.24 / 1.37 (MR not distinguished from A/A); c ÷ a 1.09 / 1.03 / 0.91.
- P-ARM's a ÷ b 1.3–2.0 refuted on 5 of 6 cells; c ÷ b 1.1–1.5 held on all.
Verdict: "slower exact decoding" is overstated as a cost of the no-web-page routes; the port is an optional gain of up to 1.37 on Apple's cores, none on N2. If taken: on OpenJPH 0.33.0 (its WebAssembly block decoder fixes a U-VLC mask 0.31.0 lacks), through decoders.sh's arm64-v8a and iphoneos builds, named not made.
Scope: two cloud runners, three sets, one thread; not a phone; c is V8 in Node, not Safari or Chrome, and times copy-out and range too.
Same-day action: the app pages' cost line (docs/app, not on claude/release-v0) changes with APP-ORDER-AGAIN, which waits on this row.
Gate: stopped in the session at a missing prerequisite (wasm-pack); comment budget, line-doc size and links pass alone; CI's gate did not run. A third CI run (README edit) was cancelled.
Owner: whether to carry the SIMDe kernels into the iOS build for the up-to-1.37 gain, or leave decoding as built today.
