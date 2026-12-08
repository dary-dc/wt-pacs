state: done
started: 2026-12-08 16:26 UTC
heartbeat: 2026-12-08 16:50 UTC
by: Q9GDpPiW
outputs: claude/v0-renew-fix 791f7e1db, from claude/release-v0 77ee2a51e (deploy/renew.sh, deploy/renew_test.sh, deploy/README.md §Why each step *Renewal*, docs/lines/release.md). No PR, not merged: the row names none; RELEASE-V0-GATHER-3 merges it after V0-RENEW-FIX-REVIEW.

## Result

* **F1 fixed** (V0-FRESH-REVIEW-DEPLOY, `deploy/renew.sh:18-19`): the copy is one command a line, and both new files are
  written (and the key's `chown` done) before either `mv`. `set -e` now stops the hook at a failed `install` or `chown`:
  `TLS_DIR` keeps its old pair whole, nothing is restarted, and the exit is non-zero, so certbot logs a failure.
* **F2 fixed** (`deploy/renew.sh:21`): the running servers are read first (`grep -vx web || true`); with none, no
  `restart` is called, where a bare `docker compose restart` started every stopped service. nginx's reload is still
  attempted and fails on a stopped `web`, as README §Renewal already said.
* **Tests** (`deploy/renew_test.sh`, in the gate): "the key's chown refused" (exit non-zero, the old pair, no docker call)
  and "no server running" (the pair copied, no `restart`). On the parent both FAIL (`ran NEWEST NEWER 3`, `NEWEST 1`);
  here all ten cases pass. **Mutants**, each killed by one case: the chown's failure ignored, the chain moved before the
  chown, the bare restart restored, the restart never called.
* **Gate**: `PYTHON=.venv/bin/python scripts/gate.sh --quick` OK in 681 s on the branch tip; 22 steps skipped by name
  (no ingest build, no nginx, no GL display, no fetched fixtures; none touches the hook). Not run: the full gate's
  decoder rebuild (docker) and its absence checks.
* **Fixtures and limits**: a stub `docker` and `chown` in a temp directory, as the existing test; no daemon, no
  certbot, no real certificate. A failure between the two `mv`s (a rename in one directory) is not handled; *theory*:
  it needs the filesystem to fail between two renames in the same directory. F2's "starts every stopped service" is
  Compose's documented behaviour, not run here.
* **Removed**: the two `&&` chains. **Added**: three lines and one comment line.

**For the owner, in plain words.** When the certificate renews, a small script copies it into place and restarts the
servers. Two things could go wrong before. If one copy step failed (for example, running the script by hand without
root), the script carried on anyway: it restarted the servers with a new certificate and the old key, which do not
match, so every connection would fail while the script reported success. Now it stops at the failure, leaves the old
certificate and key untouched, and reports an error. And if you had stopped the servers on purpose, the next renewal
started them all again; now it restarts only servers that were already running. Each fix has a test that fails without
it.

## Resume
Done. Next: V0-RENEW-FIX-REVIEW (a session other than Q9GDpPiW).
