state: done
started: 2026-12-06 14:19 UTC
heartbeat: 2026-12-06 14:43 UTC
by: 919oCtCB
outputs: claude/link-record aaa8572fa (9142f5abf ADR §9 and check.mjs, rows/check-1206-link-record-fix.txt; aaa8572fa docs/lines/client.md); ledger: LINK-RECORD.md's result corrected (S2), gate log, check.mjs log and two mutants in docs/queue/LINK-RECORD-FIX/; nothing merged, no PR (the brief names none)
## Resume

Done 2026-12-06 14:43 UTC. Nothing to resume; LINK-RECORD-FIX-REVIEW is due (blind, from a session that wrote none of it).

## Result

1. **B1, the smaller fix: the row corrected in place, no server change.** A handshake fails before the server reads the URL, so no
   server line could ever name that visit; making the lines tell the cases apart is not possible for it. ADR §9's row now reads: a
   visit with `errors.connect` and no `session path` line was refused (a `session refused` line's `url` holds its visit), or never
   reached the server (a UDP failure), or failed its handshake (a stale pin, TLS, ALPN: an unnamed `session ended` warning). The
   last two are told apart only by time. The report keeps `connect` alone, so the page cannot tell any of them apart.
2. **Claimed, measured** (`lab/visit-report/check.mjs`, 51 ok, `rows/check-1206-link-record-fix.txt`): a dial with a wrong pinned
   hash leaves `WARN session ended err=incoming session: ... certificate unknown` and no line naming its visit; a series that a
   `--root` server does not have leaves `session refused: series not found code=2 url="/none/none?visit=<uuid>"` and no path line.
   The page read `Opening handshake failed.` and `Connection lost.` respectively. Mutants (`LINK-RECORD-FIX/mutants.txt`): MA (no
   warning on a failed session) and MB (the refusal line without its URL) each killed by its check.
3. **S1, no check, for its cost.** To cover the exact downloader's dial, `check.mjs` would need a served AV1 view with its exact
   HTJ2K pair (an AV1 encode of the grey series, a second server, the AV1 decoder in headless Chromium). That is a lot to guard one
   call that goes through `dialUrl`, which is already tested (M5 killed). The first round run with a pair shows it either way: the
   exact session's `session path` line names the visit or it does not.
4. **S2 corrected in place**: ADR §9's "so no text from the URL reaches a log" now says the `session path` line and path rows; the
   refusal line logs the URL whole, as before. The same correction is in LINK-RECORD.md's result, dated.
5. **Gate** `scripts/gate.sh --quick` green on 9142f5abf, 56 steps (`gate-quick.txt`, its skips named). A first full run failed once at
   `client/view/clock.test.mjs`, a 7 ms timing check under load in a file this branch does not touch. It passed 5 of 5 alone, and the rerun was green.
6. Fixtures and limits: one cloud container, headless Chromium, loopback, nginx from apt, the grey 24-frame series, an empty
   `--root`. No phone, no real link, no Firefox or WebKit. A lost UDP path was not simulated (theory). The page's error text was seen in one run each.

**For the owner, in plain words.** The review found that one sentence of the design overclaimed. It said that if a page reports
a connection error and the server has no line for that visit, the connection never got through, and so counted it as a UDP
failure. In fact there are three cases. (1) The server refused the series. It writes a refusal line, which does include the
visit number. (2) The secure handshake failed, for example because of an old certificate after a restart. The server logs a
warning, but it cannot name the visit, because the handshake fails before it reads the address. (3) Nothing arrived at all. I
corrected the sentence: the first case is matched by the visit number, and the other two can only be told apart by the time of
the server's warning. I added two automatic checks that show what the server writes in the first two cases. I also broke the
server on purpose twice, and each check caught it. No product code changed. I did not add a check for the lossless connection:
it would need a whole second encoded series in the test, and the line it would protect already goes through tested code.
