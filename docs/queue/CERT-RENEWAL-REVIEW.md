state: done
started: 2026-12-06 04:11 UTC
heartbeat: 2026-12-06 04:27 UTC
by: eH2pUupX
outputs: findings in this file; not merged; CERT-RENEWAL-FIX and CERT-RENEWAL-FIX-REVIEW appended to docs/queue-2026-11-30.md
## Resume
Done. Findings below; CERT-RENEWAL-FIX and CERT-RENEWAL-FIX-REVIEW appended to `docs/queue-2026-11-30.md` (HEALTH-PROBE now waits
on the re-review). The release line doc lives on `claude/cert-renewal`, which this review does not push: the fix row updates it.

## Result
1. **Two blockers**, so the fix loop: CERT-RENEWAL-FIX, then CERT-RENEWAL-FIX-REVIEW; nothing merged, PR 500 stays a draft.
2. **B1 (measured)**: the hook installed by the README's symlink fails at every renewal (`deploy/.env` not found, exit 2); a
   one-word fix (`readlink -f`) was probed and works.
3. **B2 (derived from certbot's documentation, quoted)**: certbot runs the hook for every certificate on the host, so another
   site's renewal would replace wt-pacs' certificate with one for another name.
4. **Holding**: the timer only for the minted certificate; six mutants re-run here, all killed; gate `--quick --no-browser` green,
   48 steps, at `7a67fdade`.
5. **Fixtures and limits**: one cloud container, stub docker and chown, no certbot, no nginx, no docker daemon; the swap run's
   rows were read, not re-run.
6. **For the owner, in plain words**: the new renewal script does the right thing when called directly, but the way the README
   tells you to install it (a link in certbot's hook folder) makes it look for its settings in the wrong folder, so it would
   fail silently-ish at each renewal and the old certificate would stay until it expired. Separately, certbot calls every
   script in that folder for every certificate it renews, so if the same machine renews a certificate for anything else, the
   script would copy that one in and break the site. Both are small fixes; a fix row is queued, then a second review.

## Findings

Reviewed blind from CERT-RENEWAL's status file and the branch (session eH2pUupX wrote none of it). Two blockers.

**B1. The hook as the README installs it fails at every renewal.** README step: `ln -s "$PWD/deploy/renew.sh"
/etc/letsencrypt/renewal-hooks/deploy/wt-pacs`. `renew.sh` does `cd "$(dirname "$0")/.."`; through the symlink `$0` is
`/etc/letsencrypt/renewal-hooks/deploy/wt-pacs`, so it lands in `/etc/letsencrypt/renewal-hooks` and `sed` cannot read
`deploy/.env`. *Measured* (this container, a symlink in a temp hooks folder, `deploy/.env` present in the clone, a stub docker):
`sed: can't read deploy/.env: No such file or directory`, exit 2, nothing copied, nothing restarted. `renew_test.sh` runs a copy
of the script by its own path, so it cannot see this. *Probe fix*: `cd "$(dirname "$(readlink -f "$0")")/.."` (GNU and busybox
`readlink -f` both resolve it): the same symlinked call then copied the pair, restarted, reloaded, exit 0; `renew_test.sh` still
passes. Needs a test that calls the hook through a symlink from another directory, mutated (drop `readlink -f`).

**B2. Every certificate the host renews is copied in as wt-pacs'.** certbot runs every executable in
`/etc/letsencrypt/renewal-hooks/deploy` for every lineage: "any executable files found in /etc/letsencrypt/renewal-hooks/pre,
/etc/letsencrypt/renewal-hooks/deploy, and /etc/letsencrypt/renewal-hooks/post will be run as pre, deploy, and post hooks
respectively", and `--deploy-hook` is "run in a shell once for each successfully issued certificate, including on subsequent
renewals … $RENEWED_LINEAGE will point to the config live subdirectory … the shell variable $RENEWED_DOMAINS will contain a
space-delimited list of renewed certificate domains" (eff-certbot.readthedocs.io/en/stable/using.html, read 2026-12-06). `renew.sh`
takes any `RENEWED_LINEAGE`, so on a host with a second certificate (another site, a second name) its renewal replaces
`TLS_DIR`'s pair with a certificate for another name and every page fails TLS until the next wt-pacs renewal (*derived* from
the quotes and the script; not run: no certbot here). Fix, the fix row's choice with the reason: (a) the hook exits 0 doing nothing
unless `RENEWED_DOMAINS` holds `WT_URL`'s host from `deploy/.env` (one line; the by-hand call with a directory keeps working);
or (b) bind it to the one lineage, `certbot reconfigure --cert-name $DOMAIN --deploy-hook "$PWD/deploy/renew.sh"` (certbot 2.3+:
"The certbot reconfigure command can be used to change a certificate's renewal options"), in place of the `ln -s`, which also
removes B1's symlink. A test for (a) with `RENEWED_DOMAINS` naming another host: nothing copied, nothing restarted; mutated.

**Minor.**
* m1. With the deploy down (`$D down`) the hook copies the pair, then `exec -T web nginx -s reload` fails and certbot logs an
  error. Harmless (the next `up` reads the new files); say so in §Renewal or skip the reload when web is not running.
* m2. With only web running, `grep -vx web` prints nothing and `$D restart` with no service restarts web too. Harmless; optional.
* m3. The brief's bar is "one restart that drops no reader for longer than the re-dial budget". *Measured* is the bare process
  (108-128 ms); the container's stop and start are *not run* (no daemon). The stop path is sound by reading: `server-start.sh`
  `exec`s `timeout`, PID 1, which forwards SIGTERM to `series-server`, which exits on it (`server/src/main.rs` shutdown_signal);
  Debian's coreutils `timeout 0` disables the timer (the server image is `debian:bookworm-slim`, not busybox). The README already
  labels the container's gap *not run*; keep it so until a host run.

**Checked and holding.**
* Timer only for the minted certificate: `RESTART_AFTER=0` on the supplied branch; `server_start_test.sh` passes and its mutant
  (drop `RESTART_AFTER=0`) is killed.
* `renew_test.sh` passes; mutants re-run here, all killed: drop `grep -vx web`; drop the nginx reload; the key at 0644; drop the
  `TLS_DIR` guard; drop the `chown 10001`.
* Quotes: certbot's `--deploy-hook` text verified verbatim at the source above; nginx's reload text not re-fetched.
* Comment budget ok on the four scripts. No product (Rust, client) file changed; only `deploy/`, `lab/cert-swap/`, the gate's one
  line, docs.
* `lab/cert-swap/rows/2026-12-06.tsv`: 10 `after` rows exit 0 with the serial changed, 2 `bad` rows failed, as reported.

## Gate
`scripts/gate.sh --quick --no-browser` at `7a67fdade`, in a worktree, 2026-12-06 04:27 UTC: **green, 48 steps**, the renewal
hook's step among them; skipped as the gate names: the stacks end to end, the two ingests compared, the web host's check (no nginx).
The container first needed `wasm-pack` (cargo install) and Python `xxhash`, the gate's own prerequisites.
