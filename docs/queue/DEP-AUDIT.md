state: started
started: 2026-12-06 02:37 UTC
heartbeat: 2026-12-06 02:43 UTC
by: 6f5c79cc
outputs: claude/dep-audit, from claude/release-2026-12-07 (972b5fe3b); not merged
## Resume
Pushed to claude/dep-audit: 7b00e5595 (scripts/dep_audit.py, its gate.sh step, CI's cargo-audit 0.23.0, README §Prerequisites), 9cb3f4920 (both locks: quinn-udp 0.5.16, url 2.5.9, zstd 0.13.4 / zstd-safe 7.4.0 / zstd-sys 2.2.0, deploy/THIRD_PARTY_NOTICES rewritten). Run once on the release tip's locks: 5 shipped advisories, exit 1; after the bumps exit 0. Mutants M1-M8 done (the tip's locks, a drifted lab lock, a fake advisory on a shipped / dev-only crate, shipped() emptied, an npm runtime and a dev dependency). Running from the time above: scripts/gate.sh --quick. Next: the result here, docs/lines/release.md's entry, the row's review is DEP-AUDIT-REVIEW.
