state: done
started: 2026-12-24 16:05 UTC
heartbeat: 2026-12-24 16:06 UTC
by: WmqvyTii
outputs: claude/memory-budget-from-device acc6f2a7b, PR 820

## Resume

2026-12-24 16:06 UTC: acc6f2a7b pushed: B1 a-c and m1-m4 on the page, design Open 6, line doc. Next: scratch merge onto release-v0, line-doc size, done.
2026-12-24 16:05 UTC: claimed. Next: the brief.

## Result

B1 closed on `claude/memory-budget-from-device` acc6f2a7b (PR 820 updated; not merged), docs only, no code (the native path is paused).
(a) §2 gains the AV1 decoders' second copy (`decode.rs` `payload`, N × 4P while all decode, 156 MiB at the defaults on `dbts_b_max-q8-g1`); §3's `U` carries it as `d·N·4P`, `d` = `copies()` (1, 2 on AV1).
(b) The floor recomputed from §2's terms: 15 + 52 + 26 + 73 + 208 = 374 MiB plus three coded frames and `base`; 426 MiB on AV1 (was "about 340").
(c) Coded frames K + N (7 at the defaults), in the table, `U` and the floor (2c).
Moved with them: totals some 410 MiB (exact, a sixth held by the store) and some 570 MiB (AV1, a ninth); rule 5's shed (four frames' worth on AV1); "What it removes" names the copy (offset mapped straight into `narrow`, as HTJ2K does); the owner's plain words. §7 holds no number and is unchanged.
Minors taken, a line each: m1 cache optional (default none: a frame let go costs a fetch); m2 freed as cache writes end; m3 iOS's share set apart, an arm in §5; m4 `docs/native/design.md` Open 6 lists the three options.
Checked: every number recomputed from the code at the tip (P 13.63 M, s 26 MiB, 4P 52 MiB, painter 73 MiB); scratch merge onto `claude/release-v0` clean, `docs/lines/native.md` 11 649 bytes; check_links 3 unresolved, as base. Gate not run (docs only).
Fixtures and limits: a design, nothing run; numbers by arithmetic on dbts_b_max's shape; coded-frame sizes left symbolic.
For the owner: the page now counts everything the app holds while decoding the compressed series — about 150 MB more than before — and says the build should drop that needless copy. The rule itself is unchanged; its review is next.
