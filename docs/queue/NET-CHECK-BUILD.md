state: started
started: 2026-12-07 21:56 UTC
heartbeat: 2026-12-07 22:03 UTC
by: Y1KUzv7X
outputs: claude/net-check (from claude/release-v0), pending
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

## Resume
Built locally, commit 420e19da2 on claude/net-check (from claude/release-v0 77ee2a51e), not pushed yet: the gate is running
(it needs the WASM client built: rustup target add wasm32-unknown-unknown; cargo install wasm-pack --version 0.15.0 --locked;
client/transport/wasm/build.sh; fetch_openjph.sh; fetch_xxh3.sh; then scripts/gate.sh --quick). Next: push claude/net-check
(the push changes lab/net-client/ask.json, so the dry run starts), read its log with lab/net-client/read.sh RUN_ID, write the
owner's setup steps and the result here. If 420e19da2 is lost: the files are .github/workflows/net-check.yml, lab/net-client/
{ask.json,check.sh,where.sh,rounds.mjs,scrub.py,scrub_test.py,read.sh}, the page and rows from claude/net-client-actions.
