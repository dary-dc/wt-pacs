state: done
started: 2026-12-03 17:46 UTC
heartbeat: 2026-12-03 18:35 UTC
by: wz3L7TVV
outputs: claude/frame-ring 1d2fe065c: docs/client/evidence/frame-slots.md §7 (7.1 to 7.4) and §8, §5 corrected in place; lab/viewer/frame-slots-why.mjs
(the rig: Chromium memory dumps by allocator; a phone over CDP), frame-slots-why-summary.py, frame-slots-why-staging.patch and -log.patch (lab only),
rows lab/viewer/rows/frame-slots-why{,-fill,-decodes,-stages}.jsonl; docs/lines/client.md. No PR (none asked), nothing merged, no product code changed.
## Resume
Done. Not run: scripts/gate.sh (lab and docs only; this container lacks the transport WASM pkg the gate's prerequisites ask for);
scripts/comment_budget.sh on the rig and summary: ok. Next: the phone cell (frame-slots.md §7.4, its commands), on the owner's machine.
FRAME-RING-FIX is not due: this row does not say the slots are worth taking up now (see Result).
## Result
**The cause: WebCodecs' copy buffer, not the slots** (*measured*, 36 cine loads, 9 arms x 4 rounds, Chromium dumps by allocator).
(1) What grows in both arms is the `array_buffer` partition: av1-webcodecs.js readFrame allocates 24.4 MiB a decode (1.5 x the frame).
Reuse it (lab patch) or take dav1d's route and the slots' growth falls from 168 to 26-32 MiB; cache off moves nothing; media +50 bounded;
v8 flat. About 97 MiB of the slots' old "growth" was their six spare slots first written in the cine (*derived*); they cost that at rest.
(2) November's decoder was HTJ2K in WASM, which allocates nothing per frame but the frame: on dbts_b1's exact HTJ2K series and on dav1d
the slots' peak is the lower (636 vs 661, 584 vs 696 MiB), M5's ordering back. Frame size, OPFS writes of decoded frames and a view holding
nothing were not varied. (3) The fill: 1.28 x transfer over 12 rounds, slower in every one (prediction of spread failed; A/A 0.98);
zero slot waits; WebCodecs' decode and copy unchanged; the write into the slot (`place`) takes 520-660 ms on each decoder's third
decode, slots only. V8 traces show place recompiled more (40 vs 25): a lead, not established.
When a ceiling pays: WASM routes, or WebCodecs once its copy is bounded, and a phone whose collector is late; the phone cell is designed,
pre-registered, its commands in §7.4, not run. Fixtures and limits: dbts_b1 (50 x 2560x3328, 10-bit; view Q8 G1, window 15; its exact
HTJ2K series), one 4-core 15 GiB container, headless Chromium, SwiftShader, software decode, loopback; no phone, Firefox or WebKit.
**In plain words.** The slots did what they promised: decoded pictures stopped piling up. But on the browser's own video decoder each
decode first copies its picture into a throwaway buffer one and a half times its size, and that rubbish, the bigger part, is the same
with or without slots. Remove that copy, or use the other decoders, and the slots win as they did in November. Their slower open is not
running out of slots; it is the step writing each picture into its slot, slow on a few decodes, likely the JavaScript engine recompiling it.
Owner decisions: none now. The slots are not worth taking up until the copy is bounded and a phone shows a late collector (the phone cell).
