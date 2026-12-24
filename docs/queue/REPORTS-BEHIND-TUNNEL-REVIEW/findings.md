# REPORTS-BEHIND-TUNNEL-REVIEW: findings (2026-12-24)

Reviewed: `claude/reports-in-server-build` at `6280cb2bf` (merge `8c14ea0d5` of `b2fd25117` and `claude/release-gather-6` `f177083f8`),
PR 795. Blind: this session wrote none of it. Container: Linux, cargo, node 22, no wasm-pack; nothing on the lab host or a phone.

## What was checked (measured here unless marked)

* **The merge.** `git show --remerge-diff 8c14ea0d5`: `server.rs`'s conflicts are fields only, both kept (`reports`,
  `websocket_behind_proxy`); compose keeps 811's (no exact service) and #792's `--websocket-behind-proxy` with 795's `VISIT_REPORTS`;
  nginx's receiver (`visit_report` log, maps, `visit_kept_test.py`) gone as 795 removed it; entrypoint and gate lists both sides'.
* **Plan (a) as built** (`websocket.rs` `answer`): under the flag the reader is `X-Real-IP` (none or unparsable: 400) for both the
  upgrade's admission place (held in `Upgrade` as `_reader_place` until the session ends) and the report's rate; else the TCP peer.
  `server-start.sh` writes `reports_url` as `https://<WS_URL host>/id/visit-report`, nginx's `/id/` sets `X-Real-IP $remote_addr`.
  One change of order from #792: the origin check now precedes the admission place (a foreign origin takes no place). No harm found.
* **Claims rerun.** `cargo test -p series-server`: 181 passed, 4 ignored (lib). Deploy: `web-files_test.sh`, `entrypoint_test.sh`,
  `compose_test.py`, `server_start_test.sh` ok; `server/dev-server.test.py`, `client/viewer/telemetry.test.mjs` ok.
* **Mutants redone** (each reverted):
  M1 the report's rate on the socket's peer: `behind_a_proxy_each_named_readers_reports_are_counted_apart` fails.
  M2 the reader's place dropped at once (`_` for `_reader_place`): `behind_a_proxy_each_named_reader_is_bounded_by_its_own_address` fails.
  M3 schema `1..=4`: `only_an_object_of_schema_1_to_5_from_no_automated_visit_is_kept` fails (the page sends `SCHEMA = 5`).
  M4 (new) no `X-Real-IP` falls back to the peer instead of 400: both behind-proxy tests fail.
* **CI** (read, not rerun): run 51571431711, `gate` on `claude/release-reports-behind-tunnel` at `6280cb2bf`: parts, deploy,
  gate (lab), gate (product) all success; deploy's "Telemetry offered and kept by default…" (page → nginx 443 `/id/` → server kept,
  across the server made anew) and "Through nginx, one reader's 17th WebSocket refused and another reader's first admitted" success.
* **Nothing outside the brief.** After the merge: THIRD_PARTY_NOTICES regenerated, gate.yml's telemetry step moved to the server's
  receiver, `telemetry-check.mjs` compares the send to the transport file's `reports_url`: each 795's own breakage, found by CI.
* **Line-doc size** on the merged tree (`claude/release-v0` `8d8f81d40` is an ancestor, so the merge is the tip's tree): all within
  12 288 bytes; `scripts/comment_budget.sh` ok.
* **Simpler form.** None found: one address rule for upgrade and report is the plan's (a); the 400 shares `named_reader` with the dial.

## Findings

No blocker.

* **m1 (doc wording)**: `docs/adr/telemetry-in-production.md` §10.6, "Both carry the tunnel's one address … (a) in published mode …
  its fix row is in the queue", is no longer true for published mode since this merge; §10.1 (3) was corrected in place, this line
  was not. For the row that gathers minors.
* **Problem found, its action**: with `WEB_HOST_NETWORK=1` (off by default; ADR §10.6 (b), the owner's open choice) nginx tunnels from
  the host's own address to `PUBLISH_ADDR:4433`, which readers also reach, so the flag stays off and every tunnelled reader's WebSocket
  and report count as one address (README §Visit reports says so). *Derived, not run.* Not this merge's doing. Appended
  WEB-HOST-TUNNEL-READER (held on the owner's (b)) and its review.

ready to merge: claude/reports-in-server-build, 6280cb2bf
