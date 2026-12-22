# OLD-BASE-AUDIT: each code claim of the six studies, re-read at the release

Read 2026-12-22 against `claude/release-v0` `aa8e4958e`, on `claude/old-base-audit` from `claude/migration-docs-review`
`45954012a` (PR 592 with its review's fixes, the release beneath it). Three read-only passes, two studies each, then every
"differs" re-checked by the row before it was corrected. Pinned crates: quinn-proto 0.11.18/0.11.19 and quinn-udp
0.5.15/0.5.16 fetched from crates.io, sha256 matching the studies' and `scripts/patch_crate.sh`'s (`a9746dbde176`,
`0e750cca55fe`, `35a133f956da`, `af66907df186`), `diff -r` of each pair. Labels: every verdict is a reading of code
(*source*), nothing run. NC network-change, CM connection-migration, MM migration-mechanics (transport/evidence);
AS app-shell-options, MC migrating-client, NM native-migration (native/evidence).

## Differs: corrected in place, dated 2026-12-22

| claim | read at | release reading | correction |
| --- | --- | --- | --- |
| NC §2 table: the transport is fixed in `viewer.js` | `265ba3a7b` | `client/viewer/head.js:24-42` `CLIENTS` (head.js at the old base too) | path |
| NC §4: "quinn's 12 000 B initial window", `X(F)` ≈ 7R | `265ba3a7b` (default `cubic-restart`) | `tuning.rs:15-17` `#[default] Bbr`; BBR's 200 × 1 200 = 240 000 B (stream-shape.md §Adopted) | 12 000 named `cubic-restart`'s; under `bbr` ≈ 3R and 2R, still one R apart |
| NC §4: five slow-start rounds, "+ up to 3R" | `265ba3a7b` | as above: about two rounds | bound is the old server's; ≈ +1R at the release; a run names `--congestion` |
| NC §7: `networkChanged()` at `downloader.js:905-907` (PR 583) | PR branches | 906-908 on PR 583, 905-907 on PR 590; release has none (`:893-894` only `watch()`) | lines per branch |
| CM §5: the 12-07 commands | migration-official | `server.rs:67,195` origin check: a page on `localhost:8792` dialling another host is refused without `--allow-origin` | one comment line in the commands |
| MM §3 quinn row: quinn-proto 0.11.18, quinn-udp 0.5.15 as this server uses it | migration-official | `Cargo.lock` 0.11.19 (patched), 0.5.16 | versions; diffs touch nothing read |
| MM §3 "quinn newest (quinn-proto 0.11.19, …)" | — | the release already pins 0.11.19 | framed |
| MM §3: PR 589's patch keeps the window | — | not in `patches/` at the release | "(not in `claude/release-v0`)" |
| MM §3 sources: 0.11.18 / 0.5.15 hashes | 0.11.18, 0.5.15 | diffs: padding to the MTU, CONNECTION_CLOSE room, two stream-limit checks; quinn-udp a split `recv_single`; `migrate`, `update_rem_cid`, path checks, `AF_INET6` conversion unchanged; lines shift −3 (mod.rs past ~810), +14 (unix.rs past 540) | a dated re-read sentence |
| MM §4: "this server as it ships (quinn 0.11.18…)" | — | 0.11.19 patched, dual-stack `server.rs:279-283` | version |
| MM §5: 0.11.18 "the version this branch's `Cargo.lock` pins" | — | false at this branch and the release | named migration-official's |
| NM §2: the two quinn-proto patches add lines at `:222`, `:1685` | — | reply-repeated-initial also at `:344`, `:2704`, `:2720`, `:2745` and `config/transport.rs` | the full list |
| NM head: `lab/switch-client/` on PR 585 | `3687932f5` | not in the release | "not in `claude/release-v0`" |
| AS §The answer: the shell's fetches are metadata, transport file, listing | release 12-20 | also level/exact/pair paths (`viewer.js:311,333`, `pair.js:17,50`) and `/visit-report` (`telemetry.js:9,73,141`) | added |
| AS §The answer, MC §2 A: the client unchanged, `head.js` honours `"client": "ws"` | release 12-20 | a dialling link (`?port=`, `dial-link.js:41,47-52`, merged 12-09) dials WebTransport to the page's own host before the file and refuses another client | holds for plain links; the shell opens a dialling link without its fields |
| AS §3: three clock sources need no shared memory | `5e7b8c6dd` | also `posted` (`clock.js:14,19`) | four |
| MC §4: the owed runs' tools | branch tips | only `lab/session-survival/` in the release, without `arm=fetch` | one dated line |

## Holds at the release (about 110 claims; the notable)

* NC §1's whole table (`downloader.js` records, `owedAsks`/`reaskOwed` `:617,633,649`, `nextRun`, `prefixes` `:75`, `epoch`,
  `followTransportFile` `:800-812`; `Sessions::serve` `server.rs:232`; `with_no_client_auth`; `SeriesTree::find` /
  `SeriesRefusal::Changed`, now `server/src/media/series_tree.rs:125,133`; idle 30 s via `max_idle_timeout_ms: None`);
  `stallMs` 3 000, `dialMs` 5 000, `redialMs` 1 000; initial RTT 333 ms; `request_frame` names a frame.
* MM: every client and server line read at `f76188be3` and `0318beb2d` (no server or client file changed to the tip):
  admission bounds 256/16, `Admitted`, `link.rs` priorities and `Media::send`, `landed`, `fillHandlers` `:569`, `watch`.
* NM: quinn 0.11.11, quinn-proto 0.11.19, quinn-udp 0.5.16, wtransport 0.7.2, rustls 0.23.46 unchanged, so every quote
  holds by version; `quic.migration(true)` `server.rs:293`; dual-stack bind; no `fastbloom`; no early data.
* AS/MC: `client/native` (`wt-pacs/1`, dial, streams), `--raw-quic` off, `consumer.js:243`, `clock.js:74-79`,
  `view.js:162`, `viewer.js:138`, `frame-buffer.js:6`, dav1d README `:41-42`, `inside.sh:38`, emscripten 3.1.74,
  WebSocket chunk 64 KiB (`websocket.rs:35`).
* The path rows' `remote` (NC C5, measurement 3; CM §5; NM I1/I2), `handover.py`, `handover_dry.sh` and `page.js`'s
  `pace=`: absent at `aa8e4958e`, present on this branch through PR 592's port (`lab/server-telemetry/src/path.rs:39`);
  they hold once PR 592 merges. PR 590's branch, 11 commits behind the release, lacks `remote`: a measurement-3 server
  built from PR 590 alone cannot score its address clause.

## Not checked, and why

* Whether the lab host's 4434 runs a telemetry build (a deploy choice, not in `lab/host/`); which controller the 12-10
  phone server ran (its rows do not say; read as the branch's `cubic-restart`).
* quinn 0.11.11's sources (unchanged pin; quoted lines held by version); MM's 0.11.18 line numbers past the shift are
  not each re-numbered — the text says where they move.
* Seen, out of scope (the brief rules out new findings): AS §8 S23 gives `Endpoint::rebind` a sentence docs.rs 0.11.12
  gives `rebind_abstract` (a relay's quinn, not this repository's pin); `docs/transport/design.md`'s controller row
  still reads `cubic-restart` the default, which stream-shape.md §Adopted superseded 2026-12-11; AS carries a queue label
  in `docs/` (§Names).

## Stream shape (the brief's second part)

Corrected to "one uni stream a frame, every ask ranked above the fill" (`link.rs:132-134`, no `stream_mode` under
`server/src`): `docs/transport/design.md` component row and Decided row; `transport-conclusions.md` summary row and §2's
opening; `CLIENTS.md` (the WebSocket reading, the truncation paragraph, "`shared` stays the default"); `rig-limits.md`'s
verdict line; `README.md`'s perf-counts sentence. Searched all of `docs/` for `shared` stream, `` `shared` ``,
`stream-mode`: the rest are dated history, queue rows or already marked superseded (`WIRE.md`, `glossary.md`,
`devices.md`). `ARCHITECTURE.md`'s test table keeps `bothStreamModes`, which still exists in `client/contract/clauses.ts`.
