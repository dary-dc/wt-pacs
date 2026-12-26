state: done
started: 2026-12-26 06:00 UTC
heartbeat: 2026-12-26 06:04 UTC
by: z9HQMVxq
outputs: claude/work-ledger, 6bb621cb6, findings for PR 940 at 496798dc1

## Resume

2026-12-26 06:01 UTC: claimed; reviewing cd1853763..496798dc1 (the fix's commits; 62bde4e4b and 483587898 are RING-FEWER-NOTICES-FIX's). Next: recompute losses rows at 496798dc1, sums from rows, tests+mutants, doc diff scope
2026-12-26 06:00 UTC: claimed. Next: the brief.

## Result

Done: blind review of ASKED-FRAME-STEPS-FIX on `claude/ring-fewer-notices`, commits cd1853763..496798dc1 (PR 940, draft into `claude/app-docs-gather`); findings in `docs/queue/ASKED-FRAME-STEPS-FIX-REVIEW/findings.md` at 6bb621cb6. No blocker.
Recomputed (derived, no run): `losses.py` at 496798dc1 regenerates every committed losses file and verdict of all five runs byte for byte; every corrected "sent for each byte needed" on `asked-frame-steps.md`, `ring-fewer-notices.md` §Rerun 2 and `docs/native/design.md` matches the asks' sums from those rows (S2 refuted at 1.16–1.21; the bound 1.51→1.20, 1.47→1.17; 13–21 % against 35–51 %).
B2: the old parser gives the findings' 21/58/41/36/11 disagreements; the new one agrees with the carrier's in-window count in all 2 520 carrier asks, including a visit's first asks where the moved drops land; per-arm sums move by at most 53. A read straddling a post is the later ask's (test); 4 mutants redone, all caught.
Nothing outside the findings moved: no wait, step, visit or verdict other than S2 changed.
Minors: committed runs' device reads are timed up to ~70 ms late (harmless here, carrier agrees); the line doc carries figures; the RUST-CLIENT-DRAIN brief still quotes medians (coordinator's).
Fixtures: one Android emulator (WebView 162, `rmem_max` 256 KiB), two CI runners, loopback; no phone, no Wi-Fi.
Gate: stops at the missing WASM build here; CI did not run on 496798dc1. Not merged (the tip's later commits belong to RING-FEWER-NOTICES-FIX).
ready to merge: claude/ring-fewer-notices, 496798dc1
In plain words: the corrected "extra sent" figures are right, and the fixed reading of the phone's dropped packets now matches the app's own count every time; nothing else in the conclusions moved.
