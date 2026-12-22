# MIGRATION-DOCS-INTO-RELEASE-REVIEW: findings (2026-12-21)

Reviewed: `claude/migration-docs` `53baca07f` (PR 592) against `claude/release-v0` `aa8e4958e` (unmoved), blind: a session
that wrote none of it. Fixes made by this review on its own branch, `claude/migration-docs-review` (from `53baca07f`), not merged.

## What was checked, and how (measured, one cloud container, loopback)

* **Every merge** (eight, `e639db822` … `8db5a6a6c`): each merged head is its branch's reviewed tip but one
  (`claude/network-change-theory` had moved to `059adb62b`: M1). Files outside `docs/` per merge (`git diff <m>^1 <m>`): none but
  `b64dff9eb` (`claude/migration-official`): `lab/server-telemetry/src/path.rs` (the port), `lab/session-survival/` (the
  handover tool, its tests and the 12-07 dry run's rows). Plus `c6766faef`: `server/src/transport/server.rs`, inside `mod tests`
  only. No product code path changed.
* **Every study's own lines are on the tip**: each branch's `+` lines against its merge base looked up in the tip; the only
  misses are superseded *Last verified* lines, the old handover bullet replaced by its newer text, `path.rs` (the port),
  `app-shell-options.md` lines its own later commits rewrote, and the line-doc entries `53baca07f` moved (m1).
* **Each conflict redone** (`git merge-tree`, diff3) and compared with the resolution, both sides' new lines searched for:
  `docs/lines/native.md` (one date line, both dates kept), `docs/lines/codecs.md` (four merges), `docs/transport/design.md`
  (three merges: `b64dff9eb` takes the study's newer handover bullet over the base's; `8db5a6a6c` keeps both sides' sentences,
  read whole at tip lines 124–136, coherent).
* **The port, line by line**: `PathSample.remote`, filled from `connection.remote_address()` at every sample in
  `sample_until_closed`; `closed`, `sent_bytes`, `unix_ms` and the release's tests untouched; `29ed6b663`'s test carried to the
  new signature; the server test rebinds the client's socket and asserts first and last rows' addresses. As the brief asked.
* **Tests**: `cargo test -p series-server --features telemetry` 173 pass, without 167, `lab/server-telemetry` 32.
  Mutants, each failing its test: an address read once before the loop (server test fails); a constant address (both fail).
  `scripts/check_lab_absent.sh`: OK.
* **Rows committed**: every IPv4 address in the added rows is `127.0.0.1`; the other addresses in the diff are test constants
  (`10.0.0.2`, `100.64.1.9`) and version numbers.
* **CI**: gate on `claude/release-migration-docs` `53baca07f` (run 50919287873) red at `check_links.py` only, 3 unresolved;
  the release's own gate (run 50850980975) green; the probe `27068011a` with the 3 resolved green (run 50920448465).

## Findings

* **B1 (blocker, fixed in `69c3fa164`)**: the gate is red where the release's is green: `lab/switch-client/` twice (on PR 585
  only) and `migration-mechanics.md` §5's quoted `#asks-first-2026-12-02`, which resolves only inside `stream-shape.md`. Fix: the
  path named beside PR 585's commit `3687932f5`; the quote's link target pointed at `../../adr/stream-shape.md#…`, its words
  unchanged.
* **M1 (fixed in `77a08017e`)**: `059adb62b` (SPLIT-RUN-PROTOCOL-FIX-2, `network-change.md` §7's Wi-Fi back anchors; its review
  done with no blocker at 22:46) is not on the branch; PORT named it owed. Merged `--no-ff`; its one conflict, `docs/lines/codecs.md`,
  resolved as the release has the file (the entry lives in `transport.md` T8 since `53baca07f`).
* **m1 (fixed in `77a08017e`)**: `53baca07f`'s move to T8 dropped owed items: the downloader's 3 s stall that never fires at a
  reading pace (not queued), a switch offset per round in PR 590's driver, an advocate per option, the lab host serving the
  page. Restored in T8 with SPLIT-RUN-PROTOCOL-FIX-2-REVIEW's m1 (the page's build named).
* **m2 (not fixed: a study's content)**: `migration-mechanics.md` §3's new line cites `port-only-change.md`, which is only on PR 589;
  and `docs/transport/design.md` still calls the port-only window loss *derived* where §3 now says measured. Lands with PR 589's
  merge or OLD-BASE-AUDIT.
* **n1**: T8 says the studies were "merged here by PR 592" before PR 592 merges; true once it does.
* **n2 (carried from PORT)**: `lab/host/path-stats.sh` collects `remote` from a deployment unscrubbed; the owner's question.

## Verdict

No blocker open on `claude/migration-docs-review` `45954012a`: CI gate and deploy green there (run 50926717318, on `claude/release-migration-docs-review`). The three fix commits are this review's
own and want a reader before the merge (MIGRATION-DOCS-INTO-RELEASE-FIX-REVIEW).
