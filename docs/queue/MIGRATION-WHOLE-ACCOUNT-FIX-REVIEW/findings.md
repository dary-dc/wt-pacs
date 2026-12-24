# MIGRATION-WHOLE-ACCOUNT-FIX-REVIEW: findings (2026-12-24, blind)

Reviewed: `claude/native-transport-decision` `ff43df61a..15ffc0496` (PR 823), against
`docs/queue/MIGRATION-WHOLE-ACCOUNT-REVIEW/findings.md`. Read, not run: code at `15ffc0496`; quinn-proto 0.11.19 from
`static.crates.io` (sha256 `0e750cca55fe…`, the same crate as the review's); RFC 9000 from `www.rfc-editor.org` (sha256
`f88aae47f8b1…`, the same). Fixtures: documents and code only; nothing run on a phone, an emulator or the lab host.

## Nothing else changed

One commit, three files, all docs: `docs/app/decision.md` (the plain words, row 1, §1's formula line, six table rows,
the port-only paragraph, the balance), `docs/native/evidence/native-migration.md` (§0, the §2 bullet, the §4 rebinding
cell), `docs/lines/app.md` (two lines). Every hunk answers one of B1–B3, m1–m4.

## Each finding, its line read again

| finding | verdict | the line |
| --- | --- | --- |
| B1 read-ahead | closed | `frame_store.rs:124–133` `advise_ahead` → `libc::posix_fadvise(… libc::POSIX_FADV_WILLNEED)`; `read_path.rs:231`, `:233`, `:410` call it; no `O_DIRECT` in `server/src` (reads are `preadv2(… RWF_NOWAIT)` or plain, through the cache); the cell says *theory* and keeps the buffers and reads in flight as lost |
| B2 series | closed | `series_tree.rs:126–129` "A v1 bundle carries no digest, so any digest is a mismatch." → `SeriesRefusal::Changed`; no `digest=` in `client/`; `downloader.js:851` passes `digests: cfg.digests` to the worker; `decoder.js:31–40` hashes, decodes once more on another route, else `exact: false`; `screen.js:12` "`NOT EXACT — ${s.reason ?? ""}, not shown`"; AV1 (optimal-quality) has no digests, `client/README.md:392`, frames `unchecked` |
| B3 the wait | closed | *NM* §4 (lines 216–225 at `15ffc0496`): "**For a frame over one datagram, `[2R, 3R] + X(f)`** … `R + X(f)` only for a frame that fits the one datagram (about 1.2 kB)"; "E − D1 lies between `−ΔX` and `+R − ΔX`": the page's "a tie at best and up to one `R` worse" matches; against held ready `R + X(F)`, E − D0 = `[R, 2R] − ΔX`, so the page's "worth more than one to two `R`" is right (*derived*, recomputed here); the reconnect's asks' `R` now named before `X(F)` |
| m1 tickets, token | closed | quinn-proto `config/mod.rs:533` `sent: if cfg!(feature = "bloom") { 2 } else { 0 },`; 0 `fastbloom` in `Cargo.lock`; `server.rs:137–139` retries every unvalidated address when crowded, so with no token every crowded reconnect pays it |
| m2 30 s | closed | RFC 9000 §10.1: "the effective value at an endpoint is computed as the minimum of the two advertised values"; `transport-idle-sessions.md:95` "It advertises 30 s, as assumed." |
| m3 every QUIC client | closed | labelled *measured* for Chromium on a lab relay (`connection-migration.md` §5, rows 189 and 194: rebinds `moved`, 44–49 ms), *theory* for the rest |
| m4 bracketed correction | closed | §0, the §2 bullet and the §4 cell rewritten in place, each with its dated "said …" |

Row 1, the plain words and the balance agree with the table on all three blockers (read-ahead, an unrefused replaced
file caught only with digests, `[2R, 3R] + X(f)`).

## Minors (none blocks; for the end-of-file gathering row)

* n1. `native-migration.md` §0: "the server's default dual-stack socket saw an IPv4 client as an IPv6 address" — it still
  does; what the patch changed is the comparison (`to_canonical`). "sees …, so a port-only change reset … until a patch"
  says it.
* n2. The §2 bullet now labels the unpatched reset "*source* for each line" and drops the consequence's label; it is
  *measured* (`port-only-change.md`, as built, dual-stack emulated: 0 of 5 kept, the window to 12 000 B).
* n3. `decision.md` §1's formula line still gives *WA* §5.0's move `S + D + R + X(f)` with *NM*'s `[2R, 3R] + X(f)` in
  a parenthesis: answered, but one line, two prices; and the plain words' "stays in the server's memory" is the table's
  *theory* without its label.

Scratch merge onto `claude/app-options` `3c34c7426`: clean; every line doc within 12 288 bytes (largest `client.md`,
12 280). No CI check runs on this branch.

ready to merge: claude/native-transport-decision, 15ffc0496
