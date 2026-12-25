state: done
started: 2026-12-25 14:05 UTC
heartbeat: 2026-12-25 14:07 UTC
by: wqvV9vv1
outputs: claude/app-docs-gather, aa62b4f8d, PR 877

## Resume

2026-12-25 14:06 UTC: aa62b4f8d pushed (B1 logs ~/, m1 line doc); next: PR 877 body, scratch merge onto release, checks
2026-12-25 14:05 UTC: claimed. Next: the brief.

## Result

Done on `claude/app-docs-gather` `aa62b4f8d` (PR 877, draft, body updated), one commit as the brief planned.
B1 closed: in the eight raw logs under `docs/app/evidence/features-by-route/probe/` (six folders) the macOS runner's home `/Users/runner/` is written `~/`, as `97e74926f` did: 31 lines, nothing else changed; no page quotes those lines.
m1 closed: PR 877's body moves 838 from Replaces to Stay open (its origin listing `857e5ee20`, `f49d66796` is held out and carried by no other PR); `docs/lines/app.md` says the same in 838's entry.
Checked (measured) on a scratch merge onto the release's tip `851d5130c` (`de6466bb3`, not pushed): `check_personal_paths.sh` "no personal path"; `check_links.py` 3 unresolved, the same 3 as the release alone (`docs/av1/queue.md`, `docs/cloud-queue.md`), exit 1 on both; comment budget, line-doc sizes, `check_links_test.py`, `pauses_test.py`, `web-files_test.sh`, `entrypoint_test.sh`, `gate-parts_test.sh` green: `docs/queue/APP-DOCS-GATHER-FIX/repo-steps.log`.
Not run: `scripts/gate.sh --brief` stops at its prerequisites (no WASM client built in this container; building installs tools, which a worker does not do): `gate.log`. CI did not run on `aa62b4f8d` (no check run).
For the owner, in plain words: the gathered app pages carried a few log lines with the CI machine's home folder spelled out, which the gate refuses; those are now written as `~/` and the gate's check passes on the merged tree. The PR no longer claims to replace 838, because 838 still holds the reviewed origin-listing change that this gathering leaves out. APP-DOCS-GATHER-FIX-REVIEW is next.
