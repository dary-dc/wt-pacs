state: done
started: 2026-12-03 11:46 UTC
heartbeat: 2026-12-03 11:52 UTC
by: jiQQVtaM
outputs: findings in PR 480's body (§Review); evidence in docs/queue/PHONE-BUILD-M17-REVIEW/ (rows-review-container.jsonl, check.mjs, native.mjs); not merged (Amendment 8: PR 450 still open)
## Resume
Done. No blocker, so no fix rows. Left for the session that merges PR 480 after PR 450 (the week's rule, into claude/eval-release,
--no-ff, or retargeted to main if the release is there): the gate on the merged tree, and the line clause in docs/lines/client.md:
"cell M17 reviewed, the bundles rebuilt byte for byte, six mutants (five killed), no blocker, PR 480 merged, PHONE-BUILD-M17-REVIEW".
## Result
PR 480 (c8cd7ba19, lab only) reviewed: no blocker, four nits (N1 a doc comment above the wrong constant in plan.mjs; N2 the
lossy args drop "-reversible true" by position; N3 the shown reading's direction untested, rows unaffected; N4 the host ratio
noisy). Rebuilt in a fresh container: 34,929,162 B lossless and 4,613,579 B lossy, equal to the PR and to cloud Cell D.
dry_run --run lossy-htj2k 6/6 exact, --mutate 0/6; the PR's four mutants killed; of two of the reviewer's, one killed by
plan.test, one survives (N3). The lossy check is sound for what it claims (the browser decodes as the client's WASM does):
node WASM SHA-256 = Cell D's on 16/16 frames; native vs WASM differ on 0.002 % of samples, by 1; worst PSNR vs source 48.11 dB,
max error 37/1023 (measured). Host ratio, two full runs here: x1.101 [0.883-1.289] and x1.123 [0.749-1.197] against the PR's
x1.232 [1.201-1.255] (measured, host not phone). Fixtures: dbts_b1 only, frames 17-32, delta 16, one worker, Chromium, cloud
containers; no phone. Plain words: one button, the same 16 slices decoded exact and lossy, timed; rebuilt to the byte, broken six
ways, the checks hold; only a phone's number decides. No owner decision.
