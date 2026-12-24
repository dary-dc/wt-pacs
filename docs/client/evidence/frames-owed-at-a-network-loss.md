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
*derived*): most rounds would be void. So the command is issued **before** the moment the loss is aimed at:

* ***nearby***: the command as the walk starts (the first step after the first picture). On `dbts_b1-q8-g8` (23.2 MB;
  its window about two groups of 8, about 7.4 MB) the window cannot have arrived by `t` ≤ 0.67 s at the fastest rate this
  phone has shown, 44.2 Mbit/s (window bytes ≥ 2 × 44.2 Mbit/s × `t`, *derived*); the whole series cannot be held before
  4.2 s. The read's moment after the first picture is in each row (`atLoss.afterFirstPictureMs`).
* ***on demand***: the command 0.5 s before frame 8 is asked (0.437 s after frame 7's step), so the loss is aimed at
  about 0.1 s into frame 8's ask with a 0.3 s command, inside its group's transfer. The row gives Wi-Fi off after frame
  8's step and the command's own time.

**The check in the rows.** Once the command has returned (and, on demand, once frame 8 is asked), on a DevTools
connection of its own, the driver reads the report's `view` (`atLoss`; `readFrom`, `readTo`): `window` (the frames wanted), `linkFrames` (the frames arrived), `bytes`, and **`view.linkOwed`**, added for this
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

To be added: the workflow `.github/workflows/frames-owed-on-android.yml` runs cell O in the emulator's Chrome against the
release images on two series, one small enough to arrive before the loss (void), one that cannot (valid).
