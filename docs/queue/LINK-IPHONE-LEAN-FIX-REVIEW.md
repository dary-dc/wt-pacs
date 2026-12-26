state: done
started: 2026-12-26 00:54 UTC
heartbeat: 2026-12-26 01:00 UTC
by: PZJobgDh
outputs: claude/link-iphone-lean, a4e1ae843, PR 923 (reviewed, not merged)

## Plan

Decided: whether LINK-IPHONE-LEAN-FIX's two commits on `claude/link-iphone-lean` (PR 923) close its brief, blind (§Reviews).
1. Diff 94f870759 and a4e1ae843 against their parent; nothing outside the brief changed (only `product_test.sh`, `build.sh`'s comment, the evidence page, `docs/lines/app.md`).
2. (2) `product_test.sh`: rerun it on the tip (needs `build.sh --product`; if the WASM client cannot build here, say so); redo the mutants (old two-bundle list; no `app-session.js`); check `head.js`'s line that makes `app` the product's.
3. (1) the correction: read §Results 3, P8, the verdict, §What it changes, §For the owner and the line doc against `viewer-scroll-hold.md` (run 51860602448); every figure quoted traced to that page; nothing of §Results 3 given as the viewer's hold; §Results 1 and 2b's "held" arms read for a `MessageChannel`.
4. Read CI's gate on the tip (PR 923 checks); if none ran, say so.
5. Simpler form looked for. End "ready to merge: branch, commit" (not merged, per the row) or append fix rows.

## Resume

2026-12-26 00:55 UTC: Read both commits: product_test.sh passes on a4e1ae843, mutants fail (old list, no app-session.js, an extra bundle); figures traced to viewer-scroll-hold.md; no CI gate on PR 923 (base app-docs-gather), only the lab workflow on 94f870759. Running: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LINK-IPHONE-LEAN-FIX-REVIEW/gate.log on a4e1ae843 detached; next: findings, result, done (not merged).
2026-12-26 00:54 UTC: claimed. Next: the brief.

## Result

Done, blind (§Reviews): PR 923's fix (`claude/link-iphone-lean`, 94f870759, a4e1ae843) closes its brief; no blocker. **Ready to merge: `claude/link-iphone-lean`, a4e1ae843** (into `claude/app-docs-gather`; not merged, per the row).
(2) `product_test.sh` rerun on a4e1ae843: ok. Mutants redone, each fails: the old two-bundle list; `build.sh` without `app-session.js`; an extra bundle in `--product`; the parent's test on the tip fails as CI's did on PR 928. `client/viewer/head.js:28` `app: [".../dist/app-session.js"]` makes the app's client the product's; claim, check and `build.sh`'s comment changed together (its non-product echo line too, which had omitted a bundle it already built: harmless).
(1) Every figure in the correction traced to `viewer-scroll-hold.md` on `claude/viewer-scroll-hold-fix` (run 51860602448): 0.02–0.67, 0.98–1.00, 0.88–0.96, 2.4 %, 0–3 holds over 50 ms, 135 ms, 0.4–3.9 ms. No number of §Results 3 is given as the viewer's hold; P8, the verdict, §What it changes, §For the owner and `docs/lines/app.md` corrected in place, dated. §Results 1's held load read in `channels/page.js` and `wt.js`: a `setTimeout` busy loop, no `MessageChannel`, as the page says. Nothing outside the brief changed; no queue name in `docs/`; comment budget ok; line docs within 12 288 bytes; the target is an ancestor (fast-forward).
m1 (wording, for the gathering row): §For the owner says a frame is delayed "about a millisecond on average"; the measured mean wait is 0.4–3.9 ms, and that a frame's hop waits as a task does is theory there. "0.4 to 4 ms, if a frame waits as a task does" would be exact.
Simpler form: none found; the table kept as run, relabelled, is the in-place correction the rule asks.
CI: no gate ran on a4e1ae843 (PR 923's base is `claude/app-docs-gather`, not the release); only the lab workflow `link-iphone-lean` runs on 94f870759. Here: `scripts/gate.sh` stops at its prerequisites (the WASM client's `pkg/` absent, wasm-pack not installed by rule; `gate-full.log`); `--parts lab,native` OK in 204 s, five skips named (`gate.log`). The gate's product part is still owed where the WASM tool exists.
Fixtures: the cited runs' (three iOS 26 simulators, one Mac runner, scripted scroll); nothing new measured.
For the owner: the fix is right. The iPhone page no longer blames our viewer for a slowness that was the meter's, and every new number matches the run that found it; the build test now expects the app's link file the product ships, and fails if it goes missing. One sentence for you rounds a 0.4–4 ms delay down to "about a millisecond". The product half of the gate has not run on this commit anywhere yet.
