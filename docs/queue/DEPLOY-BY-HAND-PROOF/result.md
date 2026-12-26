# The by-hand page on hosts unlike the lab's (DEPLOY-BY-HAND-PROOF, 2026-12-26)

*Decides:* whether `deploy/BY-HAND.md` holds for the candidate on hosts unlike the lab's.
Commit check (*read from git*): `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9` (`claude/release-next`) holds `f85ee6319` and `50aacdd88`.
Images: pulled from ghcr.io by the page's own `docker pull` (no build on the runner): NEW `1a5f52324`, OLD `8d8f81d40`, `f893d7743`, `2c2fc1849`.

## Protocol

`.github/workflows/by-hand.yml` on `claude/deploy-by-hand-proof` (branch commit `6bce333ef`, the page's blocks identical at `1cf0c6cdc`),
pushed by this session. Each cell: a fresh GitHub runner, nginx serving another site (`other.test`) watched every 0.2 s through the whole run;
step 1 of this page between two snapshots (every file under /etc /srv /opt /var/lib /root /tmp /usr/local but the runner's own services':
waagent, snapd, podman, systemd, the agent log; Docker's lists, sockets, nginx's processes, `nginx -T`'s hash). Then the host set up at OLD,
from OLD's own page where OLD is from before the server kept the reports (`58a49f944` for `8d8f81d40`, `6cd68d1ae` for `f893d7743`),
else from this page; a renewal through certbot's hook; this page's `update`, `back`, `update`, `keep`; every `undo` last to first;
the host compared with how it was found. Reports counted after each phase: nginx's `visits.log` and the server's day files.

## Results (*measured*, run 52004986547, all ten cells green; raw rows `run-52004986547/`; earlier runs below)

| cell | runner | nginx | OLD set up by | result |
| --- | --- | --- | --- | --- |
| distro | x86-64 | 1.24.0 Ubuntu | 8d8f81d40's page | green; page and other site h1.1 |
| nginx.org-arm64 | ARM64 | 1.31.11 nginx.org | 8d8f81d40's page | green; page h2 (`http2 on;`), other site h1.1 throughout |
| no-http2-1.28.0 | x86-64 | 1.28.0 source, no HTTP/2 module | 8d8f81d40's page | green, h1.1 |
| no-http2-1.28.2-arm64 | ARM64 | 1.28.2 source, no HTTP/2 module | 8d8f81d40's page | green, h1.1 |
| from-f893d7743 | x86-64 | 1.24.0 | f893d7743's page (INNER) | green |
| this-page | x86-64 | 1.24.0 | this page at 2c2fc1849 | green; profile marked and carried as before |
| no-reports (`VISIT_REPORTS=0`) | x86-64 | 1.24.0 | this page at 2c2fc1849 | green; 404s, nothing kept |
| listen-http2-bbr | x86-64 | 1.24.0 | 8d8f81d40's page | green; other site `listen 127.0.0.1:443 http2 ssl`, `LISTEN="127.0.0.1:443 http2"`: page h2, other site h2 before, during, after; banner `transport=congestion=bbr` |
| one-core-loaded (`--cpuset-cpus 0`, a loop 50 % on core 0) | x86-64 | 1.24.0 | 8d8f81d40's page | green; see below |
| managed | x86-64 | 1.24.0, every file under /etc/nginx immutable | 8d8f81d40's page | green; the site added 4 times (install, update, back, update) and removed once by the stand-in program only, no signal from the page; the site rendered beforehand without root or nginx is the one the host renders (`cmp`) |

* **Step 1 changes nothing:** before and after equal in all ten (`read-only.txt`: 311 229 to 720 233 lines each).
* **Without the transport during an update:** 4.1 to 4.3 s from `docker stop` to `healthy` (polled every 2 s), every cell; the other site answered the same throughout (one distinct answer in `watch.log`) and the host ended as found, every cell.
* **Reports on a host set up when nginx kept them** (both OLD pages): `visits.log` 1 line after OLD; after `earlier` and the update the day file 1, `visits.log` still 1; after the way back nginx keeps again (`visits.log` 2, root-owned, the folder now 10001 `0700`); no automated report kept.
* **One core half filled against two** (8 visits, 300 frames of `grey-16.j2c`, 11.5 MB, Chromium pinned to cores 2,3, order B A A B A B B A, on one runner each time): every frame exact in all 16. Run 4: fill median 397 ms (A) vs 409 ms (B), first exact 191 vs 219 ms. Run 5 (a slower runner): 669 vs 670 ms, 310 vs 317 ms. No difference measured; where it saturates: the browser (software GL, two cores), not the server, so this says nothing of a fill the server limits. `cores.tsv`.
* **The server's log:** `json-file`, no options (Docker's default); 3 651 bytes after a start and two visits (12 lines: the banner, one `session reads` line a visit, two `session ended` warnings), 2 910 after a start and one; health results are held in the container's state (2 to 5), not the log. *Derived:* under 1 MB a day at 1 000 visits.
* **http2 on these nginx:** `http2 on;` refused by 1.24.0 and by 1.28.0 without the module, accepted by 1.31.11 (*measured*, "What this nginx makes of http2"); a legacy `listen … http2` site beside the other one turned it from h1.1 to h2 on 1.24.0 and 1.31.11 (1.31.11 warns it deprecated).

Earlier runs on the branch (faults found, then fixed): 52002415287 and 52003036705 (proof noise; and, *measured* in 5 cells: after the update from
`8d8f81d40`/`f893d7743` the server answered a team's report 204 and kept none, the folder uid 33 `0700`; the way back's `check` failed on an empty
`reports_url`), 52003703478 (the way back's check report kept by `8d8f81d40`'s nginx, whose regex needs a comma after `"automated"`), 52004355361
(8 of 10 green; two stopped on runner-agent noise in the snapshot). Limits: GitHub's standard runners, loopback only, a CA of the run's own,
one series, Chromium only, no firewall, no reboot, a stand-in for the managing program, times only between arms on one machine.

## Rerun 2026-12-26 21:30 UTC

Run 52006604672 at the branch's final `e341c5da2` (step 1's snapshot lists folders without their time, which a runner's passing temp file moved in run 52005898222): all ten cells green.
