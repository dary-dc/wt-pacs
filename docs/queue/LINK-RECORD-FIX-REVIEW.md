state: done
started: 2026-12-06 15:06 UTC
heartbeat: 2026-12-06 15:44 UTC
by: ybYGzhDr
outputs: findings here; logs in docs/queue/LINK-RECORD-FIX-REVIEW/ (gate-quick.txt, check-mjs.txt, mutants.txt); claude/link-record 8cf4bbbf9 (docs/lines/client.md only); nothing merged, no PR (the brief names none)
## Resume
Done 2026-12-06 15:44 UTC. Nothing to resume. No blocker, so no fix loop appended.
## Findings

Reviewed blind: `git diff 4a0c408dd..aaa8572fa` on `claude/link-record` (ADR §9, `lab/visit-report/check.mjs`, its rows, the line doc), against
`server/src/transport/server.rs` (`handle_incoming`, `ended`, `run_server`'s accept loop) and LINK-RECORD-REVIEW's B1, S1, S2.

**No blocker.**

* **B1 closed.** §9's row now names three cases for a connect error with no `session path` line: refused (the `session refused`
  line's `url` holds the visit), unreached, or a failed handshake (an unnamed `session ended` warning). That matches the code. Every
  exit of `handle_incoming` before `ended(...)` either returns `Err` (`incoming connection`, `handshake`, `raw QUIC session`,
  `incoming session`, `accept session`), which the accept loop logs as an unnamed `session ended` warning, or is the refusal branch.
  Both new checks pass (measured, below), and each one fails when the server is broken.
* **S1 closed by its second option.** The fix gives a reason not to check the exact dial: a check would need an AV1 pair served in
  check.mjs, to guard one call through the already-tested `dialUrl`. This is acceptable. By reading, `connectExact` still dials
  through `dialUrl`.
* **S2 closed.** §9 now says no URL text reaches the `session path` line or a path row, and that the `session refused` line logs the
  URL whole. The old sentence is marked *corrected 2026-12-06* in place.

**S3 (suggestion, not a blocker).** §9 and the line doc say that the unnamed warning is "written before the URL is read". That
holds for the handshake exits. The `accept session` exit (`session_request.accept()`, after `visit_of(&url)`) fails *after* the URL
is read, while the visit is in hand. It still writes the same unnamed warning. The count does not change: such a visit stays
"either", never a UDP failure. But the sentence is wrong for that rare exit. There are two fixes. One rewords the sentence ("before
the URL is read, or at the accept just after it"). The other names the visit on that one exit's warning. The smaller is the
rewording.

**N1.** A session that was served and then ended with an error not closed by its peer also writes an unnamed `session ended`
warning, after its named path line (`ended` returns the `Err` and the accept loop warns). So on a busy server, §9's time rule
("no such warning while the visit dialled, a UDP failure; one, either") moves some UDP failures into "either". The error is
conservative: UDP failures are undercounted, never overcounted. Worth a clause in §9 when the rule is first used on a real host.

**N2.** Mutant ME survives: writing the unnamed line at `info` instead of `warn` passes check.mjs. The check matches the text
`session ended`, not the level §9 names ("warning"). This is harmless for the join, which reads the text.

**N3.** Mutant MD (the stale-pin dial given the server's real hash) is caught only by a hang. When the dial succeeds,
`dialFrom` awaits `wt.closed` with no bound, so check.mjs never prints FAIL and was killed by my 300 s `timeout` (exit 124).
A bounded race (for example, close the transport after `ready` resolves) would turn a regression into a named FAIL.

## Result

1. **Gate** `scripts/gate.sh --quick` green (exit 0) on `aaa8572fa` (`gate-quick.txt`; its skips are named there: DICOM ingest,
   stacks end to end, Firefox, the native painter, the decoders' docker rebuild). Prerequisites I added: nginx from apt, python
   xxhash and numpy, the openjph and xxh3 vendors, the WASM client (wasm-pack installed).
2. **End to end** `node lab/visit-report/check.mjs`: 51 ok, 0 FAIL (`check-mjs.txt`). The stale pin read `Opening handshake
   failed.` on the page; the server wrote `WARN ... session ended err=incoming session: ... certificate unknown`, and its visit
   appeared nowhere. The refused series read `Connection lost.`; the server wrote `INFO ... session refused: series not found code=2
   url="/none/none?visit=<uuid>"`, with no path line.
3. **Mutants of what the fix adds** (`mutants.txt`; the server rebuilt before each run, since check.mjs uses the prebuilt
   `target/release`): MC (a refused session writes a path line naming its visit) is **killed** by the refused check. MD (the
   stale dial pins the real hash) is **caught by a hang only** (N3). ME (the unnamed line at `info`) **survives** (N2). The fix's
   own MA and MB were not re-run.
4. Fixtures and limits: one 4-core cloud container, headless Chromium, loopback, nginx from apt, the grey 24-frame series of
   check.mjs, an empty `--root`. No pair served, no phone, no real link, no Firefox or WebKit. A lost UDP path and a failed
   `accept session` were not produced (both read from the code). The path rows (`--features telemetry`) were not run.

**For the owner, in plain words.** The earlier review found that the design's table said too much. It counted every failed
connection that left no server record as "the network blocked UDP", which would have pushed the WebSocket question the wrong
way. The fix rewrote that line: the visit was refused by the server (and that refusal line names the visit), or never arrived, or
failed its secure handshake. The last two can only be told apart by time. I read the server's code and found no other way to fail
silently. I ran all the automatic tests, then ran the two new checks myself. I also broke the server on purpose three times. One
break was caught cleanly. One was caught only because the test hung, which is a weak signal worth tightening. One was not caught
at all: whether the line is marked as a warning or as information, which does not matter for matching visits. One small sentence
is still slightly wrong: a very rare failure happens after the server has read the visit number, not before. It does not change
any count. Nothing blocks this branch. No product code changed in the fix.
