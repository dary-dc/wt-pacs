# DEPLOY-FROM-ZERO-FIX-REVIEW: findings

Blind review, 2026-12-23, of `claude/deploy-from-zero` at `c2f1663b8` (draft PR 740) against `fcdca3a34`, the commit
`docs/queue/DEPLOY-FROM-ZERO-REVIEW/findings.md` reviewed, and the fix row's brief. The reviewer wrote neither the page
(udmPAyYq), its review (2PN5hqDw) nor its fix (oKF3Fz21). Labels: *read* (source at the cited line), *counted* (grep or wc
at `c2f1663b8`), *theory*. Documents only; nothing built or run.

**Verdict: ready to merge: `claude/deploy-from-zero`, `c2f1663b8`.** No blocker. Every finding closed as worded; two minors.

## The `wtransport` lines, re-read

`wtransport-0.7.2.crate` and `wtransport-proto-0.7.2.crate` fetched from crates.io; the first's sha256 `b4273ce3…c036`
equals `scripts/patch_crate.sh`'s checksum. *Read:* `wtransport-proto/src/session.rs:225-231` returns
`HeadersParseError::MethodNotConnect` unless `:method` is `CONNECT`; `wtransport/src/driver/mod.rs:608-614` stops that
stream with `ErrorCode::RequestRejected` and returns; `endpoint.rs:621-633` `accept` waits on `driver.accept_session()`;
`driver/mod.rs:330-358` is the driver's select loop over uni and bi streams and datagrams. The page's two added citations
hold too: `wtransport-proto/src/lib.rs:45` `WEBTRANSPORT_ALPN: &[u8; 2] = b"h3"`, `headers.rs:28` `pub fn generate_frame`.
quinn 0.11.11 (the patched version) has `pub fn set_server_config` at `src/endpoint.rs:275`; `Cargo.toml:56` points
`wtransport` at `patched/wtransport`; `websocket.rs:73` and `server.rs:277-297` say what the page quotes.

## Each finding

| finding | closed? | checked by |
| --- | --- | --- |
| B1 | yes | the answer with the four citations; "another HTTP/3 stack" gone (grep); three routes, each with cost and gains kept, route 3's loss matches §3's −0.99/−1.01; A's cons, the table row, §Open and the recommendation restated ("the reading is done … route 1's spike") |
| B2 | yes | B with nginx has its pieces, losses, first visit, pros, cons, a table row and its place against D in the recommendation; glibc replaced by the musl report labelled "its report … not rerun here"; H13's restarter marked *theory* |
| M1 | yes | D at 795–810 plus HTTP/3 lines; its four added items; "nothing it has today" now "no feature"; the Docker path *not measured*; the table's steps column |
| M2 | yes | no supervisor, `wait -n`, about 40 lines; the set-aside reason now the four real costs |
| M3 | yes | `Range` dropped (*counted*: none in `client/`); `websocket.rs:73` credited; the reload open to every option; CSP, MIME, the `/` rewrite and the visit receiver's 403, `client_max_body_size 16k`, two `limit_req` zones and automated filter listed (`visit-report.conf:4-9`, template :15-17, :33-34, :47-75, *counted*) |
| m1, m3 | yes | 858 in 18 files with `seccomp-uring.sh`; the profile "generated … not counted as upkeep" (page and `inventory.md`) |
| m2 | yes | 12 steps (rows 0–11), 11 by hand, CI's build automatic, as `inventory.md` §2 |
| m4 | yes | `grep -c '^## '` 15, `'^### '` 3; 7 `claude/` names (3 distinct), `UDP-PORT-REACH` once, "queue" 4 times (*counted*) |
| m5, m7 | yes | `server-start.sh:25-32` writes the file; `check_equivalence.sh` against `dev-server.py` |
| m6 | yes | a steps column per option; 8 steps named as not depending on it (the findings said at least 7) |

Nothing else changed: `git diff fcdca3a34 c2f1663b8` touches the page, one paragraph of `inventory.md` §1e and the line
doc's PR 740 entry, each traceable to a finding. Merged onto `claude/release-v0` (`origin` at this review) in a scratch
tree with no conflict: every line doc within 12 288 bytes (`release.md` 12 131), `scripts/check_links.py` the same 3
unresolved links as the base, none from this branch. No row, campaign or lever name, host name or address in the page.

## Minors (for the row that gathers them; none blocks)

* m1. D's "§4's 50–64 lines" against the review's 50–72: the review's upper end counted `websocket.conf` (14) "if it goes";
  the page does not say whether its range does. *Counted* here, roughly: the `exact` service and references in
  `compose.yml` 29, the template's exact locations 8, the entrypoint's branch 7, `compose.host.yml`'s service a few; so
  about 50 without `websocket.conf` and about 64–66 with it. Say which.
* m2. The side-by-side's "processes on the host" lists no probe for B with nginx (nor, as before, for A + B), while B is
  credited with H13's restarter, which is a probe on a timer or a watchdog. Add it, or say the watchdog replaces it.

The line doc's "the fix's blind review is owed" (`docs/lines/release.md` on the reviewed branch) is left for the merge:
changing it here would move the reviewed commit.
