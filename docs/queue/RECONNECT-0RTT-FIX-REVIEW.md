state: done
started: 2026-12-21 18:12 UTC
heartbeat: 2026-12-21 18:15 UTC
by: S4NBbkbG
outputs: findings in docs/queue/RECONNECT-0RTT-FIX-REVIEW.md; read claude/reconnect-0rtt d90d0e217, PR 588

## Plan

Decided: a blind review of RECONNECT-0RTT-FIX on `claude/reconnect-0rtt` (PR 588) at `d90d0e217`, diff from `b532f31fb`
(the tip RECONNECT-0RTT-REVIEW read). Documents only; nothing merged. Simplest first: (1) the diff read against each of
B1, m1-m5, n1-n4 in `docs/queue/RECONNECT-0RTT-REVIEW/findings.md`; (2) every new quote re-fetched (RFC 9000 §8.1.3,
§17.2.5.3, others added) and compared verbatim; (3) every new source line re-read at its version (`server.rs`,
`admission.rs` at the branch; quinn-proto 0.11.19 `token.rs`, `endpoint.rs`, `connection/mod.rs` from the crate);
(4) each changed band recomputed (2-8 %, 49-111 / 98-222 ms, the crowded rows' round trips); (5) nothing else changed.
Rules out: a code change, a measured claim, a merge. Checked by: findings by number in this file, each with its line.

## Findings

Read: `claude/reconnect-0rtt` at `d90d0e217` (PR 588, draft), the diff from `b532f31fb`, blind, 2026-12-21 18:13-18:35 UTC,
against `docs/queue/RECONNECT-0RTT-REVIEW/findings.md`. Documents only; nothing built or run; the gate not run (no code
changed, nothing merges). No blocker.

*Re-fetched 2026-12-21:* RFC 9000, 8446, 8470 (rfc-editor.org); quinn-proto 0.11.19 and rustls 0.23.46 (crates.io);
QUICHE `tls_client_handshaker.cc` at `ac027f3065b8` (sha256 `2e6c60e4c69a`, as the Sources table has it).

**Closures.**
* B1 closed. "never retries" corrected in place with a dated note; `server.rs:129-131` (the retry guard),
  `admission.rs:54-58` (`crowded`: half of either bound) and `:8-9` (256, 16) read at the branch; `WIRE.md`'s quote verbatim
  (:369-370). (a)'s four crowded rows, (c)'s slot row, (d) 3, (e)'s formula and table row and the owner's section all
  carry it. Round trips re-derived: crowded today 3 (Retry, handshake, request); token alone or 0-RTT alone 2; both 1;
  so `T0` past half is `R`, and `2R` with a token: 49-111 / 98-222 ms and 33-48 / 66-96 ms (*derived*), as written.
  New quotes verbatim and in the section cited: RFC 9000 §8.1.3 ("Including a token might allow...", line 2365),
  §17.2.5.3 ("A client MAY attempt 0-RTT after receiving a Retry packet...", line 5449). New code lines hold:
  quinn-proto `token.rs:162` and `:186` (`validated: true`, Retry and Validation tokens), `endpoint.rs:664`
  (`path_validated: remote_address_validated`), `:1212-1213`, `connection/mod.rs:2527` (inside the client's Retry
  handling). The 0-RTT-after-Retry server path is labelled theory, rightly.
* m1 closed: 49/2650 = 1.85 %, 111/1430 = 7.76 %, so 1.8-7.8 %, 2-8 %, "at least"; the band is the Wi-Fi-lost arm's
  (`network-change.md` at `3045b36c5` :13, :148), so `R` 49-111 is the right pair.
* m2 closed (the evidence file and PR 582 at `18a08d1a4`, PR 582's head); no row name left in the page.
* m3 closed: `design.md`'s line names the `3x` case, the token case and the crowded case.
* m4 closed: `client_conn.rs:530` is the quoted line. m5 closed: the later-connection claim labelled theory.
* n1 ("The server can choose", RFC 8470 line 175), n2 (Figure 3; §2.2's sentence at line 885, verbatim), n3, n4
  (the file dropped from Sources, cited nowhere) closed.
* Nothing else changed: the diff touches only these passages, the header's correction note and the line doc.

**Minor.**
* **m1.** The pin added by `d90d0e217` misses its range: at `b55334fea` `into_0rtt` is at `wire.rs:49` (and
  `enable_early_data` at :32), outside the cited `:26-47`; the range held at `9f0829f0b` (:30, :47). Cite `:28-49` at
  `b55334fea` or `:26-47` at `9f0829f0b`.

**Nits.**
* **n1.** (a)'s WebTransport row, "3 on a crowded server without a token": Chromium's WebTransport client drops every
  NEW_TOKEN (`:547`, the page's own §(b)), so for the browser it is 3 on a crowded server, token or not.
* **n2.** The owner's section, "every client it does not yet know": today the server issues no token, so every dial is
  retried past half a bound, a returning client's too; "every client that holds no address token from it" is exact.

## Resume

2026-12-21 18:14 UTC: findings pushed (no blocker; m1 the wire.rs pin, n1-n2). Next: done.
2026-12-21 18:12 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: RECONNECT-0RTT-FIX checked blind on `claude/reconnect-0rtt` at `d90d0e217` (PR 588, draft, not merged). No blocker.
B1 closed: the false "never retries" corrected in place; `server.rs:129-131`, `admission.rs:8-9/54-58` and WIRE.md's quote re-read;
the crowded rows' round trips (3 today; 2 with a token or 0-RTT; 1 with both) and bands (49-111 / 98-222 ms, 33-48 / 66-96 ms,
derived) recomputed and hold. New quotes verbatim (RFC 9000 §8.1.3, §17.2.5.3; RFC 8446 §2.2; RFC 8470 §3), new quinn-proto 0.11.19
lines hold (`token.rs:162/186`, `endpoint.rs:664/1212-1213`, `connection/mod.rs:2527`). m1-m5, n1-n4 closed; nothing else changed.
Left minor: m1 the added pin `wire.rs:26-47` at `b55334fea` misses `into_0rtt` (:49 there; the range held at `9f0829f0b`);
n1, n2 wording. All in `docs/queue/RECONNECT-0RTT-FIX-REVIEW.md` §Findings. Gate not run (documents only, nothing merged); the
line doc (`docs/lines/transport.md`, "a blind review of the correction is owed") is left to the PR's owner: no branch of mine.
Fixtures: as the page's; no crowded server run; the 0-RTT-after-Retry server path stays theory.
In plain words: the correction is right. When our server is half full it makes new clients prove their address, costing a
round trip, and the page now says so everywhere it matters; for a native app 0-RTT and an address token each win back one
round trip there, for the browser nothing. One cited line range points one commit off, and two phrasings could be sharper.
