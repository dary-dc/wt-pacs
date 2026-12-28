# The viewer on a new machine, from one page

Part of [`deploy-from-zero.md`](../deploy-from-zero.md) §8, 2026-12-23. **Decides:** whether someone with a new machine
and a name gets the viewer running from one short page, with only what runs left on it, nothing of the product changed
and nothing it does left out. **Protocol:** [`deploy/NEW-MACHINE.md`](../../../deploy/NEW-MACHINE.md), each step a command,
a check and an undo, run from its own blocks by `.github/workflows/new-machine.yml` (the page's §What the proof ran).

## What the page is

A fresh Ubuntu 24.04, nothing on it: Docker and certbot from Ubuntu's packages, the ports in ufw when it is on, certbot's
certificate copied for uid 10001 with a deploy hook, the series copied, the io_uring profile, then the two images as they
are, two `docker run` with the environment, mounts, ports and health checks `deploy/compose.yml` and `compose.host.yml`
give them: the server on the host's network, the web image's own nginx publishing TCP 443. No nginx, clone, compose or
compiler on the host. **15 commands** from step 1 to step 7, after the 8 settings and the session block (three functions,
one paste); the update 5 lines (4 until `NEW`'s io_uring profile was fetched, 12-23), the way back 4, dropping the old 3. The page's table holds what the usual deploy gives
against this page and [`BY-HAND.md`](../../../deploy/BY-HAND.md); two things are left out, each with its reason (the
transport on UDP 443, the optimal-quality pair), and deploys from a session.

## Run (2026-12-23)

**Run 51408384061 at `532783ff5`**; raw rows `claude/work-ledger`,
`docs/queue/BY-HAND-ANY-HOST/run-51408384061/`. On each runner, Docker, containerd, runc and nginx purged and
autoremoved first, the before-snapshot taken (every package and version, files under `/etc/wt-pacs`, `/srv`,
`/etc/letsencrypt`, `/var/lib/docker`, `/var/lib/containerd`, `/etc/docker`; `docker`, `certbot`, `nginx` on the path;
listeners on 80, 443, 4433, 8765; `ufw status verbose`), then install at `d38be878b`, the renewal, the update to
`f893d7743`, a team's and an automated visit report, the way back, two more, the update again, the old ones dropped,
one more, every undo, and the snapshot again.

| runner | ufw | cores | reports | page, renewal, update, way back | from `docker stop` to `web healthy` | machine after undo |
| --- | --- | --- | --- | --- | --- | --- |
| x86-64 | off | `--cpus 2` | 1 | passed; Chromium drew the series over WebTransport and the WebSocket, 3 of 3 frames exact each | 8.6 s, 6.6 s | as found |
| ARM64 | on | `--cpuset-cpus 2,3` | 1 | passed | 6.7 s, 6.6 s | as found |
| x86-64 | on | `--cpus 2` | 0 | passed, `/visit-report` 404 | 8.9 s, 7.1 s | as found |

All *measured*. Docker 29.1.3 and certbot 2.9.0, Ubuntu 24.04's. The page served over HTTP/2; the transport file named
`https://viewer.test:4433/id/…` with an empty `cert_sha256`; the renewed leaf was the one served on 4433 and on 443 after
the hook, which did nothing for another lineage; the team's reports were kept across the update and the way back (3
lines at the end, none of the automated ones). The downtime figures are each rounded up to `healthy`'s next 2 s poll:
the page and the transport are both down for those seconds, against BY-HAND's 4.2 s of the transport alone.

**What the runs corrected.** Run 51405234050: every block passed, but step 6's undo was two blocks, run reversed, so the
reports' volume was removed before its container (one block now). Run 51406126291: after the undo `runc` stayed
installed (`apt-get purge --autoremove docker.io` left it on both platforms), so step 1's undo names `containerd` and
`runc`; the proof's own browser packages had been installed after the before-snapshot (now before).

**Limits.** GitHub's 4-core Ubuntu 24.04 runners, loopback only (`viewer.test` in `/etc/hosts`): no other machine, no
provider firewall, ufw's rules applied but not crossed. **A test authority's certificate stands for certbot's**: the
`certificate` and `certificate-undo` blocks (`certbot certonly --standalone`, `certbot delete`) are not run, nor
`certbot renew --dry-run`; that certbot asks on TCP 80 and renews by its timer is *theory* from its documentation. The
151-byte smoke series and a 3-frame grey series; images of two commits of `claude/release-v0`. Docker's iptables chains
left after the undo are not in the snapshot (the page says they stay until a reboot, *theory*).

## The update's io_uring profile (2026-12-23)

**Decides:** whether an update by the page runs the new commit under the new commit's seccomp profile, as the usual
deploy does with its checkout. **Found** by the page's review: step 5 fetched the profile at `COMMIT` and the update
started `NEW` with that file. **Changed:** one line in the update, `NEW`'s profile fetched before the old containers stop;
the way back unchanged. Also from that review: compose's health `timeout` and `retries` given to both containers;
Ubuntu 24.04 named; the undo's claim narrowed to what the snapshot compares. And from a run by hand in a real shell: a
pasted `apt-get install` takes the lines pasted after it as its input, so step 1's install is a block alone with that
said, `NEEDRESTART_SUSPEND=1` on it, and the undo's purge is one command (*observed by hand*, not by the proof: it runs
the blocks as one script). **Protocol:** as above, plus, before the first update, the profile on disk marked
(`defaultErrnoRet` 38; the two commits' profiles are the same file, so this stands for a `NEW` whose profile differs)
and both containers recreated under it; after the update the server must hold a profile with `io_uring_setup` and
without the mark (`docker inspect`'s `HostConfig.SecurityOpt`), after the way back the marked one. Run 51418781234 at
`6c239ded5`; raw rows `claude/work-ledger`, `docs/queue/BY-HAND-ANY-HOST-FIX/run-51418781234/`.

| runner | ufw | reports | marked, then `NEW`'s, then the marked again | from `docker stop` to `web healthy` | machine after undo |
| --- | --- | --- | --- | --- | --- |
| x86-64 | off | 1 | held as expected; Chromium 3/3 exact over WebTransport and the WebSocket | 8.5 s, 8.4 s | as found |
| ARM64 | on | 1 | held as expected | 8.6 s, 6.6 s | as found |
| x86-64 | on | 0 | held as expected | 8.7 s, 8.6 s | as found |

All *measured*: the old container keeps the profile it was created with (Docker's client sends the file's contents,
stored compacted in the container), so the way back needs none. **The mutant**, the update's new line removed
(`claude/new-machine-fix-mutant-profile`, run 51418819884, x86-64 alone): red at the first `profile new`, the updated
server holding the marked profile; log in `docs/queue/BY-HAND-ANY-HOST-FIX/mutants/`. **Limits:** as above; the profiles
differ by the mark, not by a call a server needs, so a `NEW` denied a call under `OLD`'s profile is *theory*.

## The update after a failed download (2026-12-28)

**Decides:** whether `NEW-MACHINE.md` §Update, typed into a shell without `set -e`, leaves the running page and
transport alone when a download fails, and can then be typed again. **Read**, not run, first: the block's lines were
separate commands, so a failed pull or profile download went on to stop both containers and start `NEW`. **Found** by
the by-hand proof: the raw host answered 503 to the profile's download in three cells (run 52201535650). **Changed:** the
form `BY-HAND.md` §Update was given (draft PR 1087): one `&&` command, every download before the first `docker stop`, the
profile downloaded to a `.next` file moved into place, the loop over the two containers written out. **Protocol:** the
page's proof (§Run) plus one cell, x86-64, ufw off, reports 1: after the marked profile, the first update meets the raw
host failing the profile's download as curl 8.5.0 `-f` does on a 503 (exit 22, the `-o` file untouched; a shell function
stands in for curl that once), the block typed under `set +e` (a subshell running it line by line), then typed again;
both containers' id, start, state and image and the profile's SHA-256 are compared with before the failure, and no
`-previous` container may exist. Every other step as before. Raw rows `claude/work-ledger`,
`docs/queue/NEW-MACHINE-UPDATE-STOPS-ON-FAILURE/` (each run's job log of the new cell beside its artifacts; in the first three runs the new cell's artifact shared the
first cell's name, so its log is the record).

| run, commit | the block | after the failed download | typed again | the other three cells |
| --- | --- | --- | --- | --- |
| 52208305684, `5b812c0b2` | as it was | red: 1 ms after curl's exit 22, `docker stop wt-pacs-web`; both replaced, `NEW` started from the marked profile still on disk, and the check passed (the block "ended in success") | red: both renames refused (`-previous` exists), both containers stopped, `docker run` refused (`wt-pacs-server` exists): page and transport down | green |
| 52208412909, `0e038a1c6` | one command | green: both containers and the profile as before | green; then the way back, the update again, the old ones dropped, every undo, the machine as found | green; 6.5 to 6.6 s from `docker stop` to `web healthy`, twice each |
| 52208416768, mutant | the `&&` after `mv` dropped | red, as the old block | red | green |
| 52209007592, `46e6d3e4d` | one command, the new cell's artifact named apart | green | green; 8.4 s, 6.4 s; the machine as found | green, Chromium 3/3 exact over both; 6.6 to 8.7 s; each machine as found |

All *measured* on GitHub's runners; the mutant is on `claude/new-machine-update-stops-on-failure-mutant` (`5b9fd2b28`).
**Limits:** the stand-in fails once and leaves the file untouched, as curl `-f` does on an HTTP error; a download cut
mid-body (a partial file) is what the `.next` file is for and is *theory*, not run; a failed `docker pull` stops the
block at its first line by the same `&&` and was not run; nothing was typed into a real terminal, so a paste's own
behaviour (step 1) is not covered.
