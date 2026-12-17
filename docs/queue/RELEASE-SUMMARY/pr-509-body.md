## Release V0

`claude/release-v0` into `main`, for the owner's review of the branch as a whole. **Not for merging by any session**: its one merge into `main` is the owner's word, "merge #509", as a **fast-forward** (`image.yml` builds images only on a push to `claude/release-v0` and a deploy pulls them by commit, so a merge commit on `main` would have none; `main` is an ancestor of the tip, 0 commits behind).

Made true of the tip `b5c093c3f` (2026-12-17) by RELEASE-SUMMARY; the branch's own summary is `docs/lines/release.md` §V0. Review files are `docs/queue/<ROW>.md` on `claude/work-ledger`.

### What it carries over `main`

761 commits, 421 files, +33 839 −5 556 (*derived*, `git diff origin/main..b5c093c3f`; by files `lab/` 50 %, `docs/` 17 %, `client/` 16 %, `deploy/` 5 %, `server/` 4.5 %). Every piece entered `--no-ff` at the commit a session that did not write it reviewed with no blocker open.

| when | what | reviews |
| --- | --- | --- |
| 12-07 (RELEASE-V0-GATHER) | the 12-04 and 12-07 releases (PR 494, holding 493): the phone's screen and list, full screen, the lossless slice after an outage, the pair's check, the warm list, the dialling link. The front door: origin check (PR 499), session bound (501), no plain-HTTP page and HSTS (498), certificate renewal (500), the health probe, the dependency audit (quinn-proto 0.11.19; serde_json 1.0.157 since). A frame failing its check never painted; a frame lost with the connection wanted again; a decoder's group hold. `wt-pacs/1` only under `--raw-quic`; fsync around the pack's rename; the decoder manifest preloaded; CI on `claude/release-*` | RELEASE-V0-GATHER-REVIEW and each branch's |
| 12-09 to 12-12 | the lab host's tools (runner, link profile, ceiling, net check, WebSocket behind nginx on 443); the API page (`docs/design/api-v0.md`) and its typed configuration; ranked streams under `bbr` with the downloader's decode fix (PR 517); the data usage presets on one order; dev and prod images; a stop on a media stream ends that stream only (PR 527) | their reviews |
| 12-16 and 17 | the element shelved (PR 536); the presets named (547); telemetry on the release (544); admission at a quarter and a CPU limit (545, 549); `linux/arm64` images, published only after the ARM64 server tests (555, 557); `deploy/deploy.sh <commit>` (556); a failed early dial ends its downloader (546); the demo's licence credit (542); `main` merged in and this PR's checks fixed (554, 559, 560, 540, 553); the known limits and the warm list's cellular cost (561) | their reviews |

Merged and reverted, so not carried: keep-what-arrives (PR 518, shelved 12-11) and the element (below).

### The element, shelved

The video element's playback was merged on 12-12 and reverted on 12-16 (PR 536, the owner's 12-15 decision): under `?play=element-url` it still booted the view worker and dialled a WebTransport session it asked nothing of, beside the MP4's HTTP/3 fetch, so no comparison with the other arms was fair by construction. The design as it was: `docs/design/us-element-play.md`. PR 526 (its bench) stays an open draft.

### Presets, telemetry, server limits

* **Data usage**, a setting in the bar, four presets in order of data used: *on demand* (the frame looked at), *nearby* (the default: the frames around the reader that fit in memory), *wider* (also ten seconds of the link further on, kept coded), *whole series* (every frame kept coded). `?preset=<name>` overrides the kept choice (`client/README.md` §Data usage).
* **Telemetry**: `?telemetry=1`, off by default, one link setting for the live panel and the report sent to the host; the report's schema 3 carries the preset (`docs/adr/telemetry-in-production.md` §8).
* **Admission**: 256 sessions in all, 16 from one address (an IPv6 one by its /64), refused before the handshake; **a CPU limit**: `SERVER_CPUS` cores a server container, default 2. All three are **guesses, not measured under load** (`docs/WIRE.md` §How many sessions a server admits; `deploy/README.md` §Container settings).

### Known limits (documented, not fixed; `docs/client/design.md` §Known limits)

* **The painter's edge row**: when the picture's edge falls exactly on a pixel row's centre, the graphics chip decides, and the chips tried added a row or dropped one (*measured* on SwiftShader and two GPUs). The fix is PRs 506 and 508, not merged.
* **A partial last group not asked ahead**: under *nearby*, *wider* and *whole series*, in a narrow case of series length, group size and memory window, the last partial group's frames are fetched only when the reader comes near (*derived* from the code; no fixture reaches it).
* The warm list preloads 434 KB of `/client/` a list visit, about 35 ms at a phone's median cellular rate and 0.19 s at its p10 (*derived*, `docs/client/evidence/list-preload.md`); kept.

### Measured, and not

* *Loopback or emulated, one cloud VM*: an unloaded open a tie with its parent, a crowded one +0.2 ms (admission); the dialling link saves 0.97 round trips to frame 0; the warm list about 3 round trips on a first visit; the fsync +82 ms median on 107 MB.
* *GitHub-hosted runners to the lab host, its ceiling not measured*: the ultrasound clip exact on all three transports, 18 of 18 openings; host networking against Docker's publish a tie, 54 of 54 exact; the lossless slice 1.2 to 1.8 s after the press, 9 of 9, a corrupted fingerprint refused 9 of 9.
* *This code on the lab host* (LAB-HOST-V0-CHECK, at `a3ac5c27e`, which differs from the tip in docs only): `health.sh` green; WebTransport and the WebSocket through nginx, 2 rounds interleaved, 0 of 4 opens failed, 64 of 64 frames exact and drawn each; the server held to 2 cores; the admission defaults in force by its arguments (*derived*, not dialled).
* *CI on `b5c093c3f`* (push and this PR's merge preview): gate, deploy, both images, the manifest and the ARM64 server tests green (180 tests on aarch64 at ARM-IMAGE-REVIEW).
* *Not measured*: a phone, real or cellular links (T1 to T6, T8 to T11 of the V0 inventory), the host's ceiling, admission or the CPU limit under load. *Never run*: Firefox, WebKit.
* *Fixtures and their limits*: the gate's small grey 16-bit HTJ2K series; the cloud runs' three DBT volumes of one dataset; the lab host's 16 MiB ultrasound clip; 4-core cloud containers without a GPU, headless Chromium on SwiftShader, software decode; one small lab host and one runner's path a run; nothing timed beyond each check's own fields.

### Open, and whose

* **The owner's**: "merge #509"; who may open a study (ACCESS-OPTIONS) and with it the DNS-rebinding gap; the API page's decisions; whether a kept *Don't send* wins over `?telemetry=1` (TELEMETRY-V0-3's M2); PR 522 (the TCP idle setting); closing the open drafts whose branches this branch carries, and the other drafts into `main` (`docs/lines/release.md` §PRs).
* **Not queued**: reviewed, not gathered: `claude/v0-test-gaps-client-2`, `claude/paint-edge-row` and `claude/snapped-quad`; an idle downloader worker after a failed dial from the list (V0-TEST-GAPS-CLIENT-2-REVIEW m2); the old bounds 64 and 1024 still quoted in `deploy/README.md` (two lines) and `docs/transport/design.md:126` (WIRE.md and the code say 256 and 16).

### For the owner

This branch is V0 as it stands: the 12-07 release and its front door, the four data usage presets in place of the shelved element, telemetry you switch on by link, session and CPU limits, ARM64 images and a one-command deploy, and the two known limits written down. It is running on the lab host and opened exact from outside on both transports. Nothing open blocks the merge; the word is yours: "merge #509", as a fast-forward.
