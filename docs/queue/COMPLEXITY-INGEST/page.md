# COMPLEXITY-INGEST: what each mechanism in the ingest, the carrier, the tools and the study database earns

The row is COMPLEXITY-INGEST, from `docs/queue-measure-2026-12-22.md`, run by the skeptic's brief. It was written 2026-12-22.

- **What was read:** `claude/release-v0` at `aa8e4958e`, read only. Nothing in the product was edited, deleted or built into it.
- **Areas covered:**
  - `ingest/`: `receiver/`, `from-parser/`, `coded-frames/`, `from-dicom/`, `tools.sh`.
  - `carrier/`: `src/`, `sender/`, `pcs/`.
  - `tools/`: `pacs-verify`, `check-fastpath`, `pack-series`.
  - `common/study-db` and `common/from-disk`.
- **Already on file:** the following are cited where they apply and not repeated:
  - `docs/paths-inventory.md` (PR 595/598, on `claude/product-lab-boundary`),
  - `docs/queue/COMPLEXITY-AUDIT-report.md`,
  - `docs/reviews/`,
  - `docs/adr/pacs-receiver.md` §10.1.

**Fixtures and limits.**
- **Machine:** one cloud container.
- **Nothing timed.**
- **Two suites were run, both green:**
  - `cargo test -p pacs-receiver`: 52 passed. The `EXDEV` test ran.
  - `cargo test -p carrier -p sender -p study-db -p from-disk -p pacs-verify`: 59 passed.
- **How the numbers were found:**
  - Line counts are from `wc -l` and line ranges.
  - Defects are from `git log` on each file. The clone's history is shallow, so a defect older than its roots is not seen.
  - Benefits are quoted from `docs/`, with each quote's own label.
- **Labels used on this page:**
  - **Measured:** a number on file from a run.
  - **Estimated / theory:** the file's own word.
  - **Derived:** reasoned on this page from reading code. It was not run.

## What the whole area is, before any row

- **Size.** About 11 000 lines:
  - `ingest/` 6 921 lines with its tests.
  - `carrier/`, `sender/` and the script about 4 800.
  - `tools/` 1 065.
  - The two `common/` crates about 200.
- **On the product's real case** (a phone on wireless showing breast ultrasound and tomosynthesis), only two pieces touch what a reader sees:
  - `pack-series`, which writes every `.sbnd` served.
  - The Python ingest `ingest/from-dicom/from_dicom.py` → `coded-frames/ingest.py`, "the ingest the product runs today" (`docs/ingest/README.md` §5).
- **The rest is not deployed:**
  - The receiver, its study DB, the carrier, the sender, `pacs-verify` and `check-fastpath` are not built into the image. `deploy/Containerfile` builds `series-server` and `series-probe` only.
  - Nothing in `server/`, `client/` or `carrier/` reads a study DB.
- **What follows from that:** no mechanism below has a reader-facing number on the real case. Each benefit is a guard against a failure, a saving in bytes on the link from the hospital, or a speed-up of ingest.

**A defect found on the way.** Derived from reading the code; not run.

- **The mismatch:** the carrier and the receiver are not joined. `docs/adr/pacs-receiver.md` §10.1 already tables this:

  | side | reads or writes | words |
  | --- | --- | --- |
  | carrier (`carrier/src/handoff.rs:64–77`) | reads `<root>/status/<name>` | `committed`, `refused retry|final` |
  | receiver (`ingest/receiver/src/lib.rs:45–58, 205`) | writes `incoming/status/<f>` | `stored`, `refused`, `quarantined` |

- **What this page adds is the consequence.** Joined as built:
  1. The receiver takes the package.
  2. The carrier then finds neither the package nor a verdict it can read, so its state is `Gone` (`upload.rs:459`).
  3. The poll gets a 404.
  4. `send-package.sh:94–98` says "the carrier lost it; sending again" and `continue`s its `while :` loop. Nothing counts these resends; `ATTEMPTS` bounds only one `send`.
  5. The receiver answers the resend `stored` again (`study_db.rs` `Seen::Stored`), so the loop never ends.
- **Why it passes today:** every carrier and sender test uses a stand-in receiver (`carrier/tests/pcs.rs:80–106`, `carrier/sender/tests/send.rs:20–48`), so CI is green.
- **Cheapest experiment:** one test that runs `pacs-receiver` over a carrier root after a `send-package.sh` upload. Expected to loop or time out today.

## Rows, ordered by cost over benefit (highest first)

Cost is counted as: code lines / test lines, plus the states or options added and the defects from `git log`. Benefit is the number on file with its label.

### 1. Two ingests and the harness that keeps them equal

**What it does.**
- `ingest/from-parser` (Rust) re-implements the Python ingest from the parser's directory output.
- A Python mirror, `mirror.py`, stands in for the parser.
- `same.py` and `same_test.py` keep the two `.sbnd` outputs byte-equal at `--jobs` 1, 2 and 4.

**Cost.**
- About 676 lines in `from-parser`, 142 lines of Rust tests, and 341 lines of `mirror.py`, `same.py` and `same_test.py`.
- Second copies of several parts:
  - the group reader (`from-parser/src/group.rs` beside `receiver/src/group.rs`, COMPLEXITY-AUDIT item 5),
  - the HTJ2K encode (`htj2k.rs`, `encode.cpp`),
  - the optimal-quality code (row 3).
- `blake3` is in `requirements.txt` only for `mirror.py`.
- Defects, both in the harness: `7ccee4952`, `74ff4c640`.

**Benefit.**
- Measured: "byte-identical to the Python ingest's on all 88 lab sets, HTJ2K only" (`docs/ingest/README.md`).
- That is a proof the two agree, not a benefit to a reader. The product runs the Python one.
- What the second ingest is for — taking the parser's output at the hospital side — has no producer yet. The parser is mirrored.

**Simplest replacement.** One ingest. The harness, the mirror and the second copies go with it.
**Lost.** A ready Rust path for when the parser's output arrives.
**Experiment.** None settles worth; it is a decision of which ingest is the product.

### 2. Lossless AV1 in the Python ingest

**What it does.**
- `ingest.py:29–75, 119–158, 187–233` codes lossless AV1.
- Its choices:
  - split,
  - plain or optimized representation,
  - `grey8` 400 or 420,
  - RGB's colour transform.
- Options in `from_dicom.py`: `--codec`, `--preset` per modality.

**Cost.**
- About 150 lines and five options.
- Tests: `merge_test.py` (63 lines), `make_golden.py` (184), and the golden payloads in `client/contract`.
- Defects:
  - `faf6932d9`: a signed 8-bit source off centre decoded as 9 bits.
  - `d6597f2d0`: 4:2:0 grey written BT.709 beside full range.

**Benefit.**
- None on the product. Measured: "`auto` is HTJ2K: the per-series codec rule (queue row TOTAL4) adopted AV1 for no series" (`docs/FIXTURES.md`, `docs/defaults.md`).
- `grey8=420` is used only by `lab/av1/tools/ingest_coded.py`.

**Simplest replacement.** Move the path to `lab/`.
**Lost.** A product route to lossless AV1 that nothing takes. The client's AV1 decode still needs golden payloads, which `make_golden.py` makes.
**Experiment.** None; the measurement exists.

### 3. Optimal quality: lossy AV1, experimental, off by default

**What it does.**
- `from-parser` takes `--optimal-quality [Q]` and `--group G` (`main.rs:24–33, 175–214`; `optimal.rs`).
- The Python twin is `ingest.py:260–321`.
- It codes a lossy view series.
- Each group's frames are decoded from the keyframe to check their shape. This decode costs G(G+1)/2 decodes a group — 36 at G 8 (derived). It checks shape and depth only, not values.

**Cost.**
- About 300 lines across both languages, and two options.
- Tests:
  - `optimal.rs` 91 lines and `main.rs` 20,
  - `lossy_test.py` 197,
  - `pair_contract_test.py` 198,
  - one case in `same_test`.
- Defects:
  - `68819a222`: Q 0, a lossless stream, would have been labelled lossy.
  - `74ff4c640`.

**Benefit.**
- Measured as a candidate only: "Q 8 is a candidate, not visually lossless" (`docs/client/evidence/which-quality-is-visually-lossless.md`).
- G 8 is "chosen by no measurement" (`docs/defaults.md`).
- The path is off, and the ingest the product runs does not code it (`docs/lines/codecs.md`).

**Simplest replacement.** One copy, in whichever ingest stays. Decode only the last unit of each group.
**Lost.** Nothing today.
**Experiment.** Time one series at G 8 and G 16 with the full decode from the keyframe against the last unit's only, interleaved.

### 4. The carrier's resumable upload

**What it does.**
- Careful creation, a HEAD for the offset, a PATCH to append, and a 409 that gives the right offset.
- Built to draft-ietf-httpbis-resumable-upload-14, interop version 10 (`carrier/src/upload.rs:134–409, 540–603`).
- The PCS's side is `send-package.sh`: backoff from 1 to 60 s, 20 attempts reset by progress, a poll every 10 s for up to a day, seven environment options.
- It keeps a durable upload record (`uploads/<unit>/<rev>`, `.partial` as the offset), which nothing ever expires (`link.md` §12.8 q2).

**Cost.**
- About 300 lines for the protocol, plus 115 lines of script.
- About 1 000 test lines for the carrier, with a fault proxy and stand-in receivers.
- No defect after birth.
- The join defect above.

**Benefit.**
- Estimated: "**Whole retry costs ≤ 5 % while T ≤ M / 10.**" The worst estimated row is 5.72×, for CT 500 at 1 Mbit/s with M = 5 min.
- The same section says: "nobody has measured M at a site".
- "Tested on loopback only: nothing timed" (`docs/ingest/link.md` §11–12).
- Not deployed.

**Simplest replacement.** One POST and a retry of the whole package — the same handler (§12.8 q7).
**Lost.** Progress on a slow link that drops, which is unmeasured.
**Experiment.** C1 under netem with the "always offset 0" mutant, already pre-registered (§11.5). Or drop logs from one site for two weeks (D1).

### 5. Receiver branches no producer reaches

**What they are.**
- The `update` kind:
  - `pending()`'s ranking that puts updates first (`lib.rs:161–178`),
  - the update branches of `check_set` (`package.rs:370–438`),
  - an update in `record` (`study_db.rs`).
- A `series` revision above 1, which replaces the whole series (`study_db.rs:131–141`).
- `Seen::Stored{latest:false}`, the path that answers an older stored revision.

**Cost.**
- Roughly 60 product lines and their tests.
- Two kinds of package and one state that no producer writes. The sender writes `series` revision 1 and `addition` only (`carrier/sender/src/package.rs:28–32`). No file outside the receiver names `Kind::Update` or the word `"update"` (grep at `aa8e4958e`; `lab/metadata-store` uses the word for its own test).

**Benefit.**
- Theory. The reason for ranking updates first: "an update is kilobytes and a viewer may be waiting on it" (`docs/adr/pacs-receiver.md` §3 step 2).
- The design state itself proposes that "the revision order … would go" (§5 *Item by item*).

**Simplest replacement.** Refuse what has no producer.
**Lost.** A path to correct metadata after storage, when the PCS sends one.
**Experiment.** None; the open question is whether the PCS will send updates.

### 6. The `Downstream` hook

**What it is.** A trait with `derive` and `index` (`ingest/receiver/src/lib.rs:30–43, 131–134`), plus `Stored`'s fields.
**Cost.**
- About 30 lines and a 20-line test.
- The only implementation is `NotBuilt`, which does nothing.
- `Stored.groups` and `.bundle` are read only by the test's `Told`.

**Benefit.** None. Steps 9 and 10 are "Open (§6)" (`pacs-receiver.md` §3 table, §6).
**Simplest replacement.** Delete it, and add a call where step 9 is built.
**Lost.** Nothing today.
**Experiment.** None.

### 7. Read-back from the device, and verify at step 8

**What it does.**
- After writing, it re-hashes every staged group and the bundle as read from the device. To do so it calls `common/from-disk`: `fdatasync`, then `POSIX_FADV_DONTNEED`, then a read (`lib.rs:301–313, 448–458`).
- After the transaction (`study_db.rs:212–275`) it drops the DB's cached pages, runs `PRAGMA integrity_check` over the whole study DB, re-hashes every row written, and restores on failure.

**Cost.**
- About 120 product lines and 34 in `from-disk`.
- About 290 test lines, including the `/proc/thread-self/io` lever (Linux only).
- 15 mutation rows.
- Defect `33ffdaffc`, a test gap: a read-back through the page cache passed.
- One full read of each package and one full scan of the study DB, on every package.

**Benefit.** It guards data integrity, so it is judged by the failure it stops: our write bugs and media errors at write time.
- Theory: it "proves what will be served, not what the page cache holds" (`pacs-receive-design.md`).
- Its cost is estimated: "~1 s for 500 MB".
- Its own limit: `DONTNEED` is advice, and a drive's cache can still answer the read.
- `pacs-receiver.md` §8: "Not testable here, and so not claimed".
- No fault caught is on file.

**Simplest replacement.** A re-hash from the page cache, and a commit with `synchronous=FULL` trusted.
**Lost.** Detection of a write the device did not keep, which is unshown.
**Experiment.** Two of them:
- Time one 500 MB package with and without the read-back, and `integrity_check` on a study DB the size of the largest lab study, interleaved.
- Inject a write bug that a cached read-back passes, to show what it catches.

### 8. `check-fastpath`

**What it is.** A tool that tells whether the server's fast read path, `RWF_NOWAIT`, works on a mount (`tools/check-fastpath`, 118 lines).
**Cost.**
- 0 tests. The gate's `cargo test -p check-fastpath` runs none.
- Not in the image: `deploy/README.md` says "Proposed, not built".

**Benefit.**
- What it checks is measured: "132.5 µs per frame against 48.4 µs" (`docs/adr/disk-access.md`).
- The tool itself was never used at a deploy. Lab scripts call it.

**Simplest replacement.** The server logs its verdict on the fast path at start. It already prints `read_ring=` (`server/src/transport/banner.rs:25`).
**Lost.** A check before deploy, with an exit code.
**Experiment.** None.

### 9. `pacs-verify`, the scrub tool

**What it checks.**
- The bundle's layout.
- That the frames can be read. It does not hash them: format v1 has no per-frame hash.
- `integrity_check`.
- Each group's XXH3.

**Cost.**
- About 292 product lines and 446 test lines.
- Six dependencies.
- Defect: it failed every database the receiver wrote until `3a3cf8a46` (the two schemas, COMPLEXITY-AUDIT item 1, now one).

**Benefit.**
- It detects rot at rest. No number is on file.
- Its cron line is a proposal; no deploy runs it.

**Simplest replacement.** None needed until a study DB is deployed. Its test use (`receive.rs:54–62`) is the one place a reader of the receiver's output exists.
**Lost.** That cross-check.
**Experiment.** None until deployed.

### 10. Small branches the carrier and the sender carry for nothing

- **DELETE cancel** (`upload.rs:316–326`): about 12 lines, no test, no client.
- **One-shot POST** (`Upload-Complete: ?1` or absent, `upload.rs:177`): no client sends it, and it opens the unbounded-length case up to 8 GiB.
- **The sender's `transport` key** (`sender/src/main.rs`): only `tcp` is accepted. It is left from the QUIC listener removed in `fdfb28aea`, and has its own test.

Together about 30 lines and one test.
**Benefit.** For DELETE, conformance with the draft's §9. For the POST, "a fiber site may switch" (theory).
**Lost if removed.** Nothing used.

### 11. Supersede and the stall timeout in the carrier

**What it does.**
- Each revision has a turn: a `Slot` with a mutex, a ticket and a `Notify` (`upload.rs:33–51, 411–441`). The newest request ends an older one still open.
- `--stall-secs`, 60 by default, ends a request whose content goes silent.

**Cost.**
- About 60 lines and one async state machine.
- No test waits out the stall.

**Benefit.**
- Theory: "a PCS resuming after a stall never waits for the carrier to notice the dead connection" (`link.md` §12.1).
- A torn splice would be caught anyway, by the receiver's whole-file hash (row 13's list).

**Simplest replacement.** A plain mutex per revision, plus the stall timeout.
**Lost.** A resume waits up to 60 s.
**Experiment.** Run the stall test with supersede disabled, and time it.

### 12. Write-only parts of the study DB

- **`audit.changes`:** its text (`study_db.rs:155–178`, 24 lines) is read only by a test helper. The product's `seen()` needs just the (unit, revision, xxh3) of the audit row.
- **WAL and `busy_timeout` 5 s** (`study_db.rs:63–69`): there is one writer under the lock and no reader in the product.
  - Theory: "so a reader never waits on the writer" (`docs/defaults.md`).
  - `busy_timeout` has nothing on file.
  - §10.4 notes that WAL may break a read-only mount for a viewer.

**Lost if dropped.** A human-readable record of what changed. Nothing else today.
**Experiment.** None until a reader exists.

### 13. Addition merge

**What it does.** Rewrites the served bundle with late instances, in display order (`merge.rs`, 180 lines; `lib.rs:311–332, 421–446`).

**Cost.**
- About 230 product lines.
- About 330 test lines and about 20 mutation rows.
- No defect.

**Benefit.**
- Owner decided 10-26.
- Its replacement — resending the whole series — is estimated at "105 MB CT at 1 Mbit/s ~14 minutes" (`pcs-transfer.md`).
- The merge's own cost is "Not measured".
- It assumes the PCS bundle is already in display order (§7 q11, unconfirmed).
- It has a producer: the sender writes `addition`.

**Simplest replacement.** A full resend as revision n+1.
**Lost.** Link time per late instance, by estimate.
**Experiment.** Count late instances per 100 series at a site (M4), and time one merge on the largest lab series.

### 14. Metadata compressed with zstd or plain, both ways

**What it does.**
- The sender writes either form (`sender/src/main.rs:164`).
- The receiver detects zstd by its magic and bounds the decompression at 1 GiB (`package.rs:15–18, 274–351`).

**Cost.**
- About 40 receiver lines and two options on each side.
- A C dependency, `zstd-sys`, pinned for deterministic output.

**Benefit.** Measured on emulated links:
- "One zstd stream 3–27×".
- A series resend from 1.35 MB to 45 KB "saves 1–5 round trips: 0.12 s on fiber to 10.8 s on rural ADSL; never slower in 56 pairs; ≤ 0.8 ms CPU" (`pacs-receive-design.md`).

**It pays.** That is in bytes and round trips on the hospital's link, not a reader's wait.
**The doubt is the plain branch.**
- One form would drop an option on each side.
- The caps are "a placeholder until the largest series is measured" (1 GiB) and "untested" (64 MiB).
- Experiment: take the largest group and the largest decompressed metadata over the lab sets.

### 15. Decode-back exactness check in both ingests

**What it does.** Writes nothing unless every frame decodes back, in the same process, to the XXH3 of its source samples (`from-parser/src/main.rs:150–182`; `ingest.py:97–100, 172–178, 216–257`; `decode.cpp`).

**Cost.**
- About 100 Rust lines, 132 C++ lines and about 60 Python lines.
- Measured: the check in the same process costs 0.37–0.46 of what the earlier subprocess decode cost, per frame, on HTJ2K (n = 3, `lab/av1/exact/coded-frame/README.md`).
- It shares a blind spot with the reader. In `faf6932d9`, a wrapped signed 8-bit source passed, because the digest wrapped the same way.

**It pays.** It guards against serving a lossy frame as lossless. Its mutants are each caught (measured). No refusal on real data is on file.

## The rest, one line each (each pays, or guards correctness, data loss or security)

- **Package name grammar and whole-file XXH3** (`package.rs:20–57`, `disk.rs`). The one check over the bytes as sent: a bad resume splice, a disk fault. Guards data loss. No defect.
- **Five-line header with a 4 KiB cap** (`package.rs:80–147`). Bounds the read before parsing; derived. Security. The `layout` field admits only `2`, since layout 1 was removed in `5d0ae2cdc`.
- **Layout checks: three members, regular files, group paths, the set each kind needs** (`package.rs:193–272`). Path traversal and untrusted members. Security. About 20 mutation rows.
- **Group hash against its name, and UID against its path** (`package.rs:315–368`, `group.rs`). Stops metadata filed under the wrong object. Correctness.
- **Revision state machine and quarantine** (`study_db.rs:52–93`, `lib.rs:259–295`). Stops old pixels being placed over newer ones. Correctness. The `latest:false` part is row 5's.
- **The status file written durably** (`write_durably`: `.partial`, fsync, rename, directory fsync). The PCS deletes its copy on `stored`. Data loss. Its words and place are the join defect above.
- **Staging with an fsync per file; place by rename; unplace by hard link** (`package.rs:440–456`, `lib.rs:369–418`). Readers see whole files, and refusal path R can undo. Correctness. The gap after 6c and before 7 is §3's, untested beyond the kill points.
- **Lock, same-filesystem check, recovery of `*.work`** (`lib.rs:105–150`). No two writers; an atomic rename. Defect `791e015a1`, a test flake from the lock.
- **Crash hooks in product code** (`lib.rs:75–86`: `Step`, 8 states, `at(...)`). Test only, about 25 product lines. It buys a crash test that kills at 32 points (measured as coverage).
- **Study DB transaction with audit, on one shared schema** (`study_db.rs:95–188`, `common/study-db`). Rows change together. Defect `8c2e57f73`/`3a3cf8a46` (two schemas), fixed.
- **Mutual TLS pinned per site by SHA-256** (`carrier/src/tls.rs`). Only enrolled PCSs upload. Security. The replacement is a CA the PACS runs.
- **Unit owned by its first site** (`upload.rs:185–203`). Site B cannot see or overwrite site A's unit. Security. A race was caught while it was built (`link.md` §12.7).
- **Carrier's duplicate and conflict states** (`upload.rs:61–66, 443–460`). The same bytes are not written twice; a different hash is `refused final conflict`. Correctness. Its worth waits on the join.
- **`--max-size`, 8 GiB, and length enforcement.** Disk fill. "a placeholder until sites report their largest series" (`link.md` §11.6).
- **128-bit random upload token** (`upload.rs:605–611`). Beyond mTLS it adds only that a stale address answers 404 after a resend.
- **Outbox kept until stored, re-hashed before each send** (`sender/src/outbox.rs`, `lib.rs:37–85`). Data loss (owner decision 8). The script's own retry skips the re-hash (`pcs-transfer.md` §15.7, "a gap of seconds").
- **Deterministic build of the sender's package** (`sender/src/package.rs`, `tree.rs`). A rebuild makes the same name, so the carrier does not see a false conflict. A conflict after two faults at once is "not handled" (§15.7).
- **`--jobs` workers, default 4** (`from-parser/src/main.rs:22–23`; `ingest.py:327–351`). Measured: "4 workers 3.5–3.9×"; 4 against other counts is not measured. Running one encoder per frame made the bytes independent of `--jobs`, for +12 % encode CPU (measured).
- **Version pins: libaom by SHA-256; dav1d and OpenJPH by commit; `static_assert`; `INGEST_BUILD`** (`tools.sh:11–25`, `build.rs`). Bytes reproducible against the goldens. Defects `2102e1cf8` and `7ccee4952` (a missing encoder now refused by name). The aomenc pin is untested with the lossy path off (`docs/lines/codecs.md`).
- **Frame digests and `sourceFingerprint`; `.partial` then rename in `from_dicom.py`.** XXH3, because SHA-256 was "16–41 % of HTJ2K CPU" (measured). Defects `1a4a48026` (a partial file published) and `e1f6b817e` (a test checked the wrong digests). The `.metadata.json` beside the bundle: no product reader was found by grep.
- **`pack-series`** (68 lines). Writes every served `.sbnd`. The gate checks that a repack gives the same bytes. Essential.
- **`check.mjs`, `make_golden.py`, `stack_fixture.py`.** Lab and fixture tooling: they make and check the client's golden payloads. Not product.
- **Test harnesses: a loopback carrier, a fault proxy, stand-in receivers.** Mutation-checked (`link.md` §12.7). Their blind spot is the join defect: they encode the carrier's idea of the receiver.

## For the owner, in plain words

**What the code is.** Most of this area is the road from the hospital to the archive: a program that receives a study over the internet (the carrier), and one that checks it and files it (the receiver). Today neither is switched on anywhere. The viewer is fed by a simpler script that turns DICOM files into the served series. So nothing here makes a phone faster or slower today.

**The largest costs with the least shown for them:**
- **A second ingest written in Rust, and the harness that keeps it equal to the Python one.** It is about a thousand lines, plus copies of three parts.
- **Two video paths the product does not use:**
  - lossless AV1, which a measurement chose for no series;
  - an experimental lossy mode with an unmeasured group size.
- **Branches in the receiver for a kind of package that nothing sends:** "update" and later series revisions.
- **An empty extension point:** `Downstream`, with nothing behind it.

**What pays, and why:**
- **The checks on what arrives:** hashes, names, sizes, paths. They stop a corrupt or hostile package. They are judged by that, not by speed.
- **Compressing the metadata.** It saves up to about 10 s on a slow hospital line, measured on emulated links.
- **The exactness check in the ingest.** It stops a frame meant to be exact from being served when it is not.

**What is unproven either way:**
- **Reading every write back from the disk.** It costs about a second for half a gigabyte, estimated. It has never caught a fault, and on file it cannot show it would.
- **The upload's ability to resume.** It matters only if hospital links drop often, which nobody has measured.

**One real problem:** the carrier and the receiver disagree on where and how the answer is written. When they are joined, the hospital's script would probably resend the same study forever. Found by reading, not yet run. One test would show it.

Nothing here was decided, deleted or changed. COMPLEXITY-DEFENCE argues the other side next.
