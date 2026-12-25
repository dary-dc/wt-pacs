state: done
started: 2026-12-25 21:31 UTC
heartbeat: 2026-12-25 21:33 UTC
by: t5v1LTFY
outputs: claude/finger-scroll-cell-fix, 17e3376c7, PR 927

## Resume

2026-12-25 21:32 UTC: 2026-12-25 21:45 UTC: §6 fixed in 0bf2c39ee on claude/finger-scroll-cell-fix (B1, m1-m4), script rerun twice same table, rooms >= 8. Next: merge check onto release-v0, gate --quick, draft PR, done.
2026-12-25 21:31 UTC: claimed. Next: the brief.

## Result

Done, not merged: `docs/client/evidence/finger-scroll.md` §6 fixed on `claude/finger-scroll-cell-fix` `17e3376c7` (from `0831b5ab8`), draft PR 927 into `claude/release-v0`. Docs only; nothing run.
B1: every target at least 8 slices from either end; a series' three arms in one round share its six targets; a draw meeting a band with no target is redrawn whole, bands kept. Script regenerated from seed `20261225-finger`, room printed per stop. *Measured here (the script, not a phone):* run twice, the same 12 lines; 72 stops, least room 8, targets equal within series and round, 24 per band.
m1: the window paragraph names `dbts_b_max` (53 × 3328×4096, W = 9). m2: outcomes read in order, first that applies, else N; exhaustive (not K means 8 failed; F, C on 16, 4; S each series met; N otherwise); the rating picks only between 16 and 4. m3: `arms.json` holds px and ports (8771–8773 by letter); the session setting up the sitting starts the servers and does not open it. m4: trials split at the 3 s rest; a block whose count is not 8 is flagged.
Limits added in §6.6: no stop within 8 slices of an end is measured; the second and third arm of a series meet targets the hand has just met.
Checks: merged onto `claude/release-v0` in a scratch tree without conflict, every line doc within 12 288 bytes; `docs/lines/client.md` already points at §6 (unchanged). `scripts/gate.sh --quick --no-browser` stopped at prerequisites here (no WASM client build); CI on PR 927 is the check.
For the owner, plainly: the practice targets for the finger-scroll test used to sit right at the ends of a series, where the viewer stops you anyway, so a step size could look precise by luck of the draw. Now every target is in the open middle and all three step sizes get the same targets, so the comparison is fair. Nothing about the product changed.
