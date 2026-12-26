state: done
started: 2026-12-26 07:05 UTC
heartbeat: 2026-12-26 07:31 UTC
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

Done 2026-12-26: `claude/release-gather-11` `26597eb66`, draft PR 972 into `claude/release-v0` (from `2c2fc1849`), not merged.
Merged `--no-ff` in the brief's order, each at the commit its last review named ready to merge (each equal to its PR's head): 905 `bbb16a357`, 911 `849cca0fb`, 915 `b3362d04d`, 903 `24f4441d7`, 844 `273c00677`, 913 `a81df4d24`, 914 `0863c6284`, 902 `1c6651116`, 918 `30180ecd3`, 919 `3c7ab972d`, and 946 `4ced36228` (the coordinator's addition).
Left out: 916 (FINGER-SCROLL-CELL-FIX-REVIEW not run), 917 (KEEP-ALIVE-IDLE-CELL-FIX-REVIEW not run), 924 (its review's blocker; FALLBACK-SWITCH-WITHOUT-TYPE-FIX not run). None of 935, 936, 939, 941, 950 is in the tree; no default congestion controller changes (905 removes the lab's `cubic-classify` from the server); 839 stays reverted as in the release.
Conflicts (the brief foresaw one; there were more), each the union both sides meant, listed in PR 972's body. Code among them: imports and the closing test line in 903's merge (`viewer.js`, `screen.test.mjs`, `downloader.test.mjs`), the emitted events in 919's (`view.js`, `viewer.js`: `step` and `restored` both), `lab/viewer-shell/serve.sh`'s header. `docs/defaults.md`'s initial-window pointer moved to `tuning.rs:64–66` after 905. The release and transport line docs trimmed to fit 12 288 bytes.
Gate: CI run 51913797410 on `26597eb66` green (product, lab, native, parts, deploy, gate-passed). Here `scripts/gate.sh` stops at its WASM prerequisite (no toolchain in this container; log `docs/queue/RELEASE-GATHER-11/gate.log`); the server's `cargo test` passed here.
Next: RELEASE-GATHER-11-REVIEW (blind).
In plain words: eleven reviewed changes sit together on one branch, and CI's checks pass on it, so the release can take them all with one yes once the review agrees. A reader would notice three: the page explains failures more clearly, it decodes on one thread, and a busy server stops turning away many readers who share one network until it is half full. The rest are lab tools, tests and corrected pages. Three changes stay out because their fixes have not been reviewed yet.
Owner: nothing to decide before the review.
