# Release

Last verified 2026-12-16 against `claude/release-v0` `e77ad7165`; PR states by `gh api` 12-16 03:05 UTC. Finished entries
go to git: to `71550b59b` by LINE-DOCS-RELEASE (`git show 71550b59b:docs/lines/release.md`), each a line of
`claude/work-ledger:docs/queue/LINE-DOCS-RELEASE/map.md`; since by LINE-DOCS-RELEASE-FIX-2 (its `map.md`). §V0 is as
of 12-09 but for its 12-11 and 12-16 lines; its refresh and PR 509's body are the pending list's item 9
(`claude/work-ledger:docs/lines/coordination.md` §Resume 2026-12-15).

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

### V0: what this branch carries over `main` (2026-12-09, at `4c07d34da`)

`main` (`55f23d517`, 12-16, PR 554) is an ancestor; none behind. Every piece entered `--no-ff` at the commit a session that
did not write it reviewed with no blocker open; each gather was then re-read blind. Reviews are `docs/queue/<ROW>.md` on `claude/work-ledger`.

| piece | what it does | review | gate |
| --- | --- | --- | --- |
| the 12-04 and 12-07 releases (PR 493 in PR 494, base `972b5fe3b`) | the phone's screen and list, full screen, the lossless slice that comes back after an outage, the pair's check off the first picture, frame copy, the warm list and the dialling link | RELEASE-1204-REVIEW; RELEASE-1207-REVIEW, its blocker fixed, RELEASE-1207-FIX-REVIEW | whole, at each release |
| the front door: origin check, session bound, no plain-HTTP page and HSTS, certificate renewal, health probe, dependency audit (quinn-proto 0.11.19, serde_json 1.0.157) | only the dialled host's pages connect; at most 256 sessions, 16 an address (1024 and 64 until 2026-12-16); renewal without a manual restart | each branch's -FIX-REVIEW; DEP-SERDE-JSON-REVIEW | whole, at `1e041ffce` and `60dc748e1` |
| a frame failing its check never painted; a frame lost with the connection wanted again; a decoder's group hold | what a reader sees stays exact through failures | EXACT-FAILED-BLOCKED-, OUTAGE-WITHHELD-FIX-, GROUP-HOLD-LOSS-REVIEW | whole, `1e041ffce` |
| `wt-pacs/1` only under `--raw-quic`; fsync around the pack's rename; the manifest preloaded; gate flakes; CI on `claude/release-*` | smaller default server, a pack that survives a power cut (*theory*) | their reviews | whole, `1e041ffce` |
| the lab host's runner, the net check from GitHub-hosted machines, the WebSocket behind nginx on TCP 443 | measurement from outside; the fallback on the usual port | LAB-HOST-*, NET-CHECK-BUILD-, WS-NGINX-443-REVIEW | whole, `4c45b8e42` |
| renewal that never half-finishes, README run steps, four tests, the scrub's dashed addresses, the host's firewall chains, two front-door notes | | their six reviews | whole, `4c07d34da`; CI green |
| documents: the client's made true, `transport.md`, the API page (`docs/design/api-v0.md`) | | their reviews | link check |
| 12-16: `linux/arm64` images; `deploy/deploy.sh <commit>`; the demo's credit | each host's platform, after its tests; one command a deploy (stubs only); CC BY 4.0, [credited](../studies.md) | their reviews | CI; PRs 555, 556, 557, 542 |

**Measured, and where.** *Loopback or emulated, one cloud VM*: an unloaded open is a tie with its parent, a crowded one +0.2 ms
([admission](../transport/evidence/admission.md)); the dialling link saves 0.97 round trips to frame 0
([open-dial-first](../client/evidence/open-dial-first.md)); the warm list about 3 on a first visit, at 434 KB of `/client/` a list
visit ([list-preload](../client/evidence/list-preload.md)); the fsync +82 ms median on 107 MB ([disk layout](../disk-layout/README.md)).
*Over the internet, GitHub-hosted runners to the lab host, whose ceiling is not measured yet*: the ultrasound clip exact on all three
transports, 18 of 18 openings, 3 to 4 s whole; host networking against Docker's publish a tie (2.77 s, 54 of 54 exact); the lossless
slice on UDP 4434 1.2 to 1.8 s after the press, 9 of 9, and a corrupted fingerprint refused 9 of 9 (`claude/work-ledger:docs/queue/HOST-FIRST-RUN-FIX.md`,
`HOST-T7-PUBLISH.md`, `HOST-EXACT-4434.md`; one ~50 Mbit/s host, runners in regions GitHub picks).
Not measured: T1 to T6, T8, T9, T11 of the V0 inventory (a phone, real links, the host's ceiling). Never run: Firefox, WebKit, nginx here.

**Open, and whose.** *The owner's*: the word below; who may open a study (ACCESS-OPTIONS), and with it the DNS-rebinding gap
([origin-rebinding](../transport/evidence/origin-rebinding.md)); the API page's six decisions and the three deletions; the warm list's
data on cellular (T10); closing the PRs into `main` this branch carries; one clause about the host's image in `docs/design/lab-host.md` §9.
*Rows*: TELEMETRY-ONE-STEP-REBASE running, then its review; reviewed and waiting for a gather (none queued): `claude/v0-test-gaps-client-2`,
the host checks' branches (`host-first-run-fix`, `host-t7-publish`, `host-exact-4434`), `paint-edge-row` and `snapped-quad` (two link-check
failures first); a failed dial from the list keeps an idle downloader worker (V0-TEST-GAPS-CLIENT-2-REVIEW m2; the early dial's closed, PR 546); the host rows of 12-09 to 12-11.

**Ranked streams under `bbr`, 2026-12-11 (RANKED-ADOPT, `claude/ranked-adopt`; merged `--no-ff` at `6bb646a06` by RANKED-ADOPT-REVIEW, PR 517).** Every frame on its own
stream, asks ranked first, `bbr` the default, the downloader's decode fix: against this branch on the relay's five forms
it costs in none of 30 readings, helps in 18, and 0 of 300 visits failed ([`../adr/stream-shape.md`](../adr/stream-shape.md) §Adopted).
Not re-measured under `bbr`: the blink `cubic-restart` was chosen for, the clean and jitter cells where `bbr` cost 2-13 %.

**Data usage presets, no element (the owner, 2026-12-15).** Four presets: on demand, nearby (default), wider, whole series
(PR 547, [`client.md`](client.md)); the element shelved (PR 536, [`codecs.md`](codecs.md) §In flight).

**Admission and a CPU limit, 2026-12-16 (PRs 545, 549).** 256 sessions, 16 an address; `SERVER_CPUS` cores a server
container, default 2, a guess (`deploy/README.md` §Container settings). Unmeasured under load. CI's viewer check admits
64 an address ([admission](../transport/evidence/admission.md) §2026-12-16).

**The word.** "merge #509": PR 509 (draft, `claude/release-v0` into `main`) merged as a merge commit by the owner. Its body lists the first
gather only; this section holds the rest. Whether the rows above enter first is the owner's choice: none is a blocker.

## In flight

* **The start guard's test in CI** (MAIN-MERGE-FIX, 2026-12-16): `scripts/requirements.txt` pins PyYAML with its hashes,
  and `gate.yml` installs it, so the push gate runs `scripts/start-worker_guard_test.py` and no longer skips it; draft PR 559
  into this branch, waiting on MAIN-MERGE-FIX-REVIEW, which reads the step on the release branch's push CI.
* **The telemetry in one step**: `claude/telemetry-one-step-v0-2` (TELEMETRY-ONE-STEP-REBASE, 2026-12-09, outside the
  release) to be rebased, reviewed and merged (the pending list's item 4).
* **SELinux's absent hunks**: B2's merge dropped every hunk of `5ce4f0876` (restored, PR 433); the same rule's other
  absent hunks (twelve commits, a line match) are listed in PR 433's body, unjudged.
* **The pair's contract T3**: the Rust ingest is the pair's writer (`ingest-optimal-quality` 1), so T3 against
  `ingest.py` may never run; whether T3 moves to the Rust writer is open (RELEASE-FIX-CI, 2026-12-01).
* **One re-ask after a link drop**: PR 452's one re-ask withholds every wanted frame for the page's life after a drop
  longer than the re-dial budget (about 6–30 s, *derived*); whether one is enough: `docs/client/design.md` §Open.

## PRs

| PR | what | state |
| --- | --- | --- |
| #509 | `claude/release-v0` into `main` | draft; "merge #509" is the owner's word, after the lab-host check |
| #473 | asks first, a stream a frame (`claude/release-asks-first`, its branch in the release) | draft into `claude/eval-release`; held by its rule |
| #420 | the VL criterion (`claude/vl-criterion`, outside the release; VL-READS' commits after its last review) | draft into `claude/unified` |
| #411, #412, #424 | the frame clock removed, `handoff/` removed, the lab workspace: their branches merged into the release by RELEASE-REMOVALS (2026-12-01) | still open, drafts into `claude/unified`; closing is the owner's |
| #351, #355, #363, #498, #499, #500, #501 | the demo's chain into `claude/core` (`core-next`, `demo-fixes-0`, `-1`; #367 in [`client.md`](client.md) §PRs); the 12-07 plain-HTTP deploy, endpoint origin, certificate renewal and endpoint admission into `claude/release-2026-12-07`; every branch in the release | still open, drafts; closing is the owner's |
| #404, #406, #409 | `claude/agents-docs`, `claude/delivery` (rigs), `claude/phone-run` (the device round, [`client.md`](client.md) §In flight): outside the release, skipped by UNIFIED-SYNC-1124 | still open, drafts into `claude/unified`; the owner's |
| #524, #507, #503, #497, #490, #482, #480, #257, #255 | the other open PRs into `main`: work the release does not carry | drafts; each the owner's |

## Owed runs

* The lab-host check of `claude/release-v0`, then the demo deploy from `main` (the pending list's item 10).
* Before the release, from CACHE-BUILD-MINIMAL-REVIEW (2026-12-02): the cache of coded frames on the DBT volumes at
  CLEAN and LTE, the gain cells, Firefox, a phone. §V0's *Not measured* and *Never run* (Firefox, WebKit, nginx here).

## Waits for the owner

* "merge #509"; the rows of §V0's *Open, and whose* and the pending list first, none a blocker.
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
