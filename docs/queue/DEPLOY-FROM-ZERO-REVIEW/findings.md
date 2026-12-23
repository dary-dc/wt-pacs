# DEPLOY-FROM-ZERO-REVIEW: findings

Blind review, 2026-12-23, of `docs/design/deploy-from-zero.md` with `inventory.md` and `survey.md` on `claude/deploy-from-zero`
at `fcdca3a34` (draft PR 740), against the brief in `docs/queue-measure-2026-12-22.md` §DEPLOY-FROM-ZERO and the row's plan.
The reviewer wrote none of it. The brief asked for an advocate for today's deployment and one for each option. Four advocates
wrote these cases, each from its own reading of `deploy/` and `server/` at that commit: today, A, B, and one for C and D. Their
claims that a finding rests on were rechecked here, and the line numbers below are the reviewer's own. Labels: *read* (the code
or source at the cited line), *counted* (wc or grep at `fcdca3a34`), *theory*, *measured*.

**Verdict: not ready to merge.** Two blockers, three majors and seven minors follow. Fix row DEPLOY-FROM-ZERO-FIX and its
review are appended. Nothing was merged, and none of these findings faults the page's counts of today. The 840-line sum
rechecks exactly (17 files listed in `inventory.md`, summed with wc), and so do the proofs of non-use for `exact`, the
WebSocket tunnel and the isolation guard (`client/transport/consumer.js:245-246`).

## Blockers

**B1. A's one open question is answered from the source, and the answer changes A's cost and its recommendation.** The page
says it is "not checked" whether `wtransport` 0.7 answers an ordinary HTTP/3 `GET`, and calls "another HTTP/3 stack on the
same `quinn` endpoint" the fallback and A's largest cost. The source settles it (*read*, `wtransport` 0.7.2 from crates.io,
the version `patched/wtransport` builds):
* `wtransport-proto-0.7.2/src/session.rs:225-231`: `try_from` returns `HeadersParseError::MethodNotConnect` when `:method` is not `CONNECT`.
* `wtransport-0.7.2/src/driver/mod.rs:608-614`, verbatim: `Err(HeadersParseError::MethodNotConnect) => { stream .stop(ErrorCode::RequestRejected.to_code()) ... return Ok(()); }`.
  A `GET` is therefore reset with H3_REQUEST_REJECTED inside the driver. The application never sees it, and no response is written.
* `wtransport-0.7.2/src/endpoint.rs:621-633`: `IncomingSessionFuture::accept` waits on `driver.accept_session()`, so a connection that carries only `GET`s never yields.

So stock `wtransport` cannot serve the page. *Theory:* if an HTTPS record advertised h3 to this endpoint unchanged, every page
request would be refused. A second stack "beside" `wtransport` is not available on one connection either: the page and
WebTransport both use ALPN `h3`, and each stack's driver takes the connection's control streams (`driver/mod.rs:330-358`).
That route means replacing `wtransport` with `h3` and `h3-webtransport`, and porting
`patches/wtransport-0.7.2-settings-in-handshake.patch` (140 lines). It is the costliest route, not the fallback. The route
the page omits is a second patch to the crate this repository already patches (`Cargo.toml:56`). At `driver/mod.rs:610`,
the patch would hand a non-CONNECT request to the application instead of stopping it. *Theory:* about 60-100 lines plus a
route table, and it keeps both first-visit gains. The third route serves the page on TCP 443 only, with an HTTPS record for
`h2`. It needs no patch, keeps the dial's −1.01 and loses the page's −0.99 and the config's −1.01: on first visit it is
worse than D.

**Fix:** state the answer with these citations. Replace "another HTTP/3 stack" with the three routes, each with its cost
and what it keeps of the gains. Restate the recommendation's "once its one unknown … is settled by a reading and a spike":
the reading is done, and what remains is the patch's spike.

**B2. B with today's nginx, the variant that needs no product code and no Docker, is given one clause and is never weighed
against D.** §3 B says "Combines with A (one binary, one unit) or with today's nginx (two units)". Only B with A gets a
pieces-left list, a row in the side-by-side table and a place in the recommendation. B with nginx (two units, host nginx
with D's HTTP/3, the transport on 4433 plus the hint) has D's first-visit gains (measured apart, as D's are). It also drops
dockerd, compose (113 lines, *counted*), `push-image.sh`, `seccomp-uring.sh` and its generated profile, and the shared
volume, which becomes a directory under `/run`. It is not gated on B1. The brief asks for each option's pieces, pros and
cons, so this arm sits below its best. Its honest losses are nginx no longer pinned by digest, and HTTP/3 depending on the
host's nginx package (*theory*).
Two of the page's statements about B also under-sell it:
* "links the host's glibc unless built static": the B advocate built the server for `x86_64-unknown-linux-musl` with no code
  change. It reported a 6.3 MB static binary that served the smoke series (one build, one x86-64 container, as reported by
  the advocate and not rerun here; frame path, io_uring at run time and arm64 not run).
* "the same gap as today, H13": systemd can restart a hung unit, through `WatchdogSec=` with `sd_notify`, or through a timer
  running `series-probe || systemctl restart`. Compose cannot (`deploy/README.md` says so). B is the option where H13's
  restarter is native (*theory*).

**Fix:** give B with nginx its own pieces-left list, its own row in the table and its own place in the recommendation
against D. Correct the two statements.

## Majors

**M1. D's cost is understated, in lines and in steps.**
* "about 700 + 883": §4's removals that fall inside the 840 come to about 50-72 lines (*counted*: the `exact` service at
  `compose.yml:36-59` and its other references, `compose.host.yml`'s exact lines, the template's exact locations, the
  entrypoint's exact branch, plus `websocket.conf` 14 if it goes). D is therefore about 770-790 lines plus its additions.
  `Containerfile.prebuilt`, `build-arm64.sh`, the agent and the `.te` file are not in the 840.
* "Loses: nothing it has today" holds for features. D still adds a new UDP 443 parser that nginx calls experimental, a
  provider rule for UDP 443 (inventory step 2 lists UDP 4433 only), an HTTPS DNS record, and no check of HTTP/3. Today's
  checks use `HTTP/2 200` only (`deploy/deploy.sh:28`), and a broken QUIC listener goes unseen because browsers fall back
  to TCP.
* The page's QUIC would pass through Docker's published-port path; whether that costs anything is not measured.

**M2. C's set-aside reason is wrong, though its verdict is defensible.** C needs no supervisor: an entrypoint can start both
processes and exit with `wait -n`, and `restart: unless-stopped` restarts the container. Counted, C drops the `web` service,
the `transport` volume and its mounts, `depends_on`, one image stage and one image name per variant. That is about 40 lines
and several pieces, against a script of about 10 lines (*theory* for the script). The real costs are a server and nginx under
one CPU cap and one seccomp profile, mixed privilege in one container, and nginx restarted on every server restart. Say
those instead.

**M3. A's HTTP work and its unique gains are both mis-sized.**
* Over-stated: "range, conditional requests, gzip, rate limits". The client sends no `Range` (*counted*: no `Range`
  header in `client/`), conditionals matter only for `no-cache` revalidation, and the only rate limit is on
  `/visit-report`.
* Over-stated: the TLS TCP listener on the QUIC port's number already exists, "Binds TCP on the QUIC endpoint's port
  number" (`server/src/transport/websocket.rs:73`). The WebSocket on 443 costs nothing more.
* Over-credited: "a reload with no restart, which today's server cannot do" is given to A alone. The server owns its
  `quinn::Endpoint` (`server.rs:277-297`), and `Endpoint::set_server_config` exists (`patched/quinn/src/endpoint.rs:275`),
  so any option could reload (*theory*).
* Under-stated: the losses of nginx list neither CSP and MIME types, nor the `/` rewrite, nor the visit receiver's
  foreign-Origin 403, body cap and automated-visit filter (`deploy/nginx/wt-pacs.conf.template`, `visit-report.conf`).

## Minors (gathered at the end, per §Rules of this file)

* m1. "19 files, 840 lines": the sum lists 17 files. `seccomp-uring.sh` (18 lines) is missing from it.
* m2. "11 steps, 9 manual" does not match inventory's 12 rows (0-11), 11 of them run by hand.
* m3. The 883-line seccomp profile is generated by an 18-line script, so charging it as upkeep in "840 + 883" overstates today.
* m4. README "19 sections": 18 `##`-level headings (*counted*). "About 26" ledger names: give the count's pattern (a grep finds 7 branch names).
* m5. The transport file is written by `deploy/server-start.sh:25-32` in the server's container, not by the server.
* m6. No option has a step count to set against today's 11, and at least 7 of them do not depend on the option.
* m7. `check_equivalence.sh` "compares against nothing" under A: it compares against `dev-server.py` and could be pointed at the new server.

## Not done here

The line doc's "its blind review is owed" (`docs/lines/release.md` on `claude/deploy-from-zero`) is the fix row's to update:
that branch is not this row's. Nothing was built or run beyond the B advocate's one scratch build outside the repository.
