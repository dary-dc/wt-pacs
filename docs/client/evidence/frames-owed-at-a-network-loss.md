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

*Amended 2026-12-24 23:10, before any counted run, at the blind review of the first form* (its findings B1, B2 and m1
on the work ledger): the first form read the view once after the command returned, took the loss as that
return + 0.31 s, and let a round's owed bytes land at the faster of its own rate and 44.2 Mbit/s (rule 5 below as it
stood, `eff81710d`). That rule was **an estimate, not a bound, and erred toward valid**: the link's own per-frame rate in
cell S's rows ran up to 48.0 Mbit/s, 0.31 s was one switch, and a partly arrived frame counted whole (*derived* there).
The form below replaces it; the earlier one is in git at `eff81710d`.

**Where the loss falls.** Wi-Fi's address goes about 0.31 s *after* the command returns in cell S's one timed switch
(*derived*), and the command takes its own time (each row gives it). So the command is issued at the moment the loss is
aimed at, not before it:

* ***nearby***: the command at the first picture, polled every 20 ms on the driver's second DevTools connection. On
  `dbts_b1-q8-g8` (23.2 MB; its window about two groups of 8, about 7.4 MB) the window was whole 0.73–0.94 s after the
  first picture in cell S's rows (*derived* there, by the native plan's review); each row gives the loss after the first picture.
* ***on demand***: the command as frame 8 is asked, so the loss falls inside that ask's group if the group is not in by
  then; each row gives the loss after frame 8's step.

**The loss's own time.** The driver logs the phone's network events beside the rows (`lab/devices/phone_net.py`:
`ip -timestamp monitor link address route` and a clock check every 10 s). The loss runs from the first removal of an address on
`wlan0` received after the `disable` was issued to the last received within 1 s of it: the emulator removed its IPv6
addresses 35–103 ms before its IPv4 one (§7, run 3), and which family the session rode is not in the rows. Its `ip` stamp is the phone's wall clock in local time (the zone taken
from its receipt here, rounded to 15 minutes); the nearest clock check puts it on this host's clock to within that
check's spread (the phone's `date` read between two host reads); it is capped by its receipt on this host. The row's
`loss.hostMs` is that interval. *Theory, not measured*: `ip` stamps a message when it reads it, so the kernel's removal
can come a read's lag before the stamp; the lag is not bounded here, and a lag past the clock check's half spread moves
the loss's earliest later than the truth.

**The check in the rows.** From just before the command until the `enable`, the driver reads the report's `view` about
every 100 ms on its second connection (`polls`, each bracketed by this host's ms): `bytes` (the coded bytes of frames
whose last byte has come), `linkFrames`, **`view.linkOwed`** (the frames asked of the link whose bytes have not come,
added for this cell, `docs/adr/telemetry-in-production.md` §8), `window`, `decodedAhead` (the margin held ahead of the
hand). The report had no count of frames on the way (`held` counts frames decoded into the store, and on demand's
`window` is one frame), so `linkOwed` is the smallest client field that gives it. On the steps' clock the loss is the
interval's middle less the page's clock from the poll read in the least time; its error is the interval's half width
plus that poll's half time, given in each row. Each row also gives the bytes' return (the first poll whose `bytes`
exceeds the last poll's before the loss, at most that poll's end after the loss's earliest) and how long, at least, no
bytes came after the loss. Cell S's "steps painted after Wi-Fi off", which counts steps and not frames, is not given.

## 3. The void rule

A round is **void**, and left out of every measure and of the verdict, when:

1. the loss did not happen (no `disable`, or no poll);
2. the phone's events hold no time of the loss (no `wlan0` address removal after the command, no stamp, or no clock
   check: an `ip monitor` refused by the phone voids every round, and the log's own row says so);
3. no poll read the view surely before the loss (ending at or before its earliest) or surely **0.2 s** after it
   (starting at or after its latest + 0.2 s);
4. either poll holds no `bytes` or `linkOwed`;
5. **bytes came across the loss**: the second poll's `bytes` exceeds the first's;
6. **no frame was owed** at the first poll (`linkOwed` 0).

*Why rule 5 bounds* (*derived* from the fields' definitions): `bytes` only grows, so a valid round's page received no
frame's last byte from before the loss's earliest until 0.2 s after its latest; the `linkOwed` frames of the first poll
were therefore not whole in the page when Wi-Fi went. They could still have been whole **on the phone** only if Chrome
held their last bytes, in its sockets or its network process, for over 0.2 s plus the loss's error without handing them
to the downloader, which reads them in a worker as they come. That residue is the rule's named assumption (*theory*, not
measured): 0.2 s is two polls, and each row gives how long, at least, no bytes came after the loss, so a reader sees the
margin the round had over it. No rate enters the rule: `FASTEST_FILL`, the 0.31 s lag and the single read are gone.

*What it does to the arms* (*derived*): a round is valid only where the old path had stopped handing over frames by the
last poll before the loss. At 44.2–48.0 Mbit/s a 0.46 MB frame of `dbts_b1-q8-g8` completes every 77–84 ms, so a link
still carrying the group until its address goes completes a frame inside the 0.2 s after it and voids the round. Whether
the radio stops carrying before the address goes (*theory*: `svc wifi disable` disconnects first) is what the rows show;
on demand's 3.7 MB group needs 0.62–0.67 s at those rates, so with a command and a lag of 0.31 s or more its group is not
in at the loss, and its valid rounds no longer depend on a rate's bound, as the first form's near-edge estimate (1.8 MB
owed against 1.7 MB allowed) did. If either arm gives fewer than 10 valid rounds in 14 pairs, the result says so by
reason and gives the valid ones as they are, without a verdict.

## 4. The rule and the run

* ***nearby* rides out the loss** if, in at least 9 of 10 valid opens, no step from Wi-Fi off to the walk's end waited
  over 100 ms or went unpainted (cell S's rule, re-stated with the void rule). Under 9 of 10: **pays the loss**, and the
  waits are the number.
* ***on demand***: the longest wait across the loss and how many opens left a step unpainted, valid opens only.
* Opens run in pairs, the arms' order shuffled by seed `20261224-owed`, until **10 valid opens an arm or 14 pairs**
  (`--pairs 14`; the driver stops at a pair's start once each arm has 10 valid). Misses and voids are reported by reason.
* Fewer than 10 valid opens in an arm after 14 pairs: the result gives the voids by reason and the valid ones as they
  are, without a verdict (§3, *what it does to the arms*).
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
mutant of the void rule to fail them (run 1 and run 2: `owed == 0` never void; from §3's amendment: rule 5 dropped). **Behaviour only: no time here is a phone's.**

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

**Run 3** (2026-12-24, run 51678244052, commit `6f0446303`, §3's amended form; its loss the first removal alone, then
re-read here with the span from the first to the last within 1 s, which `1cc626e17` makes the rule): 8 opens, none
failed (`raw/frames-owed-at-a-network-loss/emulator-3/`, the phone's events beside the rows). Both reads give the same
verdicts.

| arm, series | void by the rule | valid | in the rows |
| --- | --- | --- | --- |
| *nearby*, `small` | 2 of 2, *no frame owed* | 0 | all 24 frames in before the loss |
| *nearby*, `ramp` | 0 | 2 of 2 | 153–155 of 160 owed at the last poll before the loss; no bytes for at least 2.8 s after it; no step over 100 ms or unpainted across it |
| *on demand*, `small` | 2 of 2, *no frame owed* | 0 | frame 8 in before the loss |
| *on demand*, `ramp` | 2 of 2, *no frame owed* | 0 | frame 8 (one frame, no groups) in before the loss |

What it shows: `ip monitor` is allowed to `adb shell` on this image and every round found its loss; the polls ran about
every 122 ms, each 32–75 ms long; the rule's two polls either side of the loss, the bytes' plateau and the void reasons
on their own rounds; the emulator's address removals came 147–278 ms after the command returned. The phone's own policy
on `ip monitor`, its address order and its link's behaviour are not shown by it. No time here is a phone's.

**Run 4** (2026-12-24, run 51681138140, commit `1cc626e17`, the rule as §3 states it): 8 opens, none failed
(`raw/frames-owed-at-a-network-loss/emulator-4/`). Each loss spans four removals (three IPv6, one IPv4), 88–125 ms wide.

| arm, series | void by the rule | valid | in the rows |
| --- | --- | --- | --- |
| *nearby*, `small` | 2 of 2, *no frame owed* | 0 | all 24 frames in before the loss |
| *nearby*, `ramp` | 1 of 2, *bytes came across the loss* | 1 | the valid one: 151 of 160 owed, no bytes from 25 ms before the loss's earliest to at least 971 ms after it; the void one: no bytes from 10 ms before it to 236 ms after, then frames again at 336 ms, inside the rule's 0.2 s after the loss's latest |
| *on demand*, `small` | 2 of 2, *no frame owed* | 0 | frame 8 in before the loss |
| *on demand*, `ramp` | 2 of 2, *no frame owed* | 0 | frame 8 in before the loss |

What it shows: *bytes came across the loss* on a round of its own. There the frames that came 336 ms after the loss's
earliest came after the old path had stopped (flat from before the loss), so they most likely rode the new path: the
rule voids a round whose new path delivers within 0.2 s of the loss's latest, an error toward void, not toward valid
(*derived* from its rows). A valid *on demand* round is still not shown on the emulator (its series has no groups).
No time here is a phone's.

## For the owner, in plain words

The earlier phone test said the default reader does not notice losing Wi-Fi, but in nine of ten tries the whole series
had already downloaded before Wi-Fi went, so the test asked nothing of the network. This cell turns Wi-Fi off while
frames are still on their way and checks each try against a rule written down before any phone run. Its first version
guessed when Wi-Fi really went and how fast the remaining frames could still arrive, and the review showed the guess
could keep a try in which everything had in fact arrived. Now the phone itself says when its Wi-Fi addresses went, the
page is asked ten times a second how many frames it is still waiting for, and a try counts only if the page received
nothing from just before Wi-Fi went until a fifth of a second after: then the frames it was waiting for were truly still
owed. On the emulator this worked as meant: the phone's events were readable, each try found its moment, and tries with
nothing owed were thrown out. It times nothing. The phone sitting runs it: about 55 minutes and at most 0.65 GB of
mobile data; if the phone refuses to show its network events, every try is thrown out and the result says so.
