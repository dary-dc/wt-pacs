state: done
started: 2026-12-24 23:26 UTC
heartbeat: 2026-12-24 23:30 UTC
by: zPLsdGdC
outputs: claude/native-transport-decision, 15ffc0496, PR 823

## Resume

2026-12-24 23:28 UTC: pushed 15ffc0496 on claude/native-transport-decision (B1-B3, m1-m4); next: gate --quick --brief, scratch merge onto claude/app-options for the line-doc size, then done
2026-12-24 23:26 UTC: started: reading code for B1-B3 on claude/native-transport-decision ff43df61a; next: edit docs/app/decision.md §1 and plain words, native-migration.md (m4)
2026-12-24 23:26 UTC: claimed. Next: the brief.

## Result

Done: `claude/native-transport-decision` 15ffc0496, PR 823 updated (draft into `claude/app-options`); docs only, `decision.md` §1, its plain words and the table's row 1, and `native-migration.md`, each corrected in place and dated.
B1: the read-ahead row now says what a reconnect loses is the session's buffers and its reads in flight. The bytes stay in the host's page cache (*theory*: `advise_ahead` is `posix_fadvise(WILLNEED)`, and `server/src` has no direct I/O).
B2: no changed series is refused (`series_tree.rs` `find`: "A v1 bundle carries no digest, so any digest is a mismatch"). A move keeps serving the file it opened. A reconnect serves the file that has the name now. The page catches a changed frame only where the metadata has digests: `decoder.js` hashes the frame against `cfg.digests` and `screen.js` marks it "NOT EXACT … not shown". An AV1 view shows it unchecked.
B3: a move's wait and a port-only change's wait are now `[2R, 3R] + X(f)` (*derived*, *NM* §4), not about one `R`. The balance adds two things from *NM* §4: a move at best ties a bound native re-dial, and a connection held ready (`R + X(F)`) wins unless the half frame is worth more than one to two `R` (*derived*). The re-dial's ask round trip is now named as coming before `X(F)`.
m1: a TLS ticket saves the certificate's bytes but no round trip. The server sends no address token (quinn-proto `config/mod.rs:533`, `bloom` off), so on a crowded server every reconnect pays the Retry. m2: RFC 9000 §10.1 "the minimum of the two advertised values" quoted. m3: labelled *measured* (Chromium, on a lab relay) or *theory*. m4: `native-migration.md` §0, §2 and the §4 table cell rewritten in place.
Checked by: each cell's line quoted from code at this commit, the RFC (sha256 f88aae47f8b1…) and the crate (0e750cca55fe…). Fixtures: code and documents read, nothing run on a phone or the host.
Gate: `--quick` stops at a prerequisite this container lacks: the WASM client's build (`client/transport/wasm/pkg`). Its log is committed. No CI check runs on this branch (0 check runs on this commit or the one before). On a scratch merge onto `claude/app-options` 3c34c7426 the merge is clean, every line doc is within 12 288 bytes, and the link check shows the same 3 unresolved links as before, none in these files.
For the owner: moving a connection keeps less over a reconnect than the page said, because the server's read-ahead survives in memory either way. It also waits two to three round trips, not one. Against a connection held ready it rarely wins. A reconnect has a risk the page did not name: it silently serves a replaced file, which the viewer catches only where it has checksums.
Next: MIGRATION-WHOLE-ACCOUNT-FIX-REVIEW.
