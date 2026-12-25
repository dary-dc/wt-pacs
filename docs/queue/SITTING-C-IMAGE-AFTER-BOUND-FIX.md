state: done
started: 2026-12-25 18:22 UTC
heartbeat: 2026-12-25 18:25 UTC
by: Q2WGWcE2
outputs: claude/work-ledger 11c73cbf6 (page), 6804fc4e4 (line doc); no PR

## Resume

2026-12-25 18:23 UTC: Found option (1): image.yml run 51819942493 on release 9c7399ff8 (holds PR 803 merge 3165cea92), ghcr wt-pacs-server:9c7399ff8…-dev index a1a907dd…, amd64 config 788c1798…, arm64 21c0d359…; next: check binary --help, re-push page §Sitting C and §Builds
2026-12-25 18:22 UTC: claimed. Next: the brief.

## Result

Option (1) held; no CI run was needed. The release's own `image.yml`, run 51819942493 on `claude/release-v0` `9c7399ff8` (`git merge-base --is-ancestor 3165cea92 9c7399ff8`: yes; `0e3174c89`: no), all four jobs green, pushed the dev set (B5's features) as `ghcr.io/dary-dc/wt-pacs-server:9c7399ff8…-dev`, index `sha256:a1a907dd…`, image id amd64 `788c1798…`, arm64 `21c0d359…`.
Checked (measured, cloud container, not the host): the image ids in the build logs match each platform manifest's config; the registry serves an anonymous pull; the amd64 `series-server` from its layer (SHA-256 `83ac21f7…`) lists `bbr`, `cubic-restart`, `bbr-bound`. Not checked: the arm64 binary was not run, and neither image was run under docker.
Re-pushed (ledger `11c73cbf6`): `PHONE-SHORT-SITTING/page.md` §Builds gets a new B13 with its check, and B5's line keeps sitting C as *was*, dated. §Sitting C reads "one image (B13)" and pulls it before `upc`. The sheet's §C line names B13. Nothing changed in the cell, its arms, seeds or rule. The seccomp file is the same at both commits.
Sittings 2–4 keep B5. They run `--congestion bbr` only, and `loss_bound.rs` is built only for `Congestion::BbrBound` (`tuning.rs`), so PR 803 does not reach them (derived from the code).
For the owner, in plain words: the phone test that compares the server's three congestion settings would have run on a server built before this afternoon's fix to one of them. The release's own build already made a fixed server, so the test now names that build. Nothing else about the test changed, and the other sittings did not need it.
