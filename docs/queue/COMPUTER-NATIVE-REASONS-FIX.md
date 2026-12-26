state: done
started: 2026-12-26 08:44 UTC
heartbeat: 2026-12-26 08:46 UTC
by: s196P6M9
outputs: claude/computer-native-reasons, 440bf7c44, PR 926

## Resume

2026-12-26 08:46 UTC: 440bf7c44 on claude/computer-native-reasons: B1 fixed (scope, three columns, condition), m1-m5 done; next: line-doc size step on a scratch merge into claude/app-docs-gather, then done
2026-12-26 08:44 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: B1 of COMPUTER-NATIVE-REASONS-REVIEW closed on `claude/computer-native-reasons` 440bf7c44 (PR 926, into `claude/app-docs-gather`); reading only, nothing run.
`docs/app/evidence/computer-native-reasons.md`: the answer, table row 1, §1's verdict, the Verdict and the owner's summary are scoped to the phones keeping the page; §1's table now has the three phone forms of `docs/app/decision.md` §4 as columns (page kept, decoders native, no page), with `client/native` 3 480 and the trials' cores (590, 480, 597) counted, recounted at `aa62b4f8d` (read); the page's ~20 500 is the findings' count, other filters move it by a few hundred.
The condition stated: the browser on computers is free only while the phones keep the page; with native screens or a native decoder and painter it is a second viewer of about 20 000 lines, and reason 1 then argues for one form everywhere. Added to "what would reopen it".
Minors m1 (`common` 955), m2 (P-ARM is against SSSE3, no AVX2 arm), m3 (Flexible Vectors, a 2020 post), m4 (no OPFS on WebKitGTK 2.52.6, §4.2 and §6), m5 (Tauri's licence is from its GitHub repository, unopened) done.
Line doc `docs/lines/app.md` updated; line-doc size step passes on a scratch merge into `claude/app-docs-gather`. Gate: `--quick --no-browser` stops at its prerequisites in this container (the WASM client `pkg/` is not built); nothing built to get past it; CI did not run.
For the owner: the page now says plainly that "keep the browser on computers" is only free if the phone app keeps our web page. If the phones get native screens, the browser on computers becomes a second viewer to maintain, and the same argument then points to one form everywhere. Next: COMPUTER-NATIVE-REASONS-FIX-REVIEW.
