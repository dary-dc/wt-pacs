state: done
started: 2026-12-06 18:37 UTC
heartbeat: 2026-12-06 18:43 UTC
by: Tk3G6cHr
outputs: docs/queue/WT-STATUS/verified.md (21 claims, verbatim, with verdicts); claude/wt-status a5c576f9e (from claude/eval-release c5b811b9b), draft PR 505 into claude/eval-release: docs/transport/evidence/webtransport-status.md new, transport-conclusions.md §3 corrected in place and §1 cites W1-W4, design.md §Open links, docs/lines/codecs.md; sources only, nothing run, no default changed, nothing merged
## Resume
Done 2026-12-06 18:43 UTC. Nothing to resume. WT-STATUS-REVIEW is next (a session that is not Tk3G6cHr): re-fetch every quote in verified.md, check §3 and the page against the code (race-session.ts, deploy/compose.yml, wtransport 0.7.2's connect.rs). Note: claude/eval-release is already in main (PR 450 merged); retargeting PR 505 is the coordinator's.
## Result
1. Read at source, 2026-12-06: 15 hold, 3 hold with scope (S3 widened, F3 not a drop, S7 partly), 2 corrected (F5: 0.01-0.05 % of Chrome page loads in Nov., ~30x in a year; V3: Envoy PR 47270 is server-opened streams, not a passthrough), 1 state unread (HAProxy issue 2256: page refused). S7 and V4's advisory are second-hand.
2. Corrected in place: transport-conclusions.md §3 said draft -16 and 0x2c7cf000; -17 (2026-11-02) uses 0x20b8933b. Nothing breaks: browsers still dial draft-02 or -07, both offered.
3. V4 answered from code: wtransport 0.7.2 bounds the CONNECT stream (4 096 B a frame, unknown capsules dropped one at a time), so the webtransport-go advisory has no counterpart here. Side reading, not run: an unknown non-reserved frame type is skipped without its length (frame.rs:187, stream.rs:968), which desyncs that stream; worth an upstream look, not in docs/.
4. F2's Firefox reason, from moq-dev's code (776b4d314a92): before 153 Firefox allowed two concurrent incoming streams; Safari is kept off for WebKit 319818, the bug our iOS paragraph already cites.
5. Recommendations, no default changed: WebSocket and race stay off (a precedent is not a field rate); Safari waits for one session on a device; deploy/ unchanged (no proxy passes sessions in a release).
Checks: check_links (2 unresolved, pre-existing on the base), comment budget, personal paths; the rest of the quick gate needs the WASM build, not run (docs only).
Fixtures: none; sources are the pages and repositories named in verified.md, fetched 2026-12-06; github.com pages were refused here, so PR and issue states are read from git refs.

For the owner: WebTransport is now a standard browser feature in all three engines (Safari since March), but its protocol is still an IETF draft in its last working-group review, and no server library or reverse proxy calls its support finished. One of our pages had the draft's version number and its handshake code out of date; that is fixed, and it changes nothing today because every browser still speaks the older drafts our server offers. Others who ship WebTransport keep a WebSocket beside it and race the two; we already built that, switched off, and this does not change the reason to keep it off. The security advisory against a Go library does not apply to ours: the code reads at most 4 KB at a time on that stream.
