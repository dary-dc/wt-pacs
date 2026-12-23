state: done
started: 2026-12-23 14:03 UTC
heartbeat: 2026-12-23 14:07 UTC
by: zrwaeq55
outputs: docs/queue/DEPLOY-TWO-PROGRAMS-REVIEW/findings.md on claude/work-ledger; PR 740 at 14ca74815 reviewed, not merged

## Plan

Blind review (queue-measure-2026-12-22 §Reviews) of DEPLOY-TWO-PROGRAMS: `claude/deploy-from-zero` 14ca74815 against its
parent c2f1663b8, PR 740. Documents only, so: (1) the brief's four parts and the owner's decision each answered, nothing
outside the brief changed (diff read against the parent); (2) every *counted* and *measured* claim rerun from the tree
(the six files and their bytes from `deploy/`; the CSP's one transport origin; the list's one port; the server's flags
and `WT_URL`; the affinity measurement if the container allows `taskset`); (3) the nine by-hand steps read against
`deploy/` files for a step that cannot work; (4) theory labelled, no host or product name; (5) the gate's line-doc size
and links on a scratch merge onto `claude/release-v0`. Simpler forms looked for. Ends "ready to merge: branch, commit"
or fix rows appended to the queue file. Output: `docs/queue/DEPLOY-TWO-PROGRAMS-REVIEW/findings.md` here; not merged.

## Resume

2026-12-23 14:06 UTC: read 14ca74815 against c2f1663b8 and deploy/; counted claims rerun (6 files 27669 B; taskset 1/2/3/4 -> 1/2/3/4); scratch merge onto release-v0: line docs pass, links 3 unresolved = base's; found B1 (server_name _), M1 (http2 on needs nginx 1.25.1); next: findings.md, fix rows
2026-12-23 14:03 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/deploy-from-zero` `14ca74815` (PR 740) against `c2f1663b8`: two fixes first, then ready to merge. Not merged. Findings: `docs/queue/DEPLOY-TWO-PROGRAMS-REVIEW/findings.md`.
B1: `server-alone.md` step 8 keeps the template's `server_name _;`. nginx sends a request whose Host matches no server name to the port's default server (*sourced*, nginx.org). So on a host that already serves its own sites, `<name>` reaches one of those sites, not the page.
M1: step 8's `http2 on;` needs nginx 1.25.1 (*sourced*). A host's older nginx fails `nginx -t`, and the step names no version floor.
m1 to m6, wording only: where `.env` lives once each release is its own folder; checking H6 against `main` drops the `claude/release-v0` commits that today's `deploy.sh` admits; series kept under the page's root, and going back over the same folder; one claim not labelled; two paths not listed; possible name collisions in the host's `http {}`.
Rerun here: the six files total 27 669 bytes (*counted*). Every cited code line says what the page says. `available_parallelism` under `taskset` of 1 to 4 cores gave 1 to 4 (*measured*, a 4-core cloud container, rustc 1.97.0; Docker's `--cpuset-cpus` not run).
Gate on a scratch merge onto `claude/release-v0`: line docs pass; links leave 3 unresolved, the same three as the base. No CI run exists on `14ca74815`. The line doc is not touched here: this review pushes to no branch, and the fix row updates it.
Appended: DEPLOY-TWO-PROGRAMS-FIX and DEPLOY-TWO-PROGRAMS-FIX-REVIEW.
For the owner, plainly: your decision is recorded correctly, and every count checks out. Two lines in the "our server beside your own nginx" steps would fail on a real host: the site answers to no name, and it assumes a recent nginx. Both are one-line fixes, now queued.
