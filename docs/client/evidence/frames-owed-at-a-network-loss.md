# The reader at a network loss with frames still owed

Pre-registered 2026-12-24 by the session that built cell O (`lab/phone/viewer_cells.py`), before any counted run; the
commit that adds this page is the one a result cites. Nothing below is measured on a phone yet.

## 1. The decision

On the phone of the 2026-12-22 sitting, cell S's *nearby* arm read "10 of 10: longest wait 16–21 ms, none unpainted"
across Wi-Fi lost. That verdict is **not valid for a fill in flight**: in nine of ten opens the series had most likely
all arrived before the loss (*derived* from the rows' fill rates; the rows held no frame count at the loss), so the cell
asked nothing of the network. Its *on-demand* arm met the loss 6 s after its last ask, so what an ask in flight at the
loss pays was not measured either.

*Decides:* whether the product's default reader (*nearby*) rides out a network loss while frames it wants are still on
the way, and what *on demand* pays for an ask in flight at the loss.

| outcome | leads to |
| --- | --- |
| *nearby* **rides out the loss** (§4's rule) | the native part's switch earns little at reading pace for the default reader; its finer form is decided elsewhere |
| *nearby* **pays the loss** | the measured wait across the loss is the number the native first version must beat |
| *on demand*: the wait across the loss for the ask in flight | its size, beside the 1.1–1.6 s more that the first ask after a change paid in cell S (*derived* there); no threshold |

## 2. The cell

Cell O, two arms by the product's presets (`?preset=`), each open wiped, its cache off, every slice read to the last at
one every 937 ms (`f937`), the walk starting at the first picture in both arms (no wait for a fill). The driver issues
`svc wifi disable` once, and `enable` 12 s after it (as cell S's 8 s and 20 s).

**Where the loss falls.** Wi-Fi's address goes about 0.31 s *after* the command returns (cell S's rows, *derived*), and
the command takes its own time (each row gives it, `switches`). A command issued at frame 8's ask + 0.1 s therefore puts
the loss about 0.6 s or more after the ask, when at 44.2 Mbit/s the 3.7 MB group is nearly in (it takes at least 0.67 s,
*derived*): most rounds would be void. So the command is issued no later than the moment the loss is aimed at:

* ***nearby***: the command as the walk starts (the first step after the first picture). On `dbts_b1-q8-g8` (23.2 MB;
  its window about two groups of 8, about 7.4 MB) the window cannot have arrived by `t` ≤ 0.67 s at the fastest rate this
  phone has shown, 44.2 Mbit/s (window bytes ≥ 2 × 44.2 Mbit/s × `t`, *derived*); the whole series cannot be held before
  4.2 s. The read's moment after the first picture is in each row (`atLoss.afterFirstPictureMs`).
* ***on demand***: the command as frame 8 is asked, so the loss falls at least 0.31 s into the ask, whatever the
  command's own time, inside its group's transfer if the group is not in by then. A command issued before the ask (as
  first written here, 0.5 s before) loses Wi-Fi before the ask wherever the command is fast: the emulator's took 20 ms
  (§7). The row gives Wi-Fi off after frame 8's step and the command's own time.

**The check in the rows.** Once the command has returned, on a DevTools connection of its own, the driver reads the report's `view` (`atLoss`; `readFrom`, `readTo`): `window` (the frames wanted), `linkFrames` (the frames arrived), `bytes`, and **`view.linkOwed`**, added for this
cell: the frames asked of the link whose bytes have not come (`docs/adr/telemetry-in-production.md` §8). The report had
no count of frames on the way (its `held` counts frames decoded into the store, and on demand its `window` is one frame),
so `linkOwed` is the smallest client field that gives it. Cell S's "steps painted after Wi-Fi off", which counts steps
and not frames, is not given for this cell.

## 3. The void rule

A round is **void**, and left out of every measure and of the verdict, when:

1. the loss did not happen (no read, or no `disable`);
2. the read holds no `linkOwed`, `linkFrames`, `bytes` or `at`;
3. **no frame was owed** at the read (`linkOwed` 0);
4. *nearby* only: its window had arrived at its own rate (`window` ≤ `linkFrames`);
5. **what was owed could have come before Wi-Fi went**: the owed bytes (`linkOwed` × `bytes` ÷ `linkFrames`) at the
   faster of the open's own rate (`bytes` ÷ `at`) and 44.2 Mbit/s fit in the time from the read's start to Wi-Fi's
   address going, taken as the command's return plus 0.31 s. A read after that moment can only undercount what was owed
   (a frame may come over the new network), so rules 3 and 5 then err toward void.

Rule 5 is stricter than the brief's "own fill rate": it voids every round the open's own rate voids, and more.

## 4. The rule and the run

* ***nearby* rides out the loss** if, in at least 9 of 10 valid opens, no step from Wi-Fi off to the walk's end waited
  over 100 ms or went unpainted (cell S's rule, re-stated with the void rule). Under 9 of 10: **pays the loss**, and the
  waits are the number.
* ***on demand***: the longest wait across the loss and how many opens left a step unpainted, valid opens only.
* Opens run in pairs, the arms' order shuffled by seed `20261224-owed`, until **10 valid opens an arm or 14 pairs**
  (`--pairs 14`; the driver stops at a pair's start once each arm has 10 valid). Misses and voids are reported by reason.
* *On demand* sits near the void rule's edge (*derived*): with a 0.3 s command and a group arriving at 44.2 Mbit/s,
  about 1.8 MB of the 3.7 MB group is owed at the read against the 1.7 MB the rule lets land in 0.31 s. If fewer than
  10 of its opens are valid in 14 pairs, the result says so and gives the valid ones as they are, without a verdict.
* Mobile data: at most 28 opens × 23.2 MB as if all on mobile, **0.65 GB** (*derived*; `--most-mb 650`).

```bash
python3 lab/phone/viewer_cells.py --origin lab=https://$LAB_HOST --out rows-o.jsonl --cells O --pairs 14 \
  --series dbts_b1-q8-g8 --seed 20261224-owed --most-mb 650 --wifi
python3 lab/phone/viewer_cells.py --read rows-o.jsonl
```

## 5. Predictions, theory

* *nearby*: the first-version page predicts a switch of 0.32–0.74 s + the time an app hears of the change, *theory*. A
  reader one step every 937 ms with frames still owed waits if the window ahead runs out before the new path delivers:
  **refuted** if fewer than 9 of 10 valid opens ride out the loss, which then reads *pays*.
* *on demand*: the ask in flight waits for the dead path to be noticed, then the re-dial, then the group's bytes: longer
  than cell S's 1.36–1.79 s from an ask made after the switch (*theory*). **Refuted** if the longest wait across the loss
  is under 1.36 s in most valid opens.

## 6. Fixtures and limits

The phone, its Chrome and carrier as `lab/phone/README.md` names them; the lab host's origin; `dbts_b1-q8-g8`. One
phone, one carrier, one Wi-Fi network: no claim past them. The loss is `svc wifi`, not a walk out of range. The
Android emulator shows behaviour only: no time from it is a phone's (§7).

## 7. Behaviour on the Android emulator

`.github/workflows/frames-owed-on-android.yml` runs cell O in the emulator's Chrome (Android 16 `google_apis` x86_64
image, Chrome 133, 4 GiB) on a GitHub runner against the commit's own images, two pairs on two synthetic HTJ2K series:
`ramp` (160 frames of 1024², lossless) and `small` (24 frames of 128²). Its first step runs the tests and requires a
mutant of the void rule (`owed == 0` never void) to fail them. **Behaviour only: no time here is a phone's.**

**Run 1** (2026-12-24, run 51666156095, commit `a7fa4083d`, on demand's command 0.5 s before frame 8's ask): 8 opens,
none failed (`raw/frames-owed-at-a-network-loss/emulator-1/`).

| arm, series | void by the rule | valid | at the read |
| --- | --- | --- | --- |
| *nearby*, `small` | 2 of 2, *no frame owed* | 0 | the whole series in |
| *nearby*, `ramp` | 0 | 2 of 2 | 154–156 of the window's 160 frames owed, the read 273–280 ms after the first picture |
| *on demand*, `small` | 1 of 2, *no frame owed* | 1 | 1 owed |
| *on demand*, `ramp` | 0 | 2 of 2 | 1 owed |

What it shows: the read lands at the command, the void rule separates a series held before the loss from one that
cannot be, and the rows and `--read` carry both. What it showed wrong: the emulator's `svc wifi disable` took 20 ms
(53–89 ms on *nearby*), so on demand's Wi-Fi went about 0.5 s **before** frame 8 was asked, and the rule called those
rounds valid; the command now goes at the ask itself (§2). Run 2 checks that form.

**Run 2** (2026-12-24, run 51669513662, commit `b7c976153`, the command at frame 8's ask): 8 opens, none failed
(`raw/frames-owed-at-a-network-loss/emulator-2/`).

| arm, series | void by the rule | valid | at the read |
| --- | --- | --- | --- |
| *nearby*, `small` | 2 of 2, *no frame owed* | 0 | all 24 frames in |
| *nearby*, `ramp` | 0 | 2 of 2 | 154 of 160 owed; no step over 100 ms or unpainted across the loss |
| *on demand*, `small` | 2 of 2, *no frame owed* | 0 | frame 8 in |
| *on demand*, `ramp` | 2 of 2, *what was owed could have come before Wi-Fi went* | 0 | 1 frame (0.64 MB) owed |

What it shows: each void reason that a fast link produces, on its own round, beside valid *nearby* rounds; on demand's
ask is a single frame in these series (no groups), so on the emulator's link it is in, or nearly, by the read. A valid
*on demand* round in this form is not shown on the emulator; on the phone's series its group of 8 is the case §4
derives near the rule's edge. The commands took 38–184 ms here, not the phone's.

## For the owner, in plain words

The earlier phone test said the default reader does not notice losing Wi-Fi, but in nine of ten tries the whole series
had already downloaded before Wi-Fi went, so the test asked nothing of the network. This cell turns Wi-Fi off while
frames are still on their way, and checks each try: at the moment of the loss the page now reports how many frames it
is still waiting for, and a try where nothing was owed, or where what was owed could have arrived anyway, is thrown out
by a rule written down before any phone run. Building it showed that the phone's Wi-Fi goes about a third of a second
after the command returns, so the command is now given at the moment the test aims at, not after it. On the emulator
the rule kept the tries that had frames owed and threw out the others, as it should; it times nothing. The phone sitting
runs it: about 55 minutes and at most 0.65 GB of mobile data. For *on demand* the phone may give fewer than ten valid
tries, because its 3.7 MB group can almost arrive in the third of a second before Wi-Fi really goes; the result will say
so rather than force a verdict.
