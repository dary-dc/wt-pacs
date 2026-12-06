state: done
started: 2026-12-06 03:46 UTC
heartbeat: 2026-12-06 03:48 UTC
by: RMRxLNKY
outputs: docs/queue/ACCESS-OPTIONS.md corrected in place on claude/work-ledger (7acce9bcb); nothing built, no PR, nothing merged; no adoption (coordination.md §Decisions this week unchanged); no line doc owns endpoint security, so none touched.
## Resume
Done 2026-12-06 03:48 UTC. Nothing to resume; ACCESS-OPTIONS-FIX-REVIEW is due (by a session that wrote neither the page nor this fix).

## What changed, each claim re-read at `claude/release-2026-12-07` `972b5fe3b` (its tip at the claim)

* **B1, the raw QUIC door** (*sourced at the code*): `server.rs:72` and `:259` (`wt-pacs/1` always offered; `docs/native/README.md:515` "no new flag"), `:351-352` (`store_for("")`), `:189-192` ("under `--series` the path is not read"), `deploy/server-start.sh:6,31` (`--series` the default). The page now names three doors on 4433, says the address alone reads the series on the default deploy, and gives two ways to shut the raw door: R1, a flag that drops the ALPN on a public host (refused in the handshake by name, `docs/native/README.md` §8.1, quoted), and R2, the token in the raw session's first message (a wire change, the owner's). Every option's server column says which it needs. Also noted: the Origin check of draft PR 499 runs after the raw branch returns, so E does not see that door either.
* **M1**: C1, the server verifies nginx's own `secure_link_md5` form, added with the module page quoted (fetched 2026-12-06); MD5's weaker construction said, and why the expression must not hold `$remote_addr` or `$uri` (*theory*). C2 (HMAC, an nginx helper) and C3 kept.
* **M2**: constant-time compare in B's and C's server columns (*theory*).
* **M3**: D's cell split by wire; RFC 6265 §8.5 quoted ("Cookies do not provide isolation by port."), with RFC 6455 §10.5.
* **M4**: the `exact` server on 4434 (`deploy/compose.yml:32-53`) and nginx's `EXACT_SERIES` locations (`:78-86`) named; the check and key go to both.
* **M5**: `ngx_http_auth_jwt_module` "This module is available as part of our commercial subscription." quoted.
* **M6**: the `headers` support lines (browser-compat-data, main, fetched 2026-12-06: Chrome 157, Firefox 160, Android mirrors, Safari preview, Safari iOS false) replace "not checked"; the token stays out of the server's log. The nginx build-recipe lines the review found are carried, marked *derived*, not run.
* The server's INFO/WARN refusal log of the whole URL named beside nginx's access log (the review's "not findings" note).

## Result

ACCESS-OPTIONS-FIX done; the page is corrected in place, each correction marked *Corrected*. The blocker is closed in the page: the server's UDP port has a third door, raw QUIC under `wt-pacs/1`, which carries no URL and no Origin, and under `--series` (the deploy's default) serves the one series to anyone who reaches the port. No URL check (B, C, F) and no Origin check (E) reaches it. **The recommendation among A-F does not change, but it gains R1**: C with E beside it, R1 (a flag that refuses the native ALPN on a public host) and A where possible; R2 (token in the raw first message) is a wire change left to the owner. The six minors are folded in with their sources quoted. Fixtures: none; nothing built or measured; sources fetched 2026-12-06; nginx's build flags derived from its recipe, not run.

**For the owner, in plain words:** the page about who may open a series missed one way in. Besides the browser's two connections, the server also accepts the native test client's own connection on the same port, and that one carries no link and no series name, so on a box serving one series it hands that series to anyone who can reach it. Checking a signed link (the recommended option) does not touch it. The page now says so and offers two fixes: a switch that turns the native connection off on a public box (browsers do not notice; recommended), or teaching it to carry the link too (a protocol change, yours to decide). It also adds a simpler way to make one link pass both nginx and the server (nginx's own MD5 link format, weaker than the HMAC alternative), and corrects smaller points: cookies do reach the server on the WebSocket path, the second server on port 4434 needs the same check, and iPhones cannot put the token in a header. **Decisions for the owner** (unchanged in number, one added): C, B or A; with C, the MD5 form or HMAC; the native door off on a public host or carrying the link.
