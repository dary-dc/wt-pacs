# FIRST-VISIT-443-BUILD-REVIEW: findings

Blind review, 2026-12-23, of PR 727, `claude/first-visit-443` at `b53baacb0` (four commits on `claude/release-v0` `d38be878b`),
against FIRST-VISIT-443-BUILD's brief and the queue's §Reviews. Verdict: **two blockers**; not ready to merge.

## What holds

* **The found fault (read, holds).** `deploy.sh` runs `compose.host.yml`, whose server has `ports: !reset []`; the round-trips
  diff's publish line would have moved nothing.
* **The rule works as the page says (rerun, measured, behaviour).** `docs/transport/evidence/udp-443/run.sh` rerun here: the
  same three lines as `run-2026-12-23.txt` (DNAT and REDIRECT reach 4433, the answer leaves from 443; WT_PORT=4433: nothing).
  Fixtures as the page names them: iptables 1.8.10 (nf_tables), Linux 6.18, one cloud container, no Docker, ufw, browser or QUIC.
* **Quotes found at their sources** (fetched 2026-12-23): RFC 9460 §2.3 ("the indicated port number if a non-default port number
  is specified"), §9.1 (the 443 QNAME sentence), §7.1.1 (`no-default-alpn`), §9 ("the single value"), §3 (SVCB-optional
  fallback), verbatim; iptables 1.8.10 `extensions/libxt_REDIRECT.man` ("It redirects the packet to the machine itself by
  changing the destination IP to the primary address of the incoming interface"); ufw `doc/ufw-framework.8` *Port
  Redirections* (`#CONFIG_PREFIX#/ufw/before.rules` in the source). Labels theory/derived/measured used as defined.
* **Tests and mutants.** `deploy/host-setup_test.sh` and `deploy/deploy_test.sh` pass. Five mutants of my own, all killed: the
  live `-D` dropped; REDIRECT to 4434; `WT_URL` keeping `:443`; deploy.sh's Alt-Svc refusal dropped; the ufw reload dropped.
* **Scope.** Only `deploy/` and docs changed; no server or client code. Comment budget ok; every line doc under 12 288 bytes on
  a scratch merge into `d38be878b` (clean, no conflict). The verdict "the page's HTTP/3 takes the port" stays inside its
  fixtures and is marked provisional.

## Blockers

**B1. With `WT_PORT=443` the WebSocket client dials nginx, not the server, and fails; the README and the page say the
opposite.** In the deploy (`compose.host.yml`) the server's `WS_URL` is `""` (`deploy/compose.host.yml`, tested by
`server_start_test.sh` "no ws_url, so the page dials the server's own TCP 4433"), so the transport file names no `ws_url`.
The `ws` client then dials `options.wsUrl ?? url.replace(/^https:/, "wss:")` (`client/transport/ts/ws-session.ts:27`): with
`WT_URL=https://DOMAIN/` that is `wss://DOMAIN/id/…`, TCP 443, nginx. In host mode nginx has no `/id/` location
(`WS_UPSTREAM` emptied; `deploy/nginx/entrypoint.sh:29`), so the upgrade gets nginx's 404. Today, on 4433, the same client
reaches the server's own TCP 4433. So turning the setting on breaks `?client=ws`, and a deploy with `CLIENT=ws` entirely, while
`deploy.sh`'s WebSocket check still passes: it dials `https://$domain:4433/` directly, not what the page dials. False as
written: `deploy/README.md` §The transport on UDP 443 ("`?client=ws` dials TCP 4433") and `udp-443.md` ("The host-network
WebSocket is on TCP 4433, so `?client=ws` does not reach…"). *Read from the code*, not run in a browser.
Fix, simplest first: (1) with `WT_PORT=443`, host-setup writes a WebSocket base `wss://$DOMAIN:4433/` that `compose.host.yml`
passes to the server as `WS_URL` (empty otherwise, as today), so the file names `ws_url`; check what `/id/` means with
`EVERY_SERIES=1`. (2) `deploy.sh`'s WebSocket check dials the URL the page would (the file's `ws_url`, else `wt_url` with
`wss:`), which would have caught this. Both, with a deploy_test case and a mutant each.

**B2. On a ufw host, `WT_PORT=4433` does not take the live redirect out, and each `ufw reload` adds another copy.** ufw's
`ufw_reload` is `ufw_stop` then `ufw_start` (`src/ufw-init-functions`, ufw at `bdb71dc`, 2025-01-20); with the default
`MANAGE_BUILTINS=no` (`conf/ufw.defaults`) stop deletes only ufw's own chains and never flushes the nat table, and start loads
`before.rules` with `iptables-restore -n`. Shown in a network namespace with that same `iptables-restore -n` (not ufw itself):
1 rule after the first load, 2 after a reload with the rule, still 2 after a reload with the rule taken out of the file
(`ufw-reload-netns.sh`, output `ufw-reload-netns.txt`, iptables 1.8.10). So the README's "`WT_PORT=4433` puts it back" holds
on the iptables path, which deletes live, but on ufw only after a reboot; and UDP 443 stays sent to 4433 if the owner then
turns on the page's HTTP/3. The ufw test stubs `ufw` and checks the file and the reload only. Fix: in the ufw branch, after the
reload, delete the live rule while `iptables -t nat -C` finds it when `WT_PORT=4433` (and with 443, insert it only if absent
rather than relying on the reload, or say the duplicates are harmless); a test of the live table on the ufw path; a mutant.

## Minors (no fix row of their own)

* m1. `run.sh`'s `WT_PORT=4433` case starts from an empty rules file, so it shows no rule saved, not a rule taken out; the
  443→4433 transition is shown only with stubs.
* m2. No CI ran on `b53baacb0` (the branch is not `claude/release-*`, so `gate.yml` does not fire); the gate result below is
  this container's: `scripts/gate.sh --quick --no-browser` on the scratch merge stops at its prerequisite (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing, `gate.log`), as the build row's did; the two deploy test files, the comment budget and the line-doc size were run by hand and pass. The line doc (`docs/lines/release.md` on the PR's branch) is left to FIRST-VISIT-443-FIX: a review pushes no branch of its own.
