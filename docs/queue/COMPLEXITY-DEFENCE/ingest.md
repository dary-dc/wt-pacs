# INGEST: the defence

Read: the skeptic's page `docs/queue/COMPLEXITY-INGEST/page.md`, and at `aa8e4958e` (detached worktree, full history)
`docs/ingest/{README,link,pacs-receive-design}.md`, `docs/adr/{pacs-receiver,pcs-transfer,disk-access}.md`,
`docs/av1/{README,payload-format}.md`, `docs/FIXTURES.md`, `docs/defaults.md`,
`docs/client/evidence/{which-quality-is-visually-lossless,optimal-quality-bytes}.md`, `lab/av1/exact/coded-frame/README.md`,
the code the rows name (`carrier/`, `carrier/sender/`, `ingest/receiver/`, `ingest/from-parser/`, `tools/`,
`server/src/transport/banner.rs`) and `git log`/`git show` for each mechanism. Not read: other areas' skeptic or defence
files. Nothing was built, run or timed. Fixtures and limits: every number below is quoted from a file with its own label;
the AV1 fill numbers are headless Chromium/Firefox in one 4-core container behind a 40 ms relay, not a phone; the link
numbers (`link.md` §11.2) are estimates with M unmeasured at any site; the optimal-quality byte ratios are one run on
three DBT volumes; the receiver, carrier and sender are tested on loopback only and are not deployed. Labels:
**source** (quoted), **measured** (a run on file), **derived** (reasoned here from code, not run), **theory**.

## Marks

| # | Mechanism | Mark | One-line reason | Experiment if any |
| --- | --- | --- | --- | --- |
| 1 | Two ingests and the equality harness | **skeptic holds** | The ingest became the PCS's side on 2026-10-24; the Rust copy has only lab consumers and no producer of its input | none; an owner decision |
| 2 | Lossless AV1 in the Python ingest | **only an experiment tells** | AV1 fills first where the wire is slower than its decoder (measured, container); a phone on Wi-Fi is the untested cell | phone fill, HTJ2K vs AV1 lossless, ultrasound + one DBT |
| 3 | Optimal quality (lossy AV1, off) | **only an experiment tells** | The view is 0.10–0.28 of HTJ2K's bytes on DBT (derived), the target case; off only because quality is open | the open visually-lossless Q measurement |
| 4 | Carrier resumable upload | **only an experiment tells** | Whole retry is 1.6–5.72× on a slow dropping link (estimated); M is unmeasured | D1 (a PCS's drop log, ≥ 2 weeks); C1 (netem) |
| 5a | `update` kind, `series` revision > 1 | **skeptic holds** | No producer; the design state itself proposes dropping the revision order | M4 would reopen it |
| 5b | `Seen::Stored{latest:false}` | **defence holds** | The arm that stops an older revision being staged over a newer one; mutation-checked; reachable narrowly | none |
| 6 | `Downstream` hook | **skeptic holds** | One empty impl, a placeholder by its own commit message | none |
| 7 | Read-back from the device; step-8 verify | **defence holds** | "Stored" makes the PCS delete its copy; this is the only check on the bytes that remain | time `integrity_check` on the largest lab study DB (cost only) |
| 8 | `check-fastpath` | **skeptic holds** | Its commit's reason ("silently") was removed two days later by the banner's `read_fast_path=` warn | none |
| 9 | `pacs-verify` | **skeptic holds** | Layout + readability only on v1 bundles, no per-frame hash; no deploy runs it | none until deployed |
| 10 | DELETE, one-shot POST, `transport` key | **skeptic holds** | No client; DELETE's one real use (freeing a `.partial`, since nothing expires) has no caller | none |
| 11 | Supersede + stall timeout | **only an experiment tells** | Without supersede a resume waits up to `--stall-secs` (60 s) per drop (derived); worth depends on M | D1 |
| 12a | `audit.changes` text | **defence holds** | Owner decided an audit and that prior values are not kept: the line is the only record of what changed | none |
| 12b | WAL, `busy_timeout` 5 s | **skeptic holds** | No reader exists; WAL may break a read-only mount (§10.4) | none until a reader exists |
| 13 | Addition merge | **defence holds** | Owner-decided, has a producer, replaces a whole resend (~14 min for a CT at 1 Mbit/s, estimated) | M4 (late instances per 100 series) |
| 14 | Plain (non-zstd) metadata branch | **skeptic holds** | zstd "never slower in 56 pairs" (measured); plain wins no cell | none; owner's D8 |

## Arguments

### 1. Two ingests and the harness that keeps them equal
- **Added by:** `a7502b678` 2026-10-12, "the Rust ingest, phase 1 — the parser mirror, the in-process HTJ2K coder, and
  both ingests' bundles compared". Reason, `docs/FIXTURES.md` §A compiled ingest (source): "the reasons for a compiled
  ingest are integration, one deployable binary, one definition of the store's format shared with the server, and
  streaming memory"; CPU "predicted to take HTJ2K's CPU to 0.4–0.6 of today's" (theory).
- **Measured by:** FIXTURES §Phase 1 (measured): byte-identical at `--jobs` 1, 2, 4 on 88 sets, 2 447 frames, eleven
  mutants caught. INGESTPROFILE (measured, one container, 4 cores, 5 rounds): the HTJ2K encoder is 15.2–43.1 % of
  ingest CPU, so the share a compiled ingest could cut is real. No timing of `from-parser` against `ingest.py` is on file.
- **The case missed:** `lab/noise-ingest/run.py` and `sigma-bench.rs` use `from-parser` and its `group.rs`; the parity
  harness is what makes "the PCS codes it like this" a contract another team can build against.
- **What broke before:** nothing in the product; the harness's own defects (`7ccee4952`, `74ff4c640`).
- **Mark: skeptic holds.** `docs/ingest/README.md` (source): "this repository's scope **starts at the PACS** (decided
  2026-10-24)"; the parser's output still has no producer, and option B (`pacs-receive-design.md` §1) would make
  from-parser assemble codestreams, not encode them. The CPU prediction is untimed. Which ingest stays is the owner's call.

### 2. Lossless AV1 in the Python ingest
- **Added by:** moved into the product by `19de3e086` 2026-10-09, "the ingest leave lab/ for ... ingest/coded-frames" (no
  further reason in the message).
- **Measured by:** `docs/av1/README.md:42` (measured, Chromium and Firefox, one container): "AV1 fills first wherever the
  wire is slower than its decoder (0.89–0.98 of HTJ2K on five of seven series ...) and HTJ2K wherever a slow CPU meets a
  fast link". TOTAL4's rule wanted a win "in both engines on every cell", so "no series qualifies".
- **The case missed:** the product's case is a phone on wireless — a slower wire than the bench's, and a decoder that may
  be hardware WebCodecs; the verdict was taken on a container, "not a phone". AV1 lost by a lot only at 4× CPU on 50 Mbit.
  `grey8 420` exists because Firefox's WebCodecs "refuses 4:0:0" (`payload-format.md` §8-bit grey, measured).
- **What broke before:** `faf6932d9` and `d6597f2d0` were defects found in it: it carries defects, it does not prevent any.
- **Mark: only an experiment tells.** Phone on Wi-Fi, HTJ2K vs AV1 lossless, the ultrasound and one DBT volume,
  interleaved. AV1 filling first on every cell (TOTAL4's rule) flips to defence; otherwise it goes to `lab/`.

### 3. Optimal quality: lossy AV1, off by default
- **Added by:** `a2484fec3` 2026-11-14, "--optimal-quality [Q] and --group G write the optimal-quality series after the
  exact one". Design, `payload-format.md` §Optimal quality (source): "every viewer sees a series' **optimal quality**, a
  visually lossless AV1 picture; when a reader asks for lossless, the client fetches that frame whole from the **exact
  series**".
- **Measured by:** bytes, one run, three DBT volumes (measured): Q 8 is 0.074–0.219 of HTJ2K; "at the noise rule's Q,
  0.10–0.28 (*derived*)" (`optimal-quality-bytes.md:41`). Quality: "Q 8 is a candidate, not visually lossless".
- **The case missed:** tomosynthesis on a phone over wireless is the product's real case, and this is the only mechanism
  in the area that cuts the bytes that reader waits on, by 3.6–10× (derived from the ratio). It is off because quality
  is open, not because it does not pay.
- **What broke before:** `68819a222`: Q 0 would have served a lossless stream labelled lossy; the refusal is a guard in it.
- **Mark: only an experiment tells.** The open quality measurement decides: a Q that passes at ≤ ~0.3 of HTJ2K's bytes
  keeps it (in one language, per row 1); none passing gives it to the skeptic. The G-decode timing is a cost detail.

### 4. The carrier's resumable upload
- **Added by:** `fb8fa804b` 2026-10-26, "the PCS's packages by resumable upload, with replies, mutual TLS and the PCS's
  script ... Tests: a drop and a stall mid-upload resumed ... Nothing timed and no link emulated."
- **Measured by:** nothing timed. `link.md` §11.2 (estimated): CT 500 at 1 Mbit/s, M = 5 min, whole retry 5.72×; "a 1 GB
  series fails it at 10 Mbit/s with M = 15 min (1.6×)"; "nobody has measured M at a site".
- **The case missed:** the slow dropping hospital uplink is where the estimate puts whole retry at 1.6–5.72×, and
  "Resume is ~100 lines on top of (c) (*estimated*)". Mutation-checked (§12.7: `HEAD` always offset 0 caught).
- **What broke before:** no defect after birth (one commit on `upload.rs`, full history at `aa8e4958e`).
- **Mark: only an experiment tells.** D1 is cheapest: M below ~10·T for a site's largest package keeps resume; M ≫ 10·T
  gives the skeptic one POST. C1 (pre-registered, §11.5) is the lab alternative.

### 5a. The `update` kind and a `series` revision above 1
- **Added by:** `6c4ba3e0e` 2026-10-26, the receiver crate: "one package per series or update".
- **Measured by:** theory only: "an update is kilobytes and a viewer may be waiting on it" (`pacs-receiver.md` §3).
- **The case missed:** metadata corrections after storage are a real archive need (theory); `pcs-transfer.md` §15.1
  (source): "Updates (metadata only) are designed in another row. This section reserves their place".
- **Mark: skeptic holds.** No producer, and the design state proposes the revision order "would go". M4
  (`pcs-transfer.md` §11) would reopen it if changes after commit prove frequent.

### 5b. `Seen::Stored{latest:false}`
- **Added by:** `6c4ba3e0e` 2026-10-26.
- **Measured by:** mutation row "old revision staged again" → `a_resend_of_a_stored_revision_is_stored_without_change`
  (`ingest/receiver/README.md:93`, caught).
- **The case missed (derived):** the arm is a correctness guard, not a feature: removing it folds the case into the
  `latest: true` arm, i.e. an older revision's pixels staged again over a newer one — the mutation's own words. The
  sender writes revision ≥ 2 as `addition` (`sender/src/package.rs:28–32`), so revision 2 exists today; one sender sends
  oldest first and stops on failure (`main.rs:110–125`), so the case needs two overlapping sender runs, a manual
  `send-package.sh` of a kept package, or a restored outbox — narrow, but each is an operator's ordinary act.
- **Mark: defence holds.** Judged by the failure it stops (old pixels over new), not by how often it runs.

### 6. The `Downstream` hook
- **Added by:** `6c4ba3e0e`: "Steps 9 and 10 are a Downstream interface with nothing behind it."
- **Measured by:** none. **Case missed:** none found; the test's `Told` only checks `Stored`'s fields are filled.
- **Mark: skeptic holds.** A speculative seam by its own commit message; CLAUDE.md's "Do not build for a future that may
  not arrive" applies verbatim.

### 7. Read-back from the device, and verify at step 8
- **Added by:** `6c4ba3e0e`: "two checks (the package hash; a read-back from disk after fsync and posix_fadvise
  DONTNEED)". Owner, `pacs-receive-design.md:309–310` (source): "**Decided 10-25: two checks** — ... so they prove what
  will be served (our write bugs, media errors at write time)".
- **Measured by:** cost estimated only, "~1 s for 500 MB on an SSD, estimated"; coverage measured by `33ffdaffc`'s device
  byte counts (e.g. "8: drop_db_cache removed from verify (0 of 1048715 bytes)").
- **The case missed:** the failure is irreversible data loss: "'Stored' is a promise the PCS acts on by deleting its
  copy" (`pacs-receive-design.md:312–313`). After that reply the PACS's copy is the only one; a page-cache re-hash checks
  memory, not what the device kept. Against that, ~1 s per 500 MB off the reader's path is cheap (estimated).
- **What broke before:** `33ffdaffc`: "a receive that read the staged files or the study DB through the page cache passed".
- **Mark: defence holds.** Weakness kept: `DONTNEED` is advice and a drive cache can answer; no fault caught is on file.
  The full-DB `integrity_check` per package is the part a timing could move to a narrower check — cost, not need.

### 8. `check-fastpath`
- **Added by:** `64d5a0efe` 2026-09-06: "The server handles that correctly ... but it does so *silently*: nothing in the
  logs distinguishes 48.4 us/frame from 132.5."
- **Measured by:** `disk-access.md:199` (measured): "**132.5 µs per frame against 48.4 µs** on the validation host".
- **The case missed:** it probes a directory before any series exists, with an exit code for a rollout; lab scripts
  (`lab/container-bench/dockerread.py`, `lab/scripts/workstation_run.sh`, `lab/scripts/server_ab.sh`) use it.
- **What broke before:** the silence its commit names, fixed by `6eff51a8b` 2026-09-08: `banner.rs:24` prints
  `read_fast_path=` and warns "RWF_NOWAIT is refused here (overlayfs or tmpfs?)".
- **Mark: skeptic holds.** The stated reason is gone; what remains is a lab convenience.

### 9. `pacs-verify`
- **Added by:** `5c9356c06` 2026-10-26: "check every .sbnd and study DB under a path, read from disk ... exit 1 on any
  failure."
- **Case missed:** it walks plain `.sbnd` trees, so it applies to the deployed served root, not only to study DBs; and it
  was the reader that exposed the two-schema defect (`8c2e57f73`: "fails every level with 'Invalid column type Text at
  index: 2, name: xxh3'").
- **Mark: skeptic holds.** On a v1 bundle it checks layout and readability, not frame bytes, so rot inside a frame passes
  (the client's per-frame digest catches it at view time); no deploy runs the cron line.

### 10. DELETE, one-shot POST, the `transport` key
- **Added by:** `fb8fa804b` ("the same endpoint also taking a one-shot upload"); `transport` left by `fdfb28aea`.
- **Case missed:** `link.md` §12.1: "**Nothing expires.** ... an abandoned `.partial` stays until an operator or a later
  creation of the same revision removes it", so DELETE is the one protocol path that frees one; `send-package.sh` never
  sends it. The `transport` arm refuses an old profile's `transport quic` by name (tested, `send.rs:180`).
- **Mark: skeptic holds.** None has a caller; the operator's path to free a `.partial` is `rm`.

### 11. Supersede and the stall timeout
- **Added by:** `fb8fa804b`; `link.md` §12.1 (source): "the draft's recommended approach (§10): a newer `HEAD`, `PATCH`,
  `DELETE` or creation on a revision ends the request still open on it at once".
- **Measured by:** mutation-checked only: `pcs::the_script_resumes_after_a_stall` catches "no `--speed-time`; no supersede".
- **The case missed (derived):** with a plain mutex, a resume after a stall waits for the carrier's own `--stall-secs`
  (60 s) before its `HEAD` is answered; at the estimate's M = 5 min on an 855 s package (~3 drops) that is up to ~3 min a
  package. The skeptic's "a torn splice would be caught anyway" is right but means a whole resend, not a resume.
- **Mark: only an experiment tells.** D1's drop rate decides whether 60 s per drop matters; timing the stall test without
  supersede would only confirm the derived 60 s.

### 12a. `audit.changes`
- **Added by:** `6c4ba3e0e`. Owner, `pacs-receiver.md` (source): "audit Decided 10-24/25" and "**Prior values are not
  kept** (Decided 10-24/25: an update replaces the row, no history); the audit names the hashes, not the bytes."
- **The case missed:** with no history kept, the per-row line is the only record of which group a package changed — an
  operator need when a study's metadata is questioned. `seen()` needing only (unit, revision, xxh3) does not make the
  decided audit optional.
- **Mark: defence holds.** 24 lines that implement an owner decision; its reader is a person, not code.

### 12b. WAL and `busy_timeout` 5 s
- **Added by:** `6c4ba3e0e`; `pacs-receiver.md:155` (source): "WAL so a reader never waits on the writer, until #157 reports
  how two processes collide (Open)". `docs/defaults.md:150` labels the setting "theory".
- **Mark: skeptic holds.** No reader exists, `busy_timeout` has nothing on file, and §10.4 records WAL's read-only-mount risk.

### 13. Addition merge
- **Added by:** `5d0ae2cdc` 2026-10-26, "the addition kind, merged into the series' bundle by rewrite, read-back from disk
  and rename". Owner: "**Decided 10-26 evening, late instances:** an **addition** package from the start, merged at the PACS".
- **Measured by:** only the alternative: "a 105 MB CT at 1 Mbit/s is ~14 minutes (*estimated*, §5's assumptions)"
  (`pcs-transfer.md:145`). About 20 mutation rows; no defect.
- **The case missed:** the one receiver path with a producer besides `series` (the sender writes `addition`); ultrasound
  studies are where instances arrive over time (theory).
- **Mark: defence holds.** Decided, produced, tested. M4 (late instances per 100 series, ≥ 2 sites, ≥ 4 weeks) flips it
  only if late instances prove near zero.

### 14. The plain metadata branch
- **Added by:** `5d0ae2cdc` ("one metadata member, zstd or plain"). Owner 10-26 (source): "make metadata compression
  **configurable per site** (or dynamic), on only where the link gains"; D8: "two profiles and at compile time we decide".
- **Measured by:** "never slower in 56 pairs; ≤ 0.8 ms CPU" (`pacs-receive-design.md:217–218`, measured, emulated links).
- **Mark: skeptic holds.** No link was found where plain gains, so "on only where the link gains" is always on; the plain
  arm survives by the owner's per-site decision alone, which this evidence could close.

## Numbers corrected

| Where (page, row) | Said | Correct | Source quoted |
| --- | --- | --- | --- |
| Skeptic, row 12 | "so a reader never waits on the writer" attributed to `docs/defaults.md` | It is `docs/adr/pacs-receiver.md:155`; `defaults.md:150` cites another sentence | pacs-receiver.md:155: "WAL so a reader never waits on the writer, until #157 reports how two processes collide (Open)"; defaults.md:150: "`pacs-receiver.md`: \"the rows change together or not at all\" \| theory" |
| Skeptic, row 7 | "`pacs-receiver.md` §8: 'Not testable here, and so not claimed'" given as the read-back's own limit | The sentence is about `fsync` surviving a power cut and about cost, not about what the read-back detects | pacs-receiver.md:266: "**Not testable here, and so not claimed:** that the `fsync`s make a placement survive a power cut ... and anything about cost" |
| Skeptic, row 5 | `Seen::Stored{latest:false}` among branches "no producer reaches" | It is the guard against an older revision staged over a newer one; revision ≥ 2 is produced today (derived from code) | sender `package.rs:28–32`: `let kind = if plan.revision == 1 { "series" } else { "addition" };` receiver README:93: "`lib.rs` \| old revision staged again \| `a_resend_of_a_stored_revision_is_stored_without_change`" |
| Skeptic, row 8 | Replacement: "It already prints `read_ring=` (`banner.rs:25`)" | The direct verdict is `read_fast_path=` at `banner.rs:24`, with a warn, since `6eff51a8b` (2026-09-08) | banner.rs:58: "RWF_NOWAIT is refused here (overlayfs or tmpfs?); every frame costs a blocking-pool round trip" |
| Skeptic, header | "The clone's history is shallow, so a defect older than its roots is not seen" | The `aa8e4958e` worktree has full history; `carrier/src/upload.rs` has one commit, so "no defect after birth" holds on full history | `git log --oneline aa8e4958e -- carrier/src/upload.rs` → one line, `fb8fa804b` |
| Defence's own evidence, row 3 | (the optimal-quality byte cut) | 0.10–0.28 is *derived*, not measured; the measured table is Q 8's 0.074–0.219 | optimal-quality-bytes.md:41: "at the noise rule's Q, 0.10–0.28 (*derived*)" |

Checked and correct: 5.72× and "nobody has measured M at a site" (`link.md:399, 404`); "3–27×", "never slower in 56
pairs", "0.12 s on fiber to 10.8 s on rural ADSL" (`pacs-receive-design.md:215–218`); "132.5 µs ... 48.4 µs"
(`disk-access.md:199`); "105 MB CT at 1 Mbit/s ~14 minutes" (`pcs-transfer.md:145`); "~1 s for 500 MB" (estimated,
`pacs-receive-design.md:310`); "Q 8 is a candidate, not visually lossless"; G 8 "chosen by no measurement"
(`defaults.md:133`); 0.37–0.46 (`coded-frame/README.md:35`); G(G+1)/2 = 36 at G 8 (`optimal.rs:128–133` decodes the
growing stream per frame); `send-package.sh` 115 lines; `merge.rs` 180; `check-fastpath` 118; carrier test lines ~1 063
(`tests/*.rs` 665 + `tests/common` 322 + in-file 76). The join defect matches `pacs-receiver.md` §10.1's table; its
endless-loop consequence is derived and was not run here either.
