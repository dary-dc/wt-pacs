# A second client for real-network checks: GitHub's hosted runners

*Design, 2026-12-07; the workflow below is not built.* One question: can a GitHub-hosted Actions machine open the viewer,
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
| limits | "Each job in a workflow can run for up to 6 hours of execution time." Free plan, standard runners: 20 concurrent jobs. (*Actions limits*) |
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

| job | kernel | `net.core.rmem_max` | DNS over UDP 53 | origins over `h3` |
| --- | --- | ---: | --- | --- |
| 1 | `7.0.0-1018-aws` | 4 MiB | ok | 3 of 3 |
| 2 | `7.0.0-1018-aws` | 4 MiB | ok | 3 of 3 |
| 3 | `7.0.0-1020-azure` | 1 MiB | ok | 3 of 3 |

Negative control: the same probe from a cloud session (an HTTPS proxy, no UDP out) reads `http/1.1`, 0 of 1.
Headless WebTransport on this image: the gate's deploy job runs `client/viewer/check.mjs --url` against the deploy image
on the runner's loopback, both clients, green on `claude/release-v0` `77ee2a51e`.

**Limits.** Three jobs, one image, one hour. The origins are CDN edges, probably near the runner (**theory**): this shows
UDP 443 leaves the runner, not that a far host on another port is reached. The lab host listens on UDP 4433 and 4434
today (`lab-host.md` §6); **those ports are not tested**, and the first check run (§4) is that test. The two
clouds differ: a UDP receive buffer of 1 MiB on the Azure job against 4 MiB on AWS, which can move a fill (**theory**), so
every run records its kernel.

## 4 · The workflow (designed, not built)

```
 cloud session ──push──► claude/net-check   (lab/net-client/ask.json: commit to test, series, arms, runs)
                              │  on: push, that branch, that path only; never pull_request
                              ▼
               GitHub-hosted runner, ubuntu-24.04, one job at a time (concurrency group)
                 · where.sh: kernel, buffers, cloud; the round trip to the host (TCP connect to 443, five times)
                 · check.mjs --url "$LAB_HOST_URL?series=<id>" --decoder htj2k   per arm: ts, wasm, &client=ws
                 · scrub: the secret's host, any IPv4 outside private ranges → <host>; refuse to upload if one remains
                              ▼
               the job's summary and an artifact; a cloud session reads both with gh api
```

* **Trigger**: `push` to `claude/net-check`, `paths: lab/net-client/ask.json`. Not `workflow_dispatch`, which needs the file
  on `main`. A push by the owner's account or its sessions starts it; a fork's pull request cannot (no `pull_request`
  trigger, and secrets are not passed to forks anyway).
* **Secret**: `LAB_HOST_URL` (repository secret, the page's address and the series list's path). Logs are readable by any
  signed-in user and redaction "is not guaranteed", so the job prints only the check's own result lines, after the
  scrub of `lab-host.md` §3's kind; nothing writes the URL.
* **What it reports**, per arm and run: the check's verdict (every frame complete, exact and drawn), the first picture and
  the fill's end from the page's own telemetry, the round trip, the cloud and kernel. Runs interleave the arms
  (`CLAUDE.md` §Measurement).
* **Load**: one job at a time, a fill of one series a run; the host's 50 Mbit/s is the ceiling of every throughput number,
  and runs never overlap a job of the host's own runner (the owner's schedule, not enforced here).
* **Certificate**: a CA's certificate on the host (the setup of `lab-host.md` §6 leaves room for one) needs no
  trust step; a self-signed one needs the NSS store of `lab/page-open/README.md`, its certificate from a second secret.
* **Cost**: free on a public repository (§2); about two minutes a job for Playwright's install, as in the probe.

## 5 · What it can claim, and never

| it can show (the host's 50 Mbit/s the ceiling) | it can never show |
| --- | --- |
| the deploy reached from outside the host: T7's "a check with the client off the host" | a phone's CPU, GPU, decoder or memory |
| the viewer exact and complete over a real internet path, both clients | a radio link: Wi-Fi or cellular loss, jitter, handover (T1's loss mix, T8) |
| WebTransport against the WebSocket on that path (part of T6) | a mobile network's or an office's UDP filtering (T6's field failure rate) |
| first picture and fill on a datacenter path at its round trip | which region it ran in, or a fixed one: GitHub names none, and AWS or Azure varies by job |

So it answers reachability and the product's correctness across a real path, and gives a second, fixed-kind client for
timings on that path. Every transport choice the phone decides (T1, T2's real round trips, T8, T11) stays with the phone.

## 6 · What this adds and removes

Adds, when built: one workflow and `lab/net-client/`, one secret. Removes nothing; it replaces no phone cell. The probe
workflow stays on `claude/net-client-actions` and is not proposed for any release.
