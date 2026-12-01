state: done
started: 2026-12-01 22:06 UTC
heartbeat: 2026-12-01 22:25 UTC
by: KczgF4CU
outputs: claude/simplify-build-paused 18777a36f (code fdfb28aea, docs 18777a36f; from claude/eval-release 014822c5e), draft PR 460 into claude/eval-release; SIMPLIFY-BUILD-PAUSED-REVIEW appended
## Resume
Done. Nothing owed by this row; its review is SIMPLIFY-BUILD-PAUSED-REVIEW. (a48680ee9 emptied this file by a script
error; this commit restores it.)
## Result
R5 only (Amendment 2: the native client and server stay). The carrier's experimental HTTP/3 listener is removed:
carrier/src/quic.rs (88 lines), carrier/tests/quic.rs, the quic feature (h3, h3-quinn, optional quinn), --quic, one gate
step; Cargo.lock -51 lines (h3, h3-quinn, fastrand, tokio-util; quinn stays for the viewer's server). Docs corrected in
place with the last commit 014822c5e: link.md 11.1, 11.6 q3, 12.4, 12.7, 12.8 q8, 13, 13.5; pcs-transfer.md 15.9;
docs/lines/release.md. Checks: cargo test -p carrier and -p sender green; --features quic and --quic now refused;
check_links 0 unresolved; comment budget ok; gate --no-browser green through every step up to the decoders' rebuild,
which failed at Docker Hub (429, external); the three absence checks after it run by hand, OK. Browser steps skipped
(playwright 1.63.0 here, 1.56.1 pinned). Not timed: the carrier is on no timed path. Fixtures: the carrier's loopback
tests only; one 4-core cloud container.
In plain words: the PCS's upload had two listeners, TCP and an experimental HTTP/3 one that was off by default. The
owner chose TCP in October and said yes to removing the HTTP/3 one on 12-01. It is gone, along with its test, its gate
step and four crates. No browser or viewer-server path changes. Commit 014822c5e keeps it if it is ever wanted.
Owner decisions: none.
