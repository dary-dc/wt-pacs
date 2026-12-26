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
return + 0.31 s, and let a round's owed bytes land at the faster of its own rate and 44.2 Mbit/s (its rule 5 as it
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
the loss's earliest later than the truth. That puts the true removal **earlier** than the interval, the safe side for
the rule (§3): a frame owed at a later moment was owed at an earlier one, and the residue has longer to drain (*derived*;
amended 2026-12-24 23:55 at the fix review's m3). The loss also carries the clock checks either side of its removals (the last
ending before the first's receipt, the first starting after the last's): their offsets' distance and their half spreads
summed (`loss.clocksApart`), for rule 3 below.

**The check in the rows.** From just before the command until the `enable`, the driver reads the report's `view` about
every 100 ms on its second connection (`polls`, each bracketed by this host's ms): `bytes` (the coded bytes of frames
whose last byte has come), `linkFrames`, **`view.linkOwed`** (the frames wanted of the link whose bytes have not come,
every record in state `wire`, a fill frame recorded before its run is sent included; added for this cell, `docs/adr/telemetry-in-production.md` §8), `window`, `decodedAhead` (the margin held ahead of the
hand). The report had no count of frames on the way (`held` counts frames decoded into the store, and on demand's
`window` is one frame), so `linkOwed` is the smallest client field that gives it. On the steps' clock the loss is the
interval's middle less the page's clock from the poll read in the least time; its error is the interval's half width
plus that poll's half time, given in each row. Each row also gives the bytes' return (the first poll whose `bytes`
exceeds the last poll's before the loss, at most that poll's end after the loss's earliest) and how long, at least, no
bytes came after the loss. Cell S's "steps painted after Wi-Fi off", which counts steps and not frames, is not given.

## 3. The void rule

*Amended 2026-12-24 23:55, before any counted run, at the second blind review* (its findings B1, M1, m1 to m4 on the
work ledger; the form it read is `f84ca683c`). That form voided a round when **bytes came across the loss** (any frame's
last byte between the two polls below). With polls about 100 ms apart that asked for no frame for 0.4–0.65 s around the
address removal, so it dropped the rounds whose new path delivered fast: a void reason that **follows the outcome** the
verdict measures, leaving the valid rounds enriched in slow recoveries and, if the old path carries up to its address
removal, *nearby* with none (*derived* there). It also let an inverted interval (earliest past latest) pass. The rule
below replaces it: no rate, and bytes across the loss are no longer a reason.

**A failed open is not void** (amended 2026-12-25 00:45, before any counted run, at the third blind review's B1; the
form it read is `0f89aa534`). That form dropped every failed open before reading a rule, so an open the loss broke (an
`error:` status such as "the session was lost and could not be re-dialled", an uncaught error, a step not painted in
time, the loss's own poll unanswered) left the verdict and the driver ran on until ten others passed: the worst outcome
could never count against *rides out*. Now an open whose failure was seen at or after the `disable` was issued (its
`failedMs` against the disable's `issuedMs`, this host's clock) **counts in its arm** whatever the rules below say, its
polls and switches kept in its row: in *nearby* as not riding out, in *on demand* as a step unpainted, listed by its
failure. One whose failure came before it is a **miss**, listed by reason in its arm's line, and counted in neither.
*What it does* (*derived*): a failure seen after the disable but caused before it counts against the arm, the safe side
for *rides out*; the void rules no longer read a failed open, since its polls stop at the failure and a void reason
would follow it. A failure of the driver's own after the disable (the `enable` command raising, the phone's events
unread) counts the same way, as the loss's outcome, listed by that failure: also the safe side. A `disable` command that
raised leaves no `disable` in the row, so its open is a miss though Wi-Fi may have gone (amended 2026-12-25 02:30, before
any counted run, at the fourth blind review's m2).

A round is **void**, and left out of every measure and of the verdict, when:

1. the loss did not happen (no `disable`, or no poll);
2. the phone's events hold no time of the loss (no `wlan0` address removal after the command, no stamp, or no clock
   check: an `ip monitor` refused by the phone voids every round, and the log's own row says so);
3. **the loss's time cannot be trusted**: its interval is inverted (earliest after latest), there is no clock check on
   each side of its removals, or those two checks' offsets are further apart than their half spreads summed (the phone's
   wall clock stepped, or drifted past what the checks resolve);
4. no poll read the view surely before the loss (ending at or before its earliest) or surely **0.2 s** after it
   (starting at or after its latest + 0.2 s);
5. either poll holds no `linkOwed` or `linkFrames`, or **the poll after the loss did not read the view in its own
   span**: its report's `openMs − view.at` exceeds its `hostMs` span, or `view.at` is missing (the report reuses the
   view's last answer when its `telemetry()` call fails, and a reused answer can be the first poll's own, which shrinks
   the difference below and inflates the bound; amended 2026-12-25 00:45 at the third blind review's M1);
6. **no frame was surely owed**: `linkOwed(before) − (linkFrames(after) − linkFrames(before))` is 0 or less.

*Why rule 6 bounds* (*derived* from the fields' definitions): `linkOwed` at the first poll counts the frames asked of
the link whose last byte the page had not received; `linkFrames` counts every frame whose last byte it has received, and
only grows. Of the first poll's owed frames, at most `linkFrames(after) − linkFrames(before)` reached the page by the
second poll; the rest had not reached it 0.2 s after the loss's latest. Frames asked between the polls and arrived also
count in the difference, so the bound is only lower (conservative); frames asked after the loss are not in the first
poll's `linkOwed`. Those frames left over were not whole in the page when Wi-Fi went, and could have been whole **on the
phone** only if Chrome held their last bytes, in its sockets or its network process, for over 0.2 s plus the loss's
error without handing them to the downloader, which reads them in a worker as they come. That residue is the rule's
named assumption (*theory*, not measured). Each valid row gives the bound as **the frames owed at the loss, at least**,
beside `linkOwed` at the poll before it, and how long, at least, no bytes came after the loss.

*What it does to the arms* (*derived*, not measured): a round is now void only when as many frames arrived between the
polls as were owed at the first, so the bound no longer reads how soon bytes return but how many were still to come. The
interval between the two polls is the loss's width + 0.2 s + up to two poll gaps, about 0.3–0.55 s at the emulator's
widths (88–125 ms) and poll gaps (about 122 ms); the phone's are not measured. At 44.2–48.0 Mbit/s a 0.46 MB frame of
`dbts_b1-q8-g8` completes every 77–84 ms, so a link carrying at full rate the whole interval lands about 4–7 frames.

* *nearby*: its window (about 16 frames) was whole 0.73–0.94 s after the first picture in cell S's rows, and the loss
  falls at the first picture + the command's time + about 0.31 s, so about 3–7 frames are owed at the poll before it
  (the command's time on the phone not measured). A
  round is void only if the old path, or a new one, delivered all of them by the poll after; one whose link stopped at
  the loss stays valid however fast it recovers. A round whose window completed that soon had at most about 0.3 s
  without frames to ride out: dropping it leans the valid set toward *pays*; that lean is named, not removed. Its size
(m1 of the third blind review): a round is void by rule 6 only when the new path delivered every owed frame by the
second poll's start, 214–322 ms after the loss's latest in run 5 (*measured*, §7), against §5's predicted switch of
0.32–0.74 s (*theory*): only a recovery faster than that floor is dropped.
* *on demand*: frame 8's group of 8 (3.7 MB) needs 0.62–0.67 s, the loss falls 0.35–0.5 s after its ask, so about 2–4
  of its frames are owed; the same holds.

If either arm gives fewer than 10 counted rounds (valid, or failed after the loss) in 14 pairs, the result says so by reason and gives the valid ones as
they are, without a verdict unless 2 of *nearby*'s already did not ride out (§4). The earlier form is in git at `f84ca683c`.

## 4. The rule and the run

*Amended 2026-12-25 00:45, before any counted run* (§3, *a failed open is not void*): an arm's opens **counted** are
its valid ones and those failed after the loss.

*Amended 2026-12-25 02:30, before any counted run, at the fourth blind review's B1* (the form it read is `670823ab1`).
That form read *nearby* only from 10 counted, over every counted open (`rode ≥ 9n/10`, n up to 14), while the driver
stops after 4 failed opens in a row in either arm: an outcome that breaks the page in both arms ended the run after two
pairs reading no verdict, though 2 opens not riding out already put 9 of 10 out of reach, and the threshold moved with
n. Now the verdict is read on the arm's **first 10 counted opens in run order**, a cut the driver fixes before any
outcome is read, and **2 counted opens not riding out decide *pays the loss*** whenever they come.

* ***nearby* rides out the loss** if, in at least 9 of its first 10 counted opens in run order, no step from Wi-Fi off
  to the walk's end waited over 100 ms or went unpainted (cell S's rule, re-stated with the void rule); an open failed
  after the loss rode out nothing. **Pays the loss** once 2 of them did not, at 10 counted or fewer, and the waits are
  the number; counted opens past the first 10 are reported, not read.
* ***on demand***: the longest wait across the loss (valid opens) and how many counted opens left a step unpainted, an
  open failed after the loss among them.
* Opens run in pairs, the arms' order shuffled by seed `20261224-owed`, until **10 counted opens an arm or 14 pairs**
  (`--pairs 14`; the driver stops at a pair's start once each arm has 10 counted). Failures after the loss, voids and
  misses are reported by reason in each arm's line.
* Fewer than 10 counted opens in an arm when the run ends (14 pairs, or 4 failed opens in a row in either arm, which
  stops it as a broken setup): *nearby* reads *pays the loss* if 2 of its counted did not ride out, else the result gives
  the voids by reason and the valid ones as they are, without a verdict (§3, *what it does to the arms*).
* Mobile data: at most 28 opens × 23.2 MB as if all on mobile, **0.65 GB** (*derived*; `--most-mb 650`).

```bash
python3 lab/phone/viewer_cells.py --origin lab=https://$LAB_HOST --out rows-o.jsonl --cells O --pairs 14 \
  --series dbts_b1-q8-g8 --seed 20261224-owed --most-mb 650 --wifi
python3 lab/phone/viewer_cells.py --read rows-o.jsonl
```

## 5. Predictions, theory

* *nearby*: the first-version page predicts a switch of 0.32–0.74 s + the time an app hears of the change, *theory*. A
  reader one step every 937 ms with frames still owed waits if the window ahead runs out before the new path delivers:
  **refuted** if fewer than 9 of the first 10 counted opens ride out the loss, which then reads *pays*.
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
mutant of the void rule to fail them (run 1 and run 2: `owed == 0` never void; from §3's first amendment: rule 5 dropped; from its 2026-12-24 23:55 one: rule 6's bound dropped). **Behaviour only: no time here is a phone's.**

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
| *nearby*, `ramp` | 1 of 2, *bytes came across the loss* | 1 | the valid one: 151 of 160 owed, no bytes from 25 ms before the loss's earliest to at least 971 ms after it; the void one: no bytes from 10 ms before it to 236 ms after, then bytes again in the poll ending 358 ms after it (starting 336 ms after it), past the rule's 0.2 s after the loss's latest (325 ms after its earliest) |
| *on demand*, `small` | 2 of 2, *no frame owed* | 0 | frame 8 in before the loss |
| *on demand*, `ramp` | 2 of 2, *no frame owed* | 0 | frame 8 in before the loss |

What it shows: *bytes came across the loss* on a round of its own. There the frames that came 336 ms after the loss's
earliest came after the old path had stopped (flat from before the loss), so they most likely rode the new path: the
rule voided a round whose new path delivered by the poll after the loss, an error toward void that follows the outcome
(*derived* from its rows; §3's amendment of 2026-12-24 23:55 removes it; m4 of the second review corrected this row's times in
place: "at 336 ms, inside the rule's 0.2 s" read the poll's start against the earliest, not the rule's bound). A valid *on demand* round is still not shown on the emulator (its series has no groups).
No time here is a phone's.

*Run 4 read again by §3 as amended 2026-12-24 23:55* (not rerun; its rows' losses recomputed from its phone's events by the
new `loss_at`, which adds the clock checks; `raw/frames-owed-at-a-network-loss/emulator-4/read-by-the-count-bound.txt`):
the same eight loss spans; every round's clock checks agree (offsets 0.1–15.9 ms apart against 13.9–32.2 ms of half
spreads summed). The recomputation (m2 of the third blind review), from the repository's root:

```bash
R=docs/client/evidence/raw/frames-owed-at-a-network-loss/emulator-4
python3 - "$R" <<'PY'
import json, sys
sys.path.insert(0, "lab/phone")
import viewer_cells as v
events = [json.loads(l) for l in open(f"{sys.argv[1]}/rows-o-phone-net.jsonl") if l.strip()]
rows = [json.loads(l) for l in open(f"{sys.argv[1]}/rows-o.jsonl") if l.strip()]
for r in rows:
    if r.get("cell") == "O" and r.get("switches"):
        r["loss"] = v.loss_at(events, next(s["issuedMs"] for s in r["switches"] if s["what"] == "disable"))
open("/tmp/rows-4.jsonl", "w").writelines(json.dumps(r) + "\n" for r in rows)
PY
python3 lab/phone/viewer_cells.py --read /tmp/rows-4.jsonl
```

| arm, series | void by the rule | valid | in the rows |
| --- | --- | --- | --- |
| *nearby*, `small` | 2 of 2, *no frame surely owed* | 0 | 0 owed, all 24 frames in |
| *nearby*, `ramp` | 0 | 2 of 2 | at least 151 and 152 owed at the loss (151 − 0; 153 − 1, the round the first form voided) |
| *on demand*, `small` | 2 of 2, *no frame surely owed* | 0 | 0 owed |
| *on demand*, `ramp` | 2 of 2, *no frame surely owed* | 0 | 0 owed |

The round voided before by bytes across the loss is valid now, with its one frame across the loss taken off what was
owed. No time here is a phone's.

**Run 5** (2026-12-25, run 51689784681, commit `329cdd51c`, §3 as amended 2026-12-24 23:55; its first step's mutant,
rule 6's bound dropped, failed the tests): 8 opens, none failed (`raw/frames-owed-at-a-network-loss/emulator-5/`).
Every loss found, 89–150 ms wide; every round's clock checks agree (0.02–22.7 ms apart against 14.8–39.6 ms).

| arm, series | void by the rule | valid | in the rows |
| --- | --- | --- | --- |
| *nearby*, `small` | 2 of 2, *no frame surely owed* | 0 | all 24 frames in before the loss |
| *nearby*, `ramp` | 0 | 2 of 2 | at least 154 and 155 owed (no frame between the two polls); no step over 100 ms or unpainted across the loss |
| *on demand*, `small` | 2 of 2, *no frame surely owed* | 0 | frame 8 in before the loss |
| *on demand*, `ramp` | 2 of 2, *no frame surely owed* | 0 | frame 8 (one frame, no groups) in before the loss |

What it shows: the amended rule end to end, its clock check and its bound in the rows and `--read`. A round with frames
arriving across the loss and some still owed is not in it (the run-4 round read again above is). A valid *on demand*
round is still not shown on the emulator. No time here is a phone's.

*Runs 4 and 5 read again by §3–4 as amended 2026-12-25 00:45* (not rerun; run 4's losses recomputed as above;
`raw/frames-owed-at-a-network-loss/emulator-4/read-failed-opens-counted.txt` and `emulator-5/` beside it): the same
verdicts and counts, each arm's line now giving its failures after the loss, voids and misses (none failed, *measured*:
the one failed open in each run is a warm-up's, outside cell O). Rule 5's new check voids none: in run 5's 776 polls and
run 4's 780, `openMs − view.at` falls short of each poll's own span by at least 20 ms (*measured* from the rows). A failed open
after the loss is not shown on the emulator; the tests make one (an open whose step raises once Wi-Fi is off, and one
whose failure comes while the poll before the disable is in flight, a miss). No time here is a phone's.

*Runs 4 and 5 read again by §3–4 as amended 2026-12-25 02:30* (not rerun; run 4's losses recomputed as above;
`raw/frames-owed-at-a-network-loss/emulator-4/read-first-ten-counted.txt` and `emulator-5/` beside it): the same counts
and no verdict in each, *nearby*'s line now naming its first 2 counted of 2 (*measured*: 2 valid, none failed, under 2
not riding out). The rule's early *pays* and its first-10 cut are not shown on the emulator; the tests make both, and an
open failed at its end with no exception (the page found hidden), counted. No time here is a phone's.

## For the owner, in plain words

The earlier phone test said the default reader does not notice losing Wi-Fi, but in nine of ten tries the whole series
had already downloaded before Wi-Fi went, so the test asked nothing of the network. This cell turns Wi-Fi off while
frames are still on their way and checks each try against a rule written down before any phone run. Its first version
guessed when Wi-Fi really went and how fast the remaining frames could still arrive, and the review showed the guess
could keep a try in which everything had in fact arrived. Now the phone itself says when its Wi-Fi addresses went, the
page is asked ten times a second how many frames it is still waiting for, and a try counts only if, of the frames it
was waiting for just before Wi-Fi went, some had still not come a fifth of a second after: those were truly still owed.
An earlier form threw out every try in which anything arrived in that moment, which threw out exactly the quick
recoveries the test looks for; it now counts what was still missing instead, and throws a try out if the phone's clock
cannot be trusted around the moment Wi-Fi went. A try in which the viewer broke after Wi-Fi went (an error on screen,
a step that never painted) now counts against "rides it out" instead of being replaced by another try, and a try whose
page reused an old count instead of reading a fresh one is thrown out. The verdict is read on the first ten tries that
count, in the order they ran, and two tries that did not ride it out settle it as "pays" even if the run stops early. On the emulator this worked as meant: the phone's events were readable, each try found its moment, and tries with
nothing owed were thrown out. It times nothing. The phone sitting runs it: about 55 minutes and at most 0.65 GB of
mobile data; if the phone refuses to show its network events, every try is thrown out and the result says so.
