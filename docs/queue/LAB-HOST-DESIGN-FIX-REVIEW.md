state: done
started: 2026-12-07 23:59 UTC
heartbeat: 2026-12-08 00:04 UTC
by: odYsG2St
outputs: this file (findings); claude/lab-host (docs/lines/transport.md, the review noted); nothing appended to the queue (no blocker); nothing built
## Resume
Done 2026-12-08 00:04 UTC. Reviewed claude/lab-host at 916f67c68 (docs/design/lab-host.md) against docs/queue/LAB-HOST-DESIGN-REVIEW.md.
Next: LAB-HOST-BUILD (its needs now met), carrying m1 and n1-n5 below into the runner, the page and the setup block.

## Result
1. **B1 closed.** The host holds no credential for wt-pacs; its token writes `wt-pacs-lab` alone. The fix's two
   theory rows are now sourced, and the choice of a fine-grained token stands. Re-enabling Actions there needs
   Administration write, which the token does not have.
2. **B2 closed.** `kernel.sh` reports nothing that names a cloud. The kernel flavour and the provider's name are on the
   scrubbed list.
3. **No blocker, so no -FIX-2 row.** One minor issue for the build (m1): pasted into a terminal without bracketed paste,
   step 4's `read -rs` takes the next pasted line as the token. Five nits (n1-n5). The setup block's renewal hook relies on
   `COMPOSE_PROJECT_NAME` in `deploy/.env`, and that now **holds** (tested below).
4. **Nothing else changed**: 53e293564..916f67c68 touches the page and the line doc only, and each change answers a
   finding. The page writes no address, name or provider.
5. *Fixtures and limits*: docs.github.com was refused here (proxy 403, the fetch tool ENOTFOUND), so the docs were read
   from their public source repository, `github/docs` at `main`, 2026-12-08: the same text and the permission tables'
   data files. Compose was checked with v5.7.1 (`config` only, no daemon), not the host's packaged v2. The paste was
   tested in a pty, bash 5.2.21. No host was used.

**For the owner, in plain words.** The fix holds. The VM can no longer touch your code, and GitHub's own pages confirm
it, including the two lines the fix could not check. The provider's name no longer appears in a report. One practical
point for the build's setup script: when it asks for the token, run it as a file or paste that step on its own, or the
token prompt can swallow the next line. The build can start.

## Findings

Fixtures and scope: the page at 916f67c68; `claude/release-v0` at its tip of 2026-12-08 00:00 UTC for `deploy/` and
`.github/workflows/`. Sources read 2026-12-08 from `raw.githubusercontent.com/github/docs/main` (the docs' source, which
docs.github.com renders) and `docker/docs/main`, because docs.github.com is refused here. No host was used.

**B1, closed.** Each row of §4's table checked against the source:
* *Fine-grained token*. "Each token can be further limited to only access specific repositories for that user or organization."
  and "Tokens always include read-only access to all public repositories" (*Managing your personal access tokens*). The
  merge rows hold: `fine-grained-pat-permissions.json` lists under Contents, access write, `PUT .../pulls/{pull_number}/merge`,
  `.../merge-async`, `POST .../merges` and `POST .../dispatches`. On wt-pacs-lab with Actions off, a dispatch starts
  nothing. "Contents: read and write, nothing else" is true apart from Metadata read, which every token carries (n5).
* *GitHub App*. Its two theory cells are now **sourced**. "The installation access tokens can be scoped to single or multiple
  repositories" and "Install your GitHub App on the repositories it needs to act upon" (*Managing deploy keys*, §GitHub App
  installation access tokens). The Apps' table (`server-to-server-permissions.json`, Contents) has the same merge rows, with
  `server-to-server: true`. "Installation access tokens expire after 1 hour". The verdict, the token's reach with more
  machinery, stands.
* *Deploy key*. "an SSH key that grants access to a single repository" and "You can't reuse a deploy key for multiple
  repositories" are **sourced**. "Deploy keys with write access can perform the same actions as an organization member with
  admin access, or a collaborator on a personal repository". So "merges a pull request: not by the API" understates it: it
  merges by pushing to the base branch, as a collaborator can. This does not matter on wt-pacs-lab. Also sourced: "Deploy
  keys are credentials that don't have an expiry date" (the removed renewal); and GitHub's own advice beside them, "For
  enhanced security and fine-grained control over repository access and permissions, we recommend using a GitHub App
  instead". The token stays the right choice: same reach as an App, less machinery, HTTPS.
* *Actions off on wt-pacs-lab*. `PUT /repos/{owner}/{repo}/actions/permissions` needs **Administration** write, so the
  token cannot switch Actions back on. The "Workflows (**theory**)" line is supported by GitHub's own token template,
  "Includes permission to edit workflow files for Actions - remove `workflows:write` if you don't need to do that". With
  Actions off it no longer matters.
* Nothing reaches wt-pacs from the host: no credential is stored for it, and the credential helper is set in the results
  clone's local config alone (§6 step 4).

**B2, closed.** `kernel.sh`'s fields (sysctls, `ethtool -k`'s offload lines without the interface, `uname -r | cut -d- -f1`,
`nproc`, `MemTotal`) carry no cloud name. `FLAVOUR=$(uname -r | cut -d- -f3-)` gives the flavour and blanks `generic`. The
provider's name and the flavour are scrubbed case-insensitively and checked again in the second pass. See n1 and n2.

**m1 (minor, for the build's setup block): `read -rs TOKEN` in a pasted block.** Tested in a pty (bash 5.2.21, `--norc`).
With plain paste, `read` consumed the next pasted line: `TOKEN` held `echo next-line-ran`, and that line never ran. In the
block, that is the `credential.helper` line, so the credentials file would hold the wrong text and the helper would never
be set. With bracketed paste (bash 5.2's default, if the terminal supports it), `read` waited for the typed token, but
showed no prompt. Fix: `read -rsp 'token for wt-pacs-lab: ' TOKEN`, and either run the block as a file (`sudo bash
setup.sh`) or paste step 4 on its own. Also checked: `printf … | install -m 0600 -o … /dev/stdin <file>` writes the file
(coreutils 9.4, Ubuntu 24.04's).

**Setup block, read as a fresh host.** Apart from m1, the order holds. Packages come first, then the boot rules before
Docker exists. `iptables-persistent`'s noninteractive install saves the empty rules, which step 2 overwrites (**theory**).
The clones are owned by labrun. The certificate step uses port 80, which is open in both firewalls. `deploy/.env` holds
the variables `renew.sh` reads (`WT_URL`, `TLS_DIR`) and the ones compose interpolates. `renew.sh` is mode 755 and
resolves its link to the clone. **`COMPOSE_PROJECT_NAME` from `deploy/.env` holds** (no longer theory): with the file,
`docker compose -f <clone>/deploy/compose.yml config` gave `name: wt-pacs` from `/` as well as from the clone; without it,
`name: deploy`. Docker's docs list it second in precedence after `-p` (*envvars.md*). So `renew.sh`, which passes no `-p`,
restarts the containers `deploy.sh` started. `chown 10001` matches `deploy/README.md`. The images are named
`wt-pacs-server` and `wt-pacs-web`, as `deploy.sh` tags them. Not tested: `sudo -u labrun git …` run from root's home
(this environment refused the user creation).

**Nits, for the build.**
* n1: a cloud's default hostname, its FQDN (`hostname -f`) and resolv.conf's search domain can name the provider or its
  plans (**theory**). `hostname` is scrubbed, but the other two are not. Add them to the list.
* n2: name the keys the scrubber takes from `/etc/wt-pacs-lab/env` (the five `LAB_*` values that identify the host).
  "each value" as written would also replace `LAB_SRC` and `LAB_RESULTS` and leave four placeholders for seven values.
* n3: the second pass's IPv4 check does not list `0.0.0.0`, `169.254/16` or `100.64/10`, and a naive pattern matches
  four-part version strings. It fails closed (no push), but match octets of at most 255 and allow those ranges, or expect
  false refusals.
* n4: the image workflow copies `actions/setup-node` (pinned, `node-version: 22.22.0`) as well, since `fetch_xxh3.sh`
  runs `npm pack`. The gate's deploy job does this before it.
* n5: the token's permissions, "Contents read and write; Metadata read (always included)". Infinite lifetimes are allowed
  ("Infinite lifetimes are allowed but may be blocked by a maximum lifetime policy"), so 90 days is a choice. The page
  should say so.

**Page lines the build updates when it next edits the page**: the App's and the deploy key's theory cells and §8's "not
opened here" are sourced above. The deploy key's merge cell becomes "yes, by a push to the base branch (it acts as a
collaborator)". `COMPOSE_PROJECT_NAME`'s theory becomes the test above.
