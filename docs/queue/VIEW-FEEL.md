state: done
started: 2026-12-03 14:15 UTC
heartbeat: 2026-12-03 15:50 UTC
by: QNhSnCQm
outputs: claude/view-feel 5ad2150c0 (from claude/device-round-mobile + claude/eval-release c5b811b9b): lab/devices feel round and cloud driver, docs/phone-rows/view-feel.md §1-5, rows docs/phone-rows/raw/view-feel/; no PR (none asked); review row VIEW-FEEL-REVIEW appended
## Resume
Done. Owed by others: the owner's phone run (`lab/devices/feel/series.sh`, then `lab/devices/release_round.sh feel`, then `read`);
VIEW-FEEL-REVIEW.
## Result
1. Phone command pushed first: `release_round.sh feel`, the three views x 12 rounds, 25 min cap, over Wi-Fi; dry run green
   (fake adb, headless Chromium 158: 3 rounds, 9 opens, none failed). Tests for the new parts, 6 mutants each killed.
2. Found and fixed: the page hook read the first picture as frame 0's latest paint (a step back to 0, or the J cell's
   Lossless press, moved it); round-3-mobile.md corrected in place.
3. Cloud, measured: 112 opens, 8 interleaved rounds x 7 arms (3 views, each under ?window=v0, g8 A/A) on an unshaped link
   and an LTE relay; none failed; the A/A decided nothing.
4. q24 (Q 24 G 16): longest scroll wait x0.31, slices passed x0.42-0.54, whole series x0.12-0.15, fast scroll back x0.30-0.63;
   but a jump into an undecoded group x1.72 and the window fill x1.41 (unshaped). g1: jumps x0.38-0.53, scroll back median
   wait x2.5-3.0 (decided higher on LTE). g8 best on no decided measure. First pictures: no decision.
5. ?window=v0: no reader's measure moves; whole series sooner unshaped (x0.09-0.39).
6. Saturation: this container decodes a dbts_b1 view frame in ~294 ms, twice the phone's 133-135 ms; every scroll step of
   every arm waited over 100 ms; the 135 ms floor was moot (the lever verified at 600 ms). No phone claim.
7. Q 24's cost: 45.2 dB against 51.9-52.1 dB at Q 8 (dbts_b1, PSNR, derived, snr-preview.md §3b); Q 8 is dbts_b1's noise-rule
   rung, so Q 24 is past it; its SSIM is not in the repository.
8. Gate: not run whole (the WASM client needs wasm-pack, absent here); comment budget, the kit's tests and check_links pass.
9. Fixtures and limits: dbts_b1 alone; one 4-core container, SwiftShader, software decode; a userspace relay, no radio;
   no phone. No default moves. Owner decisions: which view to open first (the phone run informs it).

For the owner: three versions of the large DBT volume were compared the way a reader uses it: open, jump, read through, flick
back. The coarse one (Q 24 in groups of 16, a sixty-sixth of the full data) feels fastest when reading and scrolling back, and the
whole volume is on the device in about a second against five to eight, but jumping into the middle of an undecoded group is
slower, and it costs about 7 dB of fidelity against today's view. The every-frame-alone version jumps fastest and scrolls back
slowest. Today's view wins nothing that was decided. This cloud machine decodes twice as slowly as your phone, so these are
pointers, not the answer: the one command in docs/phone-rows/view-feel.md §2 times the three on your phone over Wi-Fi in 25 minutes.
