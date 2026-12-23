# FLAKY-CHECKS-FIX-REVIEW (2026-12-23)

Blind review, by `docs/queue-measure-2026-12-22.md` §Reviews and §FLAKY-CHECKS-FIX-REVIEW ("the cause shown, not assumed; no test
weakened; the counts redone"), of PR 699: `claude/flaky-checks-fix` 47e0cb773 against `claude/release-gather-fixes` 4a4e1d1cd
(its tip at this review, so the merge is a fast-forward of four files). This session wrote none of the work.

Fixtures and limits (every run below): one cloud container, 4 cores, Linux; `series-server`'s lib unit-test binary, debug,
default features, libtest's default threads, each run from its own tree's `server/`, built here; no CI runner, no lab host.
Only failure counts are quoted, between arms interleaved on this machine; no time. Mutants were run with nothing else running.

## Verdict

No blocker. **Ready to merge: `claude/flaky-checks-fix`, `47e0cb773`** (PR 699, into `claude/release-gather-fixes`), with CI's gate
and deploy owed on that commit (below, *Not done*).

## 1. Nothing outside the brief

The diff touches `server/src/transport/server.rs` (the two tests only, under `mod tests`), `server/src/transport/link.rs` (a
`#[cfg(test)]` watch, `written`, and its one `#[cfg(test)]` call after `media.send` in `send_frame`), `client/viewer/telemetry-check.mjs`
(one line) and `docs/lines/release.md`. No product behaviour changes in a non-test build. Comment budget ok; every line doc within
12 288 bytes on the merged tree (the gate's step, run by hand).

## 2. The cause, shown (measured here, not only read)

* The quote holds in the crate this repository builds (`patched/wtransport` unpacks the checksum-verified 0.7.2 tarball; its
  patch touches the SETTINGS handshake only): `driver/mod.rs` `run_impl`, `let mut ready_uni_h3_streams = mpsc::channel(4);`,
  each `select!` branch `result?;`, and `accept_uni` takes `ready_uni_h3_streams.clone().reserve_owned().await` before
  `Stream::accept_uni`.
* What the fix's README left read, not measured: whether the client library, not the watch or the relay's drain, is what
  moved the count. Variant (`variant.diff`): the fix's ask test unchanged (watch, drain, 600 datagrams, same assertions) but
  dialling through the WebTransport client and `read_envelope`, as before. Alone it passes 3 of 3. Whole suite, 30 runs each,
  interleaved, seed 20261229 (`client/run.sh`, `client/rows.rows`, failing logs):

| tree | ask test failed |
| --- | --- |
| fix, WebTransport client (variant) | 7/30 |
| fix, raw QUIC (47e0cb773) | 0/30 |

  Derived: one-sided Fisher exact, p 0.005. Every failure: `frame 63 was not among the frames the first datagrams carried:
  [0, 1, 2, 3, 4, 5, 6, 7, 8]`. Verdict, scope as above: under this load the reader through the WebTransport client loses the
  ask that raw QUIC receives with everything else held equal; the cause is the test's client, not the server.

## 3. No test weakened

* **Ask test.** Before: the fill had over half its frames finish (`order.len() > frames/2`) and the ask finished in the first
  half. After: the whole fill and then the ask are *handed to QUIC* before any server datagram passes (`until_written`), a
  stronger precondition than counting finishes; then within 600 datagrams the asked frame arrives whole and at most half the
  fill does. The claim is the same (asks are not queued behind the fill); it now rests on the server's priorities alone.
  Neither form tells the ask's copy of frame 63 from the fill's (same index); the fill's copy is its last, so this is unchanged.
* **Goodbye test.** Now raw QUIC; it also checks each frame's bytes (`pattern(idx)`), which it did not before. Both mappings end
  through the same `Link::finish` (`Self::Quic { media: Media { acks, .. }, .. }`), so the server path it guards is the same;
  what is no longer exercised is the WebTransport client library's handling past a close, which is not the server's.
  `a_goodbye_behind_a_fill_ends_it_before_its_next_frame` still dials WebTransport.
* **telemetry-check.mjs.** `Promise.all([tab.waitForURL(/[?&]series=/), link(tab).click()])`: the list's links are
  `/?${new URLSearchParams({ series: id, … })}` (`client/viewer/list.js:12`) and the list is `/`, so the wait cannot match before
  the navigation. Not weakened: `pictured()` still runs after.

## 4. The counts, redone

Both trees' binaries built here, 40 whole-suite runs each, interleaved, seed 20261228 (`counts/run.sh`, `counts/rows.rows`, failing logs):

| tree | ask test failed | goodbye test failed | any test failed |
| --- | --- | --- | --- |
| 4a4e1d1cd (before) | 10/40 | 0/40 | 10/40 |
| 47e0cb773 (after) | 0/40 | 0/40 | 0/40 |

Derived: ask test, one-sided Fisher exact, p 0.0005. Agrees with the fix's `final/` (9/40 against 0/40). 0 of 40 bounds the
after rate below about 7% (95%, one-sided), no tighter; the goodbye test's own rare failure (5 in 330 runs in the fix's rows) is
not resolved by 40 runs either way.

## 5. The mutants, redone (on 47e0cb773, `--lib <test> --exact`)

| mutant | test | result |
| --- | --- | --- |
| an ask takes a fill's priority (`if false { take_ask_priority… }`) | ask | fails 3/3, `server.rs:2910` (frame 63 not among the whole) |
| `Link::finish` does not wait for its acks (`let _ = acks;`) | goodbye | fails 3/3, `a frame cut at the goodbye` |
| `written::note` removed | ask | fails 1/1, `the server never wrote it` |
| old wait (`click` then `pictured`), stand-in, navigation 100 or 300 ms late | `standin.mjs` | fails 6/6 with CI's TypeError; the new wait passes 9/9 (0, 100, 300 ms) (`standin.rows`) |

The unmutated tree: the 26 `transport::server::tests::a_*` tests pass; `--features telemetry` 169 passed.

## 6. The simpler form

Looked for. A log line is ruled out by the fix's own rows (`tracing`'s global level in a shared binary); sleeps are what the
brief removes; raw QUIC is an existing test path (`dial_raw`, `dial_raw_from`). Nothing simpler found that holds the claim.

## Minors (none blocks)

* **m1.** `clippy::type_complexity` on the new `static WATCHED: LazyLock<Mutex<HashMap<SocketAddr, UnboundedSender<(u32, bool)>>>>`
  (`link.rs:239`), a new warning; the gate does not run clippy. A `type` alias would clear it.
* **m2.** The watch's map keeps every peer ever watched for the binary's life; harmless for one test, worth a `remove` if a
  second test uses it.

## Not done

* **CI's gate and deploy on 47e0cb773.** No check run exists on that commit (`gate.yml` runs on `claude/release-*` pushes only).
  This session's push of 47e0cb773 to a new `claude/release-flaky-checks-fix` branch, to run it, was refused by the session's
  permission check; not worked round. It runs when the coordinator merges into `claude/release-gather-fixes`; the deploy job is
  where `telemetry-check.mjs` runs.
* The gate here stops at its WASM prerequisite (`missing client/transport/wasm/pkg/transport_wasm_bg.wasm`, `gate.log`); nothing
  installed.
* No line doc changed: this review has no output branch.

## For the owner

Two server tests failed now and then when the whole suite ran. The fix makes them read the server through its raw QUIC mapping
instead of the WebTransport client library. I rebuilt both versions and ran them alternately: the priority test failed 10 times
in 40 before and never in 40 after. To check the stated cause, I put the old client back into the fixed test, keeping
everything else, and it failed 7 times in 30 while the fixed one never did. So it is the test's client, not the server. Breaking
the server's ask priority or its wait at the goodbye still makes the tests fail. Nothing in the product changes. It is ready to
merge. CI has not yet run on it, because my push to start CI was refused; CI runs when it is merged.
