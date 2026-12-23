# BY-HAND-ANY-HOST-REVIEW: findings (2026-12-23)

Blind review of `claude/new-machine` at `0db2ceb9c` (draft PR 769 into `claude/release-v0`), against its brief, the
plan in `docs/queue/BY-HAND-ANY-HOST-REVIEW.md` and §Reviews. The reviewer wrote none of the work.

## What was checked, and how

* **The diff** from `98694c1e7` (release-v0 + host-by-hand merged) to the tip: 7 files, `deploy/NEW-MACHINE.md`, its
  workflow, two one-line links (`deploy/README.md`, `deploy/BY-HAND.md`), `docs/design/deploy-from-zero.md` §8's pointer,
  the evidence page and `docs/lines/release.md`. Nothing of the product changed (no `server/`, `client/`, `Containerfile`,
  compose or entrypoint). `claude/host-by-hand` has moved one commit since (`b7ce8da66`, the reopen's line counts), not in
  this branch: it merges cleanly later.
* **The two `docker run` against compose** (`compose.yml` + `compose.host.yml`, read at the tip): image, restart policy,
  host network and `--bind ADDR` for the server, seccomp, both ulimits, cores, `SERIES`, `WT_URL`, `EVERY_SERIES`,
  `--websocket`, every mount, 443 published, the web started after the server is healthy. The variables the page does not
  pass (`RESTART_AFTER`, `CLIENT`, `WS_URL`, `WS_UPSTREAM`) take the images' own defaults (`deploy/server-start.sh:6`,
  `deploy/nginx/entrypoint.sh:2`), the same values `compose.host.yml` gives; 8765 is not published, and inside the web
  container it listens on 127.0.0.1 alone when a certificate is mounted (`entrypoint.sh`), so publishing it gives nothing.
  Differences: the health checks' timing (m1) and nothing else.
* **The renewal hook** against `deploy/renew.sh`: the same pair, the same owner, the server restarted and the page's
  nginx reloaded; the lineage guard tested by the proof on another lineage.
* **The proof** (`new-machine.yml`): push to its own branch only, `contents: read`, no secret, actions pinned by commit.
  It runs the page's own blocks by tag; every tagged block of the page is either run or named as not run (`settings`,
  `certificate`, `certificate-undo`). **Mutant:** the workflow's extractor run here on the page with `--websocket` cut
  from `start`: the generated script changes (md5 `fe017cd3…` to `1e3fbcb6…`) and carries the cut, which the WebSocket
  browser check would then fail on (by reading: no WebSocket listener); the whole extracted script passes `bash -n`.
* **The claims against the raw rows** (`docs/queue/BY-HAND-ANY-HOST/run-51408384061/`): on all three runners, 9
  `healthy` lines, the sequence check → renew → check → served → update's check → reports 1 → back's check → reports 2 →
  check → reports 3; `before.txt` and `after.txt` identical; the six downtime figures 6.6, 6.6, 6.7, 7.1, 8.6, 8.9 s,
  as the evidence page gives them; Chromium `3/3 received, 3 exact` for `client ts` and `client ws`. CI at the tip
  (run 51409384279): the three jobs green.
* **The command count** recounted: steps 1–7 hold 2 + 1 + 1 + 5 + 2 + 2 + 1 + 1 = **15**, as claimed.
* **The gate** on the branch merged onto `claude/release-v0` in a scratch tree (`fb0a2ad8a`): `--quick --no-browser`
  stops at the same prerequisite the worker named (no WASM client build here); run by hand: comment budget ok, line docs
  within 12 288 bytes (largest `client.md` 12 279), no personal path, links: 3 unresolved, the same 3 on
  `claude/release-v0` alone (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`), none from this change. No gate
  run in CI: `gate.yml` runs on pushes to `claude/release-*` and on PRs into `main`, not on this branch.

## Findings

**No blocker.**

**M1. The update keeps the first commit's seccomp profile.** Step 5 fetches `deploy/seccomp-uring.json` at `COMMIT`;
§Update pulls `NEW`'s images and starts them with the same file, so a `NEW` whose profile allows another call starts
under the old one; the usual deploy updates it with its checkout. The profile has changed once on `claude/release-v0`
(`a7a6e2d02`). Failure mode (*theory*): the new server is denied the call, its check fails, and the way back restores
the old containers, which keep their own copy (Docker's client sends the profile's contents at `docker run`, as
`deploy/README.md` §With podman, rootless says of compose); the update cannot then succeed by the page alone. `BY-HAND.md`'s update
has the same gap (its update block pulls only the image). Fix, simplest: the update fetches `NEW`'s profile before
`start "$NEW"`, one line, in both pages; the way back needs nothing. Fix row appended.

**m1.** `start`'s health checks give `--health-interval 2s` only; compose gives `timeout: 2s`, `retries: 15`. Docker's
defaults (timeout 30 s, retries 3) only change when a container is marked unhealthy, but the page says it gives what
compose gives: add the two flags, or say it.

**m2.** "A fresh Ubuntu machine": the page is proven on 24.04 only (x86-64, ARM64); `docker.io`'s version differs by
release. Name 24.04 as what was run.

**m3.** "The machine is then as it came but for …": the snapshot reads packages, the named folders, listeners and ufw,
not `/etc/group` (the `docker` group `docker.io` adds) nor systemd's state. The claim is wider than what was compared;
narrow it to what the snapshot reads, or add those to it.

m1 to m3 are wording or two flags: gathered by the fix row, no row of their own.

## Verdict

ready to merge: claude/new-machine, 0db2ceb9c — no blocker; M1's fix (appended, `claude/new-machine` and
`claude/host-by-hand`) is better merged with it, after its review.
