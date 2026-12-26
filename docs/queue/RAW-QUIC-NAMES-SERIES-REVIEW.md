state: done
started: 2026-12-26 06:26 UTC
heartbeat: 2026-12-26 06:31 UTC
by: YNX5ZFzH
outputs: docs/queue/RAW-QUIC-NAMES-SERIES-REVIEW/findings.md on claude/work-ledger; PR 969 not merged; fix rows appended

## Plan

Decides: whether PR 969's proposal (no server change; the relay speaks WebTransport) is sound enough to put to the owner.
1. Recheck "the server today, by line" against `claude/raw-quic-series` at 424445bfd's own tree: the raw path, what a session brings.
2. Recheck each source the page quotes (RFC 9114, RFC 9001, the wire-parity evidence) and each number (bytes per stream, per session).
3. Fairness: does (a) get any cost the others are charged with (server lines, proxy view, 0-RTT, refusal, app size); is (b) given its best form.
4. Docs-only: nothing outside the brief changed; line-doc size on the merge onto claude/release-v0; gate --quick if it can run.
5. End "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-26 06:27 UTC: 06:40 plan pushed; server lines 329-471, origin rule, relay main.rs checked, all match. Next: fetch wtransport 0.7.2, rustls 0.23.46, quinn 0.11 sources to check quotes; then RFCs; then verdict
2026-12-26 06:26 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/raw-quic-series` at 424445bfd (PR 969). Read only: no product code, nothing run but the link check and a scratch merge onto claude/release-v0.
One blocker. B1: the PR turns CI's gate red. `gate (product)` on 424445bfd (run 51908450899) fails at `scripts/check_links.py` on `docs/app/evidence/page-kept-whole.md`, a path only `claude/page-kept-whole` holds. The base 2c2fc1849 is green. The author's Result says "CI not started", but CI had started and failed.
Checked and holds: every server line cited (server.rs 329 to 471, origin.rs 24), the wtransport 0.7.2, wtransport-proto, rustls 0.23.46 and quinn-proto 0.11.19 quotes, read in the crates' sources, RFC 9001 §5.2 and §7, RFC 9114 §6.1, the byte arithmetic, the repository quotes. A Rust client reads the close codes. The line doc is 6 101 B after the merge.
Fairness: (a) was weighed on the same columns as the others, with its costs named. One gap favours it (m1): the measured tie comes from the shared-stream mode, and its evidence claims nothing for per-frame mode, which the product now runs. Theory still predicts a tie. m2 and m3 are minor.
Not ready to merge. RAW-QUIC-NAMES-SERIES-FIX and its review are appended. Findings: `docs/queue/RAW-QUIC-NAMES-SERIES-REVIEW/findings.md`.
For the owner, plainly: the proposal is sound. A phone app can talk to the server the way the browser does, and no server change is needed. One broken file reference makes the automatic checks fail. One speed claim comes from an older server mode. Both get fixed before you are asked to approve it.
