state: done
started: 2026-12-08 16:54 UTC
heartbeat: 2026-12-08 17:18 UTC
by: bSeEoAta
outputs: findings here. Reviewed claude/v0-renew-fix at 791f7e1db (from claude/release-v0 77ee2a51e). Nothing pushed to the branch: no blocker, so no fix; the line doc's entry for the review is left to RELEASE-V0-GATHER-3, so the commit the gather merges stays the one read here.

## Resume
Done. Next: RELEASE-V0-GATHER-3 may merge claude/v0-renew-fix at 791f7e1db once its other needs are met.

## Result

**No blocker.** V0-FRESH-REVIEW-DEPLOY's F1 and F2 are fixed as the row asks, each with a test that fails before.

*Measured, re-run here* (a stub `docker` and `chown` in a temp directory, as the test's own; no daemon, no certbot, no real
certificate, so the effect on rustls, nginx and Compose stays *derived*, as the author says):
* `deploy/renew_test.sh` at 791f7e1db: 10 of 10 pass. With 77ee2a51e's `renew.sh` the two new cases fail with exactly the
  values the author quotes (`ran NEWEST NEWER 3`, `NEWEST 1`); the eight others pass.
* Six mutants of mine on `renew.sh`, four killed (the reload dropped; the key moved before its `chown`; the chain moved before
  the key's install; web restarted too), two survive (m1, m2).
* `PYTHON=.venv/bin/python scripts/gate.sh --quick` on 791f7e1db: **GATE OK in 708 s**, 11 steps skipped by name (no ingest
  build, no fetched stacks, no Mesa lavapipe, no nginx, no cargo-audit; the decoders' rebuild and absence checks by --quick);
  none touches the hook. Before it the WASM client was built (wasm-pack 0.13.1) and the decoder vendor and XXH3 reference
  fetched with the repository's own scripts; the gate refuses to start without them.
* `scripts/comment_budget.sh` ok; the added comment lines are a reason a reader needs at that line.

**m1 (minor, test gap; not a blocker)** `deploy/renew.sh:21`: dropping `|| true` survives the tests. With only `web` running
(the new case's own fixture) `grep -vx web` exits 1, `set -e` stops the hook before nginx's reload, exit 1: run here, the
stub logged only `ps --services`; at the tip the same run reloads and exits 0. The case checks the pair and the restart
count, not the reload. One more field in that check (`$(grep -c reload "$T/calls")` wanting 1) kills it.
**m2 (nit)**: a failed `install` is untested (`|| true` on the key's install survives); the chown case exercises the same
mechanism, one command a line under `set -e`, so this is coverage of a sibling line, not a hole in the fix.
**n1 (nit)**: after a refused step, `.cert.pem` (0644) and `.key.pem` (0600, root's) stay in `TLS_DIR` beside the old pair
(run here). Harmless: the server reads only `cert.pem`/`key.pem`, and the next run's `install` overwrites them.
The two-`mv` window the author names stands (*theory*: two renames in one directory, the second failing).
README §Renewal's new sentence matches what the hook does when stopped or down (pair copied, nothing started, the reload fails).

**For the owner, in plain words.** The renewal script's two fixes are right and tested: a failed copy now stops it with
the old certificate and key untouched and an error in certbot's log, and a deploy you stopped stays stopped. I broke the
script six ways on purpose; the tests caught four. One gap worth a one-line test later: if only the web front is running,
nobody checks that it still gets told to reload. Nothing here blocks merging it into the release.
