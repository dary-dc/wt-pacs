state: started
started: 2026-12-06 05:11 UTC
heartbeat: 2026-12-06 05:24 UTC
by: iQDbgBeT
outputs: findings here
## Findings so far

* **B1 (blocker, measured)**: `sub_filter_last_modified on` keeps the page's validators (nginx makes the ETag weak, keeps
  Last-Modified), and nginx's not-modified filter answers a revalidation from the file's own mtime and size before the
  substitution runs. A deploy that changes the key but leaves `index.html` byte- and mtime-identical answers 304: the browser keeps
  the page naming the old key and runs the old code from its `expires max` copies. Probe: CODE-FRESH's own test with every file
  touched to one fixed date instead of "-30 days" fails (`actual: 'one', expected: 'two'`); with `sub_filter_last_modified off`
  it and the original test pass. nginx 1.24 (Ubuntu), headless Chromium.

## Resume

Next: the remaining reads (HTML pages' quoting, the other workers' paths, the image's mtimes), then `scripts/gate.sh --quick`
on the branch, then the result. Worktree of the branch: `git worktree add --detach ../cf origin/claude/code-fresh`.
