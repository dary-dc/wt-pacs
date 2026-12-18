state: done
started: 2026-12-18 14:19 UTC
heartbeat: 2026-12-18 14:45 UTC
by: DWsMBkAT
outputs: claude/release-v0 262f2969b (PR 569 merged); findings docs/queue/DROPPED-PORT-REVIEW/findings.md

## Plan

Decided: a blind merging review of `claude/deploy-dropped-port` (bd8e1ebbf, one commit) into `claude/release-v0`; draft PR first.
Checks, simplest first: (1) what curl 28 means against a served page: can a listening plain-HTTP server ever answer 28
within `-m 5`, and does the check read only the exit code; (2) mutate the test: drop 28 from the regex, then accept any
code, and the test must fail each time; (3) the README's run-the-commit's-own-script lines, run in a throwaway clone
checked out at an older commit; (4) the diff's docs against the code (the 64 to 16 edits against WIRE.md and the server);
(5) test merge onto `claude/release-v0`'s tip, conflicts as the brief says; gate on the merged tree; merge `--no-ff` with
no blocker, read the push's CI. A blocker stops the merge and appends a fix row.

## Resume

2026-12-18 14:38 UTC: 15:22: waiting on CI for 262f2969b (arm64 image and tests green; gate, deploy, amd64 image running). Next: read it, then ledger.py done.
2026-12-18 14:23 UTC: 15:05: no blocker; merged into claude/release-v0 --no-ff at 262f2969b (tip had moved to 0570f4a1b, merge redone) and pushed; findings in docs/queue/DROPPED-PORT-REVIEW/findings.md. Next: read CI on 262f2969b (gh api repos/dary-dc/wt-pacs/commits/262f2969b/check-runs), then ledger.py done.
2026-12-18 14:23 UTC: 15:00: no blocker; merged into claude/release-v0 --no-ff at 41d2b17cc and pushed (local gate stops at the missing WASM build; deploy_test, comment budget, line-doc sizes green); findings docs/queue/DROPPED-PORT-REVIEW/findings.md. Next: read CI on 41d2b17cc (gh api repos/dary-dc/wt-pacs/commits/41d2b17cc/check-runs), then ledger.py done.
2026-12-18 14:22 UTC: 14:50: merge committed locally in worktree /tmp/mg (not pushed); conflicts resolved per brief, release.md kept under 12 288 bytes. Next: scripts/gate.sh --brief on the merged tree, then push claude/release-v0.
2026-12-18 14:22 UTC: 14:40: checks 1-4 done (28 hides no served page: the plain copy exists only without TLS, where 'the page' fails first; test fails without 28 and with [0-9]+, survives 'any nonzero'; README lines run from a clone at e0d0bd5c4 reach the pull; 256/16 match admission.rs). Next: test merge onto release-v0 tip, gate, merge --no-ff.
2026-12-18 14:20 UTC: 14:25: plan pushed; draft PR 569 opened (deploy-dropped-port into release-v0). Next: checks 1-5 of the plan in a worktree of origin/claude/deploy-dropped-port.
2026-12-18 14:19 UTC: claimed. Next: the brief.

## Result

No blocker. PR 569 (opened by this review) merged into `claude/release-v0` `--no-ff` at `262f2969b`, onto the moved tip
`0570f4a1b` (PR 568; overlap `docs/lines/release.md` only). CI on `262f2969b` green: gate, deploy, both images, arm64
server tests, manifest. Local gate stops at the missing WASM build; deploy_test, comment budget, line-doc sizes run green.
Brief's questions: (1) 28 hides no plain-HTTP page this deploy can serve (derived from `deploy/nginx/entrypoint.sh`: the
plain copy exists only without a certificate, where "the page" on 443 fails first); (2) measured: the test fails with 28
removed and with `[0-9]+`; (3) measured: the README's two lines, run from a clone at `e0d0bd5c4`, found the root and
`.env`, passed the branch check and reached the image pull (docker stubbed). Conflicts as the brief said; resolved per it.
Minor m1 (a mutant accepting any nonzero code survives the test), m2, m3: `docs/queue/DROPPED-PORT-REVIEW/findings.md`.
For the owner, in plain words: the deploy script no longer mistakes a provider's silent firewall on port 8765 for a
broken deploy, the change is tested and now on the release branch, and DEPLOY-OWN-SCRIPT can start.
