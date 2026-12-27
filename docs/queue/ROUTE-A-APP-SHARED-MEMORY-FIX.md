state: done
started: 2026-12-27 21:39 UTC
heartbeat: 2026-12-27 22:08 UTC
by: 84qwgB6n
outputs: claude/route-a-app-shared-memory, a11f87362, PR 1076

## Resume

2026-12-27 21:56 UTC: Waiting on run 52176005281 (in progress); evidence page's m2-m4 + gap line edited locally, unpushed edits small; gate --quick cannot run here (client/transport/wasm/pkg missing, wasm-pack absent: no install)
2026-12-27 21:46 UTC: page-kept-whole §1 corrected (pushed); PAGE-REDIALS-ON-A-FULL-MEMORY + review appended (ledger f542762c2). Waiting on run 52176005281; then rows to docs/app/evidence/app-links-in-the-whole-app/run-52176005281/, Results/verdict/plain words, docs/app/README.md:268 'alive under the page's rubbish', line doc, gate, PR 1076 body
2026-12-27 21:44 UTC: 106e17bc7 protocol amended (pushed before run); ce68539be the fixes; run 52176005281 in progress. Next: wait for it (gh api repos/dary-dc/wt-pacs/actions/runs/52176005281), download artifact, commit rows to run-52176005281/, correct Results/verdict/plain words, page-kept-whole §1, grep docs/app docs/native docs/client; append M1's fix row+review (page stall watch downloader.js watch() re-dials while the app's memory is full)
2026-12-27 21:42 UTC: Claimed 21:40; read the review's findings and code; next: Carrier type check, shell optString, rubbish folded, probe-session, carried.py port notes + journal no-arrays, register protocol amendment, push to start the run
2026-12-27 21:39 UTC: claimed. Next: the brief.

## Result

Done on `claude/route-a-app-shared-memory` at `a11f87362` (draft PR 1076 into `claude/app-docs-gather`, updated, not merged).
B2: `Carrier.onMessage` drops any message that is not text before reading it; the lab shell's dial reads `url` with `optString` (m5).
B1: the rubbish visit posts its eleven messages and buffer as `viewerApp` resolves; `probe-session` is a visit of its own; `carried.py` counts `port:` notes, and `journal`'s proof requires no array (m1, checked by mutation).
Protocol amendment pushed first (`106e17bc7`); rerun 52176005281 at `ce68539be` (API 36 emulator, WebView 133 and 162, `dbts_a1`; behaviour only): 14 of 14 proved, mutants 0 of 4; rubbish and probe-session 12 notes each, app alive in every visit, the port's fill 56 of 56 exact. Without the check the review's run 52169332201 saw the app die in both arms.
B3: `page-kept-whole.md` §1 and the evidence page's gap line corrected in place (a death, not a null ring); the rubbish rows, the verdict, the plain words and README's A row corrected to the rerun; greps of docs/app, docs/native, docs/client found nothing else.
M1 (*derived*): the page's stall watch (`downloader.js` `watch`, 3 s, doubled) re-dials; each new session gets up to its 15 MiB connection window, lost when it closes (held visit 1.756 again in the rerun). PAGE-REDIALS-ON-A-FULL-MEMORY and its review appended: does the product's page do this on a live link?
m2-m4 fixed in the wording (the allowlist visit was not isolated either; run 3's zero seconds 2 and 27; run 1's `wt` proof is the path tried).
Gate: `scripts/gate.sh --quick` stopped at its prerequisites here (no WASM build, nothing installed); CI's gate does not run on this base. The workflow built both APKs.
In plain words: a page could crash the app by sending one piece of binary data, and the old test of bad input never reached the app at all. The app now ignores such input and the test reaches it; on the emulator the app survived every case. Bytes sent twice during a stalled visit are explained, and whether real readers would hit that is queued.
