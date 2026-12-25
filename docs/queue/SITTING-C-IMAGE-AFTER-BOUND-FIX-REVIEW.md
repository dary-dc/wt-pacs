state: done
started: 2026-12-25 20:30 UTC
heartbeat: 2026-12-25 20:33 UTC
by: N36Hmk3h
outputs: claude/work-ledger 7ee1fbc66 (findings, line doc); no PR

## Plan

Decided by the brief: a blind review of ledger 11c73cbf6 and 6804fc4e4 (by Q2WGWcE2, not this session).
1. The image's commit holds PR 803: `git merge-base --is-ancestor` of PR 803's merge into claude/release-v0 against 9c7399ff8; and against B5's 0e3174c89 (should be no).
2. The checksum matches the run: read image.yml run 51819942493 (head sha, conclusion, job logs' pushed digest) via gh api; read the registry's index and platform manifests anonymously; compare index digest and config ids.
3. The binary: the amd64 series-server from the layer lists bbr-bound (rerun if feasible).
4. Nothing else of §Sitting C changed: the diff of 11c73cbf6 read line by line against the brief (cell, arms, seeds, rule unchanged); sheet's §C line.
5. Sittings 2-4 claim: check they run `--congestion bbr` only and loss_bound is built only for BbrBound.
Ends "ready to merge" (ledger commits, nothing to merge: no branch) or fix rows.

## Resume

2026-12-25 20:31 UTC: Checked (no commit yet): PR 803 merge 3165cea92 in 9c7399ff8, not in 0e3174c89; run 51819942493 head 9c7399ff8 green; logs' dev image ids and registry index a1a907dd/configs match. Next: amd64 series-server --help from its layer, then the diff read and sittings 2-4 claim.
2026-12-25 20:30 UTC: claimed. Next: the brief.

## Result

No blocker; nothing changed by this review. Blind read of ledger 11c73cbf6 (page) and 6804fc4e4 (line doc): `docs/queue/SITTING-C-IMAGE-AFTER-BOUND-FIX-REVIEW/findings.md`.
Measured (cloud container; no lab host, phone or docker daemon): PR 803's merge 3165cea92 and head 5d1453d3a are ancestors of 9c7399ff8, not of B5's 0e3174c89; loss_bound.rs unchanged since 3165cea92. Run 51819942493 is image.yml on claude/release-v0 at 9c7399ff8, four jobs green; its dev build writes 788c1798… (amd64) and 21c0d359… (arm64); the manifest job pushes a1a907dd… to the -dev tag; an anonymous pull of that tag hashes to a1a907dd… and its two platform manifests name those configs. The amd64 series-server (83ac21f7…) lists bbr-bound and carries the env names upc sets.
Nothing else of §Sitting C changed: cell, arms, seeds, warm-ups, predictions, rule untouched. Sittings 2-4 keep B5 (derived: they run --congestion bbr; the loss bound is built only for bbr-bound).
m1 (theory, unsourced): under Docker's containerd image store, the host's `.Id` check may print the index digest a1a907dd…, not the arch's config, and stop a good image; it fails safe; for the minors row, no fix row.
Ready: claude/work-ledger 11c73cbf6 and 6804fc4e4, already on the ledger; nothing to merge. The ledger's coordination.md is over 12 288 bytes before and after (not a branch merged onto the release).
For the owner, in plain words: the phone test of the three congestion settings now names a server build that does contain this afternoon's fix, and that build is exactly what the release's own CI made and published. Nothing else about the test moved. One small caution: the check on the host that compares the image's id may print a different (still correct) number on newer Docker setups; if it shows a1a907dd…, the image is the right one.
