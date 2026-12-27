# SHARED-RING-PER-PAGE-LIFE-REVIEW: findings

Blind review (§Reviews, `docs/queue-measure-2026-12-22.md`) of PR 1078, `claude/shared-ring-per-page-life` at
`768b60a389`, into `claude/route-a-process-gone`. Done 2026-12-27 by a session that wrote none of it. Nothing merged.

**Verdict: no blocker. Ready to merge: `claude/shared-ring-per-page-life`, `768b60a389`.**

## Checked

* **Protocol before the run.** `463bf88220` committed 21:10:53 UTC. The counted run 52172501933 (`ring-per-process.yml`,
  push, head `e70a239eae`, success) was created 21:14:37 UTC. Its §4 amendment came in `e70a239eae` itself (21:14:32),
  which is the commit that started the run, so it was pushed before the run began. Run 52175193043 on `768b60a389` is
  still running and is not counted.
* **Mapped bytes recomputed** from `maps-carrier.txt` (each `carrier` line's end minus its start, per arm and death)
  against `rings.jsonl`: all 18 of 18 rows match `carrier_maps` and `carrier_bytes`. Branch arms 1, 2 and 6: one mapping
  of 16 MiB after deaths 1 to 3, at one address per arm (`703db1e44000`, `703db1b17000`, `703db041c000`). Parent arms 3
  to 5: 2, 3 and 4 mappings (32, 48, 64 MiB), with `ringsNeverFreed` 2, 3, 4. Each arm keeps one app pid and changes
  renderer pids at every death. `ringResets` read `[0, 4143267]`, `[0, 3779916]` and `[0, 5051775]` at the fill's
  death, then 0 and 0. The seeded order is branch, branch, parent, parent, parent, branch. Recovery (`gone.jsonl`):
  fill, rest and app were back 9 of 9 at kept 1, 18, 18, and the memory signal ended nothing. TOTAL PSS after death 3:
  142 393 to 144 850 kB on the branch, 158 398 to 159 411 kB on the parent, as the page says.
* **Mutants redone** (`cargo test` in `lab/viewer-shell/android/carrier`, this container, 21 of 21 pass unmutated):
  `Places` not replaced in `Ring::reset` makes `a_reset_ring_takes_its_whole_size_again` fail at line 687 ("the dead
  life's place was still held"). `if false && Arc::strong_count…` makes `a_ring_a_session_holds_is_not_reset` fail at
  699. `journal.reset()` removed makes `a_reset_empties_the_journal` fail at 717. Each of the other 20 tests still
  passes under each mutant.
* **The reset's order against a dead page's last read**, read in `lib.rs`, `android.rs`, `MainActivity.kt` and
  `Carrier.kt`. Only `run`'s future and its readers hold an `Arc<Ring>`; `Session` holds none. `run` returns only
  after `readers.shutdown().await`, which aborts every reader and waits for it to end, and the `close` text is sent
  after `run` returns. The reset and every dial run on the UI thread (the port's callback and `givePort`), so no clone
  can be made between the count check and the reset. The reset is refused while any clone is held, and the shell
  retries every 50 ms. The dead page's own words (`READ`, `ASLEEP`) stop with its process. A recreated activity's page
  is ended by `webView.destroy()` in `onDestroy` (*theory*, as the page says), and give-backs from an earlier life are
  dropped by the `life` check. The order holds, apart from the memory-model point in m1.
* **Merged tree.** Scratch merge of `768b60a389` with the parent's newer tip `a9602d9f7c`: clean, `b8c96dd06f`, not
  pushed. On that tree: comment budget ok; `docs/lines/app.md` 12 286 bytes (the limit is 12 288); `check_links.py`
  gives the same 3 unresolved links as the parent, none new; the carrier's `cargo fmt --check` and
  `clippy --all-targets -D warnings` are clean. `gate.sh --quick --no-browser` stops at its prerequisites
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` is missing, no wasm-pack here), as the worker's did; the log is
  `gate.log` beside this file. CI's gate did not run (the PR is not into `claude/release-v0`).
* **Scope.** Only the shell's Android code, the carrier crate, a new workflow and script, the new evidence page and its
  rows, the process-gone page (corrected in place, its "owed" bullet removed) and the line doc changed. The workflow
  triggers on a push to the branch only, has `permissions: contents: read`, no secret, and actions pinned by commit.
  Simpler form looked for: freeing the ring is ruled out by a sourced fact (the androidx.webkit API has no unmap), and
  one reused ring is the smaller of the two forms.

## Minor (none blocks)

* **m1 (*theory*, `lib.rs` `Ring::reset`).** `Arc::strong_count` is a Relaxed load. Rust 1.100.1
  `library/alloc/src/sync.rs:2133` reads `this.inner().strong.load(Relaxed)`, while std's own uniqueness check uses
  `strong.load(Acquire)` (line 2941). So the count check alone does not order an ended reader's last ring writes before
  the next life's. In the memory model's terms that is a data race. In practice the two are separated by a page load
  and by JNI and Binder calls on both threads. The one-line fix is `std::sync::atomic::fence(Acquire)` after the check,
  the same step `Arc::drop` takes before freeing. No row: this is lab code and no reader pays for it. The next change to
  `lib.rs` should carry it.
* **m2 (*theory*).** A page that dies while its session is still in the QUIC handshake holds the ring until the
  handshake ends. `run` does not read `from_page` before the connection is up, and the carrier sets no idle timeout,
  so quinn's default applies. Until then the next life gets no port: the shell retries every 50 ms. The parent build
  had no such wait, because each life got a new ring. Not exercised (no `the ring still held` event in the run). No
  row: in the lab the relay is on loopback, where a handshake takes milliseconds. A native client for phones would
  race the handshake against the close.
* **m3.** `docs/lines/app.md` has two wording trims outside the brief ("reviewed blind to no blocker", "1014, 1018 and
  1013"). They fit the size rule, with 2 bytes to spare.
* **m4.** The parent moved by one iOS-only commit (`a9602d9f7c`) after the branch's merge. It merges clean and changes
  no Android file.
