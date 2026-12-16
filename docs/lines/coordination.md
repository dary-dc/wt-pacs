# Coordination

Last verified 2026-12-11 03:45 UTC (§Queue files, §Resume 2026-12-11); 2026-12-09 02:45 UTC (§The week toward V0). The sections from §Goal down are older
(2026-11-09 to 11-15) and kept for their decisions; §Resume and §How the coordinator works supersede them.

## Queue files

The workers read these in order, each until its closing time, and take the first due row:

1. `docs/queue-2026-11-30.md`, closes 2026-12-09 23:59 UTC (Amendments 1 to 24; the last is the newest word).
2. `docs/queue-2026-12-05.md`, closes 2026-12-09 23:59 UTC; its rows are due from 2026-12-05 00:00, after Amendment 21's and before Amendment 5's.
3. `docs/queue-2026-12-09.md`, closes 2026-12-13 23:59 UTC (extended 12-11 03:45 for the night's rows): transport on the lab host to Friday, one measuring row on the host at a time (its §The host is one at a time).
4. `docs/queue-client-2026-12-09.md`, closes 2026-12-13 23:59 UTC (extended 12-11 03:45): the client's two APIs from the owner's reading (goal 2); nothing on the lab host.
5. `docs/queue-usage-2026-12-16.md`, closes 2026-12-21 23:59 UTC: worker usage (`docs/design/worker-usage.md` §10 on `claude/worker-usage`), the owner's order; nothing on the lab host. START-WORKER done 12-16: draft PR 532, live checks wait on the owner (`docs/worker-start.md` §Owner on `claude/start-worker`).
   WEEK-REPORT-FIX-REVIEW done 12-16: B1 closed, nothing else changed; claude/week-report fast-forwarded to 32703a4ab (PR 529). LEDGER-CMDS-REVIEW done 12-16: PR 531's commands right, two fixes first (`take` claims a blocked row; no test of two finishes at once): `docs/queue/LEDGER-CMDS-REVIEW/findings.md`. START-WORKER-REVIEW done 12-16: no blocker; F1 (fired rows listed up to 30 min before not-before) in its status file. HOST-CMD-REVIEW done 12-16: PR 535 no blocker; M1 (an empty heartbeat line is taken at once) and two missing tests: `docs/queue/HOST-CMD-REVIEW/findings.md`. START-WORKER-FIX done 12-16: F1 and F2 closed on `claude/start-worker` 3132c5743 (PR 532), each tested and mutated; its review START-WORKER-FIX-REVIEW is next. START-WORKER-FIX-REVIEW done 12-16: F1 and F2 closed, nothing else changed, no blocker; m1 to m3 (two test gaps, one theory) in its status file.
6. `docs/queue-release-2026-12-16.md`, closes 2026-12-21 23:59 UTC: the V0 release's remaining rows (the owner, 12-16 03:10), builds side by side, merges into `claude/release-v0` one at a time; only LAB-HOST-V0-CHECK holds the lab host.

A new queue file is added here, not to the workers' prompts.

**Leaner workers, since 2026-12-12 (the owner: cut waste, never checks).** `due.py` lists only rows a worker can take
(start within 30 min, named prerequisites done, not running; `--all` lists every row not done). Workers D and E read a queue
file down to its Rows heading plus their own row and brief, wait on a long job at most every 30 minutes, end without watching
a PR they open, and carry no Claude Docs connector. Reviews, fix loops and models are unchanged.

**Workers start on events, since 2026-12-10 (the owner's word).** Worker D fires on a push to `claude/work-ledger` that
changes a `docs/queue-*.md` file (rows added, a fix loop's rows included) or `docs/queue/DONE.log` (a row finished: the
next one may be due), and as a fallback at 04:15; worker E only at 16:35, as a second fallback; B and C are off; the
coordination check runs once a day, at 21:50. A row whose not-before is in the future waits for a fallback or the coordinator's
`RemoteTrigger run`. Each firing runs `docs/queue/due.py` first (`docs/queue-2026-11-24.md` step 0).

**The pause ended at the 2026-12-08 04:00 UTC reset**, but no worker fired after it: the routines had been disabled together
at 12-07 18:40:59 UTC (all eight workers and the coordination check; the line written here then, "the routines stay
enabled", was wrong), and nothing enabled them again. Found 12-08 13:30. Since 12-08 14:20 UTC, **four workers run**
(D at :15, B at :25, E at :35, C at :45) and the coordination check: each idle firing re-reads the queue files, so four are
enough for what is left. The order until 12-09 23:59 is Amendment 27 of `docs/queue-2026-11-30.md`. The second account's
*wt-pacs transport worker* finished Amendment 26's rows (LAB-HOST-BUILD-REVIEW, 12-08 03:20) and is off.

## The week toward V0 (2026-12-07, read this first)

The owner's goals (Amendment 22, refined by 23 to 25). They carry no dates. The dates in rows are scheduling only, and the weekly
usage reset (Tuesday 04:00 UTC) is the account's, not the project's.

**How the work lands.** Everything ready goes into one branch, `claude/release-v0`, and is iterated there. The owner reviews that
branch, not each PR, and its one merge into `main` is the stable V0 (Amendment 25). Gather rows merge reviewed branches into it.

| goal | what follows from it | state |
| --- | --- | --- |
| 1. A stable release optimized for transport, plus what is pending and important elsewhere | the front door (origin check, session cap, certificate renewal, health probe, dependency audit); the exact frame never painted when its check fails (PR 495); the transport items T1 to T11 of `docs/queue/V0-INVENTORY.md` | built and reviewed, entering `claude/release-v0` through RELEASE-V0-GATHER; T1, T6, T7, T8 and T11 need a host and real links; the UDP 443 move is under review (UDP-PORT-REACH-REVIEW) |
| 1, the host | what the product needs from a host, whether the existing small cloud VM is enough, and the paid options | the owner's small cloud VM (about 50 Mbit/s) used now, its details kept out of the repository; cloud sessions use it through a pull runner (LAB-HOST-DESIGN, then -BUILD); the clients are the owner's phone and GitHub-hosted machines (NET-CLIENT-ACTIONS); a faster host is rented by the hour only while a question needs more than 50 Mbit/s (chosen 12-07, kept out of the repository); the design's review found two blockers (the host's token, a provider leak): its fix, then the build, run on the second account (Amendment 26), with the GitHub-hosted check's workflow (NET-CHECK-BUILD) and the WebSocket behind nginx on TCP 443 (WS-NGINX-443) |
| 2. The owner understands the downloader and view APIs, and simplifies | `claude/api-v0:docs/design/api-v0.md` (six decisions); the deletions `claude/delete-fill-cancel` and `claude/delete-lab-hooks` | the owner read the client's code on `claude/release-v0` with the page (12-09 session): decisions (1) and (4) taken, (3) a probe, (2), (5), (6) need nothing; the rows are `docs/queue-client-2026-12-09.md`, gathered by API-V0-GATHER |
| 3. AV1 for ultrasound, element playback | steered here since 2026-12-11 (the owner: "we steer it"; before, worked with other sessions) | the build chain IMAGES-DEV-PROD-BUILD, ELEMENT-LAYOUT-BUILD, US-MP4-H3-BUILD into `claude/release-v0`, then the bench against the worker decoders (`docs/queue-client-2026-12-09.md`) |

**The phone round**: one run card, `docs/phone-rows/run-card-2026-12.md`, reviewed. It is the owner's to run. It leaves out
migration and survival (they need a host and a SIM), and protocol B, the decoded store and the window's sliding arm (not built); the owner, 12-07: the round carries every cell it needs, so the goal-3 session queued their builds and the card's completion (`docs/queue-2026-12-05.md` §The phone round's missing cells, due by 12-09 23:00).

**Open for the owner**: ACCESS-OPTIONS (who may open a study); the host; the API page's D2 probe and the single-series probe once run; closing the PRs into `main`
that the release branch carries. The older owner questions stand as §Resume 2026-12-07, 02:40 UTC lists them.

**After the goals (the weekend of 12-12, the owner 12-08)**: secure the workflow (the lab host's write key on wt-pacs, rulesets,
who may push what); and make the queue lighter to read: every firing re-reads `CLAUDE.md`, this file, a 5 472-line queue file
and the procedure before it knows whether anything is due. The proposal is `docs/design/queue-lean.md` (QUEUE-LEAN, 12-08: a due-rows script run first, its replay listing all 265 claims since 12-06; its review QUEUE-LEAN-REVIEW, 12-09: counts and recall reproduced, two blockers in the script's stall path; QUEUE-LEAN-FIX, 12-09 01:02: both closed and a third crash of the same kind fixed (the 12-09 file has no `## Briefs`), the script fails open on status files, replay 265 of 265 and 4 of 4 stall resumes; QUEUE-LEAN-FIX-REVIEW, 12-09 02:21: both closed and reproduced, one new blocker of the same kind (a queue file listed in another spelling is skipped silently), QUEUE-LEAN-FIX-2, 12-09 02:47: closed (a numbered line naming a queue file without a readable closing time is `check`, exit 1); it was live: the script had left out the client queue file's 21 rows since 02:35; replay 285 of 285, 4 of 4; QUEUE-LEAN-FIX-2-REVIEW, 12-09 03:25: B3 closed and reproduced, replay 285 of 285, 4 of 4; one new blocker, B4, opened by the fix (a queue file listed as a bullet or indented is skipped silently), its four-line fix sketched and tested; the last round, so QUEUE-LEAN is `blocked` for the owner). *12-10*: QUEUE-LEAN-FIX-3 (the owner's word to proceed) closed B4 by reading §Queue files' list items, installed `docs/queue/due.py`; QUEUE-LEAN-FIX-3-REVIEW: closed and reproduced, replay 353 of 353 and 5 of 5 equal, no blocker, one minor (a file named without `docs/` still skipped; a one-line hardening in its directory).

**Not from the goals**, kept at low priority: QG-MODALITY-MEASURE (Amendment 10), SNAPPED-QUAD (a painter follow-up).

## Resume 2026-12-16, 03:15 UTC (worker usage)

**For worker-usage work, start at `docs/queue/usage/max-session.md` on `claude/worker-usage`, §Pending.** What
changed tonight:
* Worker D is on again (off since 12-12), with its push trigger, so rows chain overnight. At the owner's word, the 14
  adoption rows of `docs/queue-usage-2026-12-16.md` are queued: fixes, the remaining line docs, the size check and the
  worker prompt.
* Merged at the owner's word: PRs 528, 534 and 532 into `main` (532 inert until `docs/worker-start.md` §Owner); 529
  into `claude/worker-usage`; 530 and 533 into `claude/release-v0`.
* The owner (12-16): starting rows is not the coordinator's job; the push trigger does it.
* The new worker prompt is applied by the next session after its review, not overnight.

## Resume 2026-12-15

**Start here.** The release's private half (the demo host, the next port) is in the owner's private notes; the local
handoff names them. Nothing starts without the owner's explicit go: no agents, runs or queue rows; rows only once the
owner says the new queue setup (`docs/design/plans-and-starts.md`) is tested, in its format.

**Decided by the owner (12-15).** The video element is shelved from the release (PR 536, draft, `claude/element-shelve` into
`claude/release-v0`, three commits, blind review owed). The release ships the four data usage presets, named **on demand /
nearby / wider / whole series** (nearby, was window, the default; wider, was read-ahead; no aliases). Dev and prod
images kept; CODE-FRESH (PR 502) dropped; DK-SIMPLIFY's narrow case and PR 508's edge row documented as known limits only;
telemetry in the release; admission at a quarter (256 sessions, 16 per address) and a CPU limit on the container; the
native client stays off; the warm list kept, its cellular cost documented. Gates: only release branches and `main`
matter; CI runs the full gate on a push to `claude/release-*` and on PRs into `main`, so a PR into the release branch is
checked at its merge. Order at the end: a lab-host check of `claude/release-v0`, then "merge #509", then the demo
deploys from `main` only.

**Done (12-15).** PR 536 opened; PRs 504, 494, 493, 492, 491 and 486 closed, each head an ancestor of
`claude/release-v0` (branches kept); the other 13 open PRs into `main` carry work the release does not.

**Pending for the release, in order:** (1) PR 536's blind review and merge; (2) merge `claude/view-dk-design` and
`claude/read-ahead-o1` (reviewed; conflict in `docs/lines/client.md` only); (3) the preset names in code, labels, lab
scripts and the glossary; (4) `claude/telemetry-one-step-v0-2` rebased, reviewed, merged; (5) admission at a quarter
(`server/src/transport/admission.rs`) and a CPU limit in `deploy/compose.yml`; (6) the idle-worker fix
(V0-TEST-GAPS-CLIENT-2-REVIEW m2, the owner may drop it); (7) licence and credit per demo series with idc-index, public
series only; (8) docs: known limits, the warm list's cellular cost, the demo by link; (9) `docs/lines/release.md` §V0
and PR 509's body refreshed, the element's revert recorded; (10) the lab-host check, "merge #509", the demo deploy.

**After the release:** access per series (ACCESS-OPTIONS option C, theory first); the native client built out of the
server; the API page's decisions; the second round of `docs/surveys/http3-layer.md` and `us-playback.md`; the remaining
TERMS-DK renames.

## Resume 2026-12-14

**Usage, second step (the owner, 12-14)**: the proposal `docs/design/plans-and-starts.md`, for the owner's review. This
week: plans first (the owner's design session per line, a five-item §Plan, rows queued only for an open line; the first
line ultrasound playback) and worker sessions started by GitHub Actions only when a row is ready (two workflows, the token
in an environment only `main` may use, at most 2 running at once). Next week, interleaved: the builder's self-check, only
the next step queued, a background wait for lab-host jobs. Names: D becomes **queue worker (Opus)**, each run a **worker
session**; E to be paused. Nothing changed until the owner's word. §Resume 2026-12-12's start-here steps still hold.

## Resume 2026-12-12, 15:10 UTC

**Start here, in few calls**: `python3 -I docs/queue/due.py` (takeable rows; `--all` for every row not done), `tail docs/queue/DONE.log`,
the `For the owner` paragraph of each row done since this note. Read one short worker run (`RemoteTrigger list_runs`, then one
`get_run_log` page) to confirm the 12-12 prompt is followed: no whole queue file read, waits of 30 min, no wake-up after the end.
Never `RemoteTrigger list` (a 185 KB echo); `get` one trigger by id (D `trig_01CpA9SUS9qTvrEeUHL845RT`, E `trig_01R63jZZatN64Lxyqb75JRi2`).

**Usage (the owner, 12-12: limited; cut waste, never checks)**: done this session, §Queue files *Leaner workers*. Reviews, fix
loops and models unchanged. A sample of three runs found startup reads and 10-minute waits (about a quarter of a host row's
turns) as the large wastes; both fixed. The owner starts a new session per topic (no `/clear`), so this note stays short.

**Since 12-11 03:45** (status files hold numbers and limits): ranked streams with BBR in the release (RANKED-ADOPT); on the phone's
LTE a tie on time and about twice the bytes sent on long transfers, over half dropped (PHONE-ROUND-SITTING-RANKED-REVIEW); a carrier
may bill them (CARRIER-COUNT). BBR's waste: a proper rate sample stops floods, ~0.1 s on the first picture (BBR-RATE-SAMPLE, fix);
the random-loss Cubic thrifty on random loss, not behind a policer (BBR-CUBIC-RANDOM, BBR-HOST-THREE and fix). Behind a 10 Mbit/s
policer our WebTransport 8-20 times slower than HTTP/2 and HTTP/3 (H2-ARM-EXT). SMALL-XFER-CAUSE closed: the transfer gap is gone on
the release; a 30-60 ms single-frame lead waits on BBR-START. TCP idle restart: not decided by its rule (PR 522).

**Running or queued (12-12)**: BBR-START, POLICER-CAUSE (relay only), SLOW-LOAD-CAUSE, EXACT-BEHIND-FILL, each with its review;
ELEMENT-LAYOUT-BUILD-REVIEW (opens the draft PR first), then US-MP4-H3-BUILD and US-ELEMENT-BENCH.
**The owner's call, 12-12 18:58**: EXACT-BEHIND-FILL's R takes the client's route, a wire change (a stream stop ends that
stream only; a session ends by its close or the control stream's end); queued EXACT-BEHIND-FILL-FIX-3, its review, then
STREAM-STOP-BUILD and its review (`docs/queue/EXACT-BEHIND-FILL-FIX-2-REVIEW.md` §The owner's call).

**Open for the owner**: TCP-IDLE-ADOPT's setting (PR 522; recommended adopt, cheap to undo, risk unmeasured); TERMS-DK's names;
DK-ONE-KIND's wire change (after its measurement); `claude/keep-arrivals-build` (merged; deletion refused to this session's
tools); HOST-2-DESIGN's rental and setup; from 12-11: API-V0-CANDIDATES B2, the D2 lab door, the single-series probe,
ACCESS-OPTIONS, PR 509. Optional for the owner: disable unused skill plugins in this project (`/plugin`, ~7k tokens a call).

## Resume 2026-12-11, 03:45 UTC

**The session of 12-10 12:00 to 12-11 03:45** (the owner, a learning exchange; decisions binding, each recorded where it lives):

* **Ultrasound direction** (the owner's word after an outside talk, kept out of the repository's prose): element playback and
  HTTP/3 delivery are explored as candidates; the worker-decoder path stays as the baseline to bench against; no product carries
  both. **Where candidates live**, **checks by intervention**, **the WASM client stays in prod**, **everything lands in
  `claude/release-v0`**: §How the coordinator works.
* **Workers start on events** (§Queue files): verified from local and cloud pushes; B and C off. Lesson: a row pushed before its
  own not-before is not taken until the next event or fallback; date rows due at the push.
* **Modes become D and K** (VIEW-DK-DESIGN, reviewed): presets *on demand*, *window* (today's default, stays the default),
  *read-ahead* (today's `?window=v0`), *whole series*; a *Data usage* setting on the page; no low-data preset (on demand covers
  it). Amended 12-11: **one order only**, not today's behaviour kept exact (VIEW-DK-BUILD's brief).
* **Transport, measured 12-10** (each row's status file has its limits): HTTP/3 from stock nginx never worse than ours, faster on
  small transfers (H3-HOST-RUN, its cause still open); the TCP fallbacks no slower on fills, slower after idle (TCP-WAYS-RUN,
  `tcp_slow_start_after_idle` the theory, unchecked); ranked streams' deep-queue cost is frames written ahead (RANKED-DEEP-CAUSE);
  ranked streams with BBR never lost to the release on five relay forms (RANKED-LEVERS) **but three rows saw a frame of a coded
  group fail to decode** with them (DECODE-FAIL-RANKED, running); short outages recover in ~2.5 s, long ones unknown
  (HOST-OUTAGE-LONG queued); a jump throws away arrivals after the asked frame (KEEP-WHAT-ARRIVES).
* **The cellular phone sitting ran** (PHONE-ROUND-SITTING-CELLULAR, local session `phn-rl-lnk`, data only), done 03:32.
* **The egress helper is installed** on the lab host from `claude/egress-replace` `2641933f7` (`add` became `replace`; reviewed,
  merged). PROFILES-OF-INTEREST's new profiles are reviewed but **not installed** (below).

**Running at 03:45**: DECODE-FAIL-RANKED, VIEW-DK-BUILD, H3-ASK-FILL-RERUN (holds the host). **Next, chained by DONE.log**: their
reviews; KEEP-ARRIVALS-BUILD (measures first, may stop at today's behaviour); HOST-OUTAGE-LONG; RANKED-ADOPT after the decode
fix; READ-AHEAD-O1 after it and VIEW-DK; H2-ARM-RUN after RANKED-ADOPT and the profiles' install.

**For the next local session (needs SSH to the lab host, sudo allowed there; values in the private notes)**, when no row holds
`docs/queue/HOST-LOCK.md`: (1) install the helper from PROFILES-OF-INTEREST's reviewed commit (its status file, then
PROFILES-OF-INTEREST-FIX's) as `docs/design/lab-host.md` §10 says, smoke each new profile, note it in HOST-LOCK.md; (2) the
idle check by intervention for TCP-WAYS-RUN: `sysctl net.ipv4.tcp_slow_start_after_idle=0` for one run of its C2a and C2a5
cells, then back to 1, as a row with its rule first.

**Open for the owner**: API-V0-CANDIDATES B2 (accept with one line naming the `first`/`decodeFirst` clash, recommended, or one
more round); the D2 lab door (V1 or V2, V2 recommended); the single-series probe (adopt after its list-page port fix,
recommended); ACCESS-OPTIONS (signed, expiring links; with the workflow's securing after the week's goals); PR 509 when the
release is called done.

## Resume 2026-12-09, 18:00 UTC

**Done since 15:25**: VIEWER-FLOW and its review: viewer.js in data-flow order, merged into `claude/release-v0` (`a8156e2ae`;
the order trace equal on seven link forms; timed run owed, its command in `docs/client/evidence/opening-order.md` §3).
ELEMENT-SCROLL-SEARCH: no engine scrolls a `<video>` backwards without a seek per step; forward, a short play then a pause
decodes each frame once (theory); group size 1 is the cheapest lever, its bytes unmeasured. Next due: API-V0-D3-LEVERS, then
API-V0-GATHER.

**Measured today on the phone, locally (S23, Chrome 158, the product pages of `claude/us-element-play` `0110af423`,
`uscine_crc1` 6 runs an arm, `uscine_crc3` 4)**: ours against `?play=element`: first picture 286 against 374 ms; every frame
shown against 99.8 % (3.5 dropped a minute); a paused step 25 against 98 ms (median); CPU per second of play 705 against 782 ms
with the phone's codec service counted; memory added 125 against 104 MiB. No run of ours overlapped an element run. The 12-08
lab cells undercounted the hardware arms: `lab/devices/hwclip.py`'s codec pattern misses the `media.hwcodec` process (owed:
ELEMENT-CODEC-CPU below). The tools and rows of this run are kept locally with the device kit; moving them into `lab/devices`
and the numbers into `docs/lines/codecs.md` and `docs/design/view-decision-2026-12.md` is a local session's (the phone is local).

## Resume 2026-12-09, 02:45 UTC (goal 2, the owner's reading)

**The session of 12-08 evening to 12-09 02:45** was the owner reading `client/viewer/viewer.js`, `client/view/view.js`,
`view-worker.js` and `client/transport/consumer.js` against `docs/design/api-v0.md`, asking and being answered (a learning exchange;
nothing built). What it settled, binding on its rows: D1's two deletions taken; D3's typed config wanted; D2's lab door probed before
deciding; no structural change to the client's modules unless a row shows a strong reason (a responsibilities table was drafted
and not adopted); the opening's overlap never traded away; `?window=v0` and `?fill=0` stay switchable; `View.boot` stays (the
alternative, a half-started `View`, judged no better). Queued: `docs/queue-client-2026-12-09.md` (API-V0-D1, -D3-CONFIG, -D2-PROBE,
VIEWER-REFUSALS, CLIENT-DOC-POINTERS, SINGLE-SERIES-PROBE, API-V0-CANDIDATES, each with its review, then API-V0-GATHER).
**To continue the reading** in a new session: open this section and `claude/release-v0:docs/design/api-v0.md`; the traces not yet
walked are a scroll (want, ack, the memory window) and a lossless press (ask, the check, the two downloaders); the owner asks, the
session answers with the mechanism and full paths (no study guide).

## Resume 2026-12-09, 00:45 UTC

**12-08 in one paragraph.** The routines were found disabled after the reset (§Queue files); four workers and the check are on,
and the coordinator fires the other five by hand (`RemoteTrigger run`, workers F-J) whenever due rows wait. Amendment 27 of
`docs/queue-2026-11-30.md` sets the order. Goal 1: the lab host is up (VM-SETUP, local; a deploy key on wt-pacs, answers on
`lab-host/results`; rulesets on `main`, force pushes, work branches and tags asked of the owner's browser); HOST-FIRST-RUN, its
fix, HOST-T7-PUBLISH and HOST-EXACT-4434 ran from GitHub-hosted runners (exact over a real path on all three transports, T7 a
tie in the one matched pair, 4434 reached); RELEASE-V0-GATHER-3 and its review merged six more reviewed pieces, gate green.
Goal 3: two phone sittings ran (`docs/queue/PHONE-ROUND-SITTING-1.md`, `-2.md`); `docs/design/view-decision-2026-12.md` and its
review; US-ELEMENT-BUILD done behind `?play=element`. QUEUE-LEAN measured the workers' read (~700 KB a firing) and proposes
leaner forms (its review running).

**The owner's answers, 12-08**: the phone has a SIM with data, and the cellular sitting's ~4 GB is fine; the Chrome
command-line flag stays off (colour cells C1-C3 out); one repository with a deploy key, the workflow secured after the
week's goals; the host's values stay in the private notes, never here.

**Next, in order**: tonight the owner runs cell 5 on `uscine_crc2` and `crc3` from a fresh local session
(`docs/queue/PHONE-ROUND-RESUME.md`); the workers take VIEW-DECISION-UPDATE, TRANSPORT-HOST-RESULTS, RELEASE-V0-SUMMARY,
PHONE-HOST-CELLS, US-ELEMENT-PHONE-CELL, the kit fix's review and the telemetry rebase, each with its review. The cellular
sitting (PHONE-HOST-CELLS's card section) is the next phone sitting after 12-09; it decides T6 and T11. *01:10*: `docs/queue-2026-12-09.md`
opened, the owner's word: keep answering transport on the lab host to Friday (HOST-CEILING, HOST-SERVER-STATS, HOST-LINK-PROFILE,
then TRANSPORT-HOST-PROGRAM appends the ranked measuring rows); the host is held by one measuring row at a time. *02:40*: for
12-09 afternoon the owner shows the API from `claude/release-v0` and the ultrasound view's difference: US-ELEMENT-DEMO-MODES
(three arms: incumbent, `?play=element`, the element for every movement) in `docs/queue-2026-12-05.md`; V0-SIMPLIFY-CLIENT,
-SERVER and API-V0-GATHER-EARLY (12:00-15:00 UTC, what is reviewed by then) in `docs/queue-client-2026-12-09.md`, whose rows
carry the owner's API decisions (D1 deletes fill-cancel and the own worker; `claude/delete-lab-hooks` is not merged whole, its
`tick` goes through API-V0-D2-PROBE and the lab door waits for the owner's word after the probe). The coordinator fires workers
F-J by hand when due rows wait; the next coordinating session checks at 12:00 UTC that the early gather has its inputs. Open for the owner: the
release branch's word to `main` (RELEASE-V0-SUMMARY lays it out), the API page's six decisions, QUEUE-LEAN's proposal, the
lab-host page's one clause about the image's firewall chain (RELEASE-V0-GATHER-3-REVIEW).

## Resume 2026-12-08, 01:30 UTC

**Promotional API credit, 12-07 23:10 to 23:55 UTC.** Eight read-only rows ran on an expiring API credit, outside the paused
account: V0-FRESH-REVIEW-SERVER, -CLIENT, -DEPLOY, V0-README-RUN, V0-TEST-MUTATION-SERVER, -CLIENT, V0-SIMPLIFY-SEARCH-SERVER,
-CLIENT ($10 together; findings in their status files). No blocker in `claude/release-v0`. Their goal-1 findings are queued as
V0-RENEW-FIX, V0-README-FIX, V0-TEST-GAPS and V0-FRONT-DOOR-LEAKS (each with its review, from 04:00). V0-TEST-MUTATION-CLIENT
(the run had no `node`) and V0-SIMPLIFY-SEARCH-CLIENT are left `started` with a Resume, taken as any stalled row. The
simplification candidates (server S2, client S1 and S2) are goal 2's: for the owner, with the API page's six decisions.

## Resume 2026-12-07, 02:40 UTC

**The session of 12-06 15:30 to 12-07 02:40** was a learning exchange with the owner on the view's paths (copies, element
playback, hardware decode, previews, the cache); everything it decided or opened is **Amendment 24** of
`docs/queue-2026-11-30.md` and its rows (each with a review), all due before the 12-08 04:00 reset.

**The owner's words, recorded there**: AV1 is never the exact form; no HTJ2K resolution preview for ultrasound; breast ultrasound
and DBT each need a preview and the lossless series; the HTJ2K level path is removed only if the view wins on every targeted
aspect, decode time included, saying what tiles and zoom would need back; the phone's hardware decoder for the DBT view is
**tried, not dropped** (DBT-HW-VERDICT's "drop" withdrawn); the decoder copy's WASM SIMD form is parked; **every point discussed
that deserves work becomes a row at once**, spread over the usage windows (§How the coordinator works).

**Landed, reviewed** (status files in `docs/queue/`): BROWSER-DRAWN (8-bit grey exact on every browser-drawn path, 10-bit kept 256
of 1 024 levels); US-PROTOCOL-COPIES (+ fix); PREVIEW-BY-LINK (+ fix: no link rule, the view first on phones); WT-STATS-ENGINES
(`getStats` from Chromium 160, receive rate unknowable at the start; no engine migrates a WebTransport session);
MIGRATION-OFFICIAL (vendors document QUIC migration for pooled HTTP/3, none for WebTransport); DBT-HW-VIEW, -VERDICT, -TRY (+ fix:
the arm and its phone cells); HW-COST-SPLIT (+ fix); ELEMENT-STEP-PHONE; ELEMENT-SEEK-DECODES (the element re-decodes from the key
frame on every step, Chromium five more); NOISE-Q-PREVIEW (rule Q 6, 11, 7 against the demo's 8; `dbts_b1`'s view 23 to 12.5 MB;
one Q a series judged at full size, because a zoom shows the view); PREVIEW-MODEL-GENERAL (the level wins the fill only above about
100 Mbit/s for one session on frames twice the screen; a hardware view decoder ends it); CACHE-COLD-READ (26 ms cold read against
97 ms decode, cloud); DECODED-CACHE-WORTH (not now, theory; phone cell decides); COLOUR-RANGE-ENGINES (limited range right
everywhere run, costs one level on 36 of 256; 10-bit limited keeps all, +3.3 % bytes; Firefox 155's bug fixed in 157);
DECODER-STATE-REUSE (no way to hand decoded frames back to a decoder; the lever left is stopping a group's decode once the asked
frames are out).

**Done, review due**: EXACT-SWAP-COMPARE (recommends **W**, WebCodecs `prefer-hardware` with our painter for every movement,
Amendment 13 whole; A if the phone shows W inexact, late or costlier), WINDOW-SIZE-TRADE (128 MB a reported GB, 256 MB to 1 GB;
the phone decides). **Queued**: TILES-REUSE, CANDIDATES-STATE, MIGRATION-PHONE-CELL, RANGE-10BIT-COSTS, DECODED-CACHE-PROTOCOL-2,
then PHONE-ROUND-PREP (one run card for the owner's Galaxy S23 and the laptop, every phone cell written so far) and DISCARDED-RECORD (the owner's ask: every discarded candidate documented with its reasons and its code kept in history; a proposal, nothing moved).

**Open for the owner** (none forced before the phone round): the view on element playback (W against A, after protocols A and B);
the element's grey form, (a) 8-bit limited, (b) full with a description, (c) 4:0:0 with a `colr` box, (d) 10-bit limited; the
window's budget rule; the decoded store (its cell); whether a zoom should fetch the exact frame (NOISE-Q-PREVIEW: today only the
*Lossless* press does); strips in the payload format (AV1-HW-CHIPS, later); a server-side link probe is **not queued**, reopened
only if a model shows a larger gain than PREVIEW-MODEL-GENERAL's. When a row lands, explain to the owner only what changes their
picture or asks a decision, in plain words.

**Still from 12-05**: PR 493 waits for the owner's "merge #493"; the phone's USB debugging and the tour's tabs. Both queue files
close 2026-12-09 23:59 UTC; a new queue file is added here before then.

## Resume 2026-12-05, 16:30 UTC

**The pause.** The week's limit refused every cloud run from 12-04 about 19:30 to 12-05 15:45 UTC; nothing was lost, the rows then
running are stalled and resumed by the procedure (FULL-SCREEN-CHECK-FIX first, MIDDLE-PHONE-BENCH-REVIEW next). The usage until
12-08 04:00 goes to what was pending (Amendment 21); both queues close 12-09 23:59.

**RELEASE-1204-REVIEW done 2026-12-05 17:05 UTC, no blocker** (`docs/queue/RELEASE-1204-REVIEW.md`; the gate whole green on a fresh clone, 8 tours of the deploy image, mutants re-run): PR 493 at `abc59e2c7` waits only for the owner's "merge #493".

**Next, in order**: RELEASE-1204-REVIEW, then "merge #493" asked of the owner (§Resume 2026-12-04 item 3 holds the steps); Amendment
21's rows (LOSSLESS-BACK-M2, PHONE-SCREEN-DEFECTS, FRAME-PACK-DEFAULT, PR450-OPEN-POINTS, then RELEASE-1207 gathering the reviewed
branches for the release after); `docs/queue-2026-12-05.md`; Amendment 5's rows.

**Ten queue workers** (Amendment 23), the same prompt as A to C: A :05, B :25, C :45, D :15 `trig_01CpA9SUS9qTvrEeUHL845RT`, E :35
`trig_01R63jZZatN64Lxyqb75JRi2`, F :09 (asked :00, the server set :09) `trig_01K4A3nYV1ucabarPUXYcjrA`, G :10 `trig_01LVEk2dtWBQX1UrCfbiT9LP`, H :20
`trig_012E8sJTQ3XcTCCDBiqY8CNr`, I :30 `trig_01J17xCugQPUkyZwnLyLrWQ2`, J :40 `trig_01UA3zvHvmbUvcLfcdwgYtAF`; the cap of running rows is twelve.

**The week toward V0** (Amendment 22): a transport-optimized stable release, the owner learning the client's two APIs with a
search for simplifications, AV1 for ultrasound with element playback. Inputs `docs/queue/V0-INVENTORY.md`; 24 rows, the local ones
waiting for a host (the owner's question) and the phone. The film is dropped (the demo worked; the next is about transport).

**The local phone session of 12-04** (the phone's screen and the film): every commit is on origin and the screen is in the release.
Its scratch folder was lost in a reboot on 12-05; the coordinator recovered from its transcript, onto
`claude/phone-tour` (`d2c407edb`, `ee87c80f4`, `206502128`): four phone scripts in `lab/devices/`, the two takes' and the dry
run's numbers in `docs/phone-rows/raw/tour-2026-12-04/`, the stale "not run on a phone" corrected. Lost for good: take 1's own
results file (its printed lines survive) and the full-size screenshots. **Waiting for the owner**: USB debugging off and the tour's tabs closed on the phone. scrcpy stays in `~/opt` (the owner).

## Resume 2026-12-04, 16:40 UTC

**Where things stand.** `main` is `ab2cc0fb0`: PR 487, *Release 2026-12-03*, merged on the owner's word at 13:33, the gate and the deploy image green there. **The next release is gathered on `claude/release-2026-12-04`** (`c299b0c32`, draft PR 493 into `main`, its checks green): the visit report's two first times, a lost lossless slice asked again, full screen,
the clips' own speed, the pair's check moved, the touch screen's page (the picture takes the screen, a tap brings the controls), and documents. **Not in it yet: `claude/list-phone`** (`e981d67e4`), the phone's fixes made with the owner's hand on the phone: the list as blocks with three checkboxes (strip, metrics, overlay), the live numbers in a reader's words, the strip's counts, icons.

**First things for the next session, in order.**

1. **Nothing more goes into `claude/list-phone`** but a repair: frozen at `6ddd1cc3c`, documents alone after `e981d67e4`, which is green (the full gate, 60 steps, `docs/queue/LIST-PHONE-GATE.md`; the ten mutants of `lab/demo-metrics/mut.sh` killed) and accepted by the owner with the phone in hand. It goes into the release, with no PR of its own. What it changed, what was seen on a phone and what nobody tried: its `docs/lines/client.md`, first entry of §In flight.
2. **LIST-PHONE-REVIEW** (due 19:00) reads the whole branch and merges it into `claude/release-2026-12-04`; then **RELEASE-1204-REVIEW** reads the release whole.
   Before the review's claim the branch needs an hour without a push: the last one was 16:36 UTC.
3. With no blocker left, ask the owner for **"merge #493"**. With no `gh` on the owner's machine: `git commit-tree 'HEAD^{tree}' -p origin/main -p HEAD -m "Merge pull request #493: Release 2026-12-04"` with HEAD the reviewed tip, while `main` is its ancestor; push to `main`; wait for the gate there. Only the exact words, with the number, let the merge through.
4. PR-BASES (due 12-05) and the branches and PRs the two releases carry: close what is carried, by name, with the owner's yes.
5. DEMO-DEPLOY is on hold: no host.
6. **The film tool** (`claude/phone-tour`, `lab/devices/tour.sh`, a tool never merged into the product) is on the new screen and pushed: it ran whole on a phone on the screen before it, and in the dry run on this one. A film on the new screen is one command and about a minute of the phone, if wanted.

**Open findings.** LOSSLESS-BACK: a lossless slice lost for about 30 s is never asked again once the server is back; not fixed, in no release. FULL-SCREEN-CHECK-FIX: a check that flakes. FRAME-COPY (running): what the browser decoder's copy costs, in time and memory together; it decides whether the fixed slots are worth another look.
For the release after: `claude/open-dial-first` (its second fix under review), `claude/list-preload`, `claude/exact-levers`, TELEMETRY-ONE-STEP (one name and one step; every delivery timed by the same report).

**Decided 12-04** (Amendments 16 to 19): option A for the phone's screen; telemetry is one thing, a pop-up for a person and the address for automation; the strip and its counts cover no picture (28 px on a touch screen); phone fixes are made by the local session with the phone, pushed, and reviewed after.

**Decided 12-03 and 12-04** (Amendments 13 to 16 hold the words): a slice asked lossless stays lossless; releases are named by their date and gathered on one branch, checked whole; far jumps stay out for now, the slider, Home and End as they are; the cached frame's path (frame store, downloader, disk, decoder) stays; two downloaders stay for now, one session with the exact frame first is the candidate a fair
race decides (`docs/queue/EXACT-PATH-OPTIONS/page.md`); the pair's check belongs where a pair is stored and to the *Lossless* button.

**The window: designed, nothing built** (Amendments 9 to 12). `docs/design/window.md` on `claude/window-v1` states it as four priorities and what never happens; WINDOW-RULES-FIX closed its review's two
blockers, WINDOW-RULES-FIX-REVIEW is due. Beside it: the two designs compared (`docs/queue/WINDOW-TWO-DESIGNS/page.md`), the fast scroll's study (`docs/queue/SCROLL-UX/page.md`: it recommends every slice
shown, the hand held to it). **Provisional**: one scroll rule for every series; DBT at Q 8 with every frame alone; what a very fast scroll shows (the owner has no time to try
`claude/scroll-feel`, so today's behaviour stays). **Decided**: far jumps out of scope; the exact frame on request, and it pauses the background download; a kept frame stored on arrival and checked at its
first decode. The wire change is held; `?window=v0` is the beta that exists.

**The phone's answer** (VIEW-FEEL and PHONE-WARM-READ, `docs/phone-rows/view-feel.md` §5 on `claude/view-feel`; one phone, strong Wi-Fi, `dbts_b1`, *measured*): Q 24 in groups of 16 felt fastest; at Q 8 single frames
are the smoother at a reading pace, skip nothing in a fast scroll while the phone is cool, and freeze up to 1.4 s once it is warm (heat likely, not shown). So SCROLL-BACKLOG's change is not enough there.

**The slots** (`claude/frame-ring`) hold a fixed ceiling but measured no better than handed-over frames; FRAME-RING-WHY says why, FRAME-RING-FIX is held.

**Running unattended**: three queue workers an hour (minutes 5, 25, 45) and the coordination check. To start one by hand, `run` its trigger, the next only after the last one's claim; a
row waits 20 minutes after its inputs moved unless an amendment or its row lifts it.

## Resume 2026-11-30, evening (older, kept for its decisions)

A session that coordinates wt-pacs starts here, in the cloud or on a machine: **everything it needs is on `origin`**.
Coordination runs in a remote (cloud) session with no memory between sessions, so **every new owner word or
preference goes into this file or the week's queue's amendment, before the session ends**. Written 2026-11-30 22:45
UTC by the coordinating cloud session (`session_01SC7zGUYeaCJ3j8xUWLpW6z`) at the owner's request.

**The week's plan is `docs/queue-2026-11-30.md`** (this branch): its standing rules, **Amendment 1** (every owner
answer of 11-30, quoted), the rows and their briefs, and §What the phone round of 12-01 must answer. Read it whole.

**The goal.** By 2026-12-04: a deployment of breast DBT stacks and breast ultrasound clips, on phones and desktops in
the browser, mainly over home Wi-Fi, served from the owner's internet-reachable box; before it, the evaluation release
(PR 450, `claude/eval-release`) merged into `main`, cleaned and simplified, **with the cache in**. Transport tuning and
link characterization are later work. **No owner answers on 12-02**: every question for the owner is asked by
12-01; 12-02's rows build, review and merge under the queue's merge rule; 12-03 continues,
deploys and checks on a real link.

**Where things stand, 22:45 UTC.**

* Done: CACHE-DESIGN-1130 (Opus, `claude/cache-design-1130` `f753deef`, `cache-plan.md` §11: coded bytes kept by the
  downloader in OPFS, a file a frame; unreviewed); PHONE-ROUND-2-READY and its review (`claude/phone-run-2`
  `ff423b77b`: cells 3, D, W, M and S, the rule, the owner's commands; one blocker B1, the laptop's idle suspend).
* Next by the queue's order: PHONE-ROUND-2-READY-FIX (latest 12-01 07:00; it also writes the tie rule the owner
  answered: a tie picks the view worker unless round 2 shows it costing more), its -FIX-REVIEW (latest 10:00), then
  SYSTEM-FLOW, SIMPLIFY-AUDIT, CACHE-DESIGN-1130-REVIEW, and the rest as the table orders them.
* The owner's 12-01: run the phone round locally (`round-2.md` §Round 2 on 2026-12-01, about 2 h 30 min); read
  SIMPLIFY-AUDIT's list and answer the cache review's questions on 12-01.
* **Open owner questions** (asked 11-30, unanswered; recommended answers given): (1) the delivery default in this release,
  the AV1 view first and the exact frame on request on every link, FIT a product switch later; (2) PR 378 (a lost
  exact ask asked once more) ported into the release; (3) the deploy keeps the transport defaults (WebSocket built
  and off, ports published, initial window 12 000 B, `bbr` an option). Added 12-01 03:05 by PHONE-ROUND-2-READY-FIX-REVIEW: (4)
confirm the coordinator's reading of the tie rule (phone tie, laptop favouring the page view beyond its margin: that
is the worker costing more, so the script's answer stands; FIX-2 writes it so marked); (5) yes or no to the 256 MiB
memory window a tab (`cache` item 4) that the round's memory cell uses. (6), from FIX-2-REVIEW (05:31): a worker win on first picture alone
counts as a tie, so it does not stall the read (recommended yes). The round is ready to run from step 0. (7) SIMPLIFY-AUDIT
(done 07:18): twelve yes-or-no lines, all recommended yes, in `docs/proposals/simplify-fable.md` §6.5 on
`claude/simplify-audit-1130` `03f9cf32`; the owner reads them on 12-01, before 12-02's builds. Its findings
beyond the brief: the WebSocket fallback is unreachable from any page; the product's cine is a page timer while round
2 times the worker's own timer; the two optimal-quality writers disagree above 10 bits. (8) CACHE-DESIGN-1130-REVIEW (done 09:11, three
blockers, fix running from 11:05, latest 16:00): (a) keep AV1 view frames whose decode did not fail, guarded by an
XXH3 of their stored bytes (the view carries no frame digests, so the design as written cached only exact frames):
recommended yes; (b) decoded frames in this release if the desktop cells show they fit: recommended no, coded only, decoded
later; (c) no eviction from the device's store either (a full store keeps the series in memory): recommended yes.
The fix writes on these answers, marked provisional. Also open, not urgent: the general archive
  policy (Amendment 1); the ~100 remaining rows of `docs/reviews-2026-11-27.md` §1 on `claude/reviews-2026-11-28`,
  for after this release, page by page.
  2026-12-06: checked line by line (row RECOMMENDED-ROWS-BRIEF, `docs/queue/RECOMMENDED-ROWS-BRIEF.md`): Amendment 1 had
  answered them; 10 answered items no row carries, and the owner's 15, are listed there.
* Not this session's: the box's domain and certificate (WebTransport needs a secure page; the dev certificate is
  pinned by hash and lasts 10 days).

**How the work runs (this account).**

* Workers are sessions started with `create_session` with the repository attached (`source_url`, `source_revision
  claude/work-ledger`, `outcome_branch` the row's output), Opus at effort high, one named row each; the prompt tells
  them to read `CLAUDE.md`, this section, the week's queue and `docs/queue-2026-11-24.md`'s procedure, gives push
  permission to `claude/work-ledger` and the output branch, author `dary-dc <crespoydelgado@gmail.com>`, no trailers.
* **A claude.ai routine cannot do this**: its fresh session has no repository attached, and the git proxy refused its
  push (403, 11-30 17:26). Routine `trig_01JYhN5bYQMnsyGokiar8W71` is disabled for that reason.
* **Fable needs usage credits on this account**; Fable rows run on Opus, which questions the premises itself (the
  owner: "we do not even need Fable").
* The cadence: the scheduled task `trig_014u6nQFeab2Uv5axrgFoTh8` (cron `4 1-23/2 * * *`) wakes **the coordinating
  session `session_01SC7zGUYeaCJ3j8xUWLpW6z`**, which starts the next due row, at most three running. It is
  **disabled** for the usage window; the one-off `trig_01Lit4kBtD7jSdgVWTV5Cvxs` at 23:04 UTC re-enables it and starts
  PHONE-ROUND-2-READY-FIX. **A new coordinating session takes over by disabling both and creating its own**, else
  they keep waking the old session; on another account it starts its own and the two must not run the same row
  (the ledger's claim by status file prevents it).
* **12-01 13:05 UTC: the owner closed this coordinating session** (no more activity in it). The tick
  `trig_014u6nQFeab2Uv5axrgFoTh8` is disabled; nothing wakes `session_01SC7zGUYeaCJ3j8xUWLpW6z` any more. The last
  worker it started, CACHE-DESIGN-1130-FIX-REVIEW (13:05), runs on its own. The next coordinator starts its own runs.
* **12-01 14:00 UTC: coordination continues in a local session on the owner's machine.** The owner's answers to
  questions (1)-(8) are the week's queue's Amendment 2. Rows run through the local account's queue-worker routines
  (A, B, C), re-pointed at `docs/queue-2026-11-30.md`; the phone round runs in its own local session.
* **12-02 21:40 UTC: a local session coordinates.** The tag `view/page-last` is pushed (`23367a270`).
  FIT-SWITCH and PR 461 had no row left to finish them: four rows appended, with RELEASE-REVIEW's brief, which was
  missing. Still owed: DEMO-DEPLOY's commands, kept outside this repository.
* **Owed by the coordinator, not the owner**: WT-STATUS and PAINT-EDGE-ROW to their end (the owner, 12-02: handled
  without them, told only what they must know). Once PR 450 has merged and each review has no blocker: for
  PAINT-EDGE-ROW, the GPU run of its brief on a local machine; then both merges into `claude/eval-release`; on
  12-04, whatever is unfinished goes into the next queue.
* Workers' `heartbeat` times have been written wrong (in the future); trust the commit times.

**Before 11-30** (kept for reference): the program and phase 2 are closed (`docs/queue-2026-11-14.md`, amendments 27
and 28; `docs/queue-2026-11-24.md`); the brief `claude/reviews-2026-11-28:docs/reviews-2026-11-27.md` (§3: owner
actions such as the PCS note, the dataset hub's token, 21 PR bodies' old revisions; §5: what did not fit); integration
`claude/unified`; 104 open PRs, 399 remote branches, 39 tags on 11-27.

**The owner's words, 2026-11-30**, in order, kept as said; a later answer supersedes an earlier line (`final-state` 1
is answered yes; the scope moved from planning only to rows run on this account). The later answers of 11-30 (the scroll
window, no eviction, live metrics, the tie rule by evidence, the label, the cache's two answers) are quoted in the
queue's Amendment 1.

**The owner, 2026-11-30 (the week's direction, in their words' substance).** A deployment by 2026-12-04, and the
release merged into `main` before it, cleaned, simplified and optimized: nothing unnecessary or suboptimal reaches
`main`. This week stays at analysis and planning, with little usage: close every design decision theory can close,
or pick its top candidates, each backed by our investigation and, where it exists, measured data; each is worth
discussing. Where theory cannot pick one, the release carries several, switchable. The target links
(mainly wireless, varying in loss, round trip, congestion and bandwidth) are not yet characterized; that is next
week's work, with phone runs and an internet-reachable deployment, once the client is in its best shape. Empirical
work this week is allowed but is not the focus. The owner remembered the name for what reaches `main` as
"production ready"; the recommended name is `final-state` item 1's (*evaluation release*, *bench-verified*), not yet
answered.

Later the same day, the owner: **this session only plans** (not "low usage": planning is the scope); the heavy
lifting runs in independent sessions on another claude.ai account, so everything they need is on `origin`, routine
prompts included as text. **The cache matters for any real-size study** ("without it we will be resending in
practice"; minimizing what reaches the client is one of the main goals), so parking it after the release was
questioned; with amendment 28's "we will need a persistent or disk cache either way". **The branch's cleaning,
simplification and optimization is not yet done** and must be, before `main`. On contradiction 2, a leaning, not a
decision: a screen-fitting resolution level is "the ideal preview" for the HTJ2K-only arm.

Later still, the owner: **the simplification and the cache both land in this release** ("it has to be in").
The cache's case is not "minimize transfer": the goals are the README's (latency first; lowest server and network
cost), and sending a frame once is a resource saving on both sides and, client side, possibly a simplification,
which may justify a cache even if a local re-read is slower than the transport; these reasons, once validated, may
justify more runs, better candidates, or a store below the pre-registered bars. The in-tab refetches (a two-frame
rock; a group restarting at its keyframe) "seem more like bugs". A comparison worth having: the screen-fitting level
against the AV1 view at the target screen, on the same metrics ("classic preview vs preview"). The level picture's
label: **"screen-fitting resolution"** (the owner's correction of "exact at that size").

Last, the owner: **the view is decided on 12-01 by the phone run**, and nothing is removed before; desktops
use the product too, so whether the view worker is right for desktops is investigated, and if the two show no
difference one view may serve both, likely the one better on phones. PSNR (and other standard metrics) should at
least be present in view comparisons. This account may run rows: CACHE-DESIGN-1130 started 17:02 UTC
(`docs/queue-2026-11-30.md`), then about one session every two hours through the night of 11-30 and on 12-01. A persistent
store's residue is **assumed** removed by us or another process.

The owner, 18:00: **no owner answers on 12-02**, so every question is asked by 12-01 and 12-02 builds,
reviews and merges what 11-30 and 12-01 found; 12-03 continues and deploys. **The week's merge rule: phase 2's**
(reviewed, gate green, `--no-ff` into `claude/eval-release`, never `main`). **Both accounts work from one ledger**:
`docs/queue-2026-11-30.md`'s rows, claimed by status file. The owner wants a whole-system flow to refresh the design
(row SYSTEM-FLOW), and the paint's place weighed with future CPU work (window/level and other operations), not only
today's costs.

**The local CLI's routines** (another claude.ai account; a cloud session sees none of them): queue workers A
`trig_01Y6vNmyv6K54Uqcs8RXV1Gu`, B `trig_014L1Sgp7h8TW8qnzWMZ1HEQ`, C `trig_01Ax5o7S1Su75LUsYrg99mgu`, Fable
`trig_01YLsjSbhwbThdUxmqydUve2`, all disabled, prompts naming phase 2; CACHE-DESIGN `trig_01J8qVddPdmn495MrJuiJXXo`,
refused by the usage limit on 11-24 and still enabled for 2027-11-24 (its cron has no year; disable it from the
machine). 15 older wt-pacs routines there are one-offs or disabled.

**What only a machine can do**: phone and GPU runs (the device kit is `lab/devices` on `claude/phone-run-2`), anything
needing sudo, and the commit hook's term scan (below). The cloud session writes the protocol and the commands; the
owner runs them.

## Decisions this week

Every adoption or removal from 2026-12-06, one line each: what, the row, the evidence's quality (cells, runs, interleaved, A/A,
fixtures), who decided (the owner, or a standing rule). Amendment 23.

* *Proposed, not merged* (`claude/dep-audit`, DEP-AUDIT-FIX): quinn-proto 0.11.18 -> 0.11.19 for RUSTSEC-2026-0523 (reached by the server, *derived*) and -0524, both patches carried unchanged; the dependency audit now sees the patched crates. Evidence: the step fails at 0.11.18 and passes at 0.11.19, its mutant killed; the patches' tests green; no cell timed, the diff derived to move none with the server's settings; one container. Decides: DEP-AUDIT-FIX-REVIEW, then the release's merge.
* *Proposed, not merged* (PR 500, CERT-RENEWAL): a supplied certificate loses the 9-day timed restart, renewed instead by `deploy/renew.sh` (one server restart, nginx reloaded); a live reload inside the server not built. Evidence: 10 of 10 certificate swaps with a page open across them stepped exact, the bare server back in 108-128 ms; one 3-frame series, loopback, no container, not interleaved (nothing to compare against). Decides: the review, then the owner's merge of the release.
* *Proposed, not merged* (`claude/health-probe`, HEALTH-PROBE): compose's healthcheck `test -s dev-transport.json` removed for `series-probe`, a QUIC handshake to the server itself on its own ALPN, unlogged; nothing restarts an unhealthy container yet (option (a), the start script killing a server that fails N probes, asked of the owner). Evidence: a stopped server fails the probe in its test, 5 of 6 mutants killed (the sixth equivalent); in the image one run each: healthy in 4 s, unhealthy 53 s after a SIGSTOP and never restarted, healthy 3 s after resuming; one container, loopback, one hang shape, not interleaved (nothing to time against). Decides: HEALTH-PROBE-REVIEW, then the release's merge.
* *Not proposed* (MODES-ONE-RUN, `claude/modes-one` `0cc0ff82f`, `docs/client/evidence/one-mode.md`): `?fill=0` (on demand) is not removed, and R3 (`?window=v0`) does not go on by default. On demand beats the default on `g1` reading on LOSS and on two decode-bound CLEAN cells, and the head-first re-check does not recover them. It loses turns on LTE (x2.6-2.95) and cine on LTE and LOSS. V regresses on `g1` read-through, turn and burst. Evidence: 1 194 visits, interleaved (Williams), with an A/A arm, 15/15/9 runs (H re-check 9). `dbts_b1` at g1 and g8 and two clips. One 4-vCPU cloud host with software decode (CLEAN is decode-bound: this host's order only), a userspace relay, no phone. Decides: MODES-ONE-RUN-REVIEW, then the owner.

* *Proposed, not merged* (`claude/delete-lab-hooks`, DELETE-LAB-HOOKS): `startOnNeed`, `recycleAtBytes`, `readMin` and `View.tick` deleted (product -123 +7 lines), each one commit; six other lab switches probed and kept with what broke (`docs/client/evidence/lab-hooks.md`). Evidence: the whole gate on the tip, nothing failing, the same 9 skips as the base, perf counts unchanged; each removed test restored and seen to fail or duplicate; nothing timed, one container. Decides: DELETE-LAB-HOOKS-REVIEW, API-V0-OPTIONS, then the owner (two are open owner trade-offs, `recycleAtBytes` the iPhone workaround).
* *Proposed, not merged* (`claude/delete-fill-cancel` `2bb2bfe76`, DELETE-FILL-CANCEL): the downloader's `fill`, `cancel` and the request generation deleted (product -96 +35 lines; tests ported to `want`, 11 cancel tests deleted); the consumer now drops the after-start index -1 failure by name, which the generation had dropped by accident. Evidence: the whole gate green on the tip, 9 skips by name, the viewer check and the contract rig (TS, WASM, WebSocket) green, perf counts equal to the baseline, 4 of 4 mutants killed; nothing timed, one container, headless Chromium. Shares test files with `claude/delete-lab-hooks` (both from `abc59e2c7`): a merge of both meets conflicts in `downloader.test.mjs` and `dispatch-rig.ts`. Decides: API-V0-OPTIONS, then the owner.
* *Proposed, not merged* (`claude/manifest-preload`, MANIFEST-PRELOAD): `index.html` preloads the decoder manifest (one line), about one round trip off a cold direct open of a dialling link, a tie on the second open. Evidence: one cell, 12 Williams-interleaved rounds at 40/80/160 ms, an A/A tie (8 rounds), the registered mutant missed (it saved as much: ill-chosen, explained, *derived*); one synthetic 24-frame study, headless Chromium, a 4-core container, 100 Mbit/s no loss. Decided by the standing rule (adopt when no regression) on its branch; the merge is RELEASE-V0-GATHER's after its review.
* *Parked* (the owner, Amendment 24): the decoder copy's pack in WASM SIMD, FRAME-COPY's leftover; its ceiling is the range pass, a few ms a slice (*theory*, node on a cloud host, not the browser); reopened only if a phone shows the pack in the fill's time. The faster pack (FRAME-PACK-DEFAULT, adopted) stands.
* *Proposed, not merged* (`claude/outage-withheld` `e9bf6edbe`, OUTAGE-WITHHELD-FIX, its review owed): a view frame lost with the connection is wanted again 1 s after each loss while the want names it, never withheld (`#lostOnce` and the once-more rule removed, one timer added). Evidence: loopback only, one run of each outage a variant, parent and fix alternated: O-60 and O-300 withhold 40 of 50 on the parent and 0 on the fix (back 8.4 and 18.9 s after the link), O-10 and H1 (x3) equal; the dials spaced by Chromium's own throttle as its source predicts; a synthetic exact series, one headless browser, no phone.
* *Named for the owner, not proposed* (`claude/client-calls-t` `3eba758a5`, CLIENT-CALLS-T-FIX): transferred frames, the default since 12-03, fail cell T's registered rule at 4× on `dbts_b1`'s fill (`transfer`/`shared` median 1.106, mean 1.073, 95 % 1.011-1.136; about 4-6 % pooled over 18 rounds, with the two identical shared arms 3.7 % apart); a tie on `dbts_a1`; the first picture no slower. Evidence: 9 + 9 rounds, three arms interleaved (the second 9 balanced by position), an A/A arm; two series of one dataset, one 4-core container, headless Chromium, software decode, per-thread CPU caps (not a slow machine), loopback; no Firefox, phone or WebKit. Decides: the owner (keep transferred frames for their memory, or go back to `pixels: "shared"`), perhaps after a phone run; the fix re-reviewed, no blocker, every number re-derived (CLIENT-CALLS-T-FIX-REVIEW).
* *Proposed, not merged* (`claude/hardware-table` `ea864b888`, DBT-HW-VERDICT, reviewed 2026-12-06 with no blocker: `docs/queue/DBT-HW-VERDICT-REVIEW.md`): the phone's hardware decoder for the DBT view discarded for V0 (nothing built, so nothing removed; §20.5's phone cell kept written as evidence; `docs/decode/hardware.md` §21). Evidence: theory, declarations (×1.3-×14 frames a second, *derived*, not decoded at the view's size) and one phone (Galaxy S23, Chrome 157) at 256 × 256 only; nothing interleaved, no A/A; the 1 024-against-256 levels conflict reconciled from Chromium 157's WebGL upload source (WebGL2's half-float copy of a hardware frame keeps depth, inexact; `FLOAT` refused on Android). Decides: the owner (the owner leaned discard). **Withdrawn 2026-12-06 about 22:40 UTC by the owner** (Amendment 24): tried, not dropped; §21.4 corrected in place and the arm built with its phone protocol pre-registered (`claude/hardware-table` `bf6468cac`, DBT-HW-TRY, §23; a headless software dry run only, nothing on a phone).
* *Merged into `claude/release-v0`* (RELEASE-V0-GATHER, 2026-12-07, Amendment 25's standing yes; not `main`), each `--no-ff` at the commit its last review read, the review closing with no blocker open; the whole gate on the merged tip (§its status file), nothing timed by the gather itself. One line each, the evidence's quality as its review gave it:
  * `claude/exact-failed-blocked` (PR 495): a frame checked false is withheld, never painted. Node unit tests on 3x2 synthetic frames, 12 mutants (10 killed, two named survivors), nothing timed.
  * `claude/native-off` (PR 496): `wt-pacs/1` only under `--raw-quic`, `client/native` out of the default members. Read and measured on loopback (the native ALPN refused in the handshake by default, the native suite green with the flag), the image built; nothing timed. Merged with `claude/health-probe`, the default list is `h3` and the probe's ALPN.
  * `claude/deploy-plain-http` (PR 498): no plain-HTTP page beside 443, HSTS on 443. The pinned nginx image, one run a tree; M1 (HSTS over plain HTTP) survives.
  * `claude/cert-renewal` (PR 500): renewal by a certbot hook, one restart and a reload. Stub docker, seven mutants (one survivor, n1); 10 of 10 swaps on loopback, one series.
  * `claude/health-probe`: `series-probe` handshake as compose's healthcheck. Six mutants (five killed, one equivalent) and the fix's; one container, loopback, not run in the image by its fix review.
  * `claude/endpoint-origin` (PR 499): a page's Origin admitted from the dialled host or a list. Release build, loopback, both wires, 3 of 3 mutants killed.
  * `claude/endpoint-admission` (PR 501): sessions bounded in all and per address, a Retry under crowding. Loopback relays as spoofed sources, debug build; the open a tie with its A/A (20 pairs).
  * `claude/dep-audit`: quinn-proto 0.11.19 for RUSTSEC-2026-0523/-0524, the audit step. Derived from source, one container, nothing timed.
  * `claude/gate-flakes`: four checks made deterministic. One 4-core container, SwiftShader, loaded and unloaded runs, clock mutants.
  * `claude/fsync-pack`: `pack-series` syncs the file, renames, then syncs the directory, as the receiver does. Its test 10 of 10 on one cloud VM's ext4, its mutant killed; nothing timed.
  * `claude/ci-release-trigger`: CI's gate runs on a push to `claude/release-*` (one line of `gate.yml`); README's quick start corrected. One probe run on GitHub (gate and deploy green).
  * `claude/manifest-preload` (PR 504): the decoder manifest preloaded. One synthetic 24-frame study, 12 Williams-interleaved rounds and an A/A, 100 Mbit/s no loss, headless Chromium.
  * `claude/outage-withheld`: a view frame lost with the connection wanted again 1 s after each loss, never withheld. Loopback, one run of each outage a variant, parent and fix alternated; R2 (the current slice) survives.
  * `claude/group-hold-loss`: a decoder owed its group's next frame takes no other keyframe. The stand-in test fails on the parent, 3 of 3 passes; m1 (`d.next + 1`) survives, its test written, not carried.
  * `claude/client-docs-true`, `claude/transport-line`, `claude/api-v0`: documents only (the client docs made true, the transport line, the API page for the owner's reading).
  * `claude/dep-serde-json` (DEP-SERDE-JSON-REVIEW, `60dc748e1`): serde_json 1.0.151 to 1.0.157 for RUSTSEC-2026-0649/-0650, locks and notices only. The audit fails without it and passes with it; reach derived from source and probed with the advisory's payload (no `raw_value` here, so not exploitable); the whole gate on the merged tree, one container, nothing timed.

* *Merged into `claude/release-v0`* (RELEASE-V0-GATHER-2, 2026-12-08, Amendment 25's standing yes; not `main`), each `--no-ff` at the commit its last review read plus only that review's line note, no blocker open, no conflict; the whole gate OK at `30a70d337` with the audit run; nothing timed. Reviewed blind by RELEASE-V0-GATHER-2-REVIEW (12-08): no blocker, the whole gate OK again at `4c45b8e42`.
  * `claude/net-check` (NET-CHECK-BUILD-REVIEW, `2f0888b20`): the GitHub-hosted check against the lab host and its scrub. Synthetic lines, 9 tests, 12 mutants killed, one dry run on GitHub with no host.
  * `claude/lab-host` (LAB-HOST-DEPLOY-KEY-REVIEW, `89ec710c3`): the host's pull runner, its image workflow and setup, the deploy key born on the host. Local repositories for GitHub, one Ubuntu container, 13 tests, 5 of 6 mutants killed (one equivalent); nothing deployed.
  * `claude/ws-nginx-443` (WS-NGINX-443-REVIEW, `56d1c5016`): the WebSocket fallback through nginx on TCP 443, TCP 4433 closed when published. One container, loopback, the gate's 3-frame series, 3 mutants killed; nginx under podman not tried.

* *Merged into `claude/release-v0`* (RELEASE-V0-GATHER-3, 2026-12-08, Amendment 25's standing yes; not `main`), each `--no-ff` at the commit its review read, no blocker open; conflicts only in `docs/lines/release.md` and `transport.md`, both entries kept; the whole gate OK at `1cc5ddd52` (995 s, 64 steps, audit run); nothing timed. Left out: `claude/v0-test-gaps-client-2` (its review not run). Review owed: RELEASE-V0-GATHER-3-REVIEW.
  * `claude/v0-renew-fix` (V0-RENEW-FIX-REVIEW, `791f7e1db`): the renewal hook fails whole and restarts only what runs. Stub `docker`, 10 tests, 4 of 6 mutants killed (two gaps named, minor); no real certbot.
  * `claude/v0-readme-fix` (V0-README-FIX-REVIEW, `5b5ced4d6`): README renews the dev certificate first and lists the phone's origin. Read, `openssl` and one unit test; no phone run since.
  * `claude/v0-test-gaps` (V0-TEST-GAPS-REVIEW, `88ef3e22d`): tests only, four mutants the release's tests let through now killed; 12 of 14 killed, one guard untested.
  * `claude/lab-host-scrub-dashed` (LAB-HOST-SCRUB-DASHED-REVIEW, `b8aa922c1`): the runner's scrub hides addresses dashed and reversed. Made-up values, 17 tests, 19 of 21 mutants killed (two equivalent); two narrow gaps named.
  * `claude/lab-host-keep-chains` (LAB-HOST-SETUP-KEEP-CHAINS-REVIEW, `66b5fa085`): the setup's firewall keeps the image's own chains. A dry run in a network namespace, 16 cells; nothing run on a host.
  * `claude/v0-front-door-leaks` (V0-FRONT-DOOR-LEAKS-REVIEW, `812979b3a`): docs only; DNS rebinding and a rootless port forward documented, nothing built. Sources and code read, nothing run. **For the owner**: (m1) the rebinding fix is deferred to who may open a study (ACCESS-OPTIONS); (m2) rootless `podman-compose` with `compose.yml` admits 64 sessions in all, README gives two ways out.
* *Merged into `claude/release-v0`* (HOST-TOOLS-GATHER, 2026-12-09, Amendment 25's standing yes; not `main`), each `--no-ff` at the commit its review read, no blocker open; the whole gate OK at `621caeaa5` (839 s, audit run, the decoders rebuilt); the image workflow green and the `-stats` tag built; the lab host deployed at `621caeaa5` with `stats`, `health.sh` green; nothing timed. Reviewed by HOST-TOOLS-GATHER-REVIEW (12-09, no blocker; the gate OK again on `5ae01d87e`, 1 070 s).
  * `claude/host-arms` (HOST-ARMS-REVIEW, `91b0b60fe`, carrying `claude/host-server-stats` `a37823d16`, HOST-SERVER-STATS-FIX-REVIEW): server arms switched ABBA inside one job, the servers' path rows, the `-stats` tag with `lab-levers`. Fake docker and unit tests, mutants run; nothing run on the host before this deploy.
  * `claude/host-link-profile` (HOST-LINK-PROFILE-REVIEW, `f00b96679`, PR 512): an LTE-like profile or an outage on the host's egress for one job. One runner's namespace test; not installed on the host (the coordinator's §10).
  * `claude/host-ceiling` (HOST-CEILING-FIX-REVIEW, `be772bb41`): the path's ceiling, about 53 Mbit/s each way over UDP, capped outside both kernels. Four runners, one host, one run each.
  * `claude/transport-host-results` (TRANSPORT-HOST-RESULTS-REVIEW, `bd42e5e59`, PR 511): `deploy.sh`'s host, published and pair modes and the exact check, the host results folded into the docs. **One code conflict resolved by the gather**: `deploy.sh`'s `stats` (host-arms) against those modes, combined so `stats` comes last after any mode; one new test, three mutants killed.

* *Merged into `claude/release-v0`* (API-V0-GATHER-EARLY, 2026-12-09, Amendment 25's standing yes; not `main`), each `--no-ff` at the commit its review read, no blocker open; tip `d5ec80742`. The whole gate on the merged tree `a7a6e2d02`: every step OK (contract, dispatch over TS and WASM, viewer check, refusals 64/64 x3, ask-during-fill, perf counts 9 as the baseline) but the decoders' rebuild, refused twice by Docker Hub (429); `client/decode/wasm` is byte-identical to `88d9dcf9d`, where API-V0-D1-REVIEW's whole gate rebuilt it to the committed bytes; the three absence checks run by hand, OK. Skipped by name as in the parents' logs (no nginx, lavapipe, ingest build, cargo-audit):
  * `claude/api-v0-d1` (API-V0-D1-REVIEW, `88d9dcf9d`): the downloader's `fill`/`cancel` and the consumer's own Worker removed (the owner's decision 1). Gate whole and two mutants by the review; one pre-existing gap (an unstartable config's Worker) left to API-V0-D3-CONFIG.
  * `claude/viewer-refusals` (VIEWER-REFUSALS-REVIEW, `5960c0173`): the page's refusals in one function, the same words and order. `crafted.mjs` and the viewer check; the dialling link end to end, 2 rounds each side, not interleaved, no timing claim.
  * `claude/client-doc-pointers` (CLIENT-DOC-POINTERS-REVIEW, `c912e4277`): 21 comments repointed, comments only. Read pointer by pointer. **Conflicts resolved by the gather** in `consumer.js` and `viewer.js` (the release's code kept, the new pointers applied).
  * `claude/v0-simplify-client` (V0-SIMPLIFY-CLIENT-REVIEW, `6add0b78d`): the `copyBuffer: "kept"` and `pack: "loop"` lab switches removed, the strip placed once, a README paragraph. Quick gate, 10 mutants (8 killed). **Conflict resolved by the gather** in `av1.test.mjs` (the fresh-buffer test, `gen` dropped after D1).
  * `claude/v0-simplify-server` (V0-SIMPLIFY-SERVER-REVIEW, `edb069901`): the WebSocket's `refused` flag (a refused page now logs two WARNs, WebTransport one) and the dev server's schema-1 visit reports removed. Quick gate, mutants, the log measured ABBA on loopback.
  * Left to API-V0-GATHER: `claude/api-v0-d3` (review running), `claude/api-v0-candidates` (review owed); never the probes `claude/api-v0-d2`, `claude/single-series-probe`.
* *Merged into `claude/release-v0`* (VIEWER-FLOW-REVIEW, 2026-12-09, Amendment 25's standing yes; not `main`): `claude/viewer-flow` at `bf12a7195`, `--no-ff`, tip `a8156e2ae` (its tree the gated one). `viewer.js` reorganised in data-flow order, no behaviour change. Evidence: the order trace (*measured*, headless Chromium, SwiftShader, loopback, a 24-frame 160 px grey HTJ2K series and its level series, main thread only) re-run by the review against `d5ec80742`: the same fetches, workers, messages and stamps on seven link forms, three pre-registered mutants killed; the review's own mutant (the decoder builds behind the head's await) not seen by the trace, its place checked by reading. The whole gate green but the decoders' rebuild (no docker; `client/decode` untouched); absence checks by hand, OK. Timed open: owed (theory: a tie). Decided by the standing rule.
* *Merged into `claude/release-v0`* (API-V0-GATHER, 2026-12-10, Amendment 25's standing yes; not `main`): `claude/api-v0-d3` at `8e56854ea` (API-V0-D3-CONFIG-REVIEW and API-V0-D3-LEVERS-REVIEW, no blocker; it carries `claude/api-v0-d1`, already in), `--no-ff` at `13e9682b3`, no conflict; EARLY-REVIEW's m1 `ca06f5d4d`; line docs `71a3c6d7e`. The whole gate OK on `ca06f5d4d` (62 steps), the decoders' rebuild by the pinned digest through a mirror (docker.io refused the pull), rebuilt to the committed bytes, the absence checks OK. Left out: `claude/api-v0-candidates` (B2 for the owner); never the probes `claude/api-v0-d2`, `claude/single-series-probe`.
* *Merged into `claude/release-v0`* (EGRESS-REPLACE-REVIEW, 2026-12-10, the brief's merge, Amendment 25's standing yes; not `main`): `claude/egress-replace` `2641933f7`, `--no-ff` at `64dcefe57`, §10's dated line `95c78e0e9`. The egress helper `replace`s the root qdisc. Evidence: its namespace test passed twice on the host with the old helper failing it (the coordinator's runs); the review read the kernel's source for why (*theory*); the whole gate OK at `95c78e0e9` (1 199 s, decoders rebuilt), the namespace test skipped here (no netem). Minors to EGRESS-TEST-ONE-RUN.
* *Merged into `claude/release-v0`* (RANKED-ADOPT-REVIEW, 2026-12-11, the brief's merge, Amendment 25's standing yes; not `main`): `claude/ranked-adopt` `9c8091f6a` (PR 517), `--no-ff` at `6bb646a06`: every frame on its own stream, asks ranked above the fill (PR 473 whole), `bbr` the default controller (`cubic-restart` a flag), the downloader's decode fix. Evidence: the relay's five forms, cells J1, J3, K, X, 5 Williams rounds with an A/A, 300 visits, the rule committed first: 0 costs and 18 helps in 30 readings, 0 of 300 failed, exact 25 of 25, re-derived by the review; one DBT volume, one 4-vCPU container, software decode, no phone, real link or host; the blink and jitter cells not re-measured under `bbr`. Quick gate green on the merged tree.
* *Merged into `claude/release-v0`* (IMAGES-DEV-PROD-BUILD-REVIEW, 2026-12-11, the brief's merge, Amendment 25's standing yes; not `main`): `claude/images-dev-prod-build` `7742e8f00` (PR 520), `--no-ff` at `17fdb8629`: dev and prod images from one Containerfile (`WEB_SET`, `VIEWS`, `SERVER_FEATURES`), `-dev` tags pulled by `deploy.sh stats`. Evidence: prod images built on both sides and compared file by file (server identical, web differs only in the nginx template, `/lab/` 404 identical bar mtime headers), 10 mutants, the whole gate on the merged tree (one skip: no nginx). One major open (M1, a non-blocking fix row): the gate's prod absence check misses a `lab/` directory beside `client/`. Decided by the standing rule.
* *Merged into `claude/release-v0`* (STREAM-STOP-BUILD-REVIEW, 2026-12-12, the brief's merge, Amendment 25's standing yes; not `main`): `claude/stream-stop` `51abe088c` (PR 527), `--no-ff` at `600b96832`: a stop on a media stream ends that stream only, a wire change by the owner's call (12-12 18:58). Evidence: built and tested on loopback (two server tests, one contract clause on three clients), five mutants each caught, contract 252/252, the whole gate green on the merged tree (decoders' rebuild and absence checks by hand); nothing timed or measured on a link.

## How the coordinator works

The owner's standing words for the coordinating session, gathered 2026-11-30 from the earlier sessions. The rules every
agent follows are `CLAUDE.md` and, once PR 404 lands, `docs/agents/` (today on `claude/agents-docs`); they are cited,
not repeated here.

**The role.**

* Orchestrate; do not do the work. Research, measurement, builds, edits and checks go to routines or subagents; the
  coordinator writes briefs, verifies results, keeps the queue and the merges the owner names.
* Cloud whenever the cloud can do it; never ask the owner where to run. A step the cloud cannot do is recorded with
  its exact error and the complete commands for a local run.
* Fable creates options and questions premises; Opus works out one known option each, in parallel; synthesis and
  review are separate sessions (`docs/agents/queue.md` §Which model). A review's blockers start the fix loop
  itself (`docs/agents/reviews.md`).
* Every point discussed with the owner that deserves work becomes a row at once, without asking (2026-12-06); rows are
  spread over the usage windows with capacity, each window five hours after the last, before the Tuesday reset.
* One question per row. Never re-list or re-ask what the owner already answered; search the queues, amendments,
  decision pages and this file before interpreting an ambiguous owner term.
* Pace usage: the weekly allowance resets on Tuesday; spread a window's work across it rather than burning it in a
  few hours, and compress queued work before the reset.

**Decisions.**

* Decide by the evidence, not by the owner's wish: asked which tie rule they wanted, the owner answered "not what I
  want, but what evidence points at" (2026-11-30). Bring each decision with its context: what it is, the mechanism,
  the numbers with their labels, what each answer changes, and a recommendation; the owner learning the design is a
  goal of every exchange.
* **Checks by intervention, not only by theory** (the owner, 2026-12-10): every measuring row states the differences theory makes firm for its setup (a cold HTTP/2 connection one round trip longer, a profile's delay on the wire, a lever that must change a counter) and checks them first by a reading or an intervention; a result that does not show them counts for nothing. When a result is unexpected, and when an expected one matters, it is checked by an intervention (switch the cause off and on), not by "as predicted" alone.
* **Where candidates live** (the owner, 2026-12-10): a product candidate lives in the product tree, beside the path it competes with, in a directory named by its role (`client/view/` and `client/view-element/`, never `approach1`); code shared stays where it is and moves only when a second candidate uses it; `lab/` holds experiments and harness, never a product candidate. Which candidate an image carries is a build setting of the dev and prod images (IMAGES-DEV-PROD).
* **The WASM client stays in prod** (the owner, 2026-12-11, confirming 10-16): images choose what they carry by build flags; "one candidate per seam" never drops a product client the owner kept.
* **Everything discussed lands in `claude/release-v0`** (the owner, 2026-12-11): the release keeps growing; PR 509 into `main` waits for the owner's word when they call it done.
* A choice that is cheap to undo is decided on today's evidence and revisited only when a measurement shows a cost.

* Adopt when no regression: a measured winner with no trade-off becomes the default without asking. Bring the owner
  only trade-offs and changes outside the rig. What the owner proposes needs no permission to be queued and tested, and
  the numbers for its test are ours; but it is evaluated like any other idea, and where theory or evidence points
  against it, say so plainly ("I can make mistakes and my points many times are not the best ones", 2026-12-01).
* A floated idea ("what if…") gets a comparison, not an implementation. A leaning is not a decision; never write
  "agreed" for the owner's choice.
* Evaluate, don't assert: survey the options first, then a sourced theory and a pre-registered protocol, the
  empirical part in a separate session. Every verdict carries its scope: the cells tested, the fixtures and their
  limits (few fixtures: three DBT volumes timed, no breast cine), and what lies outside.
* Direction, not destination: no fixed targets; a design shows what decides each choice across a band and stays
  switchable.
* Product direction, settled: scope is breast ultrasound and DBT, stacks first; the final image is bit-exact
  (lossless), and comparison content and encoding are not levers; the target is a phone on a lossy wireless link,
  and both a faster fill and lower latency count; a low-resolution preview is never re-proposed (the preview is a
  tiny full-size frame); comparisons use client telemetry only; the device kit is kept and reusable.

**Merges and the repository.**

* A merge needs the owner's word naming it ("merge #N"), except where a queue's amendment gives a standing yes (phase
  2's was reviewed PRs into `claude/unified`, gate green, never `main`). Merges are `--no-ff` merges of the branch
  itself; nothing reaches `main` uncleaned or unreviewed. The work ledger never merges.
* Push any branch but `main` without asking. Branches and worktrees already merged may be removed without asking;
  anything else is named, file by file, and gets a yes first. No deletion by reading a general rule widely.
* PRs from the cloud only through `mcp__github__create_pull_request` (`gh` is refused there); a routine's prompt
  forbids the merge tool and the "Generated by" footer.
* Routine prompts in plain ASCII; a prompt containing a `file:line`-style reference has been rejected by the API
  (bisect with `update` if a body is refused).
* The repository is public. No private product or vendor names, nothing about any deployment host, no person's
  schedule or details beyond the commit author, and no team activity (meetings, presentations, what is shown to whom
  and when): documents are about the project. Presentations are never pushed. On the owner's machine a commit hook scans for the forbidden terms;
  a cloud session has no such hook and no term list (it is never committed), so it writes in this project's own
  words and, when unsure, asks. Work for the private projects is not coordinated from here.

**Talking to the owner.**

* Explain in prose before asking: the background, the mechanism, the numbers, the cost, and what each option changes,
  in simple words; the owner learning is a goal. Never cram that into a question form. Lead with the theory, label
  each number source, theory, derived or measured, and show the comparison.
* Give commands, not conditions: a sequence handed over is complete from any state, fallbacks included. Anything
  needing sudo goes to the owner as a command. Tool plumbing is not asked about.
* Documents: essential, diagram-first, a claim with its proof chain on one screen, official sources quoted verbatim;
  extend the file that owns a subject. Summaries for discussion: plain monospace text, lists and pipe tables, about five screens,
  candidates first, expected then measured, clickable permalinks, methods as commands.

## Goal

Get finished, reviewed work from the lines into `main`, keep `main` deployment-ready, and keep the branch and PR set
small enough that every open item has an owner and a next step.

## State now (2026-11-09)

* `main` is at #319 (`patch_crate.sh` with `git apply`); before it, #184 (rustls 0.23.46, rustls-webpki 0.103.16,
  tokio 1.53.3 for RustSec advisories, 2026-10-26).
* About 230 remote branches and about 190 open PRs, nearly all drafts. The full table, with a proposed action per
  branch, is `docs/inventory-2026-11-09.md` on `claude/repo-inventory` (temporary, no PR; it is removed once the
  owner has decided).
* `claude/av1-unified-mainbase` is the de-facto integration branch: 62 commits ahead of `main`, 3 behind; 65 open PRs
  target it. Its product change is small (`client/decode/av1*.js`: one-pass merge on by default, a signed 8-bit range
  fix; two `ingest/` fixes); the rest is `lab/av1` and `docs/`.
* On 2026-10-30 the drafts were folded into one branch per line: `claude/core` (#250, client and native),
  `claude/line-server` (#254), `claude/line-hygiene` (#256), `claude/line-pacs` (#258, not for merge yet),
  `claude/line-viewer` (#255, parked). Most older drafts are carried by one of these and need closing, not review.
* **CI `deploy` fails on `claude/core`**: the root `Cargo.toml` lists `claude/core:client/native`, which
  `deploy/Containerfile` does not copy. `main` would stop being deployment-ready if `core` merged as it is.
* 89 open PR bodies carry a "Generated with/by" line and a session link, and many commits a Co-Authored-By trailer
  (listed in the inventory). New work must not add either (`CLAUDE.md` §Agents).

## Open (ordered)

1. The owner decides the inventory's proposed actions (merge, keep, archive, delete, close).
2. The demo path into `main` by 2026-11-13 ([`optimal-quality.md`](optimal-quality.md)), each step reviewed by a
   session that did not write it, gate and CI green:
   fix `core`'s image build → #289 into `core`, then #299, then #302 rebased → `av1-unified-mainbase` into `core`
   (resolving the four `client/decode/av1*` files once, instead of #303) and `main`'s newer commits → the demo
   branches → one approving review of #250 → merge with `--no-ff`.
3. The proposed order into `main` after that: `av1-unified-mainbase` ← `line-hygiene` ← `line-server` ← `core` ←
   `line-pacs`; `line-viewer` stays parked.
4. Where the archive index lives (33 `archive/*` tags exist, no index file on `main`; `docs/archive.md` is a candidate).
   2026-12-06: the general archive policy's trade-off (row ARCHIVE-POLICY-TRADEOFF, `docs/queue/ARCHIVE-POLICY-TRADEOFF.md`):
   history and a commit pointer by default, a tag only for work never merged or a named rollback point; the owner's word.
   2026-12-07: the record of discarded candidates and where their code is kept, a proposal (row DISCARDED-RECORD,
   `docs/queue/DISCARDED-RECORD.md`): one "Set aside" table in the owning `design.md`, permalinks; evidence always merged; the owner's word.
   Reviewed 2026-12-07 09:40 (DISCARDED-RECORD-REVIEW): the shape holds, the inventory is short of its sources (B1); DISCARDED-RECORD-FIX corrects it before the owner decides.
   Corrected 2026-12-07 09:48 (DISCARDED-RECORD-FIX): 25 rows, ten candidates only on seven unmerged branches (was five on four), six tags under P3 (b); DISCARDED-RECORD-FIX-REVIEW next.
   Re-reviewed 2026-12-07 10:12 (DISCARDED-RECORD-FIX-REVIEW): no blocker; eleven candidates, not ten, and three tags by P3's own rule (four with `frame-copy`), not six; the owner's three choices stand.
5. Strip "Generated by" lines from the PR bodies listed in the inventory; trailers stay in history unless the owner
   approves a rewrite.
6. The unification by merges (`docs/queue-merge-2026-11-15.md`): stage A merges exactly the frozen list of
   `docs/queue/MERGE-INVENTORY-2-report.md` §4 (2026-11-15 12:53 UTC); its §2 names one owner question (viewer commits
   riding in with `cine-no-skip`). The baseline every stage compares against: `docs/queue/MERGE-BASELINE-report.md`
   (2026-11-15; five tips, every gate OK, `unified-pacs` on its fourth attempt; a cargo target dir per worktree).
   Stage A2 (row MERGE-A-SERVER, 2026-11-15): `claude/merge-a-server` holds the server line's 11 branches merged into
   `claude/unified-server` (five by `-s ours`, call M1), the gate green, no test count lower; the product gains the
   two lab levers of `scroll-policies` (behind `lab-levers`), its downloader lab config, and `deploy-dry-run`'s page
   without a transport file. Its blind review (MERGE-A-REVIEW-SERVER, 2026-11-15, in PR 399's body): no blocker.
   Next: stage B once the client review is done with no blocker open.
9. **The two weeks' program** (`claude/work-ledger:docs/queue-2026-11-14.md`, PROGRAM-PLAN, 2026-11-19): its
   review (PROGRAM-PLAN-REVIEW, 2026-11-19, §Program review there) found four blockers, the first that no worker
   takes its rows; PROGRAM-PLAN-FIX (2026-11-19) closed the four in place and its minors (§Program review, *Fixed*):
   the client queue's worker now takes the program's rows when none of its own is due. PROGRAM-PLAN-FIX-REVIEW
   (2026-11-19, §Program review §Re-review) found each blocker closed and none open, two nits: the program runs.

## Unification (the owner, 2026-11-09)

Every build adds code paths, tests and terms; before the owner steps back from steering, the repository is unified so
that unsupervised work starts from one clear state. For the sessions that take it on, in order:

1. Decide the inventory line by line (§Open 1), then archive or delete what it settles (`archive/<name>` tag plus one
   index line).
2. One path into `main` (§Open 2–3), each merge reviewed by a session that did not write it; nothing else merges.
3. One name per concept: reconcile `docs/glossary.md` across the merged branches (e.g. *exact series*, *optimal
   quality*, *pairing*, *lossy series*), and rename in code where two names mean one thing.
4. One implementation per job: where two branches or two clients do the same work, keep one and record the other's
   removal; experiment flags that no line still uses leave `main`; lab code stays on its line branch.
5. Every line file in `docs/lines/` reflects the unified state; stale lines say so.

## Decisions (the owner's)

* 2026-10-03: push any branch but `main`; never force-push or rewrite pushed history.
* 2026-10-07: an independent product, fully MIT; author `dary-dc <crespoydelgado@gmail.com>`, no trailers.
* 2026-10-14: a work branch takes finished work only. 2026-10-17: every merge needs the owner's explicit word per PR.
* 2026-10-18: direction, not destination: designs show what decides each choice and stay switchable; test-only code
  stays out of product functions.
* 2026-10-28: wt-pacs's choices are the owner's; the PCS's are its team's, so the two may differ by design (XXH3
  here, BLAKE3 at the PCS).
* 2026-11-04: experiments live in a line branch while still used; `main` is deployment-ready only; a dropped
  experiment becomes an `archive/<name>` tag and one index line.
* 2026-11-09: nothing reaches `main` without review; the demo is built on `claude/core`.

## Pointers

`CLAUDE.md`, `README.md`, `scripts/gate.sh`; `claude/repo-inventory:docs/inventory-2026-11-09.md`; the line branches
above; `docs/merge-readiness.md`.
