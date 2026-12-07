state: started
started: 2026-12-07 21:56 UTC
heartbeat: 2026-12-07 22:24 UTC
by: Y1KUzv7X
outputs: claude/net-check 420e19da2 (from claude/release-v0 77ee2a51e), pushed; dry run 47933669641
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
Pushed claude/net-check 420e19da2; gate --quick green locally. The dry run is run 47933669641. Next: when it completes,
lab/net-client/read.sh 47933669641 >> lab/net-client/rows/2026-12-07.txt on claude/net-check, check the lab-host environment
exists (gh api repos/dary-dc/wt-pacs/environments), push, then the Result here and state done.
