state: done
started: 2026-12-06 05:36 UTC
heartbeat: 2026-12-06 06:02 UTC
by: GMjPSESQ
outputs: findings here; raw outputs in DEP-AUDIT-FIX-REVIEW/; claude/dep-audit f37e3fb42 (docs/lines/release.md's "owed" line only); not merged (RELEASE-V0-GATHER carries the branch)
## Resume

Done 2026-12-06 06:02 UTC. Nothing to resume.

## Result

Read at `claude/dep-audit` `3c8309ba9` against `d10a2730f` (4 commits, 19 files). **No blocker.**

* **B1 closed, the check fails without its change** (*measured*). At `1923e9869` (B1 on quinn-proto 0.11.18): `scripts/dep_audit.py` exits 1, quinn-proto 0.11.18 RUSTSEC-2026-0523 and -0524 SHIPPED (`b1-as-written-at-1923e9869.txt`); with `scripts/dep_audit.py` reverted to `d10a2730f`'s, exit 0, "no known vulnerability in a shipped dependency" (`b1-reverted-at-1923e9869.txt`). Two more mutants at the tip: M3, `patch_crate.sh` saying 0.11.18 under the 0.11.19 lock, exit 1 with both SHIPPED (the version is read from that one place, as asked); M4, M3 with the `ships |=` line removed, exit 0 (that line is what marks the rewritten version shipped; it only matters when the two versions differ). The tip exits 0, its output identical to `DEP-AUDIT-FIX/b2-at-0.11.19.txt`.
* **B2 closed.** `scripts/patch_crate.sh --check` applies quinn-proto 0.11.19's two patches, quinn 0.11.11's and wtransport 0.7.2's (exit 0 each); the two patch files equal their 0.11.18 versions but for `@@` hunk headers (`diff` with those lines dropped: empty); the 0.11.19 archive's sha256 is `0e750cca…`, as pinned; the manifests differ only in `version`; `Cargo.lock` changes only that line.
* **The timing's derivation holds** (*derived*, re-read against both crates.io archives, `diff -ru` less tests): `min_mtu = min(config.min_mtu, current_mtu)` is 1200 with no `initial_mtu`/`min_mtu` set anywhere in `server/`, `client/`, `lab/` or `patches/` (grep; the patch only carries the field as context), so padding and the probe clamp are unchanged; the ACK budget change sits inside `if close`; the packet-builder kill needs an Initial token; the stream checks need a frame past the peer's limit.
* **Nothing else changed**: the other files are the lab's two registry locks, `deploy/THIRD_PARTY_NOTICES`, the version and patch names in six documents and one test's doc comment, and the gate step's title.
* **Gate** `PYTHON=.venv/bin/python scripts/gate.sh --quick`: **OK in 662 s** at `3c8309ba9` (`gate-quick.log`), prerequisites built here (wasm-pack 0.15.0, cargo-audit 0.23.0, the transport WASM, the decoder vendor, a venv from `ingest/requirements.txt`; a first run without the venv stopped at `import xxhash`, the container's not the change's). Skipped by name: the --quick ones, the ingest's build steps, the native painter and window, the stacks end to end, the cross-codec arm and Firefox, nginx, Firefox's nested workers.

**Minors** (optional). m1: the derivation names five changes but the crate diff has six source files: `endpoint.rs` (in `connect`, a client whose TLS session fails to start drops the connection id it just issued; native client only, an error path) and `config/transport.rs` (doc only) are not named; neither moves a cell. m2, for the record: the lab's `update-link` and `h3` locks report 14 lab-only advisories (rustls 0.23.45, rustls-webpki 0.103.15, tokio 1.53.1, quinn-udp 0.5.15); reported, not failing, as the step's rule says.

**Fixtures and limits**: no fixture; one Linux x86-64 container, 4 cores; RustSec database and crates.io as of 2026-12-06 05:45 UTC; reach and the no-cell claim *derived* from source, nothing timed and no hostile peer run; no Apple, BSD or Windows build; the full gate (decoders' rebuild, absence checks) not run.

**For the owner, in plain words.** I checked the repair of the new security check without having written it. I put the old check back on purpose and it again said "all clear" while the server still used the broken QUIC library, then the repaired check on the same code: it flags the hole. So the repair is what catches it. The move to the fixed library carries our two small patches word for word (only their line numbers moved), the fixed library is the exact file the public registry publishes, and the whole quick gate passes with it. I re-read what changed inside the library: the size of start-of-connection packets would only change if we changed a setting we never touch, and the rest acts only when a connection closes or a peer misbehaves, so none of our timed measurements can move. Nothing is merged; the branch goes into the release with the others.
