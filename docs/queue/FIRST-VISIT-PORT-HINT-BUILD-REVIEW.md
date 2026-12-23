state: done
started: 2026-12-23 11:29 UTC
heartbeat: 2026-12-23 11:31 UTC
by: ZzF98d1K
outputs: review of claude/first-visit-port-hint-build 3f37eea9a, PR 737; findings at docs/queue/FIRST-VISIT-PORT-HINT-BUILD-REVIEW/findings.md

## Resume

2026-12-23 11:29 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: claude/first-visit-port-hint-build, 3f37eea9a (PR 737, draft, into claude/release-v0, not merged).
Rerun here: entrypoint_test.sh 14/14 under dash and bash; the gate's other deploy/ stub tests exit 0; seven mutants of entrypoint.sh redone, all killed; line docs on the branch (which holds release-v0's tip) within 12 288 bytes; comment budget ok.
The hint matches the measured one (origin with port, after the title, as run.mjs inserted it); WT_URL is the address the server hands the browser; the web image runs its entrypoint as root on a writable layer, and a restart replaces the lines.
CSP quotes checked verbatim against WHATWG HTML and CSP3 (W3C WD 8 Dec 2026): derived, not measured, as labelled.
Not run: busybox ash and the image itself (no busybox, no daemon), check_equivalence.sh (wasm pkg not built); no CI run on 3f37eea9a. Owed to CI on the merged tree.
Minors m1-m4 (README wording on the port; underscore hosts now refused; hint() repeats origin(); no EXACT_WT_URL refusal test): docs/queue/FIRST-VISIT-PORT-HINT-BUILD-REVIEW/findings.md.
Fixtures: stub entrypoint with the repo's index.html; no browser, no image, no network.
For the owner: the change adds one line to the viewer's page telling the browser to look up the picture server's address early; it is correct, tested and matches what was measured. Before the release ships, read CI's image check on the merged branch, since the line is written by the container's shell and that shell was not available here.
