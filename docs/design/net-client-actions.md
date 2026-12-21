# A second client for real-network checks: GitHub's hosted runners

*Design, 2026-12-07; the workflow built the same day on `claude/net-check` (§4), not yet run against a host.* One question: can a GitHub-hosted Actions machine open the viewer,
headless, against the lab host (`lab-host.md` on `claude/lab-host`) across a real internet path, and for
which checks? Labels: **source** (quoted, opened 2026-12-07), **measured**, **theory**.

## 1 · The answer

**Usable, for one kind of check: the product over a real internet path from a datacenter.** A GitHub-hosted Linux runner
sends QUIC on UDP 443 to the internet from headless Chromium (**measured**, §3, 3 of 3 jobs, both clouds), and headless
Chromium on the same image already runs the viewer over WebTransport in every gate run (**measured**, §3). What it can
never be is a phone, a radio link, or a known place (§5).

## 2 · Sources

| what | GitHub's words (docs.github.com, opened 2026-12-07) |
| --- | --- |
| cost | "GitHub Actions usage is free for standard GitHub-hosted runners in public repositories, and for self-hosted runners." (*Billing and usage*) |
| limits | "Each job in a workflow can run for up to 6 hours of execution time." Free plan, standard runners: 20 concurrent jobs (a table cell, paraphrased). (*Actions limits*) |
| machine | standard Linux x64 for public repositories: 4 CPUs, 16 GB of RAM; "The Linux and macOS virtual machines both run using passwordless `sudo`." (*GitHub-hosted runners* reference) |
| where | "These jobs can run on either Amazon Web Services (AWS) or Microsoft Azure." No region is named; the IP ranges "cover the broader address space of the cloud provider regions where GitHub-hosted runners run." (*GitHub-hosted runners* concepts and reference) |
| the network | "Using GitHub-hosted runners requires network access with at least 70 kilobits per second upload and download speeds." The image's `/etc/hosts` "blocks network access to various cryptocurrency mining pools and malicious sites." **No page says anything of UDP, QUIC or ports.** |
| triggers | `workflow_dispatch`: "This event will only trigger a workflow run if the workflow file exists on the default branch." `push`: `GITHUB_SHA` is the "Tip commit pushed to the ref." (*Events that trigger workflows*) |
| secrets | "With the exception of `GITHUB_TOKEN`, secrets are not passed to the runner when a workflow is triggered from a forked repository." "GitHub Actions automatically redacts the contents of all GitHub secrets that are printed to workflow logs." "this redaction is not guaranteed." (*Using secrets*, *Secrets*) |
| logs | "You must be logged in to a GitHub account to view workflow run information, including for public repositories." (*Using workflow run logs*) |

The multi-cloud changelog (github.blog, 2026-10-28): standard 2- and 4-core Linux jobs on Free plans may run on AWS as well
as Azure, from "additional outbound IP addresses", published in `GET https://api.github.com/meta` `actions`.

## 3 · The probe (measured)

The sources leave UDP open, so the brief's one-off probe ran: `.github/workflows/net-probe.yml` and `lab/net-client/` on
`claude/net-client-actions` (`52425c7f8`), run `47864930072`, 2026-12-07 16:19 UTC, three jobs on `ubuntu-24.04` image
`20261129.29.1`. Each forced QUIC for one origin at a time (`--origin-to-force-quic-on=<origin>:443`) and read the
navigation's `nextHopProtocol`; only `h3` counts. Rows: [`lab/net-client/rows/2026-12-07.txt`](../../lab/net-client/rows/2026-12-07.txt).

| job | region (job log) | kernel | `net.core.rmem_max` | DNS over UDP 53 | origins over `h3` |
| --- | --- | --- | ---: | --- | --- |
| 1 | `us-west-2` | `7.0.0-1018-aws` | 4 MiB | ok | 3 of 3 |
| 2 | `us-west-2` | `7.0.0-1018-aws` | 4 MiB | ok | 3 of 3 |
| 3 | `southcentralus` | `7.0.0-1020-azure` | 1 MiB | ok | 3 of 3 |

The docs name no region, but each job's log header (*Runner Image Provisioner*) does: one AWS and one Azure region, both in
the US (corrected 2026-12-07 from "GitHub names none", NET-CLIENT-ACTIONS-REVIEW M1).

Negative control: the same probe from a cloud session (an HTTPS proxy, no UDP out) read `http/1.1`, 0 of 1; that line was
not pushed, and a rerun from another cloud session (22:01 UTC, in the rows) fails the navigation outright, 0 of 1.
Headless WebTransport on this image: the gate's deploy job runs `client/viewer/check.mjs --url` against the deploy image
on the runner's loopback, both clients, green on `claude/release-v0` `77ee2a51e`.

**Limits.** Three jobs, one image, one hour. The origins are CDN edges, probably near the runner, so US edges (**theory**): this shows
UDP 443 leaves the runner, not that a far host on another port is reached. The lab host listens on UDP 4433 and 4434
today (`lab-host.md` §6 on `claude/lab-host`, under review: LAB-HOST-DESIGN-FIX); **those ports are not tested**, and the
first check run (§4) is that test. UDP-PORT-REACH weighs moving the transport to UDP 443, the probe's own port; it does
not move now (WS-NGINX-443's brief), so the check reads whatever port the host's transport file names. The two
clouds differ: a UDP receive buffer of 1 MiB on the Azure job against 4 MiB on AWS, which can move a fill (**theory**), so
every run records its kernel.

## 4 · The workflow (built 2026-12-07, not yet run against a host)

```
 cloud session ──push──► claude/net-check   (lab/net-client/ask.json: series, decoder, arms, rounds)
                              │  on: push, that branch, that file only; never pull_request, never workflow_dispatch
                              ▼
               GitHub-hosted runner, ubuntu-24.04, one job at a time (concurrency group), environment lab-host
                 check.sh, every line through scrub.py, stderr included, pipefail on:
                 · where.sh: UDP out, kernel, buffers; the TCP round trip to the host, five connects
                 · rounds.mjs: check.mjs --url "$LAB_HOST_URL?series=<id>&client=<arm>" per arm, lab/order.mjs's order a round
                              ▼
               the job's log; read.sh RUN_ID turns it into rows: the region and cloud from the log's header beside them
```

* **Files**: [`.github/workflows/net-check.yml`](../../.github/workflows/net-check.yml) and `lab/net-client/`: `ask.json`,
  `check.sh`, `where.sh`, `rounds.mjs`, `scrub.py` with `scrub_test.py` (in the gate), and the reader `read.sh`.
* **Trigger**: `push` to `claude/net-check` that changes `ask.json`. Not `workflow_dispatch`, which needs the file on
  `main`; not `pull_request`, and secrets are not passed to forks anyway.
* **Secret**: `LAB_HOST_URL`, the page's address, an **environment** secret of `lab-host`, whose deployment-branch rule admits
  `claude/net-check` alone (NET-CLIENT-ACTIONS-REVIEW M2): a repository secret would be readable by a pushed workflow on any
  branch. "Secrets stored in an environment are only available to workflow jobs that reference the environment"; "Selected
  branches and tags: Only branches and tags that match your specified name patterns can deploy to the environment"
  (*Deployments and environments*). The owner's setup is the steps in NET-CHECK-BUILD's status file on `claude/work-ledger`.
  With no secret the job prints its kernel and "no host", and ends green.
* **The scrub**: logs are readable by any signed-in user and redaction "is not guaranteed", so every line the check prints,
  stderr included (Playwright's navigation errors print the URL), is masked before it reaches the log: the secret whole,
  its host name in any case, each parent domain (a wildcard certificate's name), and any global IPv4 or IPv6 address. A
  secret with no host name is refused and nothing printed. The reader masks the addresses again before rows are pushed.
* **What it reports**, per round and arm: the check's verdict (every frame complete, exact and drawn, or each failure by
  name), its fill and first exact picture in ms; per job the five TCP connects, the kernel, and from the reader the region
  and cloud. Six rounds by default, so each arm runs first, second and third equally often (`CLAUDE.md` §Measurement).
* **Which page**: the check's own `lab/` hooks come from this branch's checkout, the page from the host: the host should
  run the deploy of the `claude/release-v0` commit this branch is on.
* **Load**: one job at a time, one fill of one series a check; the host's 50 Mbit/s is the ceiling of every throughput
  number, and runs never overlap a job of the host's own runner (the owner's schedule, not enforced here).
* **Certificate**: a CA's certificate on the host needs no trust step; a self-signed one would need the NSS store of
  `lab/page-open/README.md`, not built.
* **Cost**: free on a public repository (§2); about two minutes a job for Playwright's install, as in the probe.

* **Server arms** (added 2026-12-09): `ask.json` may name a `cell` (`J1`, `J3`, `F`: `jump.mjs`, the jump timing of
  `docs/client/evidence/ask-during-a-fill.md`'s rig, from the input to the jumped frame's paint, `afterFill` when the fill
  had ended first) and `minutes` (rounds until then, in place of `rounds`). Every check prints a `stamp` line: its start
  and end in UTC ms and the runner's UDP `RcvbufErrors` before and after. Started with a host job of `lab/host/arms.sh`
  ([`lab-host.md`](lab-host.md) §5), `assign.py SWITCH_LOG ROWS` gives each check the arm whose slot holds it whole,
  `--margin-ms` (default 1 000) clear of the slot's ends for the two clocks' offset, and drops the rest, saying why. The
  workflow's 60 minutes bound `minutes`; the workflow runs from `claude/net-check`, which needs these files.
* **HTTP/3 against WebTransport** (added 2026-12-10, H3-HOST-BUILD): `"check": "h3"` with `rounds` (17: one warm-up and 16)
  runs `h3.mjs` against a host job of `lab/host/h3.sh` ([`lab-host.md`](lab-host.md) §5): every cell of
  [`../transport/delivery-prior-art.md`](../transport/delivery-prior-art.md) §8.1 every round, the arms in `lab/order.mjs`'s
  order, each check a fresh context in a Chromium launched with `--origin-to-force-quic-on=<name>:4434`, one `h3 {…}` line a
  check (readings in epoch ms on the page's clock, the runner's `RcvbufErrors` delta, the reason a check is void), and
  `h3_read.py RUN...` applies the protocol's rule to the rows of each run. The element's checks launch a browser of their own
  with `--log-net-log`, read by `netlog.mjs`. `series` in `ask.json` may rename the three series (`dbt`, `av1`, `exact`).

## 5 · What it can claim, and never

| it can show (the host's 50 Mbit/s the ceiling) | it can never show |
| --- | --- |
| the deploy reached from outside the host: T7's "a check with the client off the host" | a phone's CPU, GPU, decoder or memory |
| the viewer exact and complete over a real internet path, both clients | a radio link: Wi-Fi or cellular loss, jitter, handover (T1's loss mix, T8) |
| WebTransport against the WebSocket on that path (part of T6) | a mobile network's or an office's UDP filtering (T6's field failure rate) |
| first picture and fill on a datacenter path at its round trip | a region it chooses: it cannot be chosen, and AWS or Azure varies by job; each run's is recorded from the job log |

So it answers reachability and the product's correctness across a real path, and gives a second, fixed-kind client for
timings on that path. Every transport choice the phone decides (T1, T2's real round trips, T8, T11) stays with the phone.

## 6 · What this adds and removes

Adds: one workflow and `lab/net-client/`, one environment with one secret. Removes nothing; it replaces no phone cell. The probe
workflow stays on `claude/net-client-actions` and is not proposed for any release.
