State: done
started: 2026-12-11T12:50Z
heartbeat: 2026-12-11T13:04Z
by: local session t-wrk (the coordinator's brief of 12-11 ~12:40)
outputs: this file; docs/phone-rows/raw/2026-12-11/sitting-ranked/ (rows, setup checks, the sitting's record, its tools) as each cell lands
## Resume
2026-12-11 12:50 UTC: the rule below committed before any row. The kit's tree built and dry-run on the laptop
(§Setup). Next: HOST-LOCK the moment H2-ARM-RUN frees it (about 14:45 UTC), then §Procedure with the owner.

## Rule (committed before any row; not changed after the first row)

**Question.** Does the release with ranked streams and BBR (RANKED-ADOPT, merged into `claude/release-v0` at `6bb646a06`)
help or cost on a phone's real mobile link, where it was only measured on the cloud container's relay? Data only: no
verdict here; a blind review reads it from this rule.

**Arms**, interleaved within the sitting, never one block before the other:
* **B**: the server of `claude/release-v0` `62a084283`, the release before the merge (one shared stream, `cubic-restart`).
* **A**: the server of `54d92c0b6`, the release's head (a stream per frame, ranked; `bbr`).
* Both are the image workflow's `-stats` images of those commits (`ghcr.io/dary-dc/wt-pacs-server:<commit>-stats`: the path
  sampler on, so each session leaves its sent and lost bytes), run by the deploy at `621caeaa5` in host mode with the
  sitting's `--allow-origin` for the kit's pages (as the cellular sitting did); the same `web`. One arm on the host at a time,
  on the same ports, so the kit and its transport files do not change between arms. A switch is the `server` container
  recreated from the other image (about 20 s, healthy before the next block).
* **One client tree for both**: `54d92c0b6` with `claude/device-round-mobile` (`d4a2bc21d`) merged for the kit, locally
  (`aa8510d3d`, `$R/wt-ranked-sitting`): the merge changes no file of `client/`, `server/` or `common/`
  (`git diff --stat 54d92c0b6 HEAD -- client server common` empty), only the kit's hooks in `lab/viewer/levers.js`.
* **Setup check (a block counts for nothing without it)**: each arm's server banner, read after its start
  (`docker logs`): A `congestion=bbr` and a stream per frame, B `congestion=cubic-restart` and one shared stream; and a first
  open of each arm opening a session and filling (B's against the 54d92c0b6 client first).

**Cells** (the card's §The cellular sitting, only those ranked + BBR can move):
* **J** (step c; the jump wait): `filled` and `filling`, the Lossless press on frame 0 after or during the fill. The kit has
  no separate exact-frame-on-request cell: J's press *is* the exact frame on request (`release_round.py`'s `p0`).
* **T, D** (step b; the fill): T `webtransport` and `websocket`, D `view`, `exact`, `level`. T's `websocket` reaches the
  server's TCP 4433, which neither ranked streams nor the QUIC controller touch: **the in-sitting control** (expected a tie).
* **O, O-press** (step f; the short dropout, the case `cubic-restart` was chosen for), `--runs 2` a block: the outages of
  60 s and 10 s, never 300 s. Survival's O starts and ends on **Wi-Fi** (`survival.py`: start `wifi`, `off`, back to `wifi`):
  it reads recovery on the home Wi-Fi, not the mobile network.
* Left out: e (migration), I, H3, L, d (H1, H2), as the brief says.

**Order** (pre-registered): the mobile cells first, in blocks B, A, A, B: each block one invocation of
`release_round.py mobile` with `--cells J,T,D --pairs 3` into an OUT of its own (its own two warm-ups after each switch);
so 6 pairs of each cell per arm. Then a rest with Wi-Fi back on. Then survival in blocks A, B, B, A: each block
`survival.py phone --cells O,O-press --runs 2` into an OUT of its own; so 4 runs of each cell per arm (two of each length).
If the clock runs out, a whole pair of blocks (one of each arm) is left, never one arm's block alone; survival first. *Amended 2026-12-11 13:05 UTC, before any row (the coordinator)*: if the owner limits the data, O and
O-press go first, then T (the kit's `--cells D,J` for the mobile blocks), and J is kept. *Amended 2026-12-11 13:57 UTC, before any row (the owner: the data left
on the plan is not known, so the important things first)*: the mobile cells run **one cell at a time**, each in its own blocks
B, A, A, B (`--cells <cell> --pairs 3`, a warm-up pair after each switch, as before), in the order **J, D, T**; the data spent
(the phone's `rmnet_data*` received bytes) is told to the owner after each block, and the cellular part stops between
blocks at the owner's word, a cell left whole or not begun. Survival (O, O-press) starts and ends on Wi-Fi, spends no mobile
data, and runs after the mobile cells as before. The reading and the noise are unchanged; each cell's pairs come from its own
four blocks. *Amended 2026-12-11 17:00 UTC, before any counted row (the kit's arithmetic, found at the setup
check)*: `release_round.py` gives a cell only whole blocks of its arms (`allot`: `n - n % len(arms)`), so `--pairs 3` is 2
pairs for J and T (two arms) and 3 for D (three). J and T run `--pairs 4` a block (8 pairs an arm), D `--pairs 3` (6).

**Bytes on the wire per visit**, per arm:
* the server's: each QUIC session's `closed: true` path row (UDP bytes sent with retransmissions, lost bytes and packets),
  copied out of the container before each switch, joined to the opens by time;
* the host's: its default interface's transmitted bytes, sampled each second (times and counts only; no interface name),
  summed over each open's span: what the host put on the wire for that open, the WebSocket's included;
* the phone's, if `adb shell cat /proc/net/dev` is readable at the start: its mobile interfaces' received bytes each second,
  summed over each open's span (what the carrier counted towards the phone); else said so and left out.

**Reading** (the kit's own rule, `release_read.py`, applied across arms instead of within a cell): for each cell, each of
its arms and each measure the kit reads (first picture, fill of the window, the scroll's waits, Lossless on frame 0) and
each byte count, the k-th open of A paired with the k-th open of B in block order; the paired difference A − B, its
median's interval from order statistics (at least 95 %, needs six pairs, else "not decided"). The floor `matters` is the
larger of the kit's (a tenth of B's median, or its fixed floor for waits and counts) and **last night's spread** of that
arm and measure (the cellular sitting's rows, `docs/phone-rows/raw/2026-12-10/sitting-cellular/c-J/mobile-b-and-c.jsonl`,
six opens each: the larger of 1 − min ÷ median and max ÷ median − 1, × B's median), listed in §Noise below.
* **a help**: the interval wholly below −matters (A lower: sooner, fewer bytes);
* **a cost**: the interval wholly above +matters;
* **a tie**: the interval inside ±matters; anything else not decided.
* Survival (4 runs an arm, no interval): each run's own readings (`noticed`, `back`, withheld, the fill completed, `fillMs`)
  listed by arm, the medians beside; **a cost** is any withheld frame or incomplete fill in A's runs, or A's every `back`
  above B's every `back`; **a help** the reverse; otherwise not decided at this count.
* Opens that fail are counted per arm and listed; a pair with a failed open leaves the comparison for that pair; **any
  failure of A where B had none in the same block is a cost by itself** ("did not decode", an error).

**Noise** (last night's spread, the cellular sitting's six opens a measure; B's own spread tonight is beside it in the read):
T webtransport fill 0.95-1.07 (7 %), first picture 0.87-1.11 (13 %); T websocket fill 0.75-1.20 (25 %), first picture
0.80-1.14 (20 %); D view fill 0.88-1.24 (24 %), first picture 0.77-1.34 (34 %); D exact fill 0.96-1.15 (15 %); D level fill
0.88-1.06 (12 %); J filled Lossless 0.96-1.06 (10 %), fill 0.91-1.02 (10 %); J filling Lossless 0.87-1.11 (13 %), first
picture 0.98-1.05 (10 %). Scroll waits: the kit's fixed floors (a refresh, 17 ms; one step).

**Predicted** (*theory*, from RANKED-ADOPT's relay rows, `claude/ranked-adopt:lab/ranked-adopt/verdict.txt`; the relay is not
this link, and which of its forms this carrier resembles is not known): on a lossy or deep-queue link, the jump ×0.08-0.48
(here J's `filling` Lossless) and the fill ×0.16-0.70 (T `webtransport`, D's fills, J's fills); on a clean link, ties;
T `websocket` a tie on every link (the control); bytes sent up to ×2 under random loss, about half of them lost (LOSS K:
28.8 MB sent, 13.6 lost, against 14.4 and 0.16), near ×1 where the link loses little. Survival: no relay row measured a
dropout under `bbr` (RANKED-ADOPT §Result 3, 6): no sourced prediction; recorded.

**Never claimed**: one phone (Galaxy S23, Android 16, Chrome 158), one carrier at one place and hour (LTE last night; the
radio's own state per open in the rows), one host (the lab host: 2 vCPU, its path's cap about 53 Mbit/s each way,
`docs/transport/evidence/host-ceiling.md`; nothing here past it), the `-stats` builds (the path sampler on in both), one
DBT series family (`dbts_b1`: view `q8-g8`, exact, level), 6 pairs a mobile cell and 4 runs a survival cell an arm; the
page from the laptop over USB (`adb reverse`), so only the sessions cross the carrier.

## Procedure

1. **HOST-LOCK** taken when H2-ARM-RUN frees it; `lab-host/jobs`' head printed (again at the end; no runner job between).
2. **The host**: the state found written (image, mode, stats); `dbts_b1-level` present and served; both arms' images pulled;
   the override files in the host's `/tmp/sitting-ranked/` (an arm's image and the sitting's `--allow-origin`); the transmit
   sampler started; B up, its banner read.
3. **The phone** (the owner plugs it in and unlocks it once): settings written before, then: screen timeout maximum,
   `stay_on` 7, power saving off, DND on, brightness 1; Chrome restarted on `about:blank`, one tab; the watcher on; the
   phone's counter sampler on if readable.
4. **Setup check**: one open of B, then of A, against the 54d92c0b6 client (`release_round.py mobile --cells T --pairs 1`
   into a check OUT, not counted), each arm's banner read.
5. **Mobile blocks** B, A, A, B (Wi-Fi off, data on), a switch between each; each block's rows, the path rows and the
   samplers' lines copied and pushed after it.
6. **Rest** ≤ 33 °C, Wi-Fi on.
7. **Survival blocks** A, B, B, A; the same copying.
8. **The end**: the host put back as found (the server recreated as the deploy has it, the override removed, the sampler
   stopped, `/tmp/sitting-ranked` removed), the phone's settings put back from the before file and checked, HOST-LOCK freed
   with one line; the coordinator told.

## Setup

* **The kit's tree** (12:46-12:48): `$R/wt-ranked-sitting`, `54d92c0b6` with `claude/device-round-mobile` `d4a2bc21d` merged
  (`aa8510d3d`; one conflict, `docs/lines/client.md`, taken as 54d92c0b6's; nothing of `client/`, `server/`, `common/`
  changed). The kit's tests pass there: `release_round_test`, `survival_test`, `release_read_test` (Python), 18 Node tests.
* **The dry run** (`release_round.sh dry mobile`, 12:53-13:04; its stand-in server built from this tree, so arm A's, behind
  the kit's LTE-like relay, headless Chromium in Playwright's image): both warm-ups and 7 of 7 pairs ok (D 3, T 2, J 2), no
  failed open. B's server against this client is first met at step 4. The first try (12:48) stopped silently at the dev
  certificate: the stand-in path does not set `OPENSSL=` as the real path does, and the laptop has no `openssl`; run again with
  it set. The kit runs its cells in its own priority order (D, T, J), whatever `--cells` lists.
* **The reader** (`tools/ranked_read.py`) run on the dry run's rows copied into all four blocks: every measure a tie, as
  identical rows must give.
* **Images**: `ghcr.io/dary-dc/wt-pacs-server:<commit>-stats` exists for both arms (the registry answered 200 for both).
* **Banners**: both commits print `transport=congestion=<…>` at start when the controller is not plain cubic (B
  `cubic-restart`, A `bbr`, their defaults); neither prints its stream mode, which is the commit's (B one shared stream, A
  ranked streams only).
* **The phone** (13:54, on the laptop's USB, charging): SM-S911B, Android 16, Chrome 158.0.8127.107, 92 %, 29.5 °C.
  Before (`$R/phone-settings-before-ranked.txt`): brightness auto (156), timeout 30000, `stay_on` 0, `low_power` 1, zen 0,
  Wi-Fi 1, data 1. Set: timeout maximum, `stay_on` 7, `low_power` 0, DND on, brightness 1 (manual). `/proc/net/dev` reads
  over `adb`: the mobile counters are `rmnet_data*` (the IP sessions; `rmnet_ipa0` is their aggregate and is not added).
  Locked (always-on display) until the owner's unlock at the start.
* **The owner's part**, plain text: `/home/dardev/phone-round-2026-12/ranked-sitting-owner.txt` (not in the repository).

## Cells

| block | arm | cell(s) | start UTC | end UTC | rows | battery °C start/end | notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| the host taken | | | 16:46 | | | | HOST-LOCK from H2-ARM-RUN at the owner's word (16:39), its job `20261211-1619-h2r-a2b` cut, void. The runner service stopped (it was active, enabled); the helper's `clear` and `route-clear`; H2's nginx (`wt-pacs-h3`) removed; after: the default `fq 0:` root, no `proto 122` route, no job process; `running/20261211-1619-h2r-a2b` left (the runner answers it `crashed` at its start). Found under the job: the deploy `54d92c0b6` host mode, no stats (H2-ARM-RUN's `20261211-1223-h2r-deploy`), with the cut job's own arm override (`--congestion cubic-restart`, a file in the job's `/tmp`): the end puts back the deploy, not the job's override. `lab-host/jobs` at `e9a0773b4`. |
| the phone | | | 16:47 | 16:59 | | 31.4 | adb lost at the owner's unlock (16:47): not on USB at all (`lsusb`), back after the owner re-plugged the cable (16:59). Chrome restarted on `about:blank`; two round tabs left from earlier rounds closed over DevTools, the owner's own tab untouched. Watcher (`$R/watch.sh`) and `tools/phone-bytes.sh` on. |
| setup check B | B | J, 2 pairs, not counted | 17:00:24 | 17:01:55 | `check-B/` | 31.2 / 33.0 | banner `transport=congestion=cubic-restart`; warm-ups and 2 pairs ok, no failure; 70 MB on the phone's mobile counter; 30 path rows. The kit gives whole blocks only (`--pairs 1` planned 0): the amendment above |
| setup check A | A | J, 2 pairs, not counted | 17:02:17 | 17:03:47 | `check-A/` | 33.5 / 34.3 | banner `transport=congestion=bbr`; warm-ups and 2 pairs ok, no failure; 70 MB |
| J1-B | B | J, 4 pairs | 17:15:10 | 17:28:14 | `J1-B/` | 33.6 / 34.1 | started at 33.6 °C, over the card's 33 (the phone held there for 10 min, screen on, charging): said so; adb lost at the round's start and back after an `adb kill-server` (17:25:59; the phone still on USB, MTP mode), the round going on by itself: about 10 min idle before its warm-ups; no failed open |
| J2-A | A | J, 4 pairs | 17:28:26 | 17:30:54 | `J2-A/` | 34.1 / 36.7 | no failed open |
| J3-A | A | J, 4 pairs | 17:31:05 | 17:33:34 | `J3-A/` | 36.7 / 37.9 | no failed open; then held 17:33-17:37 to 36.0 °C (`tools/host-arm.sh`'s hold) |
| J4-B | B | J, 4 pairs | 17:37:17 | 17:40:11 | `J4-B/` | 36.0 / 38.2 | **reached 38.0 °C at 17:39:32, the card's stop, with one pair left: run to its end so that B keeps its 8 pairs** (peak 38.2 at 17:40:14, after its last open); no failed open. The cell J whole: 579 MB on the phone's mobile counter since 16:59 (both setup checks' 140 MB included) |
| the data | | | 17:59 | 18:09 | | | D1-B spent 625 MB, D2-A 640 MB (1 844 MB since 16:59); D3 held at the host before it started and the owner asked: **"u may continue without worrying for the data up to 10GB"** (18:09). D whole, then T, then survival |
| D1-B | B | D, 3 pairs | 17:50:16 | 17:54:42 | `D1-B/` | 33.4 / — | held from 17:40 to 33.4 °C first (`tools/cool.sh`); no failed open; 625 MB |
| D2-A | A | D, 3 pairs | 17:54:53 | 17:59:07 | `D2-A/` | 35.3 / — | no failed open; 640 MB. The hold to ask the owner about the data was set a few seconds after this block began, so it held D3 |
| D3-A | A | D, 3 pairs | 18:10:04 | 18:14:13 | `D3-A/` | 31.5 / 34.1 | no failed open; 635 MB |
| D4-B | B | D, 3 pairs | 18:14:25 | 18:18:53 | `D4-B/` | 34.1 / — | no failed open; 610 MB. Cell D whole: 3 089 MB since 16:59 |
| T1-B | B | T, 4 pairs | 18:21:39 | 18:24:52 | `T1-B/` | 33.2 / 35.1 | no failed open; 222 MB |
| T2-A | A | T, 4 pairs | 18:25:03 | 18:28:12 | `T2-A/` | 35.1 / 35.4 | no failed open; 225 MB |
| T3-A | A | T, 4 pairs | 18:28:23 | 18:31:34 | `T3-A/` | 35.4 / 35.6 | no failed open; 221 MB |
| T4-B | B | T, 4 pairs | 18:31:45 | 18:34:55 | `T4-B/` | 35.6 / — | started 0.1 °C over the 35.5 hold (the switch reached the host a moment before the hold was set); no failed open; 223 MB. The mobile cells whole: **3 980 MB** on the phone's mobile counter since 16:59. Wi-Fi back on at 18:35 |
| s1-A | A | O, O-press, 2 runs each (60 s, 10 s) | 18:38:05 | 18:42:33 | `s1-A/` | 33.4 / — | Wi-Fi; every run owed at t0, 0 withheld, every fill completed; O `noticed` 5 825 and 5 791 ms, `back` 95 474 and 15 740 ms |
| s2-B | B | O, O-press | 18:42:50 | 18:47:42 | `s2-B/` | 33.3 / — | as s1-A; O `noticed` 5 815 and 5 861 ms, `back` 100 286 and 35 051 ms |
| s3-B | B | O, O-press | 18:47:55 | 18:52:31 | `s3-B/` | 32.3 / — | as s1-A; O `noticed` 5 853 and 5 766 ms, `back` 92 374 and 26 331 ms |
| s4-A | A | O, O-press | 18:52:43 | 18:57:18 | `s4-A/` | 32.4 / 32.1 | as s1-A; O `noticed` 5 817 and 5 845 ms, `back` 102 552 and 15 372 ms. O-press: the fill done before each outage in every run (`noticed`, `back` empty), as the cellular sitting's. No mobile data spent by survival (the counter unchanged at 3 980 MB) |
| the end | | | 18:57 | 18:59 | `host-tx.log`, `phone-bytes.log`, `check-B/`, `check-A/` | 32.1 | the phone: settings put back from the before file and checked (brightness auto, read 152 where it was 156: auto mode's own); round tabs closed, the owner's tab untouched; `adb` port maps removed; the phone sampler stopped (6 218 samples). The host: the last path rows kept; the server recreated as H2-ARM-RUN's deploy had it (`54d92c0b6`, `compose.yml` + `compose.host.yml`, its own command, no stats, healthy; the cut job's override not put back); the transmit sampler stopped (7 721 samples: `utc_ms bytes`, nothing else); `/tmp/sitting-ranked` removed; the runner service started 18:58. `lab-host/jobs` moved during the sitting (`e9a0773b4` → `0f53d11a9`): H2-ARM-RUN's worker posted `20261211-1805-h2r-back` at 18:05 (`deploy.sh 621caeaa5 host stats`), unrun while the runner was stopped; at its start the runner answered `20261211-1619-h2r-a2b` `crashed` (void) and ran `-1805-h2r-back` (18:58:19-18:58:40, exit 0): **the host ends at `621caeaa5` host mode with stats**, the state before H2-ARM-RUN. No runner job ran during the cells |

## Result (data only: the verdict is a blind review's, by §Rule)

1. **Ran** 16:46-18:57 UTC, the host held throughout (taken from H2-ARM-RUN at the owner's word, its job void). Arms by their
   banners: B `congestion=cubic-restart` (`62a084283-stats`), A `congestion=bbr` (`54d92c0b6-stats`); one client tree
   (`aa8510d3d`: `54d92c0b6` and the kit). Setup checks passed for both before any counted row.
2. **Counted**: J 4 blocks (B, A, A, B) × 4 pairs, D 4 × 3, T 4 × 4: 8 pairs of J and T an arm, 6 of D, each with two warm-ups
   a block; survival 4 blocks (A, B, B, A) × O and O-press × 2 runs (60 s, 10 s): 4 runs of each an arm. **No open failed in
   any block** (100 counted opens and 24 warm-ups; `tools/ranked_read.py` reads 50 an arm in whole pairs). Survival: every run
   owed at t0, 0 withheld, every fill completed.
3. **Bytes**: the phone's mobile counter 3 980 MB for the mobile cells and both checks (J 440, D 2 510, T 890, checks 140, by
   block); the server's path rows per block (`<block>/path.jsonl`: each QUIC session's `sent_bytes` and `lost_bytes` at its
   close), the host's transmit counter each second (`host-tx.log`), the phone's each second (`phone-bytes.log`: mobile
   `rmnet_data*`, Wi-Fi `wlan*`).
4. **Departures from the card, each said in its row**: J1 started at 33.6 °C (the card's start is 33); J4 reached 38.0 °C, the
   card's stop, with one pair left and ran to its end (peak 38.2); T4 started 0.1 °C over the 35.5 hold. Holds between blocks
   (`tools/cool.sh`) kept the rest under 38. adb dropped once (J1's start; the round waited ~10 min and went on by itself).
   The data question held D3 for 10 min (17:59-18:10), the owner's word then up to 10 GB.
5. **The reading**: `python3 docs/phone-rows/raw/2026-12-11/sitting-ranked/tools/ranked_read.py <the kit's tree> docs/phone-rows/raw/2026-12-11/sitting-ranked`
   (the kit's tree: `54d92c0b6` with `claude/device-round-mobile` merged, for `lab/devices/release_read.py`); not run into
   this file, not judged here.
6. **Fixtures and limits**: one phone (Galaxy S23, Android 16, Chrome 158.0.8127.107) on the laptop's USB charge, brightness
   1; one carrier at one place, 16:59-18:35 UTC, LTE as the rows' `device` fields say per open; one host (2 vCPU, the path's
   cap about 53 Mbit/s each way; nothing here past it), the `-stats` builds of both arms; `dbts_b1`'s view `q8-g8`, exact and
   level series only; 8 or 6 pairs a mobile cell an arm, 4 survival runs a cell an arm, n too small for an interval there;
   survival on the home Wi-Fi only; the phone warm (31.5-38.2 °C) through the mobile cells.

**For the owner, in plain words**: the phone ran the release from before this morning and the release now, taking turns on
the lab machine, through about two hours: the jump to the exact frame, the three ways of filling, the WebSocket against our
transport, and two dropouts on Wi-Fi. Nothing failed in either version, and no frame was ever held back after a dropout. It
spent about 4 GB of mobile data. Which version was faster, and what BBR costs in data, is read by a separate review from the
rule written before the start.
