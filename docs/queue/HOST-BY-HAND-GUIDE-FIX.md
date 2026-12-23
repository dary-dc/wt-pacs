state: done
started: 2026-12-23 17:10 UTC
heartbeat: 2026-12-23 17:17 UTC
by: WmMXMNuL
outputs: claude/host-by-hand 9b10dfb64 (PR 758); claude/host-by-hand-fix-mutants a53088e45 (mutants, no PR)

## Resume

2026-12-23 17:16 UTC: by-hand run 51391066460 green x3 at 91fe80d45; mutants run 51391128902: step-2-undo-dropped red at 'The host as it was found', listen-http2 and link-not-flipped red, none green. Line doc 9b10dfb64 pushed, its by-hand run in progress. Local gate cannot run (no WASM build in container). Next: read run at 9b10dfb64, ledger done.
2026-12-23 17:12 UTC: fix 91fe80d45 run 51391066460 (by-hand) and mutants a53088e45 on claude/host-by-hand-fix-mutants run 51391128902 in progress. Next: read both; expect by-hand green x3, step-2-undo-dropped red at 'The host as it was found'.
2026-12-23 17:11 UTC: B1 and m1-m6 pushed on claude/host-by-hand 91fe80d45; by-hand.yml running. Next: mutant branch claude/host-by-hand-fix-mutants with by-hand-mutants.yml from claude/host-by-hand-review, trigger renamed.
2026-12-23 17:10 UTC: claimed. Next: the brief.

## Result

Done: B1 closed on `claude/host-by-hand` (PR 758 updated, 91fe80d45 fix, 9b10dfb64 line doc); not merged, HOST-BY-HAND-GUIDE-FIX-REVIEW next.
B1: `by-hand.yml`'s `diff /tmp/before.txt /tmp/after.txt` now has its own line, so a leftover fails the step. In the page, step 1's `openssl … && test -r` and step 4's `cmp … && cmp … && ls` are now one check to a line.
m1 to m6: `listen … http2` is now labelled *measured* with a pointer to server-alone.md §Run by hand. What lands now lists `site-<commit>.conf` and `/tmp/wt-pacs-default.before`. The page says `COMMIT=$NEW` holds in one shell only, and that an undo during an update runs the way back first (theory, not run). It names 1.24.0's `duplicate extension "js"` warning. The setup's nginx restart now prints `journalctl -u nginx` before it fails.
Checked (*measured*, GitHub runners): `by-hand.yml` green on x86-64 Ubuntu 1.24.0, ARM64 nginx.org mainline and x86-64 1.28.0 without HTTP/2, at 91fe80d45 (run 51391066460) and at 9b10dfb64 (run 51391786179).
Mutants: the review's `by-hand-mutants.yml` was given the fix's checks and its trigger renamed, on `claude/host-by-hand-fix-mutants` a53088e45 (run 51391128902, x86-64, Ubuntu nginx 1.24.0, `--cpus 2` only). `step-2-undo-dropped` went red at "The host as it was found", with 13 paths left behind. `listen-http2` went red at step 8's diff (HTTP/1.1 became HTTP/2), `link-not-flipped` went red, and `none` stayed green.
Not run: the local gate stops at its prerequisites, because there is no WASM client build in this container. The comment budget is ok, and the line doc is 12 283 bytes, within the 12 288 limit.
Unchanged, as the brief says: the other `&&` lists in the page, such as step 6's `ls … && readlink … && grep`. A later simple command (`site`, `check`) catches their failures.
For the owner: the robot that replays the by-hand guide now fails if the guide ever leaves something behind on the machine. I proved it by breaking a clean-up step on purpose, and the robot went red at the right check.
