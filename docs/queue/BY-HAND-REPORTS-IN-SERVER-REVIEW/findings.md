# BY-HAND-REPORTS-IN-SERVER-REVIEW: findings on PR 818 (`claude/by-hand-reports` `af18cf444`)

Blind: this session wrote none of the work.

## Blocker

**B1. CI's gate is red on the merged tree.** `af18cf444` merged `--no-ff` onto `claude/reports-in-server-build` `6280cb2bf`
cleanly (`7876a9ae2`, pushed to `claude/release-by-hand-reports-review`); gate run 51595189866: `deploy`, `parts`, `gate (native)`,
`gate (lab)` green, `gate (product)` red at `python3 scripts/check_links.py`:
"PATH docs/design/deploy-from-zero/server-alone.md:230: `deploy/nginx/visit-report.conf`" (a removed file named without its
commit or a removal word). On `6280cb2bf` alone the checker reports no such line (*measured*, locally). The row's own result says its
local gate stopped at prerequisites and no CI gate was read. Fix row: BY-HAND-REPORTS-IN-SERVER-FIX (one line of that page).

## Minors (for the gathering row; no fix row)

* **m1.** `docs/lines/release.md`: deleting "by-hand's `INNER` goes once 772's image is out." leaves "…`stacks_end_to_end.sh`);
  Over that, …" — a capital after a semicolon.
* **m2.** Step 9's check cannot see where a report lands: the report it sends is automated, so it is answered 204 and not kept.
  The review's mutant (the server started without `-v /var/lib/wt-pacs-reports:/reports`; `claude/by-hand-reports-review-mutant`
  `e73df1883`, run 51595036003, one x86-64 Ubuntu-nginx runner) was **healthy and passed step 9's 204**, and went red only at the
  workflow's own count (`reports 1`: 0 lines in the host folder). The workflow catches it; a reader following the page would not
  until a real visit leaves no file. A step 9 note ("after a first real visit, `ls /var/lib/wt-pacs-reports` shows today's file")
  would close it; not required by the brief.

## Checked and holding

* Scope: four files (`by-hand.yml`, `BY-HAND.md`, `server-alone.md`, `docs/lines/release.md`); nothing outside the brief.
* Plan (a) as briefed: `VISIT_REPORTS` and `/var/lib/wt-pacs-reports:/reports` (uid 10001, `0700`) on the server's container;
  `server-start.sh` passes `--reports` and names `reports_url` with a supplied certificate (`hash` empty); `INNER`, the site's
  receiver, its inner listen, the worker-user folder and the reopen are gone; no `/id/` tunnel, no `--websocket-behind-proxy`
  (the page dials TCP 4433 directly). The server checks `VISIT_REPORTS` itself (`server-start.sh` line 7), so dropping `page()`'s
  check removes a duplicate. The beacon's origin `https://NAME` is admitted by the server's same-host rule (`origin.rs`).
* Claims rerun from the API and the raw rows: run 51592451849 at `d519331b2` success on all four jobs; `d519331b2..af18cf444` is
  docs only; 8 `grep -x 204` checks on each reports-1 runner, 0 on reports-0; `update:` 4.1–4.2 s in every `without-transport.txt`.
  The author's mutant (run 51592554729, `start()` without `VISIT_REPORTS`) red at "The page, from its own blocks" — the diff on
  `claude/by-hand-reports-mutant` is that line and the matrix only.
* Mutant redone, a different one (m2 above): red, as predicted.
* Line docs on the merged tree within 12 288 bytes (`release.md` 12 255); comment budget ok. Local gate (`--quick --no-browser`)
  stops at prerequisites (no built WASM client): `gate.log` here.
* Simpler form looked for: none found; the change removes more than it adds (an env setting, a listen, a folder owner, a reopen).

Fixtures and limits: GitHub's standard runners, images built on the runner (no registry pull), one day's file, reports from one
address; behaviour only, no time quoted beyond the author's own update figure.
