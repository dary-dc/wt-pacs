# NEW-MACHINE-UPDATE-STOPS-ON-FAILURE-REVIEW (2026-12-28)

Reviewed: PR 1088, `claude/new-machine-update-stops-on-failure` `fd5e9f917`, into `claude/release-v0` (`8f4e57e66`). Blind: this session wrote none of it.

## What was rerun (*measured*, GitHub's `ubuntu-24.04` runner, the download-fails cell alone: x86-64, ufw off, reports 1, no browser)

Four branches of this review off `fd5e9f917`, each with the workflow's trigger set to itself and the matrix cut to the one cell, pushed together at 02:58 UTC (interleaved: each its own runner, at once).

| run | branch suffix | the block | failed download | typed again | whole job |
| --- | --- | --- | --- | --- | --- |
| 52213356654 | `-old` | `8f4e57e66`'s (lines apart) | FINDING x2: `docker stop wt-pacs-web` 0.09 ms after the stand-in's 503 line; both replaced, "ended in success" | FINDING: both renames refused (`-previous` exists), `docker run` refused (`wt-pacs-server` in use) | red |
| 52213359655 | `-new` | `fd5e9f917`'s | none; first `docker stop` is the second pass's | passed; the way back, the update again, every undo | green, "the machine is as found"; 8.4, 8.5 s down |
| 52213364244 | `-mutant` | `&&` after the profile's `curl` dropped | none: `mv: cannot stat '/etc/wt-pacs/seccomp-uring.next'` stops the chain | passed | green (the mutant survives; see m2) |
| 52213366806 | `-order` | both stops moved before the downloads | FINDING: `docker stop wt-pacs-web` before the curl | FINDING: `No such container: wt-pacs-web` | red |

Raw rows: `run-<id>-<variant>/` beside this file (job log, the artifact's script, log, findings, before/after).

The stand-in checked here (*measured*, this container, curl 8.5.0 as the runner's): `curl -fsSL <503 URL> -o f` exits 22, prints `curl: (22) The requested URL returned error: 503`, leaves an existing `f` as it was and creates no new one. That is what the cell's function does.

## Read

* The diff touches only the brief's files: `deploy/NEW-MACHINE.md` §Update and §What the proof ran, `new-machine.yml` (one cell, its checks, the artifact's name, trigger back on `claude/new-machine`), the evidence section, the release line doc.
* The `( set +e` subshell inside `if` / `||` runs each line as a terminal without `set -e` would; `start` and `check` are `&&` chains, so their failure reaches the cell's verdict without `set -e`.
* The author's figures recomputed from `docs/queue/NEW-MACHINE-UPDATE-STOPS-ON-FAILURE/`: the old block's stop at `.384190` after the stub's echo at `.384136` (0.05 ms); downtime 6.4 s minimum (run 52209007592, the new cell) to 8.9 s (the page's earlier row, `claude/release-v0` evidence line 33): the page's "6.4 to 8.9 s" holds.
* Simpler form looked for: none. PR 1087's form, nothing added; the `.next` and `mv` are for a partial body (*theory*, said so on the page).
* Merged in a scratch tree onto `claude/release-v0` `8f4e57e66`: clean; link check the base's 3 unresolved, none new; comment budget ok; line docs within 12 288 bytes. With PR 1087 also merged: clean, `docs/lines/release.md` 12 288 bytes. CI on `fd5e9f917`: gate-passed, gate (lab), gate (product), parts, deploy all success.

## Minors (none blocks)

* **m1** (wording): the evidence says "1 ms after curl's exit 22"; the rows give 0.05 ms (author's run) and 0.09 ms (this rerun). "Under 1 ms" is what was measured.
* **m2** (proof's reach): dropping the `&&` after the profile's `curl` is not caught, because `mv` of the missing `.next` then stops the chain. The block is right either way, as two guards. Only a `.next` left by an earlier cut download would get past it, and that is *theory*, not run. No fix: the page already lists the partial download as not run.
* **m3**: with PR 1087, `docs/lines/release.md` is at exactly 12 288 bytes. The next row on that line has to trim before it adds anything.

ready to merge: claude/new-machine-update-stops-on-failure, fd5e9f917
