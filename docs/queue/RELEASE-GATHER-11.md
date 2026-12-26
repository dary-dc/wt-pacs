state: started
started: 2026-12-26 07:05 UTC
heartbeat: 2026-12-26 07:13 UTC
by: 2AS4SQ9s
outputs: claude/release-gather-11, 26597eb66, draft PR 972

## Plan
Decides: one merge at one yes for the batch. Each PR at the commit its last review named ready to merge (all equal their PR heads):
905 bbb16a357 (SIMPLIFY-BUILD-AND-DEPLOY-REVIEW), 911 849cca0fb (DECODER-THREADS-OUT-FIX-2-REVIEW), 915 b3362d04d (INITIAL-WINDOW-WORDS-UNDER-BBR-REVIEW),
903 24f4441d7 (PAGE-FAILURES-SHOWN-FIX-2-REVIEW), 844 273c00677 (KEPT-RELAY-AT-LAUNCH-REVIEW), 913 a81df4d24, 914 0863c6284 (PHONE-CHROME-BY-PACKAGE[-FIX]-REVIEW),
902 1c6651116 (ADOPTED-GAIN-OR-TRADE-REVIEW), 918 30180ecd3 (ADMISSION-PER-ADDRESS-WHEN-CROWDED-FIX-REVIEW), 919 3c7ab972d (JUMPS-THAT-WAIT-FIX-REVIEW), 946 4ced36228 (SERVER-TEST-PORT-PAIR-REVIEW).
Left out: 916 (FINGER-SCROLL-CELL-FIX-REVIEW not run), 917 (KEEP-ALIVE-IDLE-CELL-FIX-REVIEW not run), 924 (FALLBACK-SWITCH-WITHOUT-TYPE-FIX not run; its review has a blocker).
Steps: (1) claude/release-gather-11 from claude/release-v0 2c2fc1849; merge each --no-ff in the brief's order, conflicts as the union each side meant, line docs within size.
(2) Check no default congestion controller changes, no list on the wire, none of 935/936/939/941/950 in the tree. (3) scripts/gate.sh --brief locally; draft PR into claude/release-v0; read CI's gate on it by its number.
(4) PR body: first lines what a reader sees change. Checked by: gate green; each part equals its reviewed commit but the conflicts named.

## Resume

2026-12-26 07:13 UTC: 08:05 UTC: draft PR 972 at 26597eb66; local gate stops at the WASM prerequisite (no toolchain here), server cargo test green. Next: read CI run 51913797410 on PR 972, then line doc done, ledger.py done.
2026-12-26 07:11 UTC: 07:50 UTC: all 11 merged on claude/release-gather-11 26597eb66 (pushed); out 916, 917, 924. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/RELEASE-GATHER-11/gate.log, then gh pr create --draft into claude/release-v0, read CI.
2026-12-26 07:05 UTC: claimed. Next: the brief.

## Result
