state: done
started: 2026-12-06 05:17 UTC
heartbeat: 2026-12-06 05:18 UTC
by: H9mdfa9i
outputs: findings here; no blocker, no fix row; nothing pushed to `claude/fsync-pack`; not merged (the brief: RELEASE-V0-GATHER carries it)
## Resume
Done. Nothing to resume.
## Result

Reviewed `claude/fsync-pack` at `e35bfcfb0` against its parent `972b5fe3b` (`claude/release-2026-12-07`), the diff whole (10 files).
**No blocker.**

* **The change holds** (read): `finish` flushes, `sync_all`s `NAME.partial`, renames, then `sync_all`s the parent directory (`.` for
  a bare name), the receiver's order (`ingest/receiver/src/disk.rs` `sync_dir`, the same three lines). The only product caller is
  `pack-series`; the receiver does not use `BundleWriter` (grep), so its path into the serving tree is unchanged.
* **Test, measured here** (cloud VM, ext4 on `/dev/vda`): `a_finished_bundle_is_on_the_device` passes 10/10; the mutant without the
  file's `fsync` fails 5/5 ("0 of 4194370 bytes came from the device"). The worker's numbers reproduce.
* **Numbers, derived from the raw rows**: before median 47.5 ms, after 131.5 ms, paired median +82 ms (range +75 to +96); A/A paired
  median -1 ms (range -7 to +5). As written in `docs/disk-layout/README.md` §The writer.
* Checks run: `cargo test -p series-bundle` and `-p pack-series` green; `scripts/comment_budget.sh` ok; `scripts/check_links.py` 0
  unresolved. The full gate not run (no browser or server code touched).
* Docs: `defaults.md` counts add up (47 + 45 + 22 + 9 + 3 = 126); the corrections are in place with their date, as the rule asks.

Minors (none blocks; for whoever next touches the writer):
1. The test cannot see order or the directory: an `fsync` moved after the rename, or the directory's dropped, still passes. That the
   order makes a power cut safe is **theory**; the status already says the directory's `fsync` has no test.
2. On a target directory on tmpfs the test fails falsely (**measured**: `CARGO_TARGET_DIR=/dev/shm/...`, 0 bytes from the device).
   `common/from-disk/tests/from_disk.rs` has the same limit and says "Not on tmpfs" in its doc; this test's doc could say the same.
3. `device_reads` is the third copy of one helper (`from-disk`'s tests, `ingest/receiver/src/test/mod.rs`); test code, not worth a crate.
4. A failing directory `fsync` returns an error after the rename: the bundle is in place but `pack-series` exits non-zero, so
   `from_dicom.py` writes no sidecar (**theory**, read; rare).
5. `series-server`'s tests build their bundles through `write_bundle` and now `fsync` each (about twenty small files): cost not
   measured, **theory** a few ms each.
6. README's "the old pack was not cheaper: its 107 MB were written back after its timer stopped" is **derived**, not labelled so.

Fixtures and limits: `dbts_b1`'s exact series only (the worker's rows; this review re-derived them, did not re-time); one cloud VM,
ext4 on virtio; no power cut, which cannot be made here.

For the owner, in plain words: the packer now does what the receiver always did: it tells the disk to really store the bundle's bytes
before giving the file its final name, and then stores the name itself. I checked the code line by line, ran its new test (it fails
when the first of those two steps is removed, as it should), and recomputed the timing from the raw rows: about 80 ms more on a
107 MB series on one cloud machine, which is the disk work the old pack left for later. Nothing here needs your decision; the branch
waits for the V0 release to gather it.
