state: done
started: 2026-12-07 21:56 UTC
heartbeat: 2026-12-07 22:25 UTC
by: Y1KUzv7X
outputs: claude/net-check a2722c696 (from claude/release-v0 77ee2a51e): .github/workflows/net-check.yml, lab/net-client/{ask.json,check.sh,where.sh,rounds.mjs,scrub.py,scrub_test.py,read.sh}, rows/2026-12-07.txt, docs/design/net-client-actions.md (brought from claude/net-client-actions, corrected in place), docs/lines/transport.md, the scrub's test in scripts/gate.sh. No PR (the row's output names none). Dry run: run 47933669641.
## The owner's one-time setup (the `lab-host` environment, NET-CLIENT-ACTIONS-REVIEW M2)
The dry run's job names `environment: lab-host`, so GitHub creates that environment on the first run, with **no rule and no
secret**. Before any secret is in it, give it its branch rule; in this order:
1. github.com/dary-dc/wt-pacs → Settings → Environments → `lab-host` (or *New environment*, name `lab-host`, if it is absent).
2. *Deployment branches and tags* → **Selected branches and tags** → *Add deployment branch or tag rule* → Ref type *Branch*,
   name pattern `claude/net-check` (exactly, no wildcard) → *Add rule*. Leave no other rule.
3. Only then, *Environment secrets* → *Add environment secret* → name `LAB_HOST_URL`, value the page's address as a browser
   opens it, `https://<the host's name or address>/` (no `?series=`: `lab/net-client/ask.json` names the series).
4. Check: Settings → Secrets and variables → Actions shows **no** repository secret named `LAB_HOST_URL` (a repository
   secret would be readable by a workflow pushed to any branch).
Then a session asks a run by changing `lab/net-client/ask.json` on `claude/net-check` and pushing; it reads the run with
`lab/net-client/read.sh RUN_ID`. The host should run the deploy of the `claude/release-v0` commit the branch is on.

## Result
1. **Built**: on a push to `claude/net-check` that changes `lab/net-client/ask.json` (never pull_request, never workflow_dispatch), one
   job at a time in environment `lab-host`: `where.sh` (UDP out, kernel, buffers, five TCP connects to the host), then `rounds.mjs`:
   `check.mjs --url` per arm, ts, wasm and ws, in `lab/order.mjs`'s Williams order, 6 rounds so each arm sits at each place equally.
2. **Scrub** (n2): `check.sh` pipes every line, stderr included, through `scrub.py` with pipefail: the secret whole, its host in any
   case, each parent domain, any global IPv4/IPv6; a secret with no host refused. `scrub_test.py`, 8 claims, in the gate; 9 mutants
   (no `2>&1`, no pipefail, no case fold, no parents, no whole URL, every address masked, no IPv6, refusal removed twice) all killed.
3. **M1**: `read.sh RUN_ID` turns a run's job logs into rows with the region and cloud from the log header; the page's §3 has a region
   column, §5 corrected in place. **M2**: `LAB_HOST_URL` is a `lab-host` environment secret; the owner's steps are above. n1: the
   negative control rerun from this session, 0 of 1 (it failed the tunnel, not http/1.1 as the unpushed line read; both rows kept).
   n3, n4: pointers and the paraphrase mark on the page.
4. **Dry run, measured**: run 47933669641, green, "no host"; one job, Azure northcentralus, kernel 7.0.0-1020-azure, rmem_max 1 MiB,
   UDP 53 out. The `lab-host` environment now exists (deployment 8362303589); its branch rule could not be read from here.
5. Gate: `--quick` green locally; skipped here (no ingest build, GL, nginx): none touches `lab/net-client/`. Nothing ran against a host.
Fixtures and limits: a datacenter path, a region GitHub picks (US so far), the host's ~50 Mbit/s the ceiling; a self-signed host
certificate is not handled; the check's `lab/` hooks come from the branch, so the host should run the same release-v0 commit.

**For the owner, in plain words.** The GitHub test machine is now wired up: when a session changes one small file on one branch,
GitHub opens the real viewer against your host three ways (two WebTransport clients and the WebSocket), takes turns so no one
always goes first, and records whether every frame arrived exact and how long it took. Your host's address never appears in what
it prints: every line is filtered first, and the filter is tested by breaking it on purpose nine ways. I ran it once with no
address set: it finished green and said "no host". To turn it on, four clicks in Settings (above): give the `lab-host`
environment its one-branch rule first, then the address as its secret. Nothing else for you to decide.
## Resume
Done. Review: NET-CHECK-BUILD-REVIEW (already in the table) reads claude/net-check a2722c696, runs python3 lab/net-client/scrub_test.py and
its mutants, and reads run 47933669641's log (gh api repos/dary-dc/wt-pacs/actions/runs/47933669641/jobs).
