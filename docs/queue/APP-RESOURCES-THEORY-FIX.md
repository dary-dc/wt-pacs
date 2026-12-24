state: done
started: 2026-12-24 22:15 UTC
heartbeat: 2026-12-24 22:20 UTC
by: mUQzWUwF
outputs: claude/app-resources-theory, 526796124, PR 832

## Resume

2026-12-24 22:20 UTC: page and line doc corrected, 526796124 pushed on claude/app-resources-theory (PR 832); next: scratch merge onto claude/app-options, line-doc size, then done
2026-12-24 22:18 UTC: M1 found: the run's demo-series artifact (run 51510052099, id 17737702882) dbts_a1.sbnd frames sum 67 812 443 B = 64.67 MiB, mean 1 210 936 B, 8 largest 9.64 MiB; next: edit the page (M1,B1,M3,M2,m1-m5), commit, push
2026-12-24 22:15 UTC: claimed; on claude/app-resources-theory 94bb98bb9; next M1: coded size from the run's served bundle
2026-12-24 22:15 UTC: claimed. Next: the brief.

## Result

Done: B1, M1-M3 and m1-m5 corrected in place in `docs/app/evidence/resources-by-route.md` (§Corrected 2026-12-24), `claude/app-resources-theory` 526796124 on PR 832; nothing built or run.
M1 (*read*): the `dbts_a1.sbnd` of run 51510052099's `demo-series` artifact indexes 56 frames, 67 812 443 B = 64.67 MiB (as `snr-preview.md` §3; `switch-designs.md`'s 34 MB is not this series). Cache ≤ 64.7 MiB, ring ~9.2 (≤ 9.6), C's ~17.0, transient not known by part ≥ ~57 (the ring now taken out too).
B1 (*derived*): R1 2.78-5.56 × outside the frames, refuted and ruling the page out past its ends (a stated choice); 2.44 × with frames, under A3's 2.5 ×, which trips only at 5.76 ×.
M3 (*derived*, *theory* inputs): R3 1.48-2.33 ×, from Arm's added native decode and the QUIC moved into K. Found on the way: §4's QUIC row had its direction wrong (K ÷ C rises); corrected and named in the commit.
Fixtures: one series, one emulator run (unreviewed), server QUIC costs as an order only; no phone number.
Gate: docs only; the line-doc size step run on a scratch merge onto `claude/app-options` (clean, within size); the rest of the gate not run.
`switch-designs.md`'s 34 MB for `dbts_a1` stays wrong outside this page (outside this row's scope): the owner's or a later row's to correct.
For the owner, in plain words: the page now uses the series' real size on the wire (68 MB, twice what it had), so the memory waiting for the cache is larger and the unexplained part smaller. The lines at which a phone would rule the page out are now what the page's own arithmetic gives, with no gap between "as predicted" and "refuted". Its review is next.
