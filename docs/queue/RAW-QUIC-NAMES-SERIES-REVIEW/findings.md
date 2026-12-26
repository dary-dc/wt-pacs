# RAW-QUIC-NAMES-SERIES-REVIEW: findings

*Blind review, 2026-12-26, of `claude/raw-quic-series` at `424445bfd` (PR 969, draft, into `claude/release-v0`), against
its brief and its status file's plan. Read only; nothing was run except the link check and a scratch merge.*

## What was checked, and holds

* **The server today, by line** (`server/src/transport/server.rs` at the branch): `build_endpoint` 329, the raw ALPN
  pushed only under `--raw-quic` 332–334, `handle_incoming` 381, the origin check 402–406, the path 407, `store_for`
  408, `exact_for` 409, the refusal close 414–415, `parse_opening_ask` 421, `serve_raw` 456 calling `store_for("")`;
  the test `under_root_a_raw_session_is_refused_as_a_bad_series_name` exists (1069). All as the page says.
* **The origin rule:** `origin.rs:24–25`, no `Origin` admitted (`let Some(origin) = origin else { return true }`);
  `docs/WIRE.md` §Which pages may dial's table and the "It is not authentication" quote, verbatim.
* **Sources, read in the crates' own sources (crates.io tarballs):** `wtransport` 0.7.2 `endpoint.rs:306`
  (`driver.accept_settings().await` before the CONNECT), `stream.rs:125` (`RecvStream(QuicRecvStream)`),
  `driver/streams/mod.rs:157` (`QuicRecvStream(quinn::RecvStream)`), `tls.rs` `build_default_tls_config` (sets ALPN,
  leaves early data); `wtransport-proto` 0.7.2 `SessionRequest::new` builds only `:method :scheme :protocol :authority
  :path` with the query kept, so no `Origin` is sent unless added (the page cites `endpoint.rs:491`, the
  `add_header` builder; the request itself is `session.rs:131–158`); `rustls` 0.23.46 `server_conn.rs:724` and
  `quinn-proto` 0.11.19 `crypto/rustls.rs:435`, both quotes verbatim. `Connection::close` is a QUIC application close
  (`connection.rs:305–306`) and a Rust client reads it as `ConnectionError::ApplicationClosed` with code and reason
  (`error.rs:18, 264–269`), so tests 2's 4002 is reachable.
* **RFCs:** RFC 9001 §5.2 and §7, RFC 9114 §6.1, quoted verbatim. (d) is ruled out on a sourced hard constraint as the
  method asks; (c) is ruled out on cost and says so.
* **Arithmetic (derived):** 3 B per stream (0x54 a 2-byte varint, session id 0 one byte; `docs/WIRE.md` §The raw QUIC
  mapping's table, 0x41 likewise for the control stream): 3/20 000 = 1.00015×, 3/500 000 = 1.000006×; ~300 B over
  13.2 MB = 1.00002×, over 20 kB = 1.015×. Right.
* **Quotes from the repository:** `docs/app/decision.md` §7 ("one new FoD message holding that string as the page wrote
  it", "at the web viewer's retirement"), `docs/ARCHITECTURE.md` ("early data stays off"), `docs/adr/serving-by-uid.md`
  §9 item 6, `docs/client/evidence/native-client-wire-parity.md`'s ratios (1.0004, 1.0023; +0.6, +1.1 ms) and its
  fixtures; `claude/page-kept-whole`'s §6 step 1 as quoted. The relay: `lab/loopback-relay` links `wtransport` 0.7
  (`Cargo.toml:16`), its `client_config` 71–88 pins a hash, `ask_in_address` and the opening ask's write in 94–116.
* **Nothing outside the brief:** three files, docs only (the page, one sentence in `docs/app/decision.md`, the line doc);
  no product code. Line doc 6 101 B after a scratch merge onto `claude/release-v0` (limit 12 288).

## Blocker

**B1. The PR turns CI's gate red.** CI's `gate (product)` on `424445bfd` (run 51908450899) fails at
`scripts/check_links.py`: "PATH docs/design/raw-quic-series.md:89: `docs/app/evidence/page-kept-whole.md` … 1 unresolved",
"GATE FAILED: python3 scripts/check_links.py"; the base `2c2fc1849` is green. The path lives only on
`claude/page-kept-whole` (tip `e97022228`), and the checker accepts a missing path only beside a commit, tag or word that
says so (`scripts/check_links.py:16–20`). The author's Result says "CI not started": it had started and failed. *Fix:* name
the commit beside it (`claude/page-kept-whole` at `e97022228`, `docs/app/evidence/page-kept-whole.md` §6); recheck with
`python3 scripts/check_links.py` and read CI's run on the new commit.

## Fairness of the no-change way (the brief's own question)

(a) is weighed as the others are, on the same five columns, and its costs are named against it (bytes, the app's size
not measured, the tie to the patched HTTP/3 layer). (b) is given its best form (the address whole, the same codes) and
kept as the fallback. One gap leans toward (a):

**m1. The measured tie is quoted outside its fixtures.** The parity run (2026-10-28) ran `stream_mode=shared`, one
stream for the series, and says "Nothing is claimed … of `per-frame`, which did not run"
(`native-client-wire-parity.md` §Run 2026-10-28). The product has sent a stream per frame since 2026-12-11
(`docs/WIRE.md:11`), and that is where WebTransport differs from raw: the 3-byte header and the client driver's
hand-off of each incoming stream. The page's fixture line omits the mode. *Fix:* name `stream_mode=shared` in the
fixtures, say per-frame was not measured, and label the per-frame tie *theory* (one header read and one hand-off per
frame against an 80 ms round trip); test 4's runner check, or a per-frame rerun of the parity rig, is what measures it.
The recommendation does not move on this (theory still predicts a tie), so it is a minor, folded into B1's fix.

**m2. Relay lines are not in the table.** The table counts server lines only; the relay's change differs by way (a:
the dial and stream types move to `wtransport`; b: the opening ask's write becomes the address message). Not needed to
decide, since the owner's question is the server change; one clause would close it.

**m3. `endpoint.rs:491` is the `add_header` builder, not the request.** The claim that no `Origin` is sent holds; its
source is `wtransport-proto` `session.rs:131–158` (the only headers `SessionRequest::new` writes).

## Verdict

One blocker (B1, a gate failure the PR adds); m1 to m3 minor, folded into its fix. Not ready to merge at `424445bfd`.
The proposal's substance holds: every server line, source and number checked is as stated, and (a) was weighed fairly
but for m1's scope. Appended: RAW-QUIC-NAMES-SERIES-FIX and RAW-QUIC-NAMES-SERIES-FIX-REVIEW.
