# The next phone round: one run card

Written 2026-12-07 by the round's preparation, from every phone cell written so far. **The phone**: the owner's Galaxy S23
(SM-S911B, Android 16; Chrome last recorded as 158 on 2026-12-03, `claude/view-feel:docs/phone-rows/view-feel.md`; record the
version at the start). **The host**: the owner's laptop, on the same home Wi-Fi, the phone on USB. **The link**: that Wi-Fi;
nothing impaired. Nothing here is claimed past this phone, this laptop and this link. Every time below is *stated* by the
cell's own document unless marked *derived* (by this card, from rounds × a run's time) or *not stated*.

*Corrected 2026-12-07, before any phone row*, from the card's review: the day-before block now builds into one folder with
absolute paths every cell uses (it did not meet the cells' commands); cell 11 reads its renderer by process id, PSS and RSS, after
the scroll and after `about:blank`, and runs W 63; cells 9–10's start reading is the session's dial, which crosses the Wi-Fi (the
metadata fetch crosses USB); the colour cells have commands and a place; the lessons say which cells read `adb` during a run. The
replaced text is quoted as *Was* where it carried a claim.

*Corrected again 2026-12-07, before any phone row*, from the correction's review: cell 11 names its renderer by each renderer's CPU
read through `adb` and refuses a tie (Android likely hides that CPU from Chrome); cells 4–5 run with the lab's venv first on `PATH`
(their first script needs `numpy` and `pydicom`); the day-before block checks its tools and stops at its first failure; cell 3's
round counter no longer overwrites `R`; cell 9's path samples and cell 11's time corrected.

*Completed 2026-12-08, before sitting 2* (PHONE-CARD-COMPLETE): the cells built on 12-07 and reviewed with no blocker open are
folded in at their reviewed commits: protocol B's cells P, F and M; the software arm of cells C and M; the DBT view at G 8; the
WebGPU depth probe; the colour cells' decoder named per load (their hand-kept device log replaced); the window's sliding arm. The
sittings are recounted (§The sittings). Two cells are left out and named (§Not in this round). Cells 1–4 and 6, sitting 1's, are
unchanged: sitting 1 runs them at the commits the table gave before this completion.

## The sittings

| sitting | cells, in order | time with rests | state |
| --- | --- | --- | --- |
| 1 (12-08, afternoon) | 1, 2 at G 1, 3, 4, 6, at the commits of §What runs (`85e4ea1d8`, `f0a48b5ff`, `bbcc5f7c5`) | about 1 h 50 min (*derived*: the table's 1–4 and 6 with their rests) | done 12-08 18:38 (`docs/queue/PHONE-ROUND-SITTING-1.md`); no cell to repeat |
| 2 (12-08, evening) | **5** on `uscine_crc1` with the software arm; **P, F, M**; **2 at G 8**; **GPU** (WebGPU); C3 if it fits | about 2 h 30 min to 2 h 50 min (*derived*, below) | done 12-08 21:27 but C3 (`docs/queue/PHONE-ROUND-SITTING-2.md`: `_android` needs a Chrome flag); no cell to repeat |
| 3 | 5 on `uscine_crc2` and `uscine_crc3`; C1–C3 (C3 if sitting 2 did not reach it) | about 1 h 20 min (*derived*: 60 min and two rests; *was* 2 h with C1–C3) | laid out for 12-08 night (§Sitting 3, below); C1–C3 left out, the flag stays off |
| 4 | 7; 8; 9–10; 11; 12, the sliding arm, right after 11 | about 3 h 15 min (*derived*: 40 + 30–60 + 20 + 35–50 + 8 min and four rests) | not scheduled |
| cellular | T, D, J (the mobile round); H1, H2; migration; then O, O-press, L, I, H3 as time and data allow | about 2 h 50 min for T to migration, 2 h 40 min more for the rest (*derived*, upper bounds) | laid out 2026-12-09 (§The cellular sitting); needs the host's level series first (its step a) |

**Sitting 2, in order** (the owner's order, Amendment 27: what decides the ultrasound view first, then the DBT view at G 8, then
what fits). Each line's time is its cell's own, as the table below labels it; the sum is *derived*.

| step | cell | phone state | time |
| --- | --- | --- | --- |
| a | re-pin the worktrees, units for G 8 (§Before sitting 2; the laptop only, while the phone cools from sitting 1) | — | — |
| b | 5, cell C on `uscine_crc1`: copy, frame and the software arm, 3 rounds | charger, DND, power saving off | 30 min |
| | rest | | 10 min |
| c | P, then F, then M (M with the software arm S) | same | 4 + 6 + 30 min |
| | rest, then the charger off, 5 min idle on battery, ≤ 33 °C | | 15 min |
| d | 2 at G 8 alone (`&g=8`), 8 rounds | battery, 5 min idle | 15–30 min |
| | rest, charger on | | 10 min |
| e | GPU, the WebGPU depth probe: the planted run, 2 rounds | charger, DND | ~10 min |
| f | only if 15 min are left: C3, the 10-bit limited form's cost (its forms made on the laptop in step a) | charger, DND | ~10 min |

That is 95–110 min of cells and 35 min of rests; with the re-pinning, the planted runs, the fresh starts and the Enter prompts,
about 2 h 30 min to 2 h 50 min (*derived*). If the clock runs out, a step is left whole to the next sitting, never cut inside a
cell: f first, then e. What sitting 2 leaves is the rows 3 and 4 above.

### Sitting 3 (amended 2026-12-08 22:20 UTC by PHONE-NEXT-VALUE, before any of its rows)

Chosen by value per phone minute among what is ready tonight (`docs/queue/PHONE-NEXT-VALUE.md` holds the ranking of every run
left and why the others wait). Data only, as sittings 1 and 2: no decision. Its cells are unchanged; only the clip changes.

| step | cell | phone state | time |
| --- | --- | --- | --- |
| a | the laptop only, while the phone rests: `uscine_crc2` and `uscine_crc3` fetched and their forms made | — | a few minutes |
| — | **before any Chrome cell, ask the owner about their tabs**: `hwclip.py`'s `close()` still closes every tab (PHONE-KIT-FIX (c) not landed) | — | — |
| b | 5, cell C on `uscine_crc2`: the planted draw, then 3 rounds | charger, DND, power saving off | 30 min (*measured* on `uscine_crc1`, 19:09:54–19:39:53) |
| | rest, ≤ 33 °C | | 10 min |
| c | 5, cell C on `uscine_crc3`: the same | same | 30 min |
| | rest, ≤ 33 °C | | 10 min |
| — | ~~d, C1–C3~~ **left out** (the owner, 12-08 22:21 UTC: the Chrome flag stays off); C1–C3 wait for a later card | — | — |

About 1 h 20 min (*derived*). If the clock runs out, c goes whole to a later sitting, never cut inside a cell. Step b and c, in `$R/wt-us-element` at `fb73ee025` through `in.sh`, stdin `/dev/null`, `sitting2.sh 5`'s own lines with
the clip changed (one clip an invocation, each into its own folder):
```bash
CLIP=uscine_crc2   # then uscine_crc3
C5=$ROWS/hwclip-copies-$CLIP
python3 lab/av1/fetch_data.py lab/av1/data.json "$DATA" $CLIP && python3 lab/devices/hwclip.py forms "$BUILD" "$DATA" "$C5/forms" $CLIP   # step a
python3 lab/devices/hwclip.py run phone "$C5/copies-mutate" "$C5/forms" "$DATA" $CLIP --rounds 1 --query "cell=copies&mutate=draw&seconds=2" \
  && python3 lab/devices/hwclip.py copies "$C5/copies-mutate" --expect draw
python3 lab/devices/hwclip.py run phone "$C5/copies" "$C5/forms" "$DATA" $CLIP --rounds 3 --query "cell=copies&seconds=90" \
  && python3 lab/devices/hwclip.py copies "$C5/copies" --expect phone
```
What it decides: whether cell 5's order on `uscine_crc1` (today's software path cheaper in CPU than either hardware draw, beyond
the A/A spread) holds on the other two clips, which `docs/design/view-decision-2026-12.md` §1 names as what keeps its verdict on W
provisional. It does not re-measure the player (E): the player against today's path is protocol C's, not this card's.

## What runs, in order

The order keeps the setups together and the heat apart: the two cells that want the phone **on battery after five minutes
idle** first, while it is cool; then the phone on its charger, the cells that drive Chrome by `am start` and force-stop it;
then the colour cells, which start Chrome themselves through Playwright's `_android` (so they sit with the force-stop cells,
never beside a DevTools cell); then the cells that drive Chrome over DevTools (`adb forward tcp:9222`), on the charger. Between
blocks, and wherever *rest* is written: ten minutes, screen off, until the battery reads ≤ 33 °C (`view-feel.md` §5's cool rule).

| # | cell | branch at | phone state | ports | phone time |
| --- | --- | --- | --- | --- | --- |
| 1 | hardware cost split (`docs/decode/hardware.md` §22.3) | `claude/hardware-table` `85e4ea1d8` | battery, 5 min idle | 8765 reverse | 5–10 min |
| | rest | | | | 10 min |
| 2 | DBT view on the hardware decoder (§23.2) | `claude/hardware-table` `85e4ea1d8` | battery, 5 min idle | 8765 reverse | 15–30 min |
| 3 | cold read (`docs/client/evidence/cache-options.md` §7.5) | `claude/cache-cold-read` `f0a48b5ff` | battery | 8443 reverse | ~10 min (*derived*: 6 rounds of a 48-frame write, a read in a new process, two `dd`) |
| | charger on; rest | | | | 10 min |
| 4 | protocol A, the clip through WebCodecs `prefer-hardware` (`docs/design/us-element.md` §5) | `claude/us-element` `bbcc5f7c5` | charger, DND, power saving off | 8791 reverse, 9223 forward | ≥ 7.4 min paced playback (*derived*: 8 rounds × 2 forms × 4 runs × 222 frames ÷ 32 fps) plus starts; ~15 min |
| 5 | cell C, copies, CPU and memory (§5.1), with the software arm (§5.1 *The software arm*) | `claude/us-element` `fb73ee025` | same | same | 30 min a clip, 90 min for three (*stated* §5.1; *was* 54 min, 18 a clip, before the software arm); one clip an invocation, `uscine_crc1` in sitting 2 |
| | rest | | | | 10 min |
| 6 | cell S, the element's steps and seeks (§6) | same | same | same | *not stated*: 21 opens of ~380 moves; ~30 min (*derived* from the dry run's 2 min for 3 opens, at a phone's slower start: an assumption) |
| | rest | | | | 10 min |
| C1 | colour against our painted frame (`element-colour-match.md` §1) | `claude/us-element` `fb73ee025` (*was* `bbcc5f7c5`: the decoder per load and its summary's fix since) | charger, DND | 8723 reverse; `_android` | *not stated*; ~10 min (*derived*: the cloud run's 19 loads a round × 2 rounds, at an assumed 10–15 s a load on the phone) |
| C2 | the grey range, element and WebCodecs under each hint (§5.5) | same | same | same | *not stated*; ~15 min (*derived*: 42 loads a round × 2 rounds, assumed 10 s each) |
| C3 | what the 10-bit limited form costs (§6.1) | same | same | same | *not stated*; ~10 min (*derived*: 8 cost loads and the ramp's a round × 4 rounds, assumed 15 s each) |
| | rest | | | | 10 min |
| 7 | revisit cost (`docs/client/evidence/revisit-cost.md` §3) | `claude/revisit-cost` `621130bb0` | charger, screen on | 9222 forward; 8770–8771 reverse; UDP 4433, 4434, 4443, 4444 | ~40 min |
| 8 | held writes (`held-writes.md` §3) | `claude/held-writes` `6dfa74729` | same | 9222; 8774–8775 reverse; UDP 4433, 4434 | 30–60 min |
| | rest | | | | 10 min |
| 9 | the first picture by link, Wi-Fi near (`preview-vs-preview.md` §13.6) | `claude/preview-vs-preview` `59bcc0998` | same, the phone by the router | 9222; 8765 reverse; UDP 4433–4435 | ~10 min (*derived*: 36 loads of ~15 s) |
| 10 | the same, Wi-Fi far | same | the phone in the far room | same | ~10 min (*derived*) |
| 11 | window size (`window-size.md` §4: W 8, 15, 30, 50, 63 and the A/A, G 1 and 8) | `claude/window-size-trade` `72819d6cd` (*was* `cdff6490a`: the sliding arm's counters since, the latency arms re-run) | same | 9222; 8770–8771 reverse; UDP 4433, 4434, 4443, 4444 | ~35–50 min (*derived*: 4 rounds × 2 G × 6 arms = 48 visits at the headless dry run's 39–42 s, *measured* with the 15 s exit wait and the 5 s blank, plus the phone's slower decode, not known; *was* "48 visits of ~60 s", unsourced, and before it "~40 min (4 rounds)", W 63 left out) |
| 12 | the window's sliding arm (`window-size.md` §4: S-transfer twice, S-shared last) | `claude/window-size-trade` `72819d6cd` | same, after cell 11 | 9222; 8770–8771 reverse; UDP 4433, 4434 | 7–8 min (*measured* 439 and 518 s for the three visits headless; the phone's decode not known) |

The cells added on 2026-12-08, run in sitting 2 (§The sittings):

| # | cell | branch at | phone state | ports | phone time |
| --- | --- | --- | --- | --- | --- |
| P | the element's frames over three loops (`us-element.md` §6) | `claude/us-element` `fb73ee025` | charger, DND, power saving off | 8791 reverse, 9223 forward | ~4 min (*derived* by its build, at an assumed 5–8 s a fresh Chrome start) |
| F | the first picture, element against W (§6) | same | same | same | ~6 min (*derived*, the same) |
| M | 90 s of looping: CPU and PSS, E, W and S (§6, §5.1) | same | same | same | ~30 min (*stated* §5.1: 18 opens of 90 s; *was* 21) |
| 2·G8 | the DBT view at G 8 on the hardware decoder (`hardware.md` §23.4) | `claude/hardware-table` `bff4f67a0` | battery, 5 min idle | 8765 reverse | 15–30 min (*derived*: §23.4's 30–60 min for both G, run here at G 8 alone) |
| GPU | WebGPU's external texture on a 10-bit frame (`us-element.md` §2 item 3) | `claude/us-element` `fb73ee025` | charger, DND | 8791 reverse, 9223 forward | ~10 min (*theory* by its build: 2 min a round, 2 rounds and the planted run) |

No two cells run at once, so no two bind a port together: cells 4, 5, P, F, M and GPU share 8791 and 9223 one after another; 1, 2
and 9–10 share 8765 the same way.

**Total, before this completion**: about 6 h 30 min of the phone with the rests (*derived*), so **two sittings**: cells 1–6 (about 2 h 45 min), cells
C1–C3 and 7–11 (about 3 h 45 min; *was* "cells 7–11 (about 2 h 30 min)", before the colour cells and W 63). Cells 7, 8 and 11 bind
the same UDP ports: one at a time, never at once.

## The cellular sitting

*Added 2026-12-09 by PHONE-HOST-CELLS, before any of its rows.* The cells that need a host on the internet and the phone's own
mobile network, in the order of what each decides per phone minute: goal 1's transport items T6 (the carrier) and T11 (the
delivery) first, then the handovers and migration, then the rest of survival as time and data allow. **The phone**: the same
Galaxy S23, its SIM with data, on USB (the pages come over `adb reverse`, so a radio switched off cuts the sessions, never the
page). **The host**: the owner's lab host, named only as `$HOST`; nothing about it is written in this repository. **The link**:
the phone's mobile network and the home Wi-Fi, as the phone finds them. Data only, as sittings 1 to 3: no decision. Nothing is
claimed past this phone, this host, this carrier at this place.

**The kit runs from `claude/phone-host-cells`** (`5c98c4978`): `claude/release-v0` `4c07d34da` with `claude/device-round-mobile`
merged, so the phone runs the V0 client (*was*, in each cell's own document: the kit's branch, whose client is the release of
12-03; the loopback of 12-06 copied the kit over the 12-07 release by hand). The merge changes no file of `client/` or `server/`.
Checked here, *measured* on loopback only (`docs/phone-rows/raw/survival-loopback-2026-12-09/` on that branch; one run a cell,
headless Chrome 158, a synthetic 82 MB series, the kit's 8 Mbit/s relay): H1 noticed at 3 055 ms, 0 withheld, the fill completed;
O at 60 s **0 withheld, the fill completed**, where the 12-07 client withheld 40 frames. So survival's prediction for O
(`survival-device.md`: "every frame not yet arrived is withheld") is the earlier client's; on V0 its rule (any frame withheld is
a defect) tests `c4737b49c` (a view frame lost with the connection is wanted again, never withheld). Not checked here: the mobile
round's dry run (`release_round.sh dry mobile` needs the demo series, which this cloud has not), so **step b's first pair is its
check**; if it fails at the page, run b from `$R/wt-device-round-mobile` (the 12-03 client) and name it in the rows.
The migration cell runs from `claude/migration-official` `265ba3a7b`, its own page and client, as its §5 registers it.

| step | what | phone state | time | cellular data |
| --- | --- | --- | --- | --- |
| a | the host and the laptop made ready (below); the phone rests | — | ~20 min (*derived*; the owner's SSH) | — |
| b | the mobile round, cells **T** then **D** (`round-3-mobile.md`): 6 pairs each, the warm-up | Wi-Fi off, data on, charging, unlocked, still | ≤ 32 min (*derived*: 30 opens and 2 warm-ups, "one open is about a minute at most", *stated* by the round) | ≤ 1.75 GB (*stated* a pair: T 46 MB, D 238 MB, warm-up 46 MB) |
| | rest, ≤ 33 °C | | 10 min | |
| c | the mobile round, cell **J**: 6 pairs | same | ≤ 13 min (*derived*, the same) | ≤ 0.35 GB (*stated* 51 MB a pair, a second warm-up) |
| | rest, Wi-Fi back on | | 10 min | |
| d | survival **H1** (Wi-Fi to cellular, 5 runs) and **H2** (cellular to Wi-Fi, 5 runs) (`survival-device.md`) | charging; the driver sets the radios a run | ≤ 40 min (*derived* from the driver: a run ends by 120 s after its action, plus the open; not stated) | ≤ 1.07 GB (*stated* ~107 MB a run) |
| | rest | | 10 min | |
| e | **migration** (`claude/migration-official:docs/transport/evidence/connection-migration.md` §5): 8 rounds, Wi-Fi off at 8 s, on at 20 s | charging, Wi-Fi on, data on | ~12 min (*stated* §5) and ~10 min to start the host's server | ≤ 0.13 GB (*derived*: `usb_cine`'s 16.8 MB decoded bounds its coded bytes, × 8 rounds; only what follows each switch to cellular) |
| | rest | | 10 min | |
| f | as time and data allow, each whole: **O** (6 runs), **O-press** (6), **L** (6), **I** (9), **H3** (3) | charging | ~30, ~32, ~30, ~46, ~12 min (*derived*: the runs' outages or locks, 120 s after each, ~1 min an open) | ≤ 0.68 GB for O, O-press, L, I (*stated* "under 25 MB a run") and ≤ 0.32 GB for H3 (*stated* ~107 MB a run) |

Steps b to e: about 2 h 50 min with the rests (*derived*, from upper bounds); f about 2 h 40 min more. Data, b to f whole: at most
about 4.3 GB (*derived*, the sum of the cells' own figures, each an upper bound: a whole fill an open, where the page's window
stops a DBT fill at 15 or 16 of 50 frames); the owner's word of 12-08 22:20 (the cells' full ~4 GB is fine) needs no cut. If the clock
runs out, a step is left whole to a later sitting, never cut inside a cell, f first. **Left out**: survival **S** and **W** (the
brief), and **L-doze** (not in this sitting's list; it forces Doze, a battery state, and waits for a later card).

**No runner job against the host during the sitting.** A job the runner takes redeploys or loads the host mid-cell. From step a to
the end line: no row posts to `lab-host/jobs`; the sitting's status file writes the start and the end, and the two heads
printed below must match, or the rows between them are named suspect. *Added 2026-12-09 by PHONE-HOST-CELLS-REVIEW (B1)*: since
12-09 the host is held by one measuring row at a time (`docs/queue-2026-12-09.md` §The host is one at a time), and its rows
post jobs to Friday. So before step a the sitting's session **holds the host**: it writes the sitting's name, the UTC time and a
heartbeat into `docs/queue/HOST-LOCK.md` on `claude/work-ledger` (pull, write, push; a rejected push or a live hold by a row
means wait, re-read), keeps the heartbeat under 60 minutes through the rests, and frees the file after the end line.

**Step a: the host** (the owner's SSH, or a local session's, with the lab host's private notes; `HOST` is the lab host's name
here, **not** the laptop's Wi-Fi address that `$R/env` sets for cells 7 to 12):

```bash
. $R/env; read -rp "the lab host's name: " HOST; export HOST                        # from the private notes, never a file here
git ls-remote https://github.com/dary-dc/wt-pacs.git refs/heads/lab-host/jobs      # the jobs' head, printed again at the end
# The level series: both kit drivers mirror dbts_b1-q8-g8, dbts_b1 and dbts_b1-level from the host and refuse without the third;
# the host serves dbts_b1-q8-g8, dbts_b1 and usb_cine (HOST-FIRST-RUN's health job). The three must come from one set:
ssh "$HOST" 'sha256sum /srv/wt-pacs/studies/dbts_b1.sbnd'; sha256sum "$SERIES/dbts_b1.sbnd"   # the same hash, else copy all three
scp "$SERIES"/dbts_b1-level.sbnd "$SERIES"/dbts_b1-level.metadata.json "$HOST":/tmp/
ssh -t "$HOST" 'sudo install -m 0644 /tmp/dbts_b1-level.sbnd /tmp/dbts_b1-level.metadata.json /srv/wt-pacs/studies/ &&
  cd /var/lib/wt-pacs-lab/src && sudo -u labrun docker compose -p wt-pacs -f deploy/compose.yml -f deploy/compose.host.yml restart server web'
curl -fsS -o /dev/null "https://$HOST/series/dbts_b1-level/metadata" &&
  curl -fsS -o /dev/null "https://$HOST/wt/dbts_b1-level/dev-transport.json" && echo "level: served"   # what the drivers fetch
```

The restart is the host's own (the server re-reads its studies at start, `deploy/README.md` §Several series), not a runner job.
The host stays in its host mode (one server on UDP and TCP 4433 for every series; the WebSocket on the server's own TCP 4433, not
nginx's 443): T measures that WebSocket. If a later deploy moves the transport's ports (UDP-PORT-REACH), the kit follows the
host's transport files, which each run keeps in its `series/`.

**Step a: the laptop** (the kit's tree and the migration server, built once):

```bash
( set -euo pipefail; cd "$R/main" && git fetch origin claude/phone-host-cells claude/migration-official
[ -d "$R/wt-phone-host-cells" ] || git worktree add "$R/wt-phone-host-cells" 5c98c4978
[ -d "$R/wt-migration-official" ] || git worktree add "$R/wt-migration-official" 265ba3a7b
# series-server with its path rows, in the pinned rust bookworm image (deploy/Containerfile.prebuilt: that image's glibc;
# the host's Ubuntu 24.04 carries a newer one, theory), then onto the host:
podman run --rm -v "$R/wt-migration-official:/src:z" -w /src \
  docker.io/library/rust:1.97-bookworm@sha256:0e2bcaef56d041a486784e54104a81aebe0da44bd03019bd70bc0401e42e4a97 \
  cargo build --release -p series-server --features telemetry
scp "$R/wt-migration-official/target/release/series-server" "$HOST":/tmp/series-server-telemetry
echo "{\"wt_url\": \"https://$HOST:4434/\"}" > "$R/wt-migration-official/client/dev-transport.json"   # no cert_sha256: a CA's certificate
)
```

Each command below runs in the round's shell or, for a tool the laptop lacks, through `$R/in.sh` as the other cells do
(`adb` is `~/opt/platform-tools/adb`, `handover.py`'s default); `release_round.sh` asks for Enter once, so give it a terminal.

**Step b, c** (in `$R/wt-phone-host-cells`; the phone's Wi-Fi off, data on; the driver refuses with Wi-Fi on, prints each cell's
pairs and data before the first open, and goes on from the last whole pair when run again):

```bash
cd "$R/wt-phone-host-cells" && adb shell svc wifi disable && adb shell svc data enable
lab/devices/release_round.sh mobile "$HOST" --cells T,D --gb 2      # b: T 6 pairs, D 6 (the --gb counts the whole OUT)
lab/devices/release_round.sh mobile "$HOST" --cells J --gb 2.4      # c: J 6 pairs, after the rest
lab/devices/release_round.sh read                                    # the rows stripped and read
```

**Step d, f** (in `$R/wt-phone-host-cells`; survival's step 0 first, `survival-device.md` §Run it, which checks each `adb` command
answers on this phone). **L and I unlock the phone by `keyevent 82`**, which passes no PIN: for L, either the owner unlocks at each
`unlock` (six), or the secure lock is set to none for the step and put back after (the owner's choice, written in the
settings-before file):

```bash
python3 lab/devices/survival.py phone "$ROWS/survival" --dial "$HOST" --cells H1,H2           # d
python3 lab/devices/survival.py phone "$ROWS/survival" --dial "$HOST" --cells O,O-press,L,I,H3 # f; the same command goes on
```

**Step e** (two terminals; the host's server is a process on the host for the step's length, on UDP 4434, which the host-mode
deploy leaves free and the firewall opens):

```bash
# terminal 1, the host:
ssh -t "$HOST" 'cd /tmp && sudo WTPACS_PATH_TELEMETRY=1 WTPACS_PATH_TELEMETRY_MS=200 WTPACS_PATH_TELEMETRY_PATH=/tmp/path.jsonl \
  ./series-server-telemetry --port 4434 --series /srv/wt-pacs/studies/usb_cine.sbnd \
  --cert-pem /etc/wt-pacs/tls/cert.pem --key-pem /etc/wt-pacs/tls/key.pem'           # Ctrl-C after the summary
# terminal 2, the laptop, the phone on Wi-Fi with data on:
cd "$R/wt-migration-official" && mkdir -p "$ROWS/migration" && adb shell svc wifi enable && adb shell svc data enable
python3 server/dev-server.py --port 8792 & adb reverse tcp:8792 tcp:8792
adb shell date +%s%3N; ssh "$HOST" date +%s%3N                                        # within 2 s, else the moves are not trusted
python3 lab/session-survival/handover.py run --base http://localhost:8792 \
  --out "$ROWS/migration/handover.jsonl" --rounds 8 --fill 64 --pace 937             # usb_cine's 64 frames over a minute
scp "$HOST":/tmp/path.jsonl "$ROWS/migration/" && python3 lab/session-survival/handover.py summary "$ROWS/migration/handover.jsonl" "$ROWS/migration/path.jsonl"
kill %1
```

**The end**: `git ls-remote … refs/heads/lab-host/jobs` again (the same head as at the start); `ssh "$HOST" 'rm -f
/tmp/series-server-telemetry /tmp/path.jsonl /tmp/dbts_b1-level.*'`; the phone's Wi-Fi, data, lock and screen put back from the
settings-before file. The rows go to `docs/phone-rows/raw/<date>/sitting-<n>/` with every host name, address and operator
stripped (the drivers strip theirs; `handover.py`'s rows and `path.jsonl` hold addresses: **strip `remote` to a per-round label
before committing**, or keep only the summary's lines).

**What each step decides**, by its own document's rule: b, whether the WebSocket is behind WebTransport on a mobile network (T6:
`round-3-mobile.md` §The rule, a WebSocket *lower* on the fill the first sign against the tie) and whether a delivery other than
the view fills sooner there (T11); c, whether a press during the fill needs its own lane; d, whether `stallMs` 3 s suits this phone
(H1 noticed within 3.5 s in every run) and what H2 does; e, whether Chrome on this phone moves a WebTransport session or re-dials
it (theory: it re-dials); f, whether the V0 client keeps every frame through an outage (O, O-press: a withheld frame or a pressed
slice not lossless 90 s after the link is back is a V0 defect), the lock (L), the idle radio (I) and four handovers (H3).

## Not in this round, and why

* **Connection migration** and **the survival cells** have a host and a SIM with data since 12-08: they are §The cellular
  sitting's (*amended 2026-12-09*). *Was*: "Connection migration (`claude/migration-official` `265ba3a7b`,
  `docs/transport/evidence/connection-migration.md` §5, 8 rounds, ~12 min): its session must reach the server over mobile data
  once Wi-Fi goes off, so the server needs a public UDP port: **a host**, the owner's question. [...] The survival cells
  (`claude/device-round-mobile`, `docs/phone-rows/survival-device.md`): a host, a SIM with data."
* **The decoded store** (`cache-options.md` §8.6, `claude/cache-cold-read`): its arms D1, D3, DW and M are built
  (`lab/decoded-store/`, `59da683ad`), but its cloud run stopped at round 1 on 12-07 18:45 and its review has not run
  (DECODED-STORE-ARMS is `started`, DECODED-STORE-ARMS-REVIEW not begun), and as registered it is about 28 h of the phone, 144
  visits (movements 1–5 alone about 3.6 h, by its README): not a sitting. Enters a card once reviewed, by a dated amendment
  to §8.6 choosing its movements.
* **The energy cell** (`hardware.md` §24, `claude/hardware-table` `10c6ac087`): its reader's fix is under review
  (HW-ENERGY-PROTOCOL-FIX-REVIEW `started` 12-07, stopped mid-review with no blocker found so far). Enters a card once that
  review is done with no blocker open; it wants the phone on battery for its whole length.

(*Was*, until 2026-12-08: protocol B's cells P, F and M "not built" and the window's sliding arm "not built"; both are built
and reviewed now, cells P, F, M and 12. *Was*, before that, a fifth item: "The colour cells [...] runnable, times not stated; as
built they log no decoder name, which their text asks. Optional at the end of sitting 2." They are cells C1–C3, each load's
decoder named since 2026-12-07: the element's grey form (d) waits on C3.)


## Before the day (the laptop, nothing on the phone)

Everything lands in one folder, `R`, and every command below names its inputs and outputs by absolute path; open a shell
for the round and set these first (*was*: coders, sets and `demo-series` built in the starting checkout, then read from
each worktree by relative paths that held none, and rows written to a `docs/phone-rows/raw/` no worktree has):

```bash
R=$HOME/phone-round-2026-12                      # the round's folder
export BUILD=$R/main/ingest/.build DATA=$R/main/lab/av1/data SERIES=$R/series ROWS=$R/rows
miss=; for t in git cargo node npm python3 cmake ninja meson nasm adb; do command -v $t >/dev/null || miss="$miss $t"; done
[ -z "$miss" ] && echo "tools: ok" || echo "install first:$miss"
( set -euo pipefail; [ -z "$miss" ]               # stops at the first failure; safe to run again
[ -d "$R/main" ] || git clone https://github.com/dary-dc/wt-pacs.git "$R/main"
cd "$R/main"
for b in hardware-table cache-cold-read us-element revisit-cost held-writes preview-vs-preview window-size-trade; do
  [ -d "$R/wt-$b" ] || { git fetch origin claude/$b && git worktree add "$R/wt-$b" origin/claude/$b; }; done
mkdir -p "$ROWS"
ingest/tools.sh                                   # into $BUILD: aom, dav1d, OpenJPH (cmake, ninja, meson, nasm; ~2 min here)
[ -f "$SERIES/dbts_b1-q8-g8.sbnd" ] || scripts/demo-series.sh "$SERIES" dbts_b1   # fetches into $DATA; dbts_b1, -level, -q8-g1, -q8-g8
for b in revisit-cost held-writes window-size-trade; do (cd "$R/wt-$b" &&
  cargo build --release -p series-server -p pack-series && bash client/transport/ts/build.sh && server/scripts/gen_dev_cert.sh); done
(cd "$R/wt-preview-vs-preview" && cargo build --release -p series-server --features telemetry && bash client/transport/ts/build.sh)
P=$R/main/lab/av1/.venv/bin/python                # numpy, pydicom and xxhash: the venv demo-series.sh's fetch made
$P -c 'import numpy, pydicom, xxhash'
(cd "$R/wt-hardware-table" && $P lab/devices/make_cost_units.py "$BUILD" && $P lab/devices/make_dbt_units.py "$BUILD" "$DATA/dbts_b1")
)
```

(*Was*, until 2026-12-07's second correction: the same lines with no tool check, no `set -e`, and a clone and worktrees that
fail on a second run; a missing `meson` ran on into two failed steps, *measured* in the review's dry run.)

`--features telemetry` only where the cell reads the servers' path samples (9–10): revisit cost's, held writes' and the
window's own §3 and §4 build without, as their cloud runs did (*was*: every worktree built with it). On each sitting's day, the shell
that runs the cells (the `R=` and `export` lines above and the `IF=` and `HOST=` lines below go in `$R/env`; `. $R/env` in
each new shell):

```bash
IF=$(nmcli -t -f DEVICE,TYPE,STATE device | awk -F: '$2=="wifi" && $3=="connected" {print $1; exit}')
HOST=$(ip -4 -o addr show "$IF" | awk '{sub("/.*", "", $4); print $4; exit}')   # the laptop's Wi-Fi address
if sudo firewall-cmd --state >/dev/null 2>&1; then              # README.md §2's zone, the ports for 12 hours
  ZONE=$(sudo firewall-cmd --get-zone-of-interface="$IF" 2>/dev/null | grep -vx 'no zone') || ZONE=$(sudo firewall-cmd --get-default-zone)
  sudo firewall-cmd --zone="$ZONE" --add-port=4433-4444/udp --timeout=12h
fi
```

(*Was*: `sudo firewall-cmd --add-port=4433-4444/udp`, the default zone, with no timeout.) With two devices on adb,
`export ANDROID_SERIAL=<the phone's serial>` (`adb devices`); every `adb` and Playwright's `_android` then reach the phone.

**Before sitting 2** (*added 2026-12-08*; the laptop only, after sitting 1's last cell, while the phone rests). Three worktrees
move to the commits sitting 2 and after run at; the DBT units are made again, now with the G 8 sets; C3's forms are made for
step f. In the same shell or container sitting 1 used, with `. $R/env`:

```bash
( set -euo pipefail; P=$R/main/lab/av1/.venv/bin/python
cd "$R/main" && git fetch origin claude/us-element claude/hardware-table claude/window-size-trade
git -C "$R/wt-us-element" checkout -q --detach fb73ee025
git -C "$R/wt-hardware-table" checkout -q --detach bff4f67a0
git -C "$R/wt-window-size-trade" checkout -q --detach 72819d6cd
(cd "$R/wt-hardware-table" && $P lab/devices/make_dbt_units.py "$BUILD" "$DATA/dbts_b1")   # G 1 and G 8, full and crop
(cd "$R/wt-us-element" && $P lab/element/range.py "$DATA" "$R/range-forms" && $P lab/element/ramp.py "$R/range-forms")
for w in us-element hardware-table window-size-trade; do git -C "$R/wt-$w" log -1 --format="$w %h"; done
)
```

Then, on the phone once, Chrome's cached site data cleared (the lessons: the worktrees changed). The four `cargo build`s of
§Before the day are not needed in sitting 2 (cells 7–12 are sitting 4's); `wt-window-size-trade` is moved now so sitting
4 builds it at its pin.

## Each cell's command

From the cell's document, with the paths of §Before the day put in; each block starts in that cell's worktree.

**1. Hardware cost split** (§22.3), in `$R/wt-hardware-table`:
```bash
export DEVICES_TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
mkdir -p /tmp/hwcost && python3 lab/devices/collector.py --studies /tmp/hwcost --wt /tmp/hwcost --out /tmp/hwcost/rows --host 127.0.0.1 --port 8765 &
adb reverse tcp:8765 tcp:8765 && adb logcat -c && adb shell dumpsys battery | grep temperature
adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/?t=$DEVICES_TOKEN" com.android.chrome
adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/lab/devices/hwcost.html?rounds=8" com.android.chrome
# wait for "done", then:
adb logcat -d | grep -c c2.qti.av1.decoder; adb shell dumpsys battery | grep temperature; adb reverse --remove tcp:8765
kill %1; cp -r /tmp/hwcost/rows "$ROWS/hwcost"
```
Read a `draw` above §22.2's band as possibly Chrome's second copy path (its review's N1).

**2. DBT view on the hardware decoder** (§23.2): as cell 1 with `/tmp/hwdbt` and `hwdbt.html?rounds=8`; `adb logcat -G 16M`
before `adb logcat -c`; then
```bash
adb logcat -v epoch -d > /tmp/hwdbt/logcat.txt && python3 lab/devices/hwdbt_log.py /tmp/hwdbt/rows/*.jsonl /tmp/hwdbt/logcat.txt
kill %1; cp -r /tmp/hwdbt "$ROWS/hwdbt"
```
Keep `logcat.txt`; read it by hand for any run named against its arm (its review's r2: the name is the majority decoder's).

**3. Cold read** (`lab/devices/README.md` §The cold read), in `$R/wt-cache-cold-read`, per round R of 6; the write is 48
frames (a smaller write breaks `summary.py`):
```bash
C=$ROWS/cold-read; mkdir -p "$C/studies" "$C/wt"; TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
DEVICES_TOKEN=$TOKEN python3 lab/devices/collector.py --studies "$C/studies" --wt "$C/wt" --out "$C" --host 127.0.0.1 --port 8443 &
adb reverse tcp:8443 tcp:8443                               # then http://localhost:8443/?t=$TOKEN once, on the phone
page() { adb shell am start -a android.intent.action.VIEW -d "http://localhost:8443/lab/devices/coldread.html?$1" com.android.chrome; }
K=1                                                         # then 2 to 6: the four lines below again, by hand
page "phase=write&key=c$K&frames=48"                        # wait for "write done"
adb shell am force-stop com.android.chrome
page "phase=read&key=c$K&round=$K"                          # wait for "read done"; even rounds before the flash, odd after
for f in a b; do adb shell "cd /data/local/tmp && dd if=/dev/urandom of=cold-$f bs=1048576 count=17 oflag=direct && dd if=cold-$f of=/dev/null bs=1048576 iflag=direct; rm cold-$f"; done
python3 lab/opfs-cache/cold-read/summary.py "$C"/rows-*.jsonl
```
(*Was*: the round counter named `R`, which overwrote the round's folder that C1–C3 read as `$R/range-forms`.)

**4–5. Protocol A and cell C** (`lab/devices/hwclip.sh`, in `$R/wt-us-element`; it waits for Enter before its rounds). Its first
line runs `python3 lab/av1/fetch_data.py`, which imports `numpy` and `pydicom` (`us-element.md`'s prerequisites): the lab's venv
goes first on `PATH`, so every `python3` of the script is the venv's:
```bash
export PATH=$R/main/lab/av1/.venv/bin:$PATH && python3 -c 'import numpy, pydicom'
BUILD=$BUILD DATA=$DATA OUT=$ROWS/hwclip-phone lab/devices/hwclip.sh phone uscine_crc1 uscine_crc2 uscine_crc3
```
(*Was*: the system `python3`; without the two libraries the cell stops at its first line, *measured* in a fresh container.)

**5. Cell C with the software arm**, from sitting 2, in `$R/wt-us-element` at `fb73ee025`: **one clip an invocation**, each into
its own folder, `uscine_crc1` in sitting 2 and the other two in sitting 3 (§5.1: each clip's verdict stands alone; the reader
pairs rounds across every clip it is given, SW-ARM-COSTS-REVIEW F1). The `?mutate=draw` run comes first, as before:
```bash
export PATH=$R/main/lab/av1/.venv/bin:$PATH && python3 -c 'import numpy, pydicom'
C=uscine_crc1   # sitting 3: uscine_crc2, then uscine_crc3
BUILD=$BUILD DATA=$DATA OUT=$ROWS/hwclip-copies-$C lab/devices/hwclip.sh copies $C
```
(*Was*: `OUT=$ROWS/hwclip-copies lab/devices/hwclip.sh copies uscine_crc1 uscine_crc2 uscine_crc3`, 54 min, before the software
arm.) Reading: the decoder's own cost is `copy` against `software`; `frame` against `software` is the draw and the decoder together.

**P, F, M. Protocol B's cells** (`us-element.md` §6), in `$R/wt-us-element` at `fb73ee025`, the venv first on `PATH` as for cell
5; each starts with its own planted fault and stops if the fault does not show, then waits for Enter:
```bash
export PATH=$R/main/lab/av1/.venv/bin:$PATH
DATA=$DATA OUT=$ROWS/element-play  lab/element/phone.sh play    # P: a dropped frame first, then 10 opens a form
DATA=$DATA OUT=$ROWS/element-first lab/element/phone.sh first   # F: E W W E for 10 rounds, then E delayed 100 ms
DATA=$DATA OUT=$ROWS/element-costs lab/element/phone.sh costs   # M: an idle loop first, then E, W and S, each twice a round, 3 rounds of 90 s
```
If P's planted drop reads **no dropped frame** on the phone (the standard counts frames dropped before decode or past their
deadline, and the hardware path may count neither: ELEMENT-PLAY-PROBE-REVIEW n2), P refuses to count: write it in the sitting's
file and go on to F; P is not repeated that sitting. F tells the arms apart only by more than one display period (8.3 ms at
120 Hz, 16.7 at 60). In M, S against W is the decoder **and** the draw (S draws `copy`, W `frame`); the decoder alone is cell 5's
(SW-ARM-COSTS-REVIEW F2).

**2 at G 8** (`hardware.md` §23.4), in `$R/wt-hardware-table` at `bff4f67a0`, the units made in §Before sitting 2; as cell 2 with
`/tmp/hwdbt-g8` and `hwdbt.html?rounds=8&g=8`, `adb logcat -G 16M` before `adb logcat -c`:
```bash
export DEVICES_TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
mkdir -p /tmp/hwdbt-g8 && python3 lab/devices/collector.py --studies /tmp/hwdbt-g8 --wt /tmp/hwdbt-g8 --out /tmp/hwdbt-g8/rows --host 127.0.0.1 --port 8765 &
adb reverse tcp:8765 tcp:8765 && adb logcat -G 16M && adb logcat -c && adb shell dumpsys battery | grep temperature
adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/?t=$DEVICES_TOKEN" com.android.chrome
adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/lab/devices/hwdbt.html?rounds=8&g=8" com.android.chrome
# wait for "done", then:
adb logcat -v epoch -d > /tmp/hwdbt-g8/logcat.txt && python3 lab/devices/hwdbt_log.py /tmp/hwdbt-g8/rows/*.jsonl /tmp/hwdbt-g8/logcat.txt
adb shell dumpsys battery | grep temperature; adb reverse --remove tcp:8765; kill %1; cp -r /tmp/hwdbt-g8 "$ROWS/hwdbt-g8"
```
Reading (DBT-HW-G8-REVIEW F1, F3): a forward scroll pays one unit, the row's `own`; a jump or a step back pays its group from
the key, `output`. Quote `own` for the scroll and `output` for the step back, never `output` alone. §23.4's refutation (the
median G 8 `output` over G 1's, by round, against 3–6 ×) is not printed by the summary: it is worked out from the rows, by hand,
against sitting 1's G 1 rows of cell 2 (same phone, same units at G 1).

**GPU. WebGPU's external texture** (`us-element.md` §2 item 3), in `$R/wt-us-element` at `fb73ee025`, charger, DND:
```bash
OUT=$ROWS/gpu-depth lab/element/gpu_depth.sh phone    # the planted run first, then Enter, then 2 rounds
```
A cell that printed "no WebGPU adapter" for a clip has fewer WebGPU frames than planes frames: it is incomplete, not a result
(WEBGPU-10BIT-PROBE-REVIEW finding 4); the 4:0:0 clip is a case apart only if the phone decodes it to another format than 4:2:0's.

**6. Cell S**, in `$R/wt-us-element`: `OUT=$ROWS/element-step lab/element/phone.sh step` (Enter starts the rounds after the
planted one).

**C1–C3. The colour cells**, in `$R/wt-us-element` at `fb73ee025`, Chrome closed (`_android` starts it). Each cell keeps the
device log itself, streamed to its folder's `logcat.txt` for its whole length, and each row carries its page's wall-clock span;
`load_decoders.py` names each load's decoder from the lines inside its span (protocol A's rule); `colour.sh phone` runs it itself.
C3's forms are made in §Before sitting 2:
```bash
export NODE_PATH=$(npm root -g) PATH=$R/main/lab/av1/.venv/bin:$PATH
DATA=$DATA RUN=$ROWS/colour-phone lab/element/colour.sh phone                                   # C1; writes decoders.txt
adb reverse tcp:8723 tcp:8723
PORT=8723 ACCEL=prefer-hardware,prefer-software node lab/element/range.mjs "$R/range-forms/uscine_crc1" "$ROWS/colour-range" 2 android
python3 lab/element/load_decoders.py "$ROWS/colour-range"                                       # C2
PORT=8723 ACCEL=prefer-hardware,prefer-software node lab/element/range_cost.mjs "$R/range-forms" "$ROWS/colour-range-cost" 4 android
python3 lab/element/load_decoders.py "$ROWS/colour-range-cost" && python3 lab/element/range_cost_summary.py "$ROWS/colour-range-cost"   # C3
adb reverse --remove tcp:8723
```
After a cell that stopped on an error, `pkill -f 'adb logcat'` before the next: the streamed log is stopped only on a clean end
(COLOUR-CELLS-DECODER-REVIEW n1). C3's warm-up stops the whole cell if the phone refuses a hint for one unit (its build's N1):
the error is the result, written down, not retried. (*Was*, until 2026-12-08: `adb logcat -c` and `adb logcat -v epoch -d >
.../logcat.txt` around each cell and the log read by hand; run after the new cells, the dump overwrote the log they keep, and C2
and C3 never named a decoder: COLOUR-CELLS-DECODER-REVIEW m3.)
C3 decides nothing alone: it is what the element's grey form (d), 10-bit limited, waits on (§6.4).

**7. Revisit cost** (§3), in `$R/wt-revisit-cost`:
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=$SERIES GS=1,8 CELLS=K,M,S RUNS=6 \
  OUT=$ROWS/revisit-cost-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/revisit-cost/run.mjs
for p in 8770 8771; do adb reverse --remove tcp:$p; done
```

**8. Held writes** (§3), in `$R/wt-held-writes`:
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8774 8775; do adb reverse tcp:$p tcp:$p; done
CDP=http://127.0.0.1:9222 HOST=$HOST LINKS=phone TREE=. DIR=$SERIES CELLS=F,C25,C50,C75 RUNS=6 \
  OUT=$ROWS/held-writes-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/held-writes/run.mjs
node lab/held-writes/summary.mjs $ROWS/held-writes-*.jsonl $ROWS/held-writes-*.jsonl
for p in 8774 8775; do adb reverse --remove tcp:$p; done
```
(*Was*: without held writes' `summary.mjs` line, which its §3 gives.)

**9–10. The first picture by link** (§13.6; `time.mjs`'s phone mode), in `$R/wt-preview-vs-preview`:
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote && adb reverse tcp:8765 tcp:8765
CDP=http://127.0.0.1:9222 DIAL=$HOST NODE_PATH=$(npm root -g) node lab/resolution-preview/time.mjs "$SERIES" \
  "$ROWS/preview-by-link.jsonl" --cells dbts_b1:phone:wifi-near --arms "V,V',R" --rounds 12
# then the phone in the far room: the same with --cells dbts_b1:phone:wifi-far
python3 lab/resolution-preview/summary.py "$ROWS/preview-by-link.jsonl"
adb reverse --remove tcp:8765
```
A row a load: first, viewable, exact; **the dial to the session's open** (`dialMs`, the downloader's own stamps: the one start
reading, and the one that crosses the Wi-Fi); `getStats()`, the first non-null one the view worker's metrics poll returns, with its time (the row's
`getStats` field, from Chrome 160; *was*: "at the session's open (`link`, ...)"); the metadata fetch's time and `navigator.connection` (description only: the page and its metadata come over USB through
`adb reverse`); whether the page was ever hidden (a hidden load is void, and `summary.py` lists it); the decode mean at the first
picture; the battery's °C; the servers' path samples a file a link, series and round, `t_ms` from each session's start, joined to a load by
`session_id` (each server's sessions counted from 0 in the round's load order; *was*: "a file a series and round, their clock
from `serverStartedAt`", which it is not, and near and far in one file). The dial's own spread on loopback, 9–29 ms
(*measured*), is the floor: near and far separate only by more than it (§13.6). (*Was*: "the
metadata fetch's time (the one start reading)" and "`getStats()` is **not recorded**: the session lives in the downloader's
worker, where the page's script does not reach"; the worker's `metrics` reply carries it.)

**11. Window size** (§4), in `$R/wt-window-size-trade`:
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=$SERIES SET=dbts_b1 GS=1,8 WS=8,15,30,50,63 RUNS=4 \
  OUT=$ROWS/window-size-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/window-size/run.mjs
node lab/window-size/summary.mjs $ROWS/window-size-*.jsonl
adb shell dumpsys activity exit-info com.android.chrome > "$ROWS/window-size-exit-info.txt"
```
A row a visit adds its renderer (the one whose CPU grew most over the visit: DevTools lists the renderers, `adb shell cat
/proc/<pid>/stat` reads each one's CPU, since Android's `/proc` likely hides it from Chrome itself; the row is an `error` when
none grew or the winner's growth is under twice the runner-up's, which is recorded as the margin; *was*: CPU from DevTools'
process list, a tie won silently by the first), that renderer's PSS and RSS (`dumpsys meminfo`'s by-process lines for its pid; RSS only where Android
prints it) after the scroll and 5 s after `about:blank`, how long that renderer took to exit after its tab closed
(`rendererExitMs`, null if it stayed: the next visit then shares it, and its reading includes what it kept), the battery's °C and
`deviceMemory`; a failed `adb` call is the row's `error`. (*Was*: "the largest renderer's PSS (`dumpsys meminfo`, at the visit's end)", which could be another tab's or app's
renderer, or an RSS; W 63 was not run.)

**12. The window's sliding arm** (`window-size.md` §4), in `$R/wt-window-size-trade` at `72819d6cd`, right after cell 11 on its
ports, the log's buffer raised first (a `logcat -d` keeps only the ring buffer, too small for 8 min: WINDOW-SLIDING-ARM-REVIEW
item 6):
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done
adb logcat -G 16M && adb logcat -c
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=$SERIES SET=dbts_b1 GS=1 ARMS=S-transfer,S-transfer,S-shared \
  OUT=$ROWS/window-sliding-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/window-size/run.mjs
node lab/window-size/summary.mjs $ROWS/window-sliding-*.jsonl
adb logcat -d > "$ROWS/window-sliding-logcat.txt"
adb shell dumpsys activity exit-info com.android.chrome > "$ROWS/window-sliding-exit-info.txt"
for p in 8770 8771; do adb reverse --remove tcp:$p; done
```
Reading: S-transfer swings with the collector, about 8–12 % between single passes headless (*measured*,
WINDOW-SLIDING-ARM-REVIEW item 5), so §4's refutation, pass 10 against pass 1 at 10 %, can fire on the collector alone. The review
proposes, before any phone row, the mean of passes 8–10 against passes 1–3, with the two S-transfer visits' difference as the noise
band. This card records both readings, §4's as registered and the review's beside it, and claims neither until §4 is amended
(owed on `claude/window-size-trade`, before sitting 4). Whether each visit got a fresh renderer on Android's Chrome is in the rows
(`fresh`); a visit not fresh is read apart.

**At the end**: `adb forward --remove-all; adb reverse --remove-all`, USB debugging off; the firewall rule lapses at its 12 h.

## The lessons these cells must not break

* **`adb` reads during a run only where the cell measures it so.** The rule "no adb in a timed load" came from adb riding
  the USB tether that carried that arm's network (`claude/view-feel:docs/phone-rows/next-round.md`); here no cell's
  measured link is USB (the series cross the Wi-Fi; the pages come over `adb reverse`, the same for every arm). Cells 4–5
  read the phone during their runs by design: cell C's sampler takes `dumpsys meminfo` each second and the device log is
  streamed (`us-element.md` §5.1), costs it measures beside, alike on both arms; cell M reads the same way (§6), and P, F, GPU
  and C1–C3 stream the device log alike on every arm. Cells 1–3, 6, 2 at G 8 and 7–10 read only between loads; cells 11 and 12
  read after the scroll or the pass, when the timing is done, and after `about:blank`. (*Was*: "adb never
  reads during a load, only between".) A Settings visit has dropped adb, and toggling USB debugging re-enumerated USB
  (`docs/phone-rows/README.md`, the 11-11 round). Do not open Settings during a cell.
* **The screen must not sleep**: the page's timers stop (`README.md`); stay-on-while-plugged at 7 for the charger cells.
* **A hidden page loses its decoder**: a load during which the page was ever hidden is void (`next-round.md`).
* **Same-origin loads pile renderer memory** (1.0 to 7.6 GB over six loads in an earlier round): the DevTools cells open a tab a load and
  clear the origin first; close every other tab before sitting 4 (53 were open on 11-11, a restored tab broke two starts).
* **Chrome's HTTP cache can serve old lab code**: `time.mjs` clears it a load; for the others, clear Chrome's cache once per
  worktree change.
* **Heat**: a warm phone (battery ≥ 38 °C) freezes and decodes slower (`view-feel.md` §5); each cell records the battery's
  temperature, and a cell started above 33 °C says so.
* **`am force-stop com.android.chrome`** (cells 3–6), the fresh browser of each open of cells 5, P, F, M and GPU, and Playwright's `_android` (C1–C3, which starts Chrome itself) end any
  DevTools session: never with a DevTools cell running.

## Checked here, and what only the phone can check

Dry-run headless on 2026-12-07 (one cloud container, 4 cores, Chromium 158 headless, software decode, loopback; no phone, no adb;
`dbts_b1` from `scripts/demo-series.sh`; no number is a phone's), rows in `raw/prep-dry-2026-12-07/` and on each branch:
cells 1 and 2's tests (15 of 15 each, mutants included); cell 3's cloud driver and its collector path; cell 6's
`step-dry` (191 moves a G, none wrong); cells 7, 8, 9 and 11 over DevTools against a local Chromium on port 9222 (a
round each, no failed load); the migration cell's dry run. Cells 4 and 5's `hwclip.sh dry` was not re-run here (its
fetch and build pass five minutes; its rows of 12-06 stand).

*Again after the corrections, 2026-12-07*: §Before the day run whole from a fresh clone into seven worktrees under one `R`
(coders 1.5 min, `dbts_b1`'s four series 3 min, four server builds, the hardware units 2 min 15 s); it stopped once, at
`make_cost_units.py` under the system `python3` (no `xxhash`), so the block now runs both unit makers with the lab's venv.
Then from those worktrees, with `$SERIES` and `$ROWS` as written, over DevTools on port 9222: cell 7 (G 1, K, one run), cell 8
(F, one run, and its `summary.mjs`), cell 9 (two rounds of V, V′ and R: V's and V′'s loads carry `dialMs`, R's none, as
§13.6 now says; `summary.py` reads the `wifi-near` cell) and cell 11 (every W and the A/A at G 1 and 8, one round, `adb`
stood in by `lab/window-size/adb-dry.py`): no failed load. Cell 11's dry rows show one renderer serving every visit of a G and
staying after its tab closed; the phone's rows say whether its Chrome does the same. `meminfo.mjs`'s test (5 of 5) killed
all seven of its mutants. The colour cells' `android` arm and `colour.sh phone` need the phone; their headless arms ran
on 12-06 and 12-07 (`element-colour-match.md` §2, §5.2, §6.2).

*After the second correction, 2026-12-07* (`raw/prep-dry-2026-12-07/fix-2/`): cell 11's renderer pick alone, against a headless
Chromium over DevTools with `adb` stood in: the tab that burned 3 s of CPU was named, and with every renderer's CPU read as 0 the
pick was an error; `renderer.mjs`'s test 7 of 7, six mutants killed; the block stopped at its tool check in a container without
`meson`. Cell 11 whole and cells 4–5's first lines were not re-run here.

*For sitting 2 and after, 2026-12-08* (PHONE-CARD-COMPLETE; [`raw/card-complete-2026-12-08/`](raw/card-complete-2026-12-08/README.md):
one 4-core cloud container, headless Chromium 158, software decode, SwiftShader; each tool at the commit this card pins; no number is
a phone's), every new or changed cell's dry run, one after another:

* **P, F, M** (`phone.sh dry`, 2 min 33 s): green. P's planted drop read 5 dropped of 61, the four counted opens 0, three loops
  1 990–2 001 ms against the 2 219 ms bound; F's E − W −0.4 ms (A/A 2.2), a tie inside one 16.7 ms period, the 100 ms delay
  moved it 100.6 ms; M's idle loop read lower, PSS peak E 22 MiB, S 82, W 347 (software frames: W's `frame` draw, as before).
* **5** (`hwclip.sh dry`, 4 min 38 s, green on the first attempt; protocol A's run first, 0 of 248 paced frames late): cell C's
  null, `copy` against `software` on one decoder, −0.16 ms a frame on the total against a 1.09 ms A/A spread, a tie; PSS peak
  copy 69–71 MiB, software 96, frame 352.
* **GPU** (`gpu_depth.sh dry`): the planted run failed its planes control, as it must; counted, 10-bit software frames 256 of
  1 024 by `textureLoad` and by sampling, 4:2:0 and 4:0:0, 8-bit 256 of 256, planes 1 024 of 1 024; `prefer-hardware` refused.
* **C1–C3's decoder per load**: the committed dry spans and made log re-made byte for byte, `load_decoders.py` 5, 56 and 28 loads
  as expected, the planted lines counted by none; `range_cost_summary.py` prints the same with the decoders file beside the rows.
* **2 at G 8** (`make_dbt_units.py --slices 12`, the four sets byte for byte §23.4's sizes; `hwdbt.test.mjs --rounds 2`, 7 min
  48 s): 24 of 24; `output` G 8 over G 1, 4.21 × `full` (292.3 against 69.4 ms) and 4.25 × `crop`, inside 3–6 ×; `nochain`
  and `fixed` killed; hardware refused, recorded.
* **12** (the sliding arm over DevTools, `adb` stood in, 6 min 43 s): three visits whole, each fresh, 40 decoded a pass.
  VmRSS + VmSwap, pass 10 over pass 1: S-transfer 0.99 and 0.91, S-shared 0.98; peak: S-transfer 1 006 and 1 018 MB, S-shared
  1 715; the mean of passes 8–10 over 1–3: S-transfer 0.98 and 0.95, S-shared 1.12. So again §4's pass 10 against pass 1 alone
  would read S-shared as not growing; the peak and the review's mean both see it.

Not re-run here: cells 1–4, 6 and 7–11 (unchanged since their dry runs above; sitting 1 runs 1–4 and 6 at their old commits),
cell 11's latency arms at `72819d6cd` (re-run by its build after the refactor), and the colour cells' headless arms.

Only the phone can check: the hardware decoder's name in the device log, the phone's copies, PSS, RSS and temperature, the
DevTools path on Android's Chrome (`page.route`, `Storage.clearDataForOrigin`, `SystemInfo.getProcessInfo` there), the format
`dumpsys meminfo` prints on Android 16, the real Wi-Fi's times, Playwright's `_android` on this phone, and `hwclip.sh`'s and
`handover.py`'s adb halves, never yet run on a phone.

## For the owner, in plain words (2026-12-08)

The card now carries every phone test built yesterday that passed its review. Sitting 1, running now, answers the hardware
decoder's raw cost, the DBT view one slice at a time, the cold read from storage, the clip through WebCodecs and the video
element's steps. Sitting 2, this evening, about 2 h 30 min to 2 h 50 min with its rests, answers the ultrasound question first:
what each way of showing a clip costs the phone in processor time and memory, hardware against today's software decoder (cell 5 on
one clip, and M); whether the video element plays without dropping frames (P) and who shows the first picture sooner (F). Then
whether the phone's hardware decoder makes a jump into a group of 8 DBT slices fast enough, and, if time is left, whether WebGPU
keeps a hardware frame's 10-bit greys. Two more sittings, about 2 h and 3 h 15 min, hold the rest: the other two clips, the colour
cells, revisits, held writes, the first picture by link, the window's size and its leak check. Two tests are not on the card yet:
the decoded-frame store (its cloud run and review are unfinished, and as designed it needs about 28 hours of the phone) and the
battery-energy cell (its review is still open). Every new tool ran green in the cloud today at the version the card names; none of
those numbers says anything about the phone.
