state: done
started: 2026-12-26 08:01 UTC
heartbeat: 2026-12-26 08:24 UTC
by: 1N8PawbN
outputs: claude/raw-quic-series a2919e4d5, PR 969 (draft, not merged)

## Resume

2026-12-26 08:23 UTC: CI gate (product) run 51919153279 still running; parts, deploy green. Next: read its conclusion, then ledger.py done
2026-12-26 08:13 UTC: gate --quick done (see log); line doc 6 173 B on scratch merge onto release-v0. Waiting on CI check-runs for a2919e4d5a, then ledger.py done
2026-12-26 08:03 UTC: a2919e4d5 pushed: B1, m1-m3 fixed, check_links 0 unresolved (full history). Next: scratch merge onto release-v0 line-doc size, read CI gate (product) on a2919e4d5 (gh api repos/dary-dc/wt-pacs/commits/a2919e4d5a/check-runs), then ledger.py done
2026-12-26 08:01 UTC: claimed. Next: the brief.

## Result

`claude/raw-quic-series` at `a2919e4d5` (PR 969, draft, into `claude/release-v0`), documents only: `docs/design/raw-quic-series.md` and one line of `docs/lines/app.md`.
B1 closed: §4 names `docs/app/evidence/page-kept-whole.md` beside `claude/page-kept-whole` at `e97022228`. `python3 scripts/check_links.py` with full history (measured): "checked 578 files, 5642 links, 7107 backticked paths (464 named beside their commit or removal); 0 unresolved". A shallow clone shows 3 unresolved, all in queue records whose files git history holds; the base shows the same 3.
CI on `a2919e4d5`, run 51919153279: `gate (product)` success ("GATE OK in 1076 s", the same check_links line, "0 unresolved"); gate-passed, parts and deploy success.
m1 closed: §3's time bullet says "a tie, measured on one shared stream; per frame, theory". Its fixtures name `stream_mode=shared`. It says per-frame was not measured, labels the per-frame tie *theory*, and names test 4 or a per-frame rerun as what measures it.
m2 closed: the table's server-lines cells add the relay's change. Under (a) its dial and stream types move to `wtransport`; under (b) its opening ask's write becomes the address message.
m3 closed: the no-`Origin` claim now cites `wtransport-proto` 0.7.2 `SessionRequest::new`, `session.rs:131–158`, in place of `endpoint.rs:491`.
The recommendation is unchanged: (a), no server change. The line doc is 6 173 B after a scratch merge onto `claude/release-v0`.
Not run: the local `scripts/gate.sh --quick` stopped at its prerequisites (the WASM client is not built in this container). CI's run above stands in for it.
RAW-QUIC-NAMES-SERIES-FIX-REVIEW is next.
For the owner, plainly: the proposal now passes the automatic checks. It says openly that its speed tie was measured in an older sending mode, and that in today's mode the tie is expected but not yet measured. Nothing in its advice changed: the app can talk to the server the way the browser does, with no server change.
