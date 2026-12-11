state: done
started: 2026-12-11 15:00 UTC
heartbeat: 2026-12-11 15:03 UTC
by: zEmubuHf
outputs: this file; docs/queue/HOST-2-DESIGN-REVIEW/ (search.sh, the review's own search, and search-out.txt, its output on claude/release-v0 7c5d22c4a and claude/work-ledger; base-images.txt, the four pinned base images' platforms read from the registry); nothing on claude/host-2-design changed; no fix row appended (no blocker)
## Resume
2026-12-11 15:03 UTC: done. Nothing to resume.
2026-12-11 15:00 UTC: claimed. Skipped in table order: H2-ARM-RUN (running, heartbeat 14:45); H2-ARM-RUN-REVIEW, TCP-IDLE-CHECK-REVIEW, PHONE-ROUND-SITTING-RANKED-REVIEW (their rows not done); BBR-RATE-CAP-BUILD-REVIEW (its row blocked); CARRIER-COUNT-REVIEW (running).

## Method

Reviewed: `claude/host-2-design` `139e176ec` (`docs/design/lab-host.md` §1, §8, §9, §11; `docs/lines/transport.md`), from
`claude/release-v0` `54d92c0b6`. Blind: before reading §11, my own search (`search.sh`) over `claude/release-v0` `7c5d22c4a`
(code, workflows, deploy, docs) and the work ledger's queue rules and `due.py`, plus by hand: every `lab/host` and
`lab/net-client` script, both workflows, `deploy/Containerfile`, the transport WASM build, and the branches that add host
scripts since (`claude/h2-arm-build`: `h2.py`, `h3.py`, `egress-profile`). Then §11 read against what the search found.
Checked against sources: the vCPU correction (`lab-host/results` job `20261208-1832-kernel`, `out.txt`: "nproc=2",
"MemTotal:         977100 kB": **matches**); GitHub's runner table (`github/docs` `data/reusables/actions/supported-github-runners.md`
on `main`, fetched 15:00: "Use of the standard {% data variables.product.prodname_dotcom %}-hosted runners is free and unlimited
on public repositories", a Linux row "4 | 16 GB | 14 GB | arm64 | ubuntu-24.04-arm, ubuntu-22.04-arm, ubuntu-26.04-arm":
**matches** the design's quote); the derived 10⁹ ÷ 9 600 bit = 104 167 datagrams a second (**matches**); a leak search of
the diff (addresses, domains, provider and processor-vendor names: **none**; the 4 cores and ~1 Gbit/s are the queue row's
own words). Nothing built, deployed or run against a host.

## Findings

**No blocker.** Every single-host place my search found is in §11.1's table or its build row's list, except those in M3.

* **M1 (major): the join couples the first host to the arm64 build.** §11.2 has each platform push `<commit>-amd64` /
  `<commit>-arm64` and a join step write `<commit>`, the tag `deploy.sh` pulls (`lab/host/deploy.sh` line 23: "no $image:...
  .github/workflows/image.yml has not built this commit", exit 3). The design itself lists the arm64 build as untested
  ("Open until the first arm64 run"). If the arm64 job fails, the join never runs, `<commit>` is never pushed, and the
  **first** host cannot deploy that commit either: against §11's "nothing running moves". Fix for the build row: the amd64
  job keeps pushing `<commit>` exactly as today, and the join (after both) replaces it with the index only when both
  succeeded; or the join takes whichever platforms succeeded. A test or a dry run of the failing-arm64 case.
* **M2 (major): a client branch fires only with the workflow file on that branch's own commit.** GitHub runs a push's
  workflow from the pushed commit, and rows push their client branch from their working branch (e.g. `claude/net-check`
  `46b22691c` from `claude/h2-arm-data`, H2-ARM-RUN's outputs). A commit whose `net-check.yml` still says
  `branches: [claude/net-check]` and `group: net-check`, pushed to `claude/net-check-fast`, starts nothing. §11.1 should say
  the workflow change lands in `claude/release-v0` first and every fast-host row's client branch is built on a commit that
  carries it (63 remote branches carry a `net-check.yml` today, by `git ls-tree` over `origin/*`).
* **M3 (major): single-host text the design does not list for the build row** (`search-out.txt` §docs): `docs/design/net-client-actions.md`
  line 4 ("against the lab host"), line 92 (§4 *Load*: "the host's 50 Mbit/s is the ceiling of every throughput number"; "runs
  never overlap a job of the host's own runner") and line 108; `.github/workflows/image.yml` line 1 ("because the lab host
  cannot (1 GB)": the fast host's memory is not known); `deploy/README.md` §ARM64 (lines 97-100). Each either gains "the first
  host" or a per-host clause in the build row; *Load*'s rule becomes a per-host one.
* **m1: one open item is already answerable, one is mislabelled.** (a) The four pinned base images: `deploy/README.md` line 97
  already says "pinned by multi-platform digests that carry `linux/arm64`", and I read each digest from the registry: all four
  are OCI indexes with `linux/arm64/v8` (`base-images.txt`, **measured** today). (b) "`cargo install wasm-pack` and
  `client/transport/wasm/build.sh` ... (**theory**: they fetch prebuilt binaries)": `cargo install` builds wasm-pack from source
  (`deploy/Containerfile` line 65), and `build.sh` has an `aarch64` case with its own pinned binaryen checksum (lines 8-11,
  read). What stays open is wasm-pack's own fetch of `wasm-bindgen` at build time on aarch64 (**theory**, not read).
* **m2: one tag, two client bundles.** Built per platform, the `web` image's `/srv/wt-pacs/client` (esbuild's native binary,
  wasm-pack, wasm-opt) comes from two separate builds under one tag; equal bytes are expected, not checked. §11.4 keeps hosts
  apart, but "the same release on both" needs it: the build row compares the two trees' hashes once, or builds the
  architecture-free stages once (the design's own fallback).
* **m3: the secret's reach.** Widening the `lab-host` environment's branch rule to `claude/net-check-fast` gives that branch's
  jobs `LAB_HOST_URL` too, and `claude/net-check`'s jobs `LAB_HOST_FAST_URL`. Harmless while both branches are equally
  trusted; an environment a host (`lab-host-fast`, its own rule and secret) mirrors §11.1's "one key a host" and lets
  `check.sh`/`scrub.py` stay unchanged (the secret keeps the name `LAB_HOST_URL` in each environment). Either is sound; say why.
* **n1**: deploy keys are repository-wide, so "nothing can run on the wrong host" and "two runners never race one results
  branch" hold by each host's env file, not by permission; §4's trade covers it, one clause would say so.
* **n2**: results commits from both runners carry the same identity (`runner.py` `IDENTITY`, `lab-host`); the branch names the
  host. `read.sh`'s header already prints the run's `head_branch`, so a client row names its host mechanically.

## Result

HOST-2-DESIGN-REVIEW, done, **no blocker**. Fixtures: `claude/host-2-design` `139e176ec`, `claude/release-v0` `7c5d22c4a`, the
work ledger at claim time; a search and reading (measured only: four registry manifests); no build, no host, no run.
The design's routing (a jobs/results branch pair, a lock, a client branch a host) covers every single-host place my search
found in code; its quotes and its vCPU correction check out; nothing host-specific leaked. Three majors for the build row:
M1 the multi-platform join would stop the first host deploying if arm64 fails; M2 the client workflow must be on each
fast-host row's own commit; M3 four docs passages still say "the host". Minors: the base images are arm64-ready (measured
here), wasm-pack is built not fetched; one tag holds two client builds; the environment's reach. No fix row (no blocker); the
coordinator carries M1-M3 into the build row's brief.

*For the owner, in plain words*: the plan for a second host is sound: each host gets its own mailbox, lock and client
branch, so nothing running today has to move, and nothing private leaked. Three things the builder must not miss. First,
as written, if building the arm64 image fails, the shared image name is never published, so the *current* host could not
deploy either; the build must keep publishing today's image on its own. Second, GitHub only runs the client check if the
updated workflow file is in the very commit pushed, so the change must reach the release branch before any row uses the
new host. Third, four documents still speak of "the host" in the singular. Good news on the open question: all four base
images the build starts from already ship arm64 versions, checked against the registry today.
