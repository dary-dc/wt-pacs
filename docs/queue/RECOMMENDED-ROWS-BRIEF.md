state: done
started: 2026-12-06 18:22 UTC
heartbeat: 2026-12-06 18:25 UTC
by: nYGXdZ8u
outputs: findings in this file (the table below); a pointer in docs/lines/coordination.md; nothing built, run, merged or closed
## Resume
Done 2026-12-06 18:25 UTC. Nothing to resume.
## Findings

Source: `docs/reviews-2026-11-27.md` section 1 on `claude/reviews-2026-11-28` (`aabe77bf8`), its 118 table lines, read whole (here 102 lines, a few grouped where one fact answers them).
Checked against: `main` at `ab2cc0fb0` (git grep, ancestry of each named branch), the PRs' states on GitHub (REST,
read 18:23 UTC), the status files under `docs/queue/`, and Amendments 1-5 of `docs/queue-2026-11-30.md`.

**The premise (source, quoted).** Amendment 1: "I agree with the rest in here. I think we can simply proceed with them";
Amendment 2 reads it so: "PR 378 (Q2): yes, already answered by Amendment 1's 'I agree with the rest'". So every
**yes** of the table already has the owner's word; what is left is whether it was done. Four marks:

* **DONE** a row or merge did it (evidence named); **OVERTAKEN** a later amendment or decision replaced it;
* **OPEN** answered yes, not done, and no row in an open queue carries it; **OWNER** still the owner's word or hand (★).
* "Not verified" means this row did not find the build or its absence; nothing here was run.

| page | # | mark | evidence |
| --- | ---: | --- | --- |
| unified-to-main | 1 | DONE | PRs 411, 412, 424 merged by commit (RELEASE-REMOVALS); their heads are ancestors of `main`. The PRs are still open: closing them is OWNER |
| | 2 | DONE / OPEN | 378 ported (PR 463, in `main`); 368 not ported, still open on `claude/demo-fixes-2` (see frame-integrity 6) |
| | 3 | DONE | 370, 309, 265, 372 open, unmerged, as asked |
| | 4 | DONE | PR 449 merged 12-01, no tags (Amendment 1). The general policy: ARCHIVE-POLICY-TRADEOFF done 12-06, OWNER |
| | 5 | OVERTAKEN | the release merged into `main` (PR 450 12-03, PR 487 12-04) |
| | 6 | OPEN | DOCS-PAIRS has no status file; held in the phase-2 plan, in no open queue |
| final-state | 1 | DONE | `README.md` line 13 "Evaluation release, toward bench-verified", line 18 "not a medical device" |
| frame-integrity | 1 | OVERTAKEN | Amendment 1 named the view *AV1 view*; the states are built (PR 457; `client/README.md` 120-123) |
| | 2 | DONE | PR 452 (438 carried) merged 12-01, in `main`; PR 438 still open: closing it is OWNER |
| | 3 | OVERTAKEN | Amendment 2 (a): a view frame kept only with its stored bytes' XXH3 (CACHE-INV-DIGEST item 1) |
| | 4 | not verified | `metadata.json` carries the frames' digests; a digest *over* `metadata.json` was not found on `main` |
| | 5 | OPEN | CACHE-INV-DIGEST (done) says why it matters now; not built; the next queue's, by Amendment 2 |
| | 6 | OPEN | PR 368 open, unported, its fix row never run; no row carries it |
| | 7 | DONE | PR 463 |
| | 8 | DONE | `client/transport/downloader.test.mjs` 270: a crashed decoder's frames asked again; "once" not verified |
| pacs-sync | 1-3 | DONE | PRs 407, 422, 417 merged 11-24 |
| | 4, 5, 7 | not verified | design defaults; no build found or sought. M-R2 measured by PACS-SYNC-MR2 (PR 503, open) |
| | 6 | OWNER | layout A holds until the PCS answers; the note is not sent (pcs-note 1) |
| | 8 | OPEN | queued, not built; no row found |
| | 9 | — | no |
| | 10 | OWNER | = pcs-note 1 |
| client-calls | 1 | OVERTAKEN | transferred frames became the default (MEMORY-CHURN-CLOUD); cell T run by CLIENT-CALLS-T 12-06: small series holds, `dbts_b1` unresolved at 4x |
| | 2, 7, 8 | DONE | PRs 439, 418, 419 merged 11-25 |
| | 3 | OPEN | CLIENT-CALLS-T's re-read: form (c) fails by one frame, settles nothing; the decisive run is owed; the release ships form (a) |
| | 4-6 | — | stop, stop, no |
| | 9 | DONE | `?overlay=1`, off by default (`client/README.md` 136) |
| non-cine-series | 1 | not verified | |
| | 2 | DONE | PAGE-CELL-LEVEL 12-06: the level's first picture x0.34 of the whole frame's at 5 Mbit/s, its prediction refuted as stated; nothing adopted |
| | 3 | OWNER | in the PCS note, unsent |
| | 4 | DONE | PR 456 merged 12-01 (Amendment 1's yes, now) |
| | 5 | — | waits, as asked |
| transport-stack | 1 | DONE | WebTransport the one wire |
| | 2 | DONE | TRANSPORT-FLAGS-RUN |
| | 3-5, 7 | OVERTAKEN | Amendment 2: WebSocket selectable from the URL, off (RELEASE-WS-SWITCH done); the deploy uses the host network (decided, not a proposal); 12 000 B and `bbr` kept |
| | 6 | OVERTAKEN | #39 asks first: RELEASE-ASKS-FIRST blocked, its review kept it out (PR 473 open); #96 still held |
| reports | 1, 4, 7-9 | not verified | the product's telemetry is PR 370 (kept open, item 11); 12-04 decided telemetry is one thing: a pop-up and an address (TELEMETRY-ONE-STEP done) |
| | 2 | not verified | |
| | 3 | not verified | the D5a rerun: only PAGE-RUNS-* status files name it; no verdict found |
| | 5, 10, 11 | — | no; no; PR 370 kept open (it is) |
| | 6 | OPEN | = frame-integrity 5 |
| engines | 1 | not verified | |
| | 2 | DONE | the layout bug fixed (RELEASE-FIX-LAYOUT done) |
| | 3, 4 | DONE | ENGINE-CELLS; lever 2 on Firefox is row D, OWNER |
| | 5 | OWNER | WEBKIT-CHECK, local, waits for an Apple device |
| | 6 | — | out of scope, as asked |
| paused-lines | 1-2, 4-7 | DONE | Amendment 2 R4: paused, not removed; NATIVE-OFF: the native ALPN only under `--raw-quic`, the crate out of `default-members` |
| | 3 | not verified | native's lab settings out of `window.rs`, `count.rs` |
| repository | 1 | OWNER | PR 404 open, "do not merge"; AGENTS-DOCS-REVIEW: no blocker, one owner decision (the git rules leave the file every session loads) |
| | 2 | OVERTAKEN | Amendment 1: no more archive tags, history and doc pointers; the general policy is OWNER (unified-to-main 4) |
| | 3 | OWNER ★ | FOOTERS-NEW left the "Requested by" lines as they are |
| | 4 | OWNER ★ | DATASET-HUB (design) and DIGEST-TWO-HOSTS done; DIGEST-TWO-HOSTS-REVIEW running 12-06 18:14; then the token |
| | 5 | DONE | the ledger never merged |
| | 6 | OPEN | PR-TIDY's status reads `started`, heartbeat 2026-11-18, in a closed queue |
| delivery-per-link | 1 | OVERTAKEN | Amendments 2-3: the AV1 view first, the exact frame on request, the default; three deliveries on `?delivery=` (PR 474) |
| | 2, 3 | OVERTAKEN | B and the level are URL candidates (Amendment 3), not defaults |
| | 4 | DONE | DELIVERY-RUN-2 |
| visually-lossless | 1, 5, 8 | DONE | the label claims no visibility (*AV1 view*, PR 457). Q 8 reopened per modality (QG-MODALITY-SURVEY, 12-06; *provisional*) |
| | 2 | OVERTAKEN | Amendment 1: a neutral *AV1 view*, not *lossy AV1 · about N : 1* |
| | 3 | DONE | sized by EXACT-UNASKED (PR 440 merged) |
| | 4, 6, 7, 9, 10 | — | no; no; no; no; not now |
| ingest-optimal-quality | 1, 2, 4, 7 | not verified | |
| | 3, 5 | OWNER | wait for the PCS (its trigger; F1 after pacs-sync 7) |
| | 6 | OWNER | F2 open, with the store layout |
| | 8 | OPEN | the decode-back guard: queued, no row found |
| | 9, 10 | DONE | PRs 413, 421 |
| | 11 | OWNER | = pcs-note 1 |
| phone-decode-route | 1-3 | DONE | as the table says |
| | 4-6, 9 | OVERTAKEN in part | Amendments 22, 24 (after 1-5): hardware decode explored for ultrasound; DBT's hardware view in DBT-HW-* rows |
| | 7 | DONE | PHONE-BUILD-M17 (PR 480, open into `main`, waits for "merge #480"); PHONE-BUILD-M5 (branch, no PR) |
| | 8 | OWNER ★ | MIDDLE-PHONE-BENCH built the static cell (PR 489, open); the trial and the run are the owner's |
| | 10 | not verified | |
| exact-frame-layout | 1, 2, 4 | — | yes, no, no: nothing to do |
| | 3 | not verified | P1, P2 in the next phone round |
| | 5 | OVERTAKEN | Amendment 3: the resolution preview (an HTJ2K level, no stretching) is a URL candidate |
| | 6 | OWNER | = pcs-note 1 |
| view-target | 1 | DONE | the view worker, the one view (Amendments 2, 4); `?view=page` refused by name |
| | 2 | not verified | the four start settings: SIMPLIFY-BUILD-SETTINGS (PR 461) removed closed settings; not mapped one to one |
| | 3 | OVERTAKEN | Amendment 2: the page view removed by commit, tag `view/page-last` |
| | 4 | DONE | round 2 ran 12-01 (VIEW-DECISION) |
| | 5 | — | |
| asking | 1 | OVERTAKEN | the window (Amendments 1, 4, 9-12): ahead of the reader, nearest first; far jumps out of scope |
| | 2, 2b | DONE | as decided; movement is by scroll (Amendment 1) |
| | 3 | DONE | `waitAhead`, `holdEveryOther` absent from `main`'s client and server |
| | 4 | — | held |
| cache | 1 | DONE | Chromium only, *provisional* |
| | 2, 3 | not verified | |
| | 4 | OVERTAKEN | Amendment 1: 256 MiB decoded window; CACHE-INV-QUOTA measured it **per series**, not per tab: the page's word and the code differ |
| | 5 | OVERTAKEN | Amendments 1-2: the cache is in, no eviction; residue assumed removed (standing rules) |
| | 6 | OVERTAKEN | the cache turned on: PR 458 merged into the release 12-02, in `main` |
| pcs-note | 1 | OWNER ★ | drafted (PCS-NOTE done), not sent by any record found |
| us-dbt-carry | 1, 4, 5, 7, 8 | not verified | CLIP-RATE done and US-CLIP-CELLS running touch 4, 5 |
| | 2 | OWNER | in the PCS note |
| | 3 | OPEN | *Original, source lossy*: no such label on `main` (git grep); no row found |
| | 6 | DONE | colour clips exact only; COLOUR-VIEW-MEASURE measured a colour view, no product change |
| this queue's rows | A | DONE | DEFAULTS-TABLE, PR 444 merged |
| | B | OVERTAKEN | the gate was green on `main` at the merge (coordination §Resume 2026-12-04) |
| | C | OVERTAKEN | Amendment 3 named the *resolution preview* a candidate; "a low-resolution preview is never re-proposed" stands |
| | D | OWNER | lever 2 on Firefox: no amendment answers it |
| | E | DONE | PR 440 merged |
| | F | OVERTAKEN | round 2 readied by PHONE-ROUND-2-READY-FIX and -FIX-2 and run 12-01 |
| | G | OVERTAKEN | CACHE-DESIGN-1130 took its place; the cache built (PR 458) |
| | H | OVERTAKEN | Amendment 3: the deliveries switchable (FIT-SWITCH) |

## Result
RECOMMENDED-ROWS-BRIEF: the 118 lines of the 11-27 table checked (git and the ledger; nothing run). Amendment 1's "I agree
with the rest" already answered every yes, so the question was what got done. Counts by line of this table (102): 33 DONE (one
in part), 22 OVERTAKEN, 10 OPEN, 15 OWNER, 14 not verified, 9 a no or a hold with nothing to do.
OPEN (answered, no row carries them): PR 368's fix and port; the view frame's ingest digest (frame-integrity 5);
DOCS-PAIRS; dav1d on need's decisive run; the group file's one reader; the decode-back guard; the *Original, source
lossy* label; PR-TIDY, stalled since 11-18 in a closed queue. One discrepancy: the 256 MiB window is per series in the
code (CACHE-INV-QUOTA), per tab in the page.
Fixtures and limits: none measured; "not verified" lines were not sought in code; GitHub read once, 18:23 UTC.
**Owner's word or hand, last**: send the PCS note (it unblocks 8 lines); close PRs 411, 412, 424, 438 (in `main`);
the archive policy; PR 404's git-rules question; "Requested by" in old PR bodies; the dataset hub's token after
DIGEST-TWO-HOSTS-REVIEW; the middle-band phone's trial; lever 2 on Firefox; WEBKIT-CHECK's Apple device.

For the owner, in plain words: on 11-30 you said yes to the whole table, so nothing in it waits for a yes any more.
I went through every line and checked what actually happened since. Most of it is done or has been replaced by a later
decision of yours (the neutral *AV1 view* label, the cache being on, one view, the window). Nine accepted items were
never given a row and are quietly sitting undone; the biggest are the integrity work (PR 368 and the ingest-side
digest for view frames) and the label for a clip whose source was already lossy. What still needs you is mostly
outside the code: sending the PCS note, closing four PRs whose content is already in `main`, and three small policy
answers. Nothing here changes the product.
