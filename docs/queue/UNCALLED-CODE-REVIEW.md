state: done
started: 2026-12-25 16:18 UTC
heartbeat: 2026-12-25 16:23 UTC
by: pMwtfE93
outputs: claude/uncalled-code, 1fd30a51b, PR 894 (reviewed, ready to merge)

## Plan
Decided: blind review of PR 894 (`claude/uncalled-code` at `1fd30a51b`) against UNCALLED-CODE's brief and plan, §Reviews.
1. Each removal (valueAt x3, the two `Default` impls, the second painter, `format.rs`'s check) re-run by `git grep` for a caller on the branch.
2. Read the diff for anything outside the brief (reference.js/web-files.sh, check.html, docs) and for a simpler form.
3. Mutants redone on the changed tests (view fatal-error, tuning default, header read).
4. Gate's runnable steps and the viewer's page check; what cannot run here named; CI on PR 894 read.
5. Merge in a scratch tree onto `claude/release-v0`, line-doc size step. End "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-25 16:19 UTC: 16:30 UTC: plan pushed; callers re-grepped on 1fd30a51b (none for valueAt, both Default impls test-only, painter only lab/ and check.html); next: node/cargo tests, mutants, gate --brief, CI of PR 894
2026-12-25 16:18 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: `claude/uncalled-code`, `1fd30a51b` (PR 894, draft into `claude/release-v0`).
Callers re-grepped on `1fd30a51b`: `valueAt` in no .js/.mjs/.ts/.html/.rs/.sh file (docs only, as history); `TransportTuning::default` and `AdmissionLimits::default` only inside `mod tests` and `server/src/transport/tuning.rs`'s tests, `cargo check --lib --bins` clean without them; `painter.js`/`painter-worker.js` loaded only by `client/paint/check.html` and `lab/paint-reuse`, and the prod image hides `/lab/painter/painter.js`. No helper is left orphaned (`samplesOf` keeps `lab/viewer/check-view.js`, `rescale` keeps `voi.js`'s own use).
Mutants redone, each killed (`mutants.txt`): the view's dead-worker reject removed; the header's two fields swapped; the header read's context dropped; the tuning default's offload flipped; `reference.js` put back in the viewer's graph.
Ran here (`steps.log`): series-bundle 14/14, series-server all suites green, comment budget, web-files test, controller 82/82, view 18/18, view worker, list, voi, paint worker, paint check `--zoom1` through the moved painter. Doc links: the same 3 unresolved as at base, none from this PR.
Not run: `scripts/gate.sh` stops at its prerequisites (no transport WASM: no wasm-pack nor wasm32 target, nothing installed), so the viewer's page check, the contract and the decoder-vendor steps did not run here. CI did not run: `gate.yml` has no pull_request trigger for `claude/release-v0` and no check ran on `1fd30a51b`.
Scratch merge onto `claude/release-v0` (`851d5130c`, unmoved): clean; line docs within 12 288 bytes (`client.md` 12 277); comment budget ok.
Minor (m1): `docs/lines/client.md` is 11 bytes under its limit, so the next entry must trim. Nothing outside the brief beyond follow-ons of the removals (the `reference.js` comment and the list test's filter, two doc comments cut for the budget). Simpler form looked for: none found; the typed header read is simpler than the check it replaces.
Fixtures and limits: Linux container, headless Chromium with SwiftShader; no phone, no lab host; nothing timed.
For the owner: the cleanup holds up. Nothing in the product calls what was removed. The tests that changed catch the breakages they are meant to catch, and the branch merges cleanly onto the release. The one gap is the viewer's full page check, which needs a build this container cannot make. CI does not run on PRs into the release either, so that check should be run once before or at the merge.
