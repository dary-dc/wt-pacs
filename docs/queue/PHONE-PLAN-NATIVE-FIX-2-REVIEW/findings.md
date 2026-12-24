# PHONE-PLAN-NATIVE-FIX-2-REVIEW: findings

Blind review (this session wrote none of the work) of `docs/queue/PHONE-PLAN-NATIVE/page.md` §B1 as corrected at ledger
`7fff86a9f`, against `docs/queue/PHONE-PLAN-NATIVE-FIX-REVIEW/findings.md`, 2026-12-24. Attacked first, as the brief asks:
whether B1 names one design, and whether that design can count a round with the window arrived at the loss. Read at
`claude/phone-switch-frames-owed` `f72fc0a72` (cell O's page `docs/client/evidence/frames-owed-at-a-network-loss.md`,
unchanged since `dd95330fa`; `lab/phone/viewer_cells.py` `void`, `AT_THE_WALKS_START`, `FASTEST_FILL`,
`LOSS_AFTER_RETURN_S`; `client/transport/downloader.js` `arrivals`, `record`, `wireMs`; `client/view/controller.js`
`openingWant`) and cell S's rows (`docs/phone-rows/raw/2026-12-22/phone-sitting-1/viewer-switch-0318beb2d.jsonl`, one S23,
home Wi-Fi, pairs 1–9 *nearby*, 10 *on demand*). Labels: *stated*, *measured* (a row), *derived*, *theory*. Nothing run on
a phone; `openingWant` run in node at `f72fc0a72`.

## Answer to the attack

**One design: yes.** B1 names cell O, at `dd95330fa` or the commit its review accepts, drops its own void rule and
timing, and says it adds none. (What it still asks of the cell beyond cell O's page is M1.)

**Can that design count a round with the window arrived at the loss: yes (B1).**

## Blocker

**B1 (in cell O, which the page runs as written). Rule 5's two numbers are estimates, not bounds, and both err toward
valid.** Cell O reads the view once, just after the disable command returns (`readFrom`), and voids a round when the owed
bytes "at the faster of the open's own rate (`bytes` ÷ `at`) and 44.2 Mbit/s fit in the time from the read's start to
Wi-Fi's address going, taken as the command's return plus 0.31 s" (*stated*, §3 rule 5; `void()`). A round whose owed
frames arrive in that gap at a faster rate, or in a longer gap, is counted valid with the window on the phone at the loss.
* *44.2 Mbit/s is not the fastest rate this phone has shown* (`FASTEST_FILL`'s comment). It is 7,378,024 B × 8 ÷ pair 5's
  report `fillMs` 1,335 ms (*derived*), the time from the dial to the window **decoded**: the dial and the last decodes
  are in it, the fix review's B1 again. The link's own rate, each frame's bytes over its `wireMs` (last byte − the later of
  its ask and the previous frame's last byte, `landed`), averages 43.4, 42.5, 46.9, 43.7, 45.5, 31.2, 48.0, 44.5, 43.4
  Mbit/s in pairs 1–9 (*derived*: `view.bytes ÷ linkFrames ÷ downloadMs`, means over the open): above 44.2 in four of
  nine, and single frames faster still (the rows hold means only). The open's own rate, `bytes ÷ at` with `at` from the
  open, is lower again.
* *0.31 s is one switch*: step 2 of the 12-22 sitting, "with battery saver on and 19 background tabs" (*stated*,
  `PHONE-SITTING-1-READ/read.md` l. 18), not cell O's conditions; cell O logs no address removal of its own
  (`viewer_cells.py` has no `phone_net` read).
* *Size* (*derived*): in 0.31 s, 44.2 Mbit/s carries 1.71 MB, 48.0 carries 1.86 MB, and a 0.5 s lag at 48.0 carries
  3.0 MB, about six of this series' 0.46 MB frames. A round owing 1.7–3.0 MB at the read is counted though its frames may
  all have come. And `bytes ÷ linkFrames` is the mean of the frames arrived, the group's larger first frame among them,
  so the owed later frames are overstated (*theory*), the same direction.
* *How often* (*derived*, cell S's rows): cell O's *nearby* command fires at slice ≥ 1, which, with no wait for the fill,
  is the walk's first step: 45–134 ms after the first picture in cell S's *on demand* arm (10 opens), which also waits no
  fill. The read is then about 0.1–0.25 s after the first picture, likely well before most of the 7.4 MB is in, so most
  rounds should owe far more than 3 MB. The flaw is at the margin, but the rule does not guarantee what it claims.

*Simplest fix* (for PHONE-SWITCH-FRAMES-OWED, before any counted run): rule 5 takes the round's own loss, Wi-Fi's address
removal read in the phone's events as the 12-24 20:55 amendment already asks (`phone_net.py`'s `ip -timestamp`, clock
join and its error named), and a rate that bounds the link from above: twice the fastest per-frame rate in the rows
(about 96 Mbit/s), as the brief's first `2 ×` had, or the Wi-Fi link speed the phone reports for the round. What it
removes: `LOSS_AFTER_RETURN_S`, a constant from another sitting's conditions.

## Major

**M1. The *pays* outcome leads to a number cell O does not give.** The page's *pays* branch sets "the browser's recovery,
the time from the loss to the first rise of `view.bytes` after it" against *FV* and B3, and asks each row for the margin
at the loss; cell O's page reads once, before the loss, and its *pays* leads to "the measured wait across the loss"
(§1). The page lists this (points 2, 3, 7) but defers it, while saying it runs cell O "as written": run so, its *pays*
outcome has no number. The 20:55 amendment to PHONE-SWITCH-FRAMES-OWED already asks the polls, the loss in the phone's
events, the recovery and the margin; cell O at `dd95330fa` follows none of them. *Fix:* the same amendment; the page
stands once cell O's accepted commit gives both.

## Minor

* **m1.** "The 10-frame window, 7,378,024 B" is wrong at the open: `openingWant(50, nearby, 15, 8)` at `f72fc0a72` gives
  frames 0–15, two groups of 8 (the memory window 15 of 2560 × 3328 × 2 B frames, held as whole groups), and 7,378,024 B
  is 31.8 % of the series' 23,206,924 B for 32 % of its frames (*derived*). The report's `window` 10 is read at the walk's
  end, cursor at 49 (groups 48–49 and 40–47). So point 5's "§2 still says about two groups of 8, about 7.4 MB where cell
  S's rows give 10 frames" is itself wrong; cell O's count is right (when `series.fillFrames: 10` is taken is *not
  checked*). The 734–937 ms and the 0.37–0.41 s are unaffected.
* **m2.** Point 1's "not checked" can be checked: the first case holds (*derived* above, the walk's first step 45–134 ms
  after the first picture with no fill wait; *nearby* in cell S waited the fill, its first step 33–104 ms after it).
  Under *nearby*'s decoding the step may come later (*theory*).
* **m3.** For PHONE-SWITCH-FRAMES-OWED-REVIEW: *on demand*'s command is coded at slice ≥ 8 with no delay
  (`AT_FRAME_8S_ASK`), that is at frame 8's step, not "0.5 s before frame 8 is asked" as §2 says (point 6 quotes §2).

## Closed and holding

The fix review's B1 on the page (its own void rule and timing dropped; one design named; "inside the 0.73 s" restated as
decoded, 734–937 ms recomputed: pairs 1–9 `fillView.at − firstPictureMs`), M1 (the margin from frames arrived, the decoded
one labelled a lower bound), m1, m2. Totals recomputed and hold: B 55 + 190 = 245 min; A, B, C 230–270 + 245 + 90 =
565–605 min (9.4–10.1 h); with R 605–645 (10.1–10.8 h); GB unchanged. The owner's paragraph's "about four hours" is 245
min. Nothing outside the page changed in `7fff86a9f`.

## Verdict

The page now names one design; that design, as pushed, can still count a round with the window arrived at the loss (B1),
and does not give the number the page's *pays* outcome needs (M1). Both are cell O's, whose row is still building before
any counted run: the action is a dated amendment to PHONE-SWITCH-FRAMES-OWED (the 20:55 precedent), which its worker
re-reads at each push and its review attacks; no fix row for the page. The page is ready to hand to the owner once
PHONE-SWITCH-FRAMES-OWED-REVIEW accepts a cell O commit that closes B1 and M1. m1–m3 minor, gathered as the file's rule
says.

## For the owner, in plain words

The plan now points at a single test design for the network-change cell, as asked. But that design still has a small
hole: to decide whether a round really had pictures on the way when Wi-Fi went, it assumes your phone never downloads
faster than 44.2 Mbit/s and that Wi-Fi always disappears 0.31 s after the command. The first number was measured to the
moment the pictures were decoded, not received, and the phone's own records show it receiving faster than that in four of
nine opens; the second comes from a single switch made with battery saver on. So a round near the edge could still count
when nothing was left to arrive. In most rounds the cut comes early enough that this will not matter, but the rule
should be safe on its own: read the moment Wi-Fi really went from the phone, and use a speed that is a true ceiling. The
same test also does not yet record how soon the browser starts receiving again, which is the number the plan compares
the app against. Both are fixes to the test being built now, not to the plan, and they have been added to that row's
instructions before it runs anything.
