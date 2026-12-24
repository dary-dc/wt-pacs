# SIMPLIFY-SEARCH-12-24-REVIEW: findings

*2026-12-24, a blind review (this session wrote none of the work).* Reviewed: `docs/proposals/next-simplifications.md` on
`claude/simplify-search-1224` `f065a7d01` (draft PR 794 into `claude/release-gather-5`), read against the code at
`a4172890d`, the commit the page names. **Read** = taken from the tree with `git grep`/`sed`; **derived** = worked out
from the read; nothing was run but `scripts/check_links.py` on both trees. Fixtures and limits: one commit, no build, no
browser, no measurement; a design is judged on whether its build would hold, not built.

## Verdict

One blocker, on item 3 only. Items 1, 2 and 5 are right as designed, apart from the minors; item 4's defect is real and its
words wait on the owner as the page says. Not merged (the row's line). Fix rows appended: SIMPLIFY-SEARCH-12-24-FIX (item 3's
design and the minors on the page) and its review; LAB-STAMPS-OUT (item 1) and TLS-READ-ONCE (item 5), each with its review.

## What holds (read)

* Every file:line the page cites exists at `a4172890d` and says what the page says: `compose.yml:36-60,68-69,75,90`,
  `host-setup.sh:87` (`EVERY_SERIES=1` always written), `deploy/README.md:403`, `lab/host/deploy.sh:16-40`, `banner.rs:19`,
  `server.rs:87,115`, `websocket.rs:86-89,96-99,102-115`, `WIRE.md:432-434`, `handoff.rs` (`committed`, `refused retry|final`,
  `<root>/status/`), `receiver/src/lib.rs:18-31,162` (`stored|refused|quarantined`, `<incoming>/status/`), `downloader.js:322`,
  `clock.js:9,34`, `view-worker.js:136`, `levers.js:89`, `list.js:75`. `ws_user_timeout` has no reader outside the server.
  `write_verdict` is called only from tests (`carrier/tests/*`, `carrier/sender/tests/send.rs`).
* The cited decisions say what the page says: paths-inventory S4, C1 (the owner, 2026-12-11), C9, C10, S10; `api-v0.md` D2;
  PRs 761 and 771 open, PR 649 (the list's dav1d warm-up restored on review, B1 of its fix); the complexity summary's
  items 3, 6, 12; `docs/lines/metadata.md` item 3 ("reply file and words").
* Item 2's arithmetic (derived): 30 × 3 600 = 108 000 entries; at 60–100 B each (theory: five fields, four of them
  heap doubles, under pointer compression) 6.5–10.8 MB. A new `Cine` is made at each `play` (`view-worker.js:107`), so the log
  lives one play, never trimmed within it, as the page says.
* Only the page and `docs/lines/release.md` changed; the branch merges cleanly onto `claude/release-gather-5` and
  `claude/release-v0`; `release.md` is 12 279 bytes.

## B1 — item 3 cannot be built as designed

Item 3 moves the pair's `exact` service to a lab overlay **and** removes nginx's exact-series locations and its `EXACT_SERIES`
check. The page takes the exact series' transport file from nginx: `connectExact` fetches `/wt/${pair.id}/dev-transport.json`
(`client/viewer/viewer.js:368`), which for a pair on a second server only `wt-pacs.conf.template:94-95` answers
(`/srv/wt-pacs/exact-wt/`), and the web image bakes the template. So the overlay's pair would load its view and fail its exact
frames: the lab's `pair` mode (`lab/host/deploy.sh:15-18,37-38`) breaks. The design also omits readers its build must change:

* `deploy/check_equivalence.sh:96-110` — the gate's deploy-image check runs the web image with `EXACT_SERIES` and the
  `exact-wt` mount, and `WT_ORIGINS` naming 4434: it tests exactly the locations item 3 removes;
* `deploy/server_start_test.sh:25-37` — the single-series branch item 3 deletes is tested there;
* `deploy/README.md:380-395,421-422` (§An optimal-quality series, the `EXACT_*` rows), `deploy/BY-HAND.md:63,67`,
  `deploy/NEW-MACHINE.md:272`, `deploy/compose_test.py:12` (`--profile pair`), `lab/host/runner_test.py:380`;
* dropping `server-start.sh`'s single-series branch changes the compose default without `EVERY_SERIES` (every `up` becomes a
  `--root` server over `/studies`): a second change, not part of "one server for a pair".

*Fix (SIMPLIFY-SEARCH-12-24-FIX):* rewrite item 3 in one of two whole forms, simplest first — (a) no pair route at all: the
`exact` service, the `pair` profile, the `EXACT_*` variables and nginx's exact locations go, the lab's `pair` mode becomes
`host` with `EVERY_SERIES=1` (one `--root` server already serves a pair, `README.md:403`), `check_equivalence.sh` checks the
pair through the `--root` tree; (b) the service moves to a lab overlay and nginx keeps its locations. Name every reader above,
keep the single-series branch question separate, recount the lines.

## Minors

* **m1.** "also removes census defect D1" (§3 table, item 3's *Cost*): D1 is already fixed in the tree read — `compose.yml:51`
  `command: ["--websocket"]`, from `8a28be141`.
* **m2.** Item 1 calls the `boot` stamps per-frame: they ride the first frame only (`downloader.js:225-226`, `bootCarried`).
  Item 1's run-time part is the per-frame `stats()` object; `boot` is one object a session. The "about 25 stamp sites" reads as
  14 assignments, 3 declarations and 4 carriers (`git grep`), about 21.
* **m3.** Item 1 also has readers the page does not list: `controller.js:530-538` (`ledger`), `lab/viewer/levers.js:57`,
  `lab/downloader-cost/page.js:88`; and its "one door D2 picks" waits on the owner: until then the existing `telemetry`
  call is the door.
* **m4.** Item 4's mapping: the receiver's `refused` does not split; read from `lib.rs:155-170`, a first refusal moves the
  package to `refused_before` (the PCS may resend: `refused retry`), and a refusal after it or a conflict quarantines
  (`refused final`). Also unsaid: the carrier's tests use `write_verdict` as the receiver's stand-in, so "leaves the carrier"
  moves it to a test helper; and which crate holds "one module".
* **m5.** Item 5's new test (one fingerprint on both listeners) passes today too: it guards the behaviour, not the change. The
  `bind_any` helper must carry the UDP side's dual-stack flag (`server.rs:284-310`), which the TCP side does not have.
* **m6.** `` `lab/host/compose.pair.yml` `` (page line 136) is a path that does not exist: `check_links.py` counts 4 unresolved on
  the branch against the parent's 3 (exit 1 on both). Name it as proposed or drop it with B1's fix.
* **m7.** For CINE-LOG-ON-ASK (already started): there is no `cine` *intent*; `cine` is a call read after the play
  (`view-worker.js:136`), and the product and the lab both play on `"timeout"` (`viewer.js:143`, `levers.js:84`). The lab's ask
  has to ride `play` itself (a `log` field on the `play` intent, set by `View.play`'s caller).

## For the owner, in plain words

I checked the simplifications page line by line against the code it was read from. Its facts are right: every file and line it
points to says what it claims, and its sums hold. Four of its five ideas can be built as written. The fifth, keeping only one
server for the lossless pair, is not finished as a design: it would take away the web server's routes that the lab's
two-server set-up still needs to find the lossless frames, and it forgets the deployment check and five documents that use those
routes. I have queued a rewrite of that one idea, with two whole choices to pick from, and queued the builds for the per-frame
lab numbers and the certificate read. The page also says one old defect goes away that was in fact already fixed. Nothing here
needs your decision beyond the receipt's file and words, which is already on your list.
