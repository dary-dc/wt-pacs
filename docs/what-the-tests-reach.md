# What the tests reach of the code no reader's run reached

**Question (the coordinating session, 2026-12-25).** [`what-the-product-runs.md`](https://github.com/dary-dc/wt-pacs/blob/claude/code-the-product-runs/docs/what-the-product-runs.md)
(`claude/code-the-product-runs`, PR 858) lists the lines that no reader's visit ran: about 235 of the server's error
handling, its 165-line cold read, and about 180 of the page's functions. Does a test reach each block a reader can meet
(a lost link, a bad file, a refused session, a slow disk)? Where none does, the smallest test through the store's or the
transport's own test levers, or the reason it cannot be reached. No new lever in the product.

**Decides** which of those failures are proved by a test, which are proved only by reading, and what is owed.

## Method (2026-12-25, measured)

* **Server.** `cargo test -p series-server -p fod -p frame-envelope -p series-bundle` (default features, the gate's set
  of the server's tests and the three crates PR 858 counted) built with `-C instrument-coverage`; rustc 1.100.1's own
  `llvm-profdata` and `llvm-cov export -format=lcov` over every test binary and `series-server`/`series-probe`. A line is
  lcov's `DA` line; everything from `mod tests {` down is left out, as `scripts/comment_budget.sh` counts. These are not
  PR 858's `llvm-cov report` lines (2 121 here against its 2 175): the two do not compare line for line.
* **Page.** The gate's node tests of `client/` (every `node client/….mjs` in `scripts/gate.sh`, with
  `client/transport/ts/build.sh` run first, `product_test.sh` too) under `NODE_V8_COVERAGE`. A function PR 858's
  `page-check.json` (the gate's browser check under its corrected tool) never ran counts as reached when a node test
  counted a function of the same name at the same line; in the TypeScript bundles, of the same name only. Then the ones
  PR 858's reader's visit (`page-visit.json`) never ran either are kept.
* **Fixtures and limits.** One container, 4 cores, Linux, io_uring available, the series in `/tmp` (RWF_NOWAIT
  honoured). PR 858's page rows are reused, not rerun: no browser here ran. Node's coverage leaves out a module
  collected before the process ends (`downloader.js?init-failed` and `?head-twice` were missing from the take), so a
  page function marked reached by nothing may have been reached: the list errs towards *not reached*. The server's
  lines are not intersected with the visit's, which PR 858 kept by function alone: each block was read instead.
* **Mutation.** Each new test against the code it claims, by hand (`mutants.log`).

## Results

Raw rows: [`what-the-tests-reach/`](what-the-tests-reach/).

**Server: the tests already reach nearly all of it.** Before this row the tests ran 1 939 of 2 121 lines; the cold
read and the error handling the visits missed are tested, save these. Five new tests (and one assertion) reach 5 more
lines, 1 944 (91.7 %). Of the 177 left (`server-unrun-classed.tsv`):

| class | lines | what |
| --- | ---: | --- |
| a lab arm | 65 | `--congestion bbr-bound`, `cubic-restart`, `cubic` (PR 858's) |
| the operator's | 35 | `main.rs` (23, the binary; the visit ran it), a bad `--series`, `WTPACS_READ_PATH` misspelt, the reports' directory, the probe's ALPN and file |
| logging | 22 | fields read only when a subscriber is on (DEBUG, or no subscriber in tests); the visit ran them |
| another system | 16 | io_uring refused (a container's seccomp), RWF_NOWAIT refused on overlayfs or tmpfs, no IPv6 to bind |
| not the server's | 10 | `pack-series`' writer, the WASM client's envelope reader |
| a broken client or page | 7 | a FoD message under 4 bytes or cut mid-message by a finish, a binary WebSocket message, an Origin neither http nor https, a visit report over its cap |
| unreachable | 11 | `unreachable!`, a const fn, a closing brace, the detached link's arms, a slice that always converts, the ring's sizing |
| a lab arm in the default build | 1 | `link.rs:153`: `whole` is false only from the lab stall |
| dead | 1 | `format.rs:104`: `read_layout` always hands `prefix_len` a whole header |
| the product's path, not a failure | 2 | a fill whose frames asks have all served |
| **a reader's failure, no lever** | **7** | below |

The seven a reader can meet and no lever reaches (a filesystem refusing RWF_NOWAIT after its probe accepted it,
`frame_store.rs:110–112`, is counted under another system):

* *A slow disk:* `frame_store.rs:108` and `:196`: RWF_NOWAIT answering EAGAIN part-way, and at the probe. Only a real
  page-cache miss makes it, and eviction is not a lever (CLAUDE.md); `force_short_reads` stands in for it and is tested.
* *A failing device:* `frame_store.rs:149` (a real read error's message: `fail_blocking_reads` fails before the read),
  `uring_reader.rs:74` (an io_uring completion carrying an errno: the tests' write-only descriptor fails the ring at its
  submit), `read_path.rs:384` (a failed read still owned by the slot it must reuse; *not settled*: the pool lever's
  failures are all abandoned reads).
* *A lost link:* `websocket.rs:293–294`, a Close read while a socket write fails. The existing close-mid-fill test reads
  the Close between two frames; nothing orders the two.

**New tests** (`abc828a68`, `0ac3e8f5c`), each a block a reader meets:

| test | block | mutants |
| --- | --- | --- |
| `a_bundle_shorter_than_its_header_is_unreadable` | a cut copy: `series_tree.rs:77` | an io error as not found: killed; the header read ignored: survives (all-zero header bytes are refused at the magic, the same refusal) |
| `an_open_failing_on_the_disk_is_unreadable_and_the_servers` | `EIO` at open: `series_tree.rs:77` | EIO as not found: killed; unreadable not the server's: killed |
| (an assertion in `running_out_of_descriptors_…`) | the reason "server busy": `series_tree.rs:64` | the reason changed: killed |
| `a_failed_read_ahead_fails_its_frame_once` | a failed read ahead of the frame asked: `read_path.rs:210` | taken as abandoned: killed |
| `a_close_mid_write_ends_the_session_cleanly` | the reader leaving mid-frame: `link.rs:226` | the write's error not a goodbye: killed; swallowed as a stop: survives (stop and close end the session the same here) |
| `a_websocket_ping_is_passed_over` | a proxy's ping: `websocket.rs:311` | a ping refused: killed |
| `decodersThatNeverComeUpFailTheStart` (node) | decoders that never come up: `downloader.js` `lose`, `failQueued` | no start failure: killed; queued frames not failed: killed |

**Page.** Of the 198 functions the gate's browser check never ran, the node tests reach 97
(`page-reached-by-node-tests.tsv`); 71 are reached by no test and no visit (`page-reached-by-nothing.tsv`). Of the 71,
**16 are failures a reader meets** and no test shows: the page's own failure display (`viewer.js` `failed`, `withheld`,
`waiting`, `unshown`); the GL context lost on a phone (`paint-worker.js:215`, `view-worker.js` `lost`); a frame the wire
refused reaching the controller (`view-worker.js` `onError`); the early dial refused and the pair failing (`viewer.js:63`,
`:110`); the frame cache or IndexedDB refused in a private window (`downloader.js:888`, `r.onerror`); an OPFS remove
failing (`cache.js:79`); under the *wider* and *whole-series* presets, a kept frame refused or its keyframe failing to
decode (`unkeep`, `uncached`); the transport file failing to load (`head.js:39–40`). One more, `lose`, is reached now. The
rest: 18 the page's own controls and silencing catches; 18 of the TypeScript session's control-stream and error callbacks,
matched by name only (the contract rig in `client/contract/` is their test and was not run here); 5 lab arms, 3 defaults no
caller leaves out, 6 the product's path that is no failure, 2 another browser's, 1 dead (`valueAt`), 1 the list's link.
Eleven of the 16 live in the page and its workers, which no node test drives: they need the browser check made to fail on
purpose, through what `run_check.sh` already serves (an unknown series, a crafted frame, a lost context). The other five
are the downloader's (`:888`, `r.onerror`, `unkeep`, `uncached`) and `cache.js`'s, which `downloader.test.mjs`'s fakes
can drive. Both are the fix row below.

## Verdict (scope: the gate's tests in one container; the page's rows PR 858's)

The tests reach what the visits did not, for the server: of its cold read and its error handling, seven lines a reader
can meet stay untested, each for a reason a lever cannot answer without a new one (a real miss, a real device error, a
filesystem, a race). On the page the gap is larger and of one kind: what the reader is *shown* when something fails is
in no test.

**Actions.** Fix row PAGE-FAILURES-SHOWN (in the work ledger) drives the 16 page blocks, eleven through the viewer's check and five through the downloader's node test; the
seven server lines and the dead header check are lines in §G of the what-stays list on `claude/work-ledger`.

**For the owner, plainly.** The earlier study found that about 400 lines of the server and about 180 functions of the
page never ran when we used the viewer like a reader. We ran the existing tests the same way. For the server, they
already cover almost all of it: the slow disk, a bad file, a refused or lost session are tested. We added six small
tests for the gaps that could be closed, and broke the code on purpose to see each fail. Seven lines are left, and each
needs something a test cannot fake without adding a switch to the product. For the page, the tests do not check what
the reader sees when something goes wrong: a frame that fails, a lost picture on a phone, a private window that refuses
storage. That is queued as its own task.
