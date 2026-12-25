state: done
started: 2026-12-25 03:15 UTC
heartbeat: 2026-12-25 03:18 UTC
by: xEtriM8X
outputs: claude/native-c0-fill-moves 1e2acf5dc, PR 860; ledger fbf4f3ee9

## Resume

2026-12-25 03:17 UTC: Step 2 pushed: ledger fbf4f3ee9 (sitting 3 back to 72 cycles, no --fill-arms, return line). Next: gate --quick, PR 860 body note, done.
2026-12-25 03:17 UTC: Step 1 pushed: claude/native-c0-fill-moves 1e2acf5dc (B1 page, m1, m4, migration-arms-emulated, NM §5.3, line doc). Next: step 2, Sitting 3 back to 72 cycles in docs/queue/PHONE-SHORT-SITTING/page.md in /tmp/wt-ledger.
2026-12-25 03:15 UTC: claimed. Next: the brief.

## Result

B1 closed in place, nothing built or run. `claude/native-c0-fill-moves` 1e2acf5dc (PR 860, updated): `c0-fill-moves.md`'s "the build N runs"
corrected at the rule and the verdict (*was* …): N's sitting 3 serves B5 (`0e3174c89`, whose `patch_crate.sh` lacks
`bbr-min-rtt-from-start`; `ad291e2c1` is on neither `main` nor `claude/release-v0`, checked with `git merge-base --is-ancestor`),
so by the pre-registered rule N keeps no C0 fill round until its server carries the patch. The same line in
`migration-arms-emulated.md` (twice) and `native-migration.md` §5.3; m1 (35 of 40, *was* 37) and m4 (the plain words: the fix is
on no release branch yet) in the same commit; `phone.py --fill-arms` stays (tested). Ledger fbf4f3ee9: Sitting 3 back to
72 cycles, about 95 min, 1.6–2.4 GB, no `--fill-arms`, its correction line saying so (*was* 84 cycles …), and one line on when
C0 fill rounds return (an image at a commit carrying `ad291e2c1`, `phone.py` from a branch with `--fill-arms`). The run sheet
names no such image, so the revert, not a replacement. Checked by grep of each line; line docs within 12 288 bytes on the
scratch merge onto `claude/native-keep-alive-late-route`; comment budget ok. `scripts/gate.sh` cannot run here (no
`client/transport/wasm/pkg`, log in `docs/queue/NATIVE-C0-FILL-MOVES-FIX/gate.log`), and CI did not run (PR 860's base is not
`claude/release-v0`). NATIVE-C0-FILL-MOVES-FIX-REVIEW next.
In plain words: the emulation showed C0 survives a Wi-Fi drop during a download only on a server with the 12-23 congestion fix,
and the phone run's server image does not have it, so the phone run goes back to its smaller plan without C0's download rounds;
they come back when the server is rebuilt with that fix.
