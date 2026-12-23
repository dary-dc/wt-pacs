# DEPLOY-TWO-PROGRAMS-FIX-REVIEW: review

Blind review, 2026-12-23, of `claude/deploy-from-zero` at `aac8a5790` (PR 740, draft, into `claude/release-v0`) against
`14ca74815`, the commit DEPLOY-TWO-PROGRAMS-REVIEW read. The brief: B1, M1 and m1 to m6 closed as
`docs/queue/DEPLOY-TWO-PROGRAMS-REVIEW/findings.md` asks, nothing else changed.

**Verdict: ready to merge: `claude/deploy-from-zero`, `aac8a5790`.** No blocker, no major; two minors (wording) for the
gathering row. Not merged here (the row's table line).

## Nothing else changed

`git diff --stat 14ca74815 aac8a5790`: three files, 25 lines added and 8 removed. `docs/design/deploy-from-zero/server-alone.md`
(B1, M1, m3, m4, m5, m6), `docs/design/deploy-from-zero.md` §6 (m1, m2), and the entry for this work in `docs/lines/release.md`. Every hunk belongs to one of
those findings. No code, template or script is touched.

## Each finding

* **B1 closed.** Step 8 now runs `sed -i 's/server_name  _;/server_name <name>;/'` on the rendered file. It also says that
  `<name>` must not already be a `server_name` of the host's sites. *Rerun* (this cloud container, Python's `str.replace`
  standing in for `envsubst`, which is not installed here): the template at `aac8a5790` was rendered with the seven
  variables. The `sed` found its one `server_name  _;` (two spaces, `wt-pacs.conf.template:39`), and the result was
  `server_name n.example;`. No `${…}` was left. The second `limit_req_zone` is keyed on `$server_name`, and a name
  there still works. *Sourced*, fetched from nginx.org on 12-23, verbatim: "nginx tests only the request’s header field “Host” to
  determine which server the request should be routed to." (*How nginx processes a request*).
* **M1 closed.** The floor is named, and the older form is given. *Sourced*, nginx.org on 12-23: `ngx_http_v2_module`,
  under "Syntax: http2 on | off;", reads "This directive appeared in version 1.25.1."; `ngx_http_core_module`, `listen`, reads "The http2 parameter
  (1.9.5) configures the port to accept HTTP/2 connections." Both match the page.
* **m1 closed.** `.env` sits outside `releases/` and is linked in. Certbot's hook links to `current/renew.sh`. The clone steps are named. At
  `aac8a5790`, `deploy/deploy.sh:13-14` is the branch test, `53-54` the fetch and refusal, and `80` the checkout.
* **m2 closed.** §6 says the compare API admits `main` only, and that this drops the `claude/release-v0` commits that `deploy.sh:13-14` admits.
* **m3 closed.** The series move to `/srv/wt-pacs-studies`, outside the page's root, and step 6's `-v` follows them. Going back now
  says to empty `/srv/wt-pacs`, except `wt/`, first, or to use §6's folder per commit.
* **m4 closed**, labelled *theory*. See n1.
* **m5 closed.** `/studies/<id>.metadata.json` is named, with the link to use when it is needed. `/reports` must exist and be writable by
  the host nginx's user (`visit-report.conf:11`, `access_log /reports/visits.log`).
* **m6 closed.** The four `map`s, `log_format visit_report` and the two `limit_req_zone`s are named, together with `nginx -t`.

## Gate

`aac8a5790` already contains `claude/release-v0`'s tip (`d38be878b`, an ancestor), so the merge is its own tree. Line docs:
each is under 12 288 bytes (`release.md` 12 165). `check_links.py` leaves 3 unresolved links, the same three the earlier review
found, none of them in a file this PR touches. `check_links_test.py` OK. Not run here: `nginx -t` on the rendered file, because this container has no
nginx and no Docker daemon. No check run exists on `aac8a5790` (GitHub's check-runs list is empty).

## Minors (wording; for the gathering row, no fix row)

* **n1** m4's quote, "when limited by a process-wide affinity mask or cgroup quotas", is a fragment of std's caveat that
  `available_parallelism` "may overcount … when limited by a process-wide affinity mask or cgroup quotas and
  sched_getaffinity() or cgroup fs can’t be queried" (doc.rust-lang.org, 12-23). It supports "both are limits", but
  the page says "names both as limits", which reads as a stronger claim than the source makes. Better: quote the whole clause, or keep *theory* with no quote.
  The earlier review's `taskset` rerun covers the pin alone.
* **n2** In `docs/lines/release.md` the entry still says "the fix's review is owed". The merge or the gathering row updates it.
  This review pushes to no branch.

## For the owner, plainly

The two problems the last review found are fixed. Run beside your own nginx, the site now answers to its own name, and
the steps say which setting an older nginx needs. The six smaller wordings are fixed too, and nothing else changed. I
re-checked both nginx quotes against nginx.org. I rendered the setup file and confirmed that the name substitution
works. I could not run nginx's own config check here. The work is ready to merge into the release branch.
