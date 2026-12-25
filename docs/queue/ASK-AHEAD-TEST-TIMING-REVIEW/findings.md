# ASK-AHEAD-TEST-TIMING-REVIEW: findings (2026-12-25)

Reviewed: `claude/ask-ahead-test-timing` at `6a9d9f8fe` (draft PR 852 into `claude/exact-own-file`, whose tip `5ada02cb4` it
contains: the merge is the branch). Blind: this session wrote none of it.

Fixture of every rerun: one 4-vCPU cloud container; the new test's fixture (48 fill streams and one ask, each a 3-byte
header, its rank, 64 KB, queued while the test's relay drops the server's datagrams; a quinn client; the product's
`build_endpoint`). Times are not quoted; only counts of fill streams holding a byte when the ask ended (of 48).

## Checked

* **The patch against its source** (quinn-proto 0.11.19 from crates.io, checksum as pinned): `PendingStreamsQueue` holds a
  stream once (pushed only when it becomes pending; `next` is the partly written one, taken first whatever its rank).
  `reprioritize` re-ranks `next` in place, else removes the stream from the heap and pushes it at the new rank behind
  that rank's queue; a stream not queued is untouched. No stream is lost or doubled. `scripts/patch_crate.sh quinn-proto
  --check`: applies. 0.11.19 is quinn-proto's newest release (crates.io API, 12-25): no upstream release to take instead.
* **The claim rerun** (measured): alone 1, 1, 2, 1, 2 in 5 runs; in the full `cargo test -p series-server` 1 in 9 runs,
  2 in 2, 3 in 1, of 12 (`rerun-full-suite.txt`). Bound 12: green every run.
* **Mutants redone**: (A) the patch left out of `patch_crate.sh`: 39, 38, 37, red 3 of 3; (B) `reprioritize` drops the
  stream without pushing it back: the fill never arrives, red 2 of 2 (accept timeout).
* **Raw rows recomputed** from `docs/queue/ASK-AHEAD-TEST-TIMING/`: the full-suite row (7-13 in 17, 17 in 1, 22-30 in 12)
  and the after-fix rows (1 in 29, 2 in 1) match the evidence page.
* **Scope**: only the patch, its plumbing, the test, its pointer at `link.rs`, the docs that held the retracted claim.
  The lab's `port-change/run.sh` still strips its own patch (`port-only-mapped` stays last in `WHAT`).
* **One other failure**, 1 of 12 full-suite runs: `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted`, the known
  flake whose fix `fd26e28a2` (PR 728) is not in this base. Not the patch's: its code runs only when `set_priority`
  changes a rank, called only from `Media::send`, after the session exists.
* **Simpler form looked for**: ranking before the header is queued is not possible through wtransport 0.7.2 (the header
  is written inside the opening future, as the evidence quotes); opening fewer fill streams ahead changes the design.
  The 17-line patch is the smallest found.
* Gate (`--quick --no-browser`): stops at prerequisites (no WASM client build here), as for the row; comment budget ok;
  line docs within 12 288 bytes (`transport.md` 12 287). CI did not run: PR 852 is stacked, 0 check runs.

## Minors (none blocks; for the gathering row)

* m1 `patched/quinn-proto/Cargo.toml`'s head comment lists the crate's patches and omits `-requeue-on-priority.patch`.
* m2 the evidence page's "alone" row says the ask came 7 to 12; `before-alone.txt` gives 8 to 12.
* m3 `docs/lines/transport.md` line 3: the `git show` pointers lost their path (`71550b59b:`), no longer a command one
  can run; the file is 1 byte under its limit.
* m4 (test gap) the new test checks the patched quinn queue under the product's endpoint, not `Media::send`'s own order;
  that the product ranks after the header is queued rests on the wtransport source quoted, not a test. A product-level
  test needs a client that accepts every stream (wtransport's holds 4 header-less ones).

ready to merge: claude/ask-ahead-test-timing, 6a9d9f8fe
