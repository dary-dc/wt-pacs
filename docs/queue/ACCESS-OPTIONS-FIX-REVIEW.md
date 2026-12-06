state: done
started: 2026-12-06 04:10 UTC
heartbeat: 2026-12-06 04:11 UTC
by: tVw3vn9L
outputs: this file (claude/work-ledger): findings, no blocker, two nits. Nothing built, nothing merged, no PR; no adoption (coordination.md §Decisions this week unchanged); no line doc owns endpoint security, so none touched.
## Resume
Done 2026-12-06 04:11 UTC. Nothing to resume. Reviewed `docs/queue/ACCESS-OPTIONS.md` as corrected by ACCESS-OPTIONS-FIX (`7acce9bcb`, by RMRxLNKY; the page by Ls5T6UmA, the first review by 6gy5qc2D; this session wrote none of them), every code claim at `claude/release-2026-12-07` `972b5fe3b` (still the branch's tip at this review), every quoted source fetched again 2026-12-06.

## What was checked, and how

* **B1, the raw door: closed.** The page now names three doors on 4433 and what each needs. At `972b5fe3b`: `server.rs:72` `pub const NATIVE_ALPN: &[u8] = b"wt-pacs/1";`, `:259` `tls.alpn_protocols.push(NATIVE_ALPN.to_vec());` (no flag), `:296-302` the raw branch returns before `with_quic_connecting` (`:303`), `:352` `sessions.store_for("")`, `:189-192` "under `--series` the path is not read" and `Series::One(store) => return Ok(...)`, `:350` the doc line on `--root` and the test at `:873` `under_root_a_raw_session_is_refused_as_a_bad_series_name`: **all true**. `websocket.rs:150` `sessions.store_for(&url)`: **true**. `deploy/server-start.sh:6` (`EVERY_SERIES:=` empty), `:20-26` (`--root`), `:31` (`--series`): **true**, so "the address alone" on the default deploy holds on all three doors. `docs/native/README.md:515-516` "no new flag: the raw ALPN is always offered, since offering it changes no byte a browser sees (§8.1)" and §8.1 (`:454-457`) "In QUIC no overlap is fatal: `no_application_protocol`, connection error 0x178 ... an unknown ALPN is refused in the handshake by name": **verbatim**, so R1's mechanism (drop the ALPN, the native client refused by name, no browser byte changed) follows from the native design's own reading. `docs/WIRE.md:335` §The raw QUIC mapping exists, so R2 is rightly a wire change and the owner's. ENDPOINT-ORIGIN's diff (`claude/endpoint-origin` `f865dfd5f` against `972b5fe3b`) puts `sessions.origins.admit` after `with_quic_connecting`, after the raw return: E's "does not see the raw door" is **true**.
* **M1 (nginx's own form): closed.** C1 is added with its weakness and two sound constraints (no `$remote_addr`, no `$uri`, since the session path `/` and the metadata path `/series/metadata` differ, `wt-pacs.conf.template:70-77` and `compose.yml:16`). Module quotes "Defines an expression for which the MD5 hash value will be computed and compared with the value passed in a request." and "The MD5 hash value passed in a request is encoded in base64url.": **verbatim**. The MD5 weakness is labelled *theory, not analysed*: right.
* **M2 (constant-time compare): closed** in B's and C's server columns.
* **M3 (cookies on the WebSocket upgrade): closed.** RFC 6265 §8.5 "Cookies do not provide isolation by port.  If a cookie is readable by a service running on one port, the cookie is also readable by a service running on another port of the same server.": **verbatim** (rfc-editor.org text, fetched 2026-12-06). The D cell now separates the two wires correctly.
* **M4 (the 4434 server): closed.** `compose.yml:32-53` (`exact`, profile `pair`, no `EVERY_SERIES`, so `--series`; published `4434:4433` udp and tcp) and `wt-pacs.conf.template:78-86` (the two `EXACT_SERIES` locations): **true**.
* **M5 (`auth_jwt` commercial): closed.** "This module is available as part of our commercial subscription." and `auth_basic`'s "Access can also be limited by address, by the result of subrequest, or by JWT.": **verbatim**.
* **M6 (`headers` support): closed.** mdn/browser-compat-data main, `api/WebTransport.json`, `options_headers_parameter`: chrome 157, chrome_android mirror, firefox 160, firefox_android mirror, safari "preview", safari_ios false: **as the page says**. The log line is right: `log_series_refusal` (`:381-388`) prints the URL only, INFO for a client's mistake, WARN for the operator's.
* `deploy/README.md:315` names nginx 1.29.8: **true**. The pkg-oss build-flag reading stays *derived, not run*, as labelled.

## Findings

No blocker. Two nits, neither changes a claim or the recommendation:

* **n1.** R1's text does not say the flag applies to the 4434 server too; the page's "whatever is chosen applies to it too" covers it, but R1 is where a builder will read. One clause.
* **n2.** C1's MD5 note says the key is "prefixed or suffixed"; for a secret placed last (nginx's example) length extension does not apply, for one placed first it does (*theory*). Worth one clause when the owner weighs C1 against C2.

**Does the recommendation still follow?** Yes. B1 adds R1 to every URL-checking option and changes nothing among A to F; C + E + R1, with A where the host allows, remains the cheapest option that covers both URL doors with an expiry, and R1 over R2 for V0 follows from R1 being a flag with no wire change while the native client is a measurement tool. Still *provisional*: the host and its readers are the owner's open question.

## Result

ACCESS-OPTIONS-FIX-REVIEW done, no blocker: the second round closes B1 and M1-M6 at their sources. Every code line the corrected page cites is where it says at `972b5fe3b`, every new quote is verbatim, and the browser-support and nginx-module lines match what was fetched today. Two nits (R1 should name the 4434 server; the MD5 note could say which key position allows length extension) are left for whoever builds the chosen option. Fixtures: none, nothing measured; sources fetched 2026-12-06; the pkg-oss build flags derived, not run (no Docker daemon here).

**For the owner, in plain words:** the options page is now correct and complete enough to decide from. It says that today anyone who can reach the box can read its series, that a password on the web page would not stop that, and that the native test client's own connection is a third way in that must be switched off on a public box (a flag) or taught to carry the link. The recommendation stands: a signed link with an end date, checked by the server, with the native door switched off on a public host. Your decisions are unchanged: C, B or A only; with C, nginx's MD5 link form (least code) or HMAC with a small nginx helper (stronger); and the native door off or carrying the link.
