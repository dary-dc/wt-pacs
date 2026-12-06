state: done
started: 2026-12-06 15:37 UTC
heartbeat: 2026-12-06 16:36 UTC
by: wYoAuSn2
outputs: claude/outage-withheld e9bf6edbe (from claude/release-2026-12-07 972b5fe3b: 669f65216 theory, c4737b49c fix + tests + mutants + docs, raw rows, the line doc, e9bf6edbe results); docs/client/evidence/a-frame-lost-in-an-outage.md and raw/; nothing merged, no PR (the brief names none)
## Resume
Done 2026-12-06 16:36 UTC. Nothing to resume. OUTAGE-WITHHELD-FIX-REVIEW is due (its brief: the shape against B, the test and a mutant, cell O rerun 60 s, the throttle).
## Result
1. **Shape A built** (theory first, 669f65216): a view frame lost with the connection is wanted again 1 s after each loss while the
   want names it, never withheld; one timer for every lost frame. B (#lostOnce cleared on resumed) rejected on reading: resumed is
   never posted after the give-up and withheld is never cleared, so B needs three more pieces and is A with more state.
2. **Removes** #lostOnce, #askAgain, the once-more rule and the parent's burst of 1 600 refusals in 4 s; **adds** #rewant. A slice lost
   in an outage now waits as not here (a cine waits on it rather than skipping a blank).
3. **Measured** (loopback, one run each outage, parent and fix alternated by run, not ABBA): O-60 and O-300 withhold 40 of 50 on the
   parent, 0 on the fix (back 8.4 s and 18.9 s after the link returned, fills completed); O-10 equal (2.0 s); H1 x3 equal (back 4.75-4.77 s).
4. **Chromium's throttle** (source quoted: every failed handshake pending 5 min, each dial delayed 10 ms x 2^(P-1) x [0.5,1.5), 60 s cap)
   spaces the retries: waves 5.2, 5.3, 5.8, 6.0, 8.1 s apart against derived 5.2, 5.3, 5.6, 6.3, 7.6 s; 13 failed dials in a 300 s outage.
5. Tests: three in controller.test.mjs, the first fails on the parent; 6 mutants, 5 killed, 1 equivalent replaced by a killed one.
   Gate --quick green on the branch (57 steps; 10 skips by name: ingest build, native, nginx, fetched stacks, Firefox, decoders' rebuild).
6. Docs corrected in place: design.md §Decided (marked under review), ARCHITECTURE.md's failure diagram, store/downloader comments.

**Fixtures and limits**: one 4-core cloud container, Chrome for Testing 158.0.8127.88 headless, loopback relay 8 Mbit/s, drop-mode
outages (dials end at 4.0 s); synthetic g1024, 50 frames 16-bit, 82 006 814 B, opened exact (no AV1 view). Not a phone, a real link,
dbts_b1, a dial that fails at once, or O-press, I, L, S. One run per outage length per variant.

**For the owner, in plain words.** When the network dropped for a minute or more while a series loaded, the viewer used to give
up on every slice still on its way and leave those slices blank until you reloaded the page. It asked once more, but that one try
failed within four seconds because the network was still down. Now a slice lost that way is simply still owed: the viewer asks
for it again a second after each failure, for as long as you are near it, as it already did for a lossless request. I tested it in
the cloud with the network cut for 10, 60 and 300 seconds. The old code left 40 of 50 slices blank after 60 and 300 seconds. The new
code left none blank and finished loading 8 and 19 seconds after the network came back. A worry was that retrying keeps hammering
the connection. Chrome itself prevents that: it delays each new attempt more after every failure, up to a minute. In five minutes
there were 13 attempts, as Chrome's source code predicts. One change you may notice: during an outage, playback stops at a slice
that has not arrived and waits for it, instead of skipping over a blank slice. Limits: a cloud browser and a made-up series, one
run per outage length, no phone yet; on a phone with no signal the attempts fail at once, so they start closer together.
