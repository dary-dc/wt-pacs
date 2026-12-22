# Release

Last verified 2026-12-22 (the reviewed fixes gathered, §In flight); 2026-12-17 against `claude/release-v0` `b5c093c3f`; PR states by `gh api` 12-17 00:50 UTC; PR 509's merge
and the demo deploy's state 2026-12-18 18:10 UTC. Finished entries
go to git: to `71550b59b` by LINE-DOCS-RELEASE (`git show 71550b59b:docs/lines/release.md`), each a line of
`claude/work-ledger:docs/queue/LINE-DOCS-RELEASE/map.md`; since by LINE-DOCS-RELEASE-FIX-2 (its `map.md`). §V0 and PR 509's
body by RELEASE-SUMMARY (its status file on `claude/work-ledger`).

## Plan

Not written: it comes from the owner's design session (worker-usage.md N2). The release's order today is the pending
list of `claude/work-ledger:docs/lines/coordination.md` §Resume 2026-12-15 (the owner's decisions of 12-15).

## Goal

Get finished, reviewed work from the lines into `main`, keep `main` deployment-ready, and keep the branch and PR set
small enough that every open item has an owner and a next step.

**The owner's standing decisions:**

* 2026-10-03: push any branch but `main`; never force-push or rewrite pushed history.
* 2026-10-07: an independent product, fully MIT; author `dary-dc <crespoydelgado@gmail.com>`, no trailers.
* 2026-10-14: a work branch takes finished work only. 2026-10-17: every merge needs the owner's explicit word per PR.
* 2026-10-18: direction, not destination: designs show what decides each choice and stay switchable; test-only code
  stays out of product functions.
* 2026-10-28: wt-pacs's choices are the owner's; the PCS's are its team's, so the two may differ by design (XXH3
  here, BLAKE3 at the PCS).
* 2026-11-04, corrected 2026-11-11: nothing reaches `main` uncleaned. An experiment still in use stays on its line's
  unified branch, which reaches `main` only once clean; one no longer in use is removed with a commit and recovered
  from history if needed again (`git log --diff-filter=D -- <path>`), not from a kept branch or tag (the 11-04 text
  said an `archive/<name>` tag and an index line). `lab/` on `main` is the measurement harness only: product code
  never imports `lab/`, no lab code sits inside product modules, nothing from `lab/` enters the deploy image or the
  default build; `scripts/check_lab_absent.sh` enforces it in the gate. `lab/` off `main` entirely is a proposal
  (row LAB-OFF-MAIN, `docs/reviews/lab-off-main.md`: options A–E, E recommended first).
* 2026-11-09: nothing reaches `main` without review; the demo is built on `claude/core`.
* 2026-11-11: wt-pacs stays self-contained: line state lives in `docs/lines/`, the private notes keep only rules such
  as forbidden topics and strings. The work queue's rows run in parallel while the usage window is free.

## One view

### V0: what this branch carries over `main` (2026-12-17, at `b5c093c3f`)

`main` (`55f23d517`, PR 554) is an ancestor; none behind. 761 commits, 421 files (*derived*, `git diff --dirstat=files,cumulative`:
`lab/` 50 %, `docs/` 17 %, `client/` 16 %, `deploy/` 5 %). Every piece entered `--no-ff` at the commit a session
that did not write it reviewed with no blocker open: `docs/queue/<ROW>.md` on `claude/work-ledger`.

| when | pieces | reviews |
| --- | --- | --- |
| 12-07 | the 12-04 and 12-07 releases (PR 494): the phone's screen and list, full screen, the lossless slice after an outage, the pair's check, the warm list, the dialling link; the front door (origin check, session bound, no plain-HTTP page, HSTS, renewal, health probe, dependency audit); a frame failing its check never painted, a lost one wanted again, a decoder's group hold; `wt-pacs/1` only under `--raw-quic`; fsync around the pack's rename | RELEASE-V0-GATHER-REVIEW and each branch's |
| 12-09 to 12-12 | the lab host's tools and checks; the API page's typed configuration; ranked streams under `bbr` (PR 517, [`stream-shape.md`](../adr/stream-shape.md) §Adopted); the data usage presets; dev and prod images; a stop ends one stream (PR 527) | their reviews |
| 12-16 | the element shelved (PR 536); the presets named (547); telemetry (544); admission and a CPU limit (545, 549); `linux/arm64` images (555, 557); `deploy/deploy.sh <commit>` (556); the early dial's downloader fix (546); the demo's credit (542); `main` merged in and PR 509's checks fixed (554, 559, 560, 540, 553); the known limits (561) | their reviews |

* **The element, shelved** (the owner, 12-15): its code reverted (PR 536); under `?play=element-url` it still dialled
  a session it asked nothing of, so no comparison was fair ([`codecs.md`](codecs.md) §In flight).
* **Presets**: *on demand*, *nearby* (default), *wider*, *whole series* (PR 547, [`client.md`](client.md)).
* **Telemetry**: `?telemetry=1`, off by default, one link setting for the live panel and the report (PR 544).
* **Server limits**: 256 sessions, 16 an address, and `SERVER_CPUS` cores a container, default 2: guesses, unmeasured
  under load ([admission](../transport/evidence/admission.md) §2026-12-16; `deploy/README.md` §Container settings).
* **Known limits**: the painter's edge row and a partial last group not asked ahead ([client design](../client/design.md) §Known limits).

**Measured.** *Loopback or emulated, one cloud VM*: an unloaded open a tie with its parent, a crowded one +0.2 ms
([admission](../transport/evidence/admission.md)); the dialling link saves 0.97 round trips to frame 0
([open-dial-first](../client/evidence/open-dial-first.md)); the warm list about 3 round trips on a first visit, at 434 KB of `/client/` a list visit
([list-preload](../client/evidence/list-preload.md)); the fsync +82 ms median on 107 MB ([disk layout](../disk-layout/README.md)).
*GitHub-hosted runners to the lab host (about 50 Mbit/s, ceiling not measured)*: the ultrasound clip exact on all three
transports, 18 of 18; host networking against Docker's publish a tie (54 of 54 exact); the lossless slice 1.2 to 1.8 s
after the press, 9 of 9 (`HOST-FIRST-RUN-FIX.md`, `HOST-T7-PUBLISH.md`, `HOST-EXACT-4434.md`). The tip's code
(`a3ac5c27e`) there: WebTransport and the WebSocket through nginx, 0 of 4 failed, 64 of 64 frames exact, 2 cores
(`LAB-HOST-V0-CHECK.md`: one runner, one 16 MiB series). 180 server tests on GitHub's ARM64 runner (ARM-IMAGE-REVIEW).
*Not measured*: T1 to T6, T8 to T11 of the V0 inventory (a phone, real links, cellular, the host's ceiling), admission under
load. *Never run*: Firefox, WebKit.

**Open, and whose.** *The owner's*: who may open a study (ACCESS-OPTIONS) and the DNS-rebinding gap
([origin-rebinding](../transport/evidence/origin-rebinding.md)); the API page's decisions; telemetry's M2 ([`client.md`](client.md)
§Waits for the owner); PR 522; closing the PRs into `main` this branch carries. *Not queued*: reviewed, not gathered:
`claude/v0-test-gaps-client-2`, `paint-edge-row`, `snapped-quad`; an idle downloader after a failed connect from the list: fixed and
tested on `claude/list-connect-worker` (2026-12-22, draft PR 634, reviewed: no blocker); the same on the exact series, every failed
join stopping its downloader, on `claude/exact-connect-worker` (2026-12-22, draft PR 662 into PR 634's branch), its review owed; the present-tense 64 and 1024 corrected to 16 and 256 on `claude/on-demand-limits` (PR 567, merged 2026-12-18 at `ce9f2ad55`).

**Merged.** The owner's "merge #509" (2026-12-17): `main` had gained PR 566, so `main` was merged into this branch
(`91c73b8b4`; its gate, both images, the arm64 server tests and the manifest green), then `main` fast-forwarded to it
(a merge commit would have no images, `deploy.sh` pulls by commit). PR 509 merged 23:41 UTC; its body is RELEASE-SUMMARY's.

## In flight

* **Fixes from the owner's use of the demo** (`claude/work-ledger:docs/queue-release-fixes-2026-12-18.md` and
  `queue-deploy-2026-12-18.md`), each a draft PR into this branch, merged by its review (findings in its status file),
  all 2026-12-18. In `main` and on the demo: PRs 567, 568, 569, 571 (four minor findings open) and 572, each named at
  `git show 22729b828:docs/lines/release.md` §In flight. Next, for a later `main`: the memory window's share, PR 573,
  merged here 12-18 (a tie, a jump fixed); the fuller report (steps, who), PR 574, in review. The minor findings of the
  reports' reviews (the steps' cap tested, a step left for cine keeps no wait, the visit-report lab check current, a hide
  before the host's answer still sends): PR 580, merged here 2026-12-21 (at `bdf9ac275`, fast-forward).

* **The images' pushes** (2026-12-22): `image.yml` failed at its pushes on the registry's `unknown blob`, a refusal that
  passes on a later try (`deploy/README.md` §Dev and prod images); each push tried again, neither platform cancelling the
  other: draft PR 644, reviewed ready to merge at `5a67c7180` (2026-12-22), its README counts corrected after. Owed:
  its first run on this branch after the merge.

* **The reviewed fixes gathered** (2026-12-22): `claude/release-gather-fixes`, over this branch at `524e57ed0`, holds
  every PR of the 12-22 queue whose last review said ready to merge, each at its reviewed commit, PR 644 first: product
  changes 622, 650, 629, 652, 645, 643, 639, 636, 659, 649, 634, 662, 660, 640, 642, 666, 670, 638, 641, 647, 665, 635,
  668, 637; studies 615, 631, 651, 655, 656, 661, 626, 628, 625, 653, 630, and the documents and lab files of 603, 633
  and 657 without their code. Out, the owner's: the stop on a jump (632, 654, 664, and 658, 667 that hold it), 646's
  idle decoders, 669's C ABI decoder; not ready: 663; a plan whose run needs server levers: 648. The list, conflicts
  and why: `claude/work-ledger:docs/queue/GATHER-FIXES/list.md`. Draft PR into this branch; its blind review next.

* **The demo deploy** of `main` `52b4bf95c`: live since 2026-12-18 17:56 UTC, the checks from outside passed; a phone over
  cellular is owed, and the deploy agent is not installed.

* **SELinux's absent hunks**: B2's merge dropped every hunk of `5ce4f0876` (restored, PR 433); the same rule's other
  absent hunks (twelve commits, a line match) are listed in PR 433's body, unjudged.
* **The pair's contract T3**: the Rust ingest is the pair's writer (`ingest-optimal-quality` 1), so T3 against
  `ingest.py` may never run; whether T3 moves to the Rust writer is open (RELEASE-FIX-CI, 2026-12-01).
* ~~**One re-ask after a link drop**: PR 452's one re-ask withholds every wanted frame for the page's life after a drop
  longer than the re-dial budget (about 6–30 s, *derived*); whether one is enough: `docs/client/design.md` §Open.~~
  *Corrected 2026-12-22: fixed in the release on 2026-12-07; a frame lost with the connection is wanted again after a
  pause, never withheld (`client/view/controller.js` `refused`,
  [`a-frame-lost-in-an-outage.md`](../client/evidence/a-frame-lost-in-an-outage.md)).*

## PRs

| PR | what | state |
| --- | --- | --- |
| #509 | `claude/release-v0` into `main` | merged 2026-12-17 at `91c73b8b4`; `main` forwarded to `52b4bf95c` 12-18 |
| #647 | the web image on nginx's alpine-slim base (`claude/web-image-slim`): 20 MB less on a host's first pull | draft 2026-12-22, its blind review next |
| #623 | the 12-22 product changes gathered (`claude/release-gather-product`): #609 with #589, #604 with #592, #620, #621, #619, each at its reviewed commit | draft into this branch 2026-12-22, its blind review next, then the owner's word |
| #624 | the 12-22 lab tools and studies gathered (`claude/release-gather-studies`) over #623; #603 left out | draft, its blind review next |
| #473 | asks first, a stream a frame (`claude/release-asks-first`, its branch in the release) | draft into `claude/eval-release`; held by its rule |
| #420 | the VL criterion (`claude/vl-criterion`, outside the release; VL-READS' commits after its last review) | draft into `claude/unified` |
| #411, #412, #424 | the frame clock removed, `handoff/` removed, the lab workspace: their branches merged into the release by RELEASE-REMOVALS (2026-12-01) | still open, drafts into `claude/unified`; closing is the owner's |
| #351, #355, #363, #498, #499, #500, #501 | the demo's chain into `claude/core` (`core-next`, `demo-fixes-0`, `-1`; #367 in [`client.md`](client.md) §PRs); the 12-07 plain-HTTP deploy, endpoint origin, certificate renewal and endpoint admission into `claude/release-2026-12-07`; every branch in the release | still open, drafts; closing is the owner's |
| #404, #406, #409 | `claude/agents-docs`, `claude/delivery` (rigs), `claude/phone-run` (the device round, [`client.md`](client.md) §In flight): outside the release, skipped by UNIFIED-SYNC-1124 | still open, drafts into `claude/unified`; the owner's |
| #524, #507, #503, #497, #490, #482, #480, #257, #255 | the other open PRs into `main`: work the release does not carry | drafts; each the owner's |

## Owed runs

* The demo on a phone over cellular (§In flight).
* Before the release, from CACHE-BUILD-MINIMAL-REVIEW (2026-12-02): the cache of coded frames on the DBT volumes at
  CLEAN and LTE, the gain cells, Firefox, a phone. §V0's *Not measured* and *Never run* (Firefox, WebKit, nginx here).

## Waits for the owner

* The rows of §V0's *Open, and whose*, none a blocker.
* Closing the PRs PR-TRIAGE found carried (`claude/work-ledger:docs/queue/PR-TRIAGE-report.md`: 237 to close of 269,
  2026-11-16; many since closed) and the ones the release carries.
* Stripping "Generated by" lines from the PR bodies the inventory lists; trailers stay in history unless the owner
  approves a rewrite.
* The archive policy (`claude/work-ledger:docs/queue/ARCHIVE-POLICY-TRADEOFF.md`, `DISCARDED-RECORD*.md`).
* `lab/` off `main` entirely (LAB-OFF-MAIN, `docs/reviews/lab-off-main.md`: options A–E, E recommended first).

## Pointers

`CLAUDE.md`, `README.md`, `scripts/gate.sh`; [`../design/README.md`](../design/README.md) (the release's decisions);
[`../defaults.md`](../defaults.md); `docs/reviews/` (`eval-release.md`, `pr-450.md`, `merge-plan.md`, `clean-product.md`,
`lines-ready.md`, `pre-main.md`); `docs/merge-readiness.md`; the reviews of every gather:
`claude/work-ledger:docs/queue/<ROW>.md`.
