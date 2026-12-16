state: blocked
started: 2026-12-16 06:08 UTC
heartbeat: 2026-12-16 06:45 UTC
by: xCwo41CM
outputs: claude/server-limits-review 6e07bbd00 (the merge, not pushed to claude/release-v0); gate logs docs/queue/SERVER-LIMITS-REVIEW/

## Resume

2026-12-16 06:36 UTC: gate run 2: every test green to the decoder rebuild, which failed for no docker daemon (host, not the change; gate-2-no-docker.log). dockerd started; gate run 3 running in /tmp/wt-rel. Next: on green push claude/release-v0, read CI, done.
2026-12-16 06:33 UTC: gate run 2 running on 6e07bbd00 (/tmp/wt-rel). Next: on green push claude/release-v0, read CI, done.
2026-12-16 06:23 UTC: gate run 1 red on one test: the_half_rtt_flight_fits_what_a_client_keeps_undecrypted saw a 4-datagram flight in 1 of 40 dials (server.rs:2385); the test overrides per-address and stays under 128 in all, so not this change's numbers; 6 of 6 reruns alone green. Next: gate --brief again; log gate-1-failed.log kept.
2026-12-16 06:15 UTC: toolchain set up (wasm-pack, WASM client built); gate --brief running on 6e07bbd00 in /tmp/wt-rel with PYTHON=/tmp/gvenv/bin/python. Next: on green push claude/release-v0, read CI, done.
2026-12-16 06:10 UTC: admission test 6 of 6 mutants killed on the merge; compose config cpus 2 on server and exact (3 with SERVER_CPUS=3); merged locally at /tmp/wt-rel as 6e07bbd00 (docs/lines/release.md conflict: both kept). Next: gate --brief there, log docs/queue/SERVER-LIMITS-REVIEW/gate.log; on green push claude/release-v0, read CI, done.
2026-12-16 06:09 UTC: 2026-12-16 06:09 UTC: read PR 545 (5be5a8fe2): code and compose right; m1 deploy/README.md:312 and docs/transport/design.md:126 still say 64 / 1024 and 64. Next: run admission tests + mutants, compose config, merge at release-v0 tip a20cafc55 in /tmp/wt-rel, gate --brief.
2026-12-16 06:08 UTC: claimed. Next: the brief.

## Result

Review of PR 545 (`claude/server-limits` at `5be5a8fe2`): **no blocker in the change; not merged**: the push of the merge to `claude/release-v0` was stopped by this session's permission mode, so the merge `6e07bbd00` (at the tip `a20cafc55`, `--no-ff`; `docs/lines/release.md` conflict resolved keeping both paragraphs in order) waits on `claude/server-limits-review`, unpushed to the release.
Checked, **measured** on the cloud container: the code is the two constants, the `Default` and the flags read them; the new test kills 6 of 6 mutants on the merge (255, 257, 15, 17, `Default` at 1024, the flag at 64); `docker compose config` gives `cpus: 2` on `server` and `exact` (with `--profile pair`, also with `compose.host.yml`), 3 under `SERVER_CPUS=3`; `docs/defaults.md` lines `:29`/`:58` right; WIRE.md's derived /56 case (16 × 16 = 256) right.
Gate `--brief` on `6e07bbd00`: run 1 red on `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted` (one dial of 40 saw a 4-datagram flight; the test sets its own per-address bound and stays under 128 in all, so not this change's numbers; green 6 of 6 alone and in run 2: a load flake, pre-existing); runs 2 and 3 green on every step but the decoders' rebuild, which cannot run here (no docker daemon, then the base image pull refused through this container's proxy; no decoder file changed); the three absence checks run alone green. Logs `docs/queue/SERVER-LIMITS-REVIEW/gate-{1,2,3}-*.log`. Skipped by host: ingest builds, cargo-audit, netem, lavapipe, fetched stacks, nginx, cross-codec arm and Firefox.
Minor, not blockers:
* m1: two stale numbers: `deploy/README.md:312` "the per-address bound (64)" and `docs/transport/design.md:126` "1024 in all and 64 an address are guesses" (DOCS-PASS can take both).
* m2 (*derived*, not measured): Retry starts at 8 sessions from one address; a reader holds one session a series, two under the pair, so a household past about 4 to 8 open series pays a round trip and one past 16 sessions is refused.
* m3: the release-line doc is not updated (the output branch could not be pushed).
Fixtures and limits: unit tests on documentation addresses, compose config only; nothing under `compose up` or load; CI on the merge not read (not pushed).
For the owner, in plain words: the change is right: a server now admits 256 sessions, 16 from one address, and each server container gets 2 cores by default; the tests catch every wrong number tried. It is merged locally and tested, but this session was not allowed to push into the release branch, so it is not in `claude/release-v0` yet. Owner decision: push `claude/server-limits-review` (`6e07bbd00`, a fast-forward of `claude/release-v0`) or let a session allowed to do it push and read CI; IDLE-WORKER-FIX-REVIEW waits on this row.
