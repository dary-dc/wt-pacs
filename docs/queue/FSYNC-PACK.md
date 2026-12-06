state: done
started: 2026-12-06 04:41 UTC
heartbeat: 2026-12-06 04:48 UTC
by: kT1KbvTU
outputs: claude/fsync-pack e35bfcfb0 (8f6227817 the fsync and its test, 236eb790c formatter undone, the timing script, e35bfcfb0 rows and documents); no PR (the brief names none); not merged
## Resume
Done. Nothing left to resume; FSYNC-PACK-REVIEW is due.
## Result
* `common/series-bundle/src/writer.rs` `finish`: flush, `fsync` of `NAME.partial`, rename over `NAME`, `fsync` of the directory
  (`.` for a bare name). The receiver's `sync_dir` was not shared: it lives in `pacs-receiver`, which depends on `series-bundle`,
  so sharing it means moving a write-durability helper into the format crate or `from-disk` (whose role is reads); the writer
  carries the two calls itself.
* Test `a_finished_bundle_is_on_the_device` (4 MiB bundle, `DONTNEED`, read back, device bytes from /proc/thread-self/io): real
  10/10 pass; mutant without the file's fsync fails 5/5 (0 of 4 MiB from the device). The directory's fsync has no test.
* Measured (`lab/pack-durability/time.sh`, rows `lab/pack-durability/raw/`): `dbts_b1` exact, 50 HTJ2K frames, 107,407,602 B,
  12 pairs interleaved A B B A, each run after `sync`, frames warm in the page cache; one cloud VM, 4 vCPU Xeon 2.1 GHz, ext4
  on virtio. Before 47.5 ms median, after 131.5 ms; paired +82 ms (+75 to +96); A/A -7 to +5 ms. No other host or disk claimed.
* Tests: series-bundle, pack-series, the gate's line-294 crates, pacs-receiver, series-server all green; link check and comment
  budget green. The full gate not run (no browser step touched).
* Docs corrected in place: `docs/disk-layout/README.md` §The writer, `containers.md` §Write, `docs/defaults.md` (row, counts
  48 none to 47 / 21 theory to 22, the untested list), `docs/lines/release.md`.
* Not testable here, so not claimed: that a packed bundle survives a power cut.

For the owner, in plain words: packing a series used to write the file and rename it into place without asking the disk
to really store the bytes first, so a power cut just after a pack could leave a bundle with the right size but holes
nobody would notice. Now the packer forces the bytes to disk before the rename, and forces the rename itself to disk
after, exactly as the receiver already does. The price, measured on one cloud machine, is about 80 ms on a 107 MB
series: the old pack only looked faster because the kernel wrote those bytes later, after the timer stopped.
Nothing to decide; the review reads it next.
