state: done
started: 2026-12-17 00:34 UTC
heartbeat: 2026-12-17 00:37 UTC
by: zezu592P
outputs: claude/release-summary c1ed5df17, draft PR 562; docs/queue/RELEASE-SUMMARY/pr-509-body.md

## Plan

*Decided by the brief:* `docs/lines/release.md` §V0 and PR 509's body made true of `claude/release-v0`'s tip
(`b5c093c3f`), the body's text in this file. *Options, simplest first:* (1) rewrite §V0 in place from the tip's
own documents (each claim traced to the file and commit that carries it), and draft the body from the rewritten
§V0; (2) regenerate from the merge log alone, ruled out: merge subjects are not sources and miss what was dropped.
*Rules out:* any host fact, any private name; new measurement (only what `docs/` already holds, labelled).
*Check:* every number traced to its source on the tip; every pointer resolves (the link check); `git diff
origin/main..tip --stat` matches "what the branch carries"; the gate on the branch; CI read after the push.

## PR 509 body

The text, byte for byte, is `docs/queue/RELEASE-SUMMARY/pr-509-body.md` beside this file (its own `##` headings would
split this file's sections). RELEASE-SUMMARY-REVIEW writes it to PR 509 with no blocker, e.g.
`gh api -X PATCH repos/dary-dc/wt-pacs/pulls/509 -F body=@docs/queue/RELEASE-SUMMARY/pr-509-body.md`.

## Resume

2026-12-17 00:37 UTC: 01:10 draft PR 562 (claude/release-summary c1ed5df17 into claude/release-v0); PR 509 body in docs/queue/RELEASE-SUMMARY/pr-509-body.md; next: done
2026-12-17 00:36 UTC: 01:00 §V0 rewritten, claude/release-summary c1ed5df17 pushed; next: PR 509 body draft into this file, draft PR into claude/release-v0
2026-12-17 00:34 UTC: 00:45 plan pushed; branch claude/release-summary from b5c093c3f (local); gathering facts for §V0 and PR 509 body
2026-12-17 00:34 UTC: claimed. Next: the brief.

## Result

Done. `claude/release-summary` `c1ed5df17` (one commit from `claude/release-v0` `b5c093c3f`), draft PR 562 into `claude/release-v0`; not merged (RELEASE-SUMMARY-REVIEW's).
* `docs/lines/release.md` §V0 rewritten true of `b5c093c3f`: what it carries over `main` (761 commits, 421 files, by date, *derived* from git), the element shelved and why, the four presets, telemetry, the server limits (guesses, unmeasured under load), the two known limits, measured and not (LAB-HOST-V0-CHECK added), open and whose, the word ("merge #509", a fast-forward, as §Resume 21:20 says).
* Stale lines corrected: the host-check branches were in since 12-09; TELEMETRY-ONE-STEP, DOCS-PASS and the lab-host check done; *Last verified* moved.
* PR 509's body: `docs/queue/RELEASE-SUMMARY/pr-509-body.md` (named in §PR 509 body above); the review writes it.
* Found, not fixed (outside the brief): `deploy/README.md:235,335` and `docs/transport/design.md:126` still quote 64 and 1024 (SERVER-LIMITS-REVIEW m1, not closed by DOCS-PASS); listed under §V0 *Not queued*.
* Checks (*measured*): `scripts/check_links.py` 0 unresolved; release.md 10 630 bytes (limit 12 288); CI on `b5c093c3f` read green (gate, deploy, both images, manifest, ARM64 tests). Full gate not run here: docs only; CI's run on PR 562 is the review's to read.
* Fixtures: none run; every figure quoted from the document or review file it cites, whose fixtures the text names.

For the owner, in plain words: the release's one-page summary and the text for PR 509's description now describe the branch as it actually is tonight, not as it was on 12-09: everything added since (presets, telemetry, limits, ARM64 images, one-command deploy, known limits), the video element taken out and why, what has been measured and what has not, and what is still yours to decide. The lab-host check passed, so nothing blocks "merge #509" (as a fast-forward). Three old session-limit numbers remain in two deploy and design docs; a one-line fix each, not queued.
