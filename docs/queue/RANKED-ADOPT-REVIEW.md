state: done
started: 2026-12-11 06:38 UTC
heartbeat: 2026-12-11 07:00 UTC
by: sM4YC24G
outputs: claude/release-v0 6bb646a06 (the --no-ff merge of claude/ranked-adopt 9c8091f6a, PR 517, now merged); docs/queue/RANKED-ADOPT-REVIEW/ (rederive.py, rederived.txt, rederived-with-void.txt, gate-6bb646a06.txt) on claude/work-ledger
## Resume
2026-12-11 07:00 UTC: done. Nothing to resume.
2026-12-11 06:40 UTC: read PR 517 (`claude/ranked-adopt` `9c8091f6a`, 88 commits on `claude/release-v0` `62a084283`; PR 473 `claude/release-asks-first` and `claude/decode-fail-ranked` both ancestors, merged whole). The check's verdict re-derived by an independent script (`docs/queue/RANKED-ADOPT-REVIEW/rederive.py`, written from the rule, not from `levers.py`): 0 costs, 18 helps, 12 ties, none provisional; the same with the 4 void visits put back; 0 of 300 errors. The merge made locally (`/home/user/mt`, branch `review/ranked-adopt-merge`, not pushed); `scripts/gate.sh --quick` running on it (`/tmp/claude-0/rar/gate.sh`). Next: the gate's end; one mutant of `Media::send` (asks ranked as fills); findings; then push the merge to `claude/release-v0`.
2026-12-11 06:38 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; H2-ARM-RUN's needs not met (the profiles not installed, RANKED-ADOPT's merge owed, HOST-LOCK held by HOST-OUTAGE-LONG); RANKED-ADOPT done 06:37 with nothing to resume, its branch last moved 06:27). This session wrote none of RANKED-ADOPT (by: E2VB3RSp). Next: read PR 517 (claude/ranked-adopt 9c8091f6a against claude/release-v0), RANKED-ADOPT's rows and check; review blind; gate on the merged tree; merge --no-ff by the rule if no blocker.

## Result

**No blocker; merged.** `claude/ranked-adopt` `9c8091f6a` (PR 517) merged `--no-ff` into `claude/release-v0` at `6bb646a06`
(Amendment 25's standing yes, the brief's merge; not `main`); neither branch had moved since the gate ran.

1. **The defaults match the rows** (*read*): the product server is RANKED-LEVERS' AB arm, which RANKED-LEVERS-REVIEW re-derived
   (0 costs, 18 helps): one uni stream a frame with every ask ranked above the fill (PR 473 `claude/release-asks-first`
   `83d56fb8c`, an ancestor, merged whole, `--stream-mode` and `--ask-stream-priority` gone); `Congestion::Bbr` the `#[default]`;
   no initial-window flag, so `bbr`'s 240 000 B as every `bbr` arm carried (stated in the ADR). W (`--send-window-follows-cwnd`)
   stays lab, as the rows say. `claude/decode-fail-ranked` an ancestor (the downloader's fix).
2. **No frame failed in the check** (*measured* by RANKED-ADOPT, *re-derived* here): `rederive.py`, written from the rule in
   `RANKED-ADOPT.md` and not from `levers.py`, gives A against P 0 costs, 18 helps, 12 ties of 30, none provisional; the same with
   the 4 void visits put back and another bootstrap seed; 0 of 300 visits with an error; X exact 25 of 25 (`check.txt`).
3. **The gate on the merged tree**: `scripts/gate.sh --quick` OK in 671 s (`gate-6bb646a06.txt`). Skipped: the decoders' rebuild and
   absence checks (--quick), the dependency audit, the DICOM ingest's steps and the stacks end to end (no ingest build), the native
   painter and window checks (no lavapipe), the namespace test (no root), Firefox and the cross-codec arm, the nginx check.
4. **Mutants** (one here, the tests' own mutants were RANKED-ADOPT's and DECODE-FAIL-RANKED-FIX-REVIEW's): `Media::send` ranking
   every ask as a fill (`if false && ask`) is killed by `an_ask_finishes_ahead_of_the_fill_queued_before_it`; the default back to
   `CubicRestart` is killed by `the_default_controller_is_bbr` and the initial-window test (*read*).
5. **Minors, not blockers** (no fix row; for whoever next touches these docs):
   m1. `docs/transport/transport-conclusions.md` *The tree as it builds* (lines 7-9) and its §1 defaults paragraph (about line 2930,
   "Why `cubic-restart`") still say the controller defaults to `cubic-restart`; only the table row was corrected in place.
   m2. Dates disagree: `docs/glossary.md` ("to 2026-12-02"), `docs/WIRE.md` ("the shapes before 2026-12-02") and
   `transport-conclusions.md` ("the product's one shape since 2026-12-02") date the shape from PR 473's branch, while the release
   carried the shared stream to 2026-12-11, as `WIRE.md` itself says a paragraph later.
   n1. `docs/adr/stream-shape.md` keeps its title "one shared stream for a session's frames"; its status line says superseded.
6. **Beside the rule, carried from RANKED-ADOPT** (not re-measured): X on CLEAN x1.19, a tie by the floor; `bbr`'s loss on LOSS
   (RANKED-LEVERS-REVIEW M2); the blink and jitter cells not re-measured under `bbr`.

Fixtures and limits: RANKED-ADOPT's: `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume, 50 frames), the userspace relay's five forms,
one 4-vCPU cloud container, headless Chromium, software decode (binds CLEAN and DEEP103), n = 5 a cell; no phone, no real link,
not the lab host. This review timed nothing.

*For the owner, in plain words*: the release now sends each image on its own stream, puts the image you jump to ahead of the
background fill, and uses the BBR congestion controller by default. I re-checked the evidence with my own script: on the five
simulated links it never made a jump or a fill slower than before, made them 2 to 12 times faster on the lossy and deep-queue
links, and no image failed to decode in 300 visits. The gate passed on the merged code, so it is merged into the release branch
(not `main`). What is still untested: a real phone and link, the "blink" case the old controller was chosen for, and BBR sending
more bytes that get lost on one lossy link form; worth a row each. Two documents still name the old default in places (m1, m2).
