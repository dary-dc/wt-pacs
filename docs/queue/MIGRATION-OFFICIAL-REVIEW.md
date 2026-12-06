state: done
started: 2026-12-06 22:12 UTC
heartbeat: 2026-12-06 22:13 UTC
by: CJoeqeWv
outputs: findings here and in PR 507's body (claude/migration-official at 4d7fa2e84, reviewed whole); no commit to the branch; not merged
## Resume

Done. No blocker, so no fix row. The two minor points below are for the author's branch whenever it is next touched; PR 507 waits
for the owner's word. The transport line's entry MIGRATION-OFFICIAL owed on claude/transport-line is still owed (not this row's).

## Result

**No blocker.** Every quotation in docs/transport/evidence/connection-migration.md was re-fetched on 2026-12-06 and found verbatim
(whitespace and HTML markup aside): RFC 9000 §9 (three), RFC 9114 §10.10, draft-ietf-webtrans-http3-17 (dated 2 November 2026; the
termination rule and the 0-RTT line), the W3C Editor's Draft (dated 4 December 2026; the pooling line), chromium.org/quic, the
Chrome Platform Status entry (its API record: updated 2025-08-25), Bugzilla 1910991 (RESOLVED FIXED, resolved 2025-01-08) and
1962425 (NEW, last changed 2025-04-25), Safari 26.4's post. The word "migration" is absent from draft-17, the W3C draft, Chrome's
developer article, the Chromium blog post and both MDN pages, as claimed (Safari's post has one "migrates", about audio capture).
The Platform Status search returns 25 entries for "webtransport"; seven mention "migrat", none about connections (developer
migration of an API), so "name no migration" holds. The four Chromium files at 159.0.8154.59 match the stated sha256 prefixes
(5e6e0b2664c8, a6efb8f6292c, fd1b1a927f8a, 13f494746974); features.cc enables kMigrateSessionsOnNetworkChangeV2 under IS_ANDROID
only; quic_context.h reads it into migrate_sessions_on_network_change_v2; the Android browser test drives fetch('/simple.txt').
Checks: check_links.py 0 unresolved (393 files), check_links_test OK, comment budget OK. Full gate not run (docs only, no WASM build
here, as the author found).

**Minor (not blocking)**
* M1, delivery-prior-art.md §8: "so a fetch reaches migration in Chromium on Android alone" claims past the evidence: Safari's
  HTTP/3 stack is "not documented" in the PR's own table. Suggest "among the stacks read, only Chromium on Android".

**Nits**
* N1, evidence §1: the RFC 9000 disable_active_migration quote stops before ", unless the endpoint has acted on a preferred_address
  transport parameter from the peer" with no ellipsis; the dropped exception should be marked.
* N2, evidence §2: the WebTransport client names no migration symbol, as said, but it does take a NetworkHandle target_network at
  construction and binds its one socket to it (DoConnect, CreateDatagramClientSocket(..., target_network_, ...)): a fixed network,
  which supports the reading and could be named.
* N3, evidence §2: "today's stable" 159.0.8154.59 is the desktop stable; Android's stable is 159.0.8154.58 (chromiumdash,
  2026-12-06). features.cc and the WebTransport client are byte-identical at .58 (same sha256 prefixes), so nothing changes.

Fixtures and limits: documents and source fetched 2026-12-06 by this review; nothing run, no device; Firefox's tracker read as of
its last change; WebKit's Network.framework not readable.

**For the owner, in plain words.** I checked every quote in the migration document against the original pages and source files,
fetched again today: all are there, word for word, and the code files are exactly the versions it names. Its conclusion stands. No
browser's or standard's document promises that a WebTransport session survives a switch from Wi-Fi to mobile data; Chrome's own
entry says WebTransport does not use the shared connection pool, and Chrome only moves pooled connections, and only on Android. So
our client's quick reconnect remains what keeps a visit alive, until a phone test says otherwise. One sentence says only Chromium
on Android moves a fetch's connection; Safari was not read, so it should say "among the browsers read". Nothing blocks the PR.
