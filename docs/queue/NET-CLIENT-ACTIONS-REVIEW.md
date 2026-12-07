state: done
started: 2026-12-07 18:21 UTC
heartbeat: 2026-12-07 18:24 UTC
by: jTtT2zKL
outputs: findings in this file; nothing changed on claude/net-client-actions (77b992d00), read whole: docs/design/net-client-actions.md, .github/workflows/net-probe.yml, lab/net-client/{probe.mjs,where.sh,rows/2026-12-07.txt}, the docs/lines/transport.md entry.
## Result
**No blocker.** Two findings that should be fixed when the workflow is built (M1, M2), four nits. Blind: read from the branch, the docs and the run's logs.

**Sources, every one opened 2026-12-07 ~18:30 UTC** (docs.github.com through its article API; github.blog). All twelve quotes are verbatim on
the pages named: free use on public repositories ("Usage limits, billing, and administration" and the Actions *billing-and-usage* concept page);
6 h a job and the Free plan's 20 concurrent jobs (*Actions limits*, a table row, so a paraphrase in the quote column, n4); 4 CPUs, 16 GB,
ubuntu-24.04, passwordless sudo (*GitHub-hosted runners* reference); "AWS or Microsoft Azure", 70 kbit/s and the /etc/hosts block list
(concepts page); the IP-range sentence (reference); workflow_dispatch's default-branch rule and push's GITHUB_SHA (*Events that trigger
workflows*); forks get no secrets (*Using secrets*); redaction "not guaranteed" (*Secrets*); logs need a signed-in account (*Using workflow
run logs*). The 2026-10-28 changelog ("GitHub Actions adds multi-cloud compute to improve reliability") says what is claimed: standard 2- and
4-core Linux jobs, Free plans automatic, "additional outbound IP addresses", api.github.com/meta. No page mentions UDP or QUIC: confirmed.

**The probe, re-derived from run 47864930072's logs** (gh api …/actions/jobs/<id>/logs, 3 jobs, success, push of 52425c7f8): every line of
rows/2026-12-07.txt matches its job's log; image ubuntu-24.04 20261129.29.1 in each. The method holds: `--origin-to-force-quic-on` and the
navigation's own `nextHopProtocol` = h3, so a pass cannot be a TCP fallback. **The CI claim holds**: gate.yml's deploy job (ubuntu-24.04,
same image version, run 47860166609) runs check.mjs --url on the deploy image with the ts and the wasm clients, both WebTransport, green on
claude/release-v0 77ee2a51e. **Nothing names the host**: no address in the branch's files (the one IPv4 is the public resolver in where.sh),
none in the rows or the probe's logs.

**M1, a claim corrected by the logs.** §5 says it can never show "which region it ran in … GitHub names none"; each job's log header
(*Runner Image Provisioner*) names it: `Region: us-west-2` on both AWS jobs, `Region: southcentralus` on the Azure one (and on the gate's
deploy job, us-west-2). The docs name no region; the run records one. Correct §3's table (a region column) and §5's row to "a region it
cannot choose; recorded from the job log", and have the built workflow's reader keep it beside the kernel. It also places the probe:
one AWS region and one Azure region, US, so "CDN edges near the runner" is US-edge, still theory.

**M2, the secret's reach.** A repository secret is readable by a push-triggered workflow on **any** branch of the repository, cloud
sessions' branches included; §4's protection is only that nobody else can push. An Actions environment with a deployment-branch rule
narrows it to the one branch: "Secrets stored in an environment are only available to workflow jobs that reference the environment";
"Selected branches and tags: Only branches and tags that match your specified name patterns can deploy to the environment" (*Deployments
and environments*, opened 2026-12-07). Recommend LAB_HOST_URL as an environment secret on claude/net-check only. A fix for LAB-HOST-BUILD's
workflow, not a blocker of a design nothing yet runs.

**Nits.** n1: the negative control (cloud session, http/1.1, 0 of 1) has no pushed row; add its line to rows/. n2: the scrub must take
stderr too (`2>&1 | scrub`, pipefail): Playwright's navigation errors print the URL, and masking covers only the secret's whole string,
not its host inside a rewritten URL. n3: §3, §4 cite lab-host.md §3 and §6 on claude/lab-host, still under review (LAB-HOST-DESIGN-REVIEW);
and UDP-PORT-REACH may move the transport to UDP 443, which would make the probe's own port the one that matters: one line pointing there.
n4: the 20 jobs is a table cell, mark it so.

**Scope**: the page's claims stay inside its evidence: 3 jobs, one image, one hour, UDP 443 to CDN edges only; 4433/4434 to a far host
untested and said so; the 50 Mbit/s host the ceiling of every timing; phone, radio, carrier filtering left to the phone. Held.

**For the owner, in plain words.** I re-checked the page that proposes GitHub's free build machines as a second test client for your
lab host. Every GitHub sentence it quotes is really on GitHub's pages, the test it ran says what it claims (all three machines really used
QUIC, the protocol WebTransport rides on), and nothing in it reveals your host. Two things to fix when the workflow is built: the page says
we can never know where a machine ran, but GitHub's own job log prints the region (two in Oregon on AWS, one in Texas on Azure), so each run
can record it; and your host's address should be kept as a secret only one branch can read, which GitHub supports, rather than one every
branch can. Nothing for you to decide.
## Resume
Done. M1 and M2 belong to whoever builds the workflow (LAB-HOST-BUILD or a row after it); no fix row appended, as there is no blocker.
