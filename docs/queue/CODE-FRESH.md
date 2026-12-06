state: started
started: 2026-12-06 04:21 UTC
heartbeat: 2026-12-06 04:27 UTC
by: LA7avje3
outputs: claude/code-fresh 0126cbfd1 (df383f08c relative URLs, 0126cbfd1 the build key, its test, the checks); no PR yet; not merged
## Resume
Done (pushed): df383f08c the product's code named relative to itself; 0126cbfd1 deploy/nginx/client-key.sh, the template's include,
the Containerfile step, check_equivalence.sh (key-normalised page, keyed path checked), deploy/nginx/client-key.test.mjs (mutants:
key not renewed -> 'one'; include dropped -> 'one' and the equivalence check's MISS), web-files_test.sh's /client/ refusal (mutant killed).
Next: the options section in docs/client/evidence/stale-client-code.md (dated 2026-12-06), deploy/README.md line 343,
docs/lines/client.md (§Waits for the owner, its date); the gate (--quick, nginx installed by apt); the draft PR into claude/release-2026-12-07.
