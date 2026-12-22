# OLD-BASE-AUDIT-FIX-REVIEW: findings

Reviewed 2026-12-22: PR 600, `claude/old-base-audit` `ce543bdca` (the same commit as `claude/release-old-base-audit`),
the three commits past `026837e23` (the commit OLD-BASE-AUDIT-REVIEW read), against `claude/release-v0` `aa8e4958e`,
which `ce543bdca` contains. Labels: every verdict is a reading of code or of a document (*source*) or arithmetic on it
(*derived*); nothing was run but `scripts/check_links.py` (3 unresolved, the same 3 as the audit's and its review's) and
the grep below; CI's gate run 50941585971 read: `success` on `ce543bdca`.

## Each closure, re-read

| finding | closure at `ce543bdca` | release reading | verdict |
| --- | --- | --- | --- |
| B1 `decode/README.md:619` | past tense, dated: since 2026-12-11 a stream a frame, so a pause's bound is the connection's window, Chromium's 15 MiB; device queue ≤ H + 15.25 MiB; pays only where Q ≫ 15 MiB (theory) | `link.rs:132-134` a uni stream a frame; `docs/native/quic_streams.py:6` `CREDIT_CONN = 15 * MIB` (`quic_context.cc:21`); 15 MiB + the 256 KiB pipe = 15.25 MiB (*derived*) | closed |
| B1 `decode/README.md:632-633` | dated: the ask's stream outranks the fill's; paused fill streams can hold the connection's credit, so a pause still ends when an ask is in flight (theory, not measured) | `link.rs:133,203-219`: asks at `i32::MAX − n`, fills ranked below every earlier fill; test at `:282` | closed |
| B1 `native/quic-compared.md:80,84` | dated in line, and a head note dating every "today", "the default", "the flag" about stream modes to 2026-12-11 | as above; no `--stream-mode` in `server/src` | closed |
| B1 `av1/adr-unit.md:185` | dated: a stream a frame since 2026-12-11; a group's frames still decode in order on one decoder, so the conclusion stands (theory) | as above | closed |
| B1 `native/README.md:504,595,601` | dated: no stream mode since 2026-12-11, one stream a frame for both ALPNs; the tests in the one shape | `server.rs:365` one `Link::quic` for every session; `link.rs:162-167` `WebTransport` and `Raw` open uni the same way | closed |
| B1 `WIRE.md:459` | "in both stream modes until 2026-12-11, in the one shape since" | as above | closed |
| m1 `CLIENTS.md` | "the only shape in the release since 2026-12-11 (§Asks first, §Adopted)", "removed from the release 2026-12-11"; no 2026-12-02 left but `:108`, another row's date | `adr/stream-shape.md` head: held out of 2026-12-04, adopted 2026-12-11 | closed |
| n1 `connection-migration.md` §5 | `--allow-origin http://localhost:8792` now on the server command, the note above it | `server.rs:67` `--allow-origin`; `origin.rs:43,105` | closed |

## The grep, redone

The FIX's pattern (`docs/queue/OLD-BASE-AUDIT-FIX/grep.md`) over `docs/**/*.md` and `README.md` at `ce543bdca`: **324 hits**,
the FIX's count. Read by file, every present-tense document (`ARCHITECTURE.md`, `glossary.md`, `levers.md`,
`transport/design.md`, `transport-conclusions.md`, `WIRE.md`, `CLIENTS.md`, `rig-limits.md`, `link-conditions.md`,
`native/README.md`, `native/quic.md`, the ADRs, `client/evidence/*`): no hit left that claims a shared stream or a
stream mode is the release's, undated. `ARCHITECTURE.md:1126`'s `bothStreamModes` is the client's contract clause,
still in the release (`client/contract/clauses.ts:280`); `telemetry-server-pipeline.md:234` is a lab harvest's flag
(lab scripts still pass `--stream-mode`, `lab/scripts/neighbour_cells.sh:55`: lab tools, out of this row's scope).

## Findings

No blocker.

**n1:** `glossary.md:27` ("to 2026-12-02"), `adr/telemetry-server-pipeline.md:152` ("until 2026-12-02") and
`transport-conclusions.md` §2's note ("the reading to 2026-12-02") date the end of the shared stream by the work
branch's supersession, where m1 dated `CLIENTS.md` by the release's 2026-12-11. Both dates are in
`adr/stream-shape.md`'s head, so nothing is false; one date per page would read better.

**n2:** `grep.md` classes `rig-limits.md:131` ("so `shared` sends quinn's stock 10-segment batch") as a measurement
fixture; it is a present-tense sentence about "the unified tree", covered by the dated correction at `:123`, eight
lines above (outside the classifier's three-line rule). Nothing to change in `docs/`.

Nothing else changed: `026837e23..ce543bdca` touches 17 `.md` files, each a grep hit or a finding above, and
`docs/lines/transport.md`'s dated entry; no code.

Ready to merge: `claude/old-base-audit`, `ce543bdca`.
