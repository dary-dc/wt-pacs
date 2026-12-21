# SPLIT-RUN-PROTOCOL-REVIEW: findings

Blind review, 2026-12-21, of `docs/transport/evidence/network-change.md` §7 on `claude/network-change-theory` at
`9bded668d` (PR 576), against §6 at the same commit and CLAUDE.md §Measurement; the author's status file read only after
these findings were formed. Read beside it: PR 583's page and downloader (`claude/network-change-split-tools` at
`496f5881c`: `lab/session-survival/page.js`, `client/transport/downloader.js`, `lab/session-survival/README.md`),
`handover.py` at `claude/migration-official`, and arm A's run of 2026-12-21 (`claude/work-ledger:docs/queue/PHONE-NETWORK-2026-12-21.md`,
its `tools/cell-a.sh` and `a-migration/summary.txt`). Nothing was run. Severity: **blocker** (the run would hand the owner a
verdict set by the setup, not by the arm), **major**, **minor**, **nit**.

Held: §6's predictions and refutations are quoted verbatim in §7's verdict rules; every quantity is a wait; the host's cap
is named and the reading cell is far under it; C3, C4 and the void list close arm A's three harness faults; C1–C8 are
interventions, each with what is lost when it fails.

## Blockers

**B1. Measurement 2's arm cannot show `T`: the transport file is fetched over USB, not the radio.** §4 places `T`, "the
viewer's transport-file fetch, `2R` to `3R`", between the viewer and the lab page; §7 scores 2 as `follow=always` minus
`off`. PR 583's page sets `transportFile: FOLLOW ? new URL("/wt/dev-transport.json", location.href).href : undefined`
(`page.js`, *source*), the page's own origin, and the phone's page is served from the laptop through `adb reverse
tcp:8792 tcp:8792` at `http://localhost:8792` (`cell-a.sh`, *source*; §7's C3 keeps that page server). So the fetch rides
USB, which the switch does not touch: `follow=always` differs from `off` by a few milliseconds whatever the viewer
really pays (*derived*), and §6's refutation ("if the medians differ by less than one `R`") fires from the fixture. The
arm loses to its fixture, not its merits. Fix: the transport file (or the page) from an origin across the radio — the lab
host's, as PHONE-VIEWER-DRIVER opens the viewer on its host's own origin — named in Fixtures; else measurement 2 does
not run, said. The conditional sixth arm (the viewer, "only if the driver reads its frame waits") is decided before the
run, not at it.

**B2. The switch's phase within the pace is fixed, so measurement 1's verdict is set by one constant.** The reading cell
switches "Wi-Fi off at 8 s … after the page is ready" with an ask every 937 ms; if the asks start at ready, every round
switches `a` ≈ 8 000 mod 937 = 504 ms after an ask, and the next ask, the first send on the dead route (§4: the session
"dies at its first send after the old network's route is gone"), comes about 433 ms after the switch (*derived*). Then
`t_closed − t_change` in `off`, which refutation 1 thresholds at 0.3 s, is about `P − a` by construction: at this phase
it is refuted, at `a` > 0.64 s it is not (*derived*). The gain of `change=redial` and `follow=failure` over `off` moves the
same way. (`handover.py` times from the tab's opening, not ready, so there `a` drifts with load time, uncontrolled: no
better.) Recording `a` per switch does not vary it. Fix: each round's switch at 8 s plus an offset drawn uniform in
`[0, P)`, the list drawn and written into §7 before the run, the same offset for every arm of a round (paired); the
verdict on the median over that uniform `a`, with each switch's `a` beside its row.

**B3. The re-check misses the likeliest way a `change` arm loses to its implementation: firing early.** `change` is not
only a network switch. The WICG draft (fetched 2026-12-21, `wicg.github.io/netinfo`, sha256 prefix `0e287090317b`):
"When the properties of the underlying connection technology change, due to a switch to a different connection type or
effective connection type, change in upper bound on the downlink speed of the first network hop, or change in effective
downlink or rtt estimates, the user agent MUST run the steps to update the connection values", which fire `change` when
the rounded rtt or downlink moves "10% greater or smaller" (*source*; Chrome's own thresholds not read). PR 583's
`networkChanged()` redials (`change=redial`) or recycles (`change=recycle`) on every `change` and every `online`
(*source*). So (i) a `change` from an estimate, or one to type `none` before the new default exists, can make
`change=redial` dial into no route, fail, and wait `redialMs`; (ii) at Wi-Fi back, an estimate `change` while mobile is
still the default makes `change=recycle` dial on mobile, and 3's refutation ("the new session's first server row carries
the mobile address") fires though make-before-break on the right `change` was never tried; (iii) §7's `t_change`, "the
first such row after `t_end`", may be an estimate's, and C2 and the "no `change` row" void pass on it. §7's re-check names
only "an option that did not fire … or fired late". Fix: `t_change` is the first `change` row whose `type` differs from
the row before (the rows carry `navigator.connection`'s fields, README §The worker's rows); count per arm the dials
started by other `change` rows and the failed dials they cause; score 3 on the session dialled at the type-changing
`change` and place that `change` against logcat's `t_default`; the re-check also reads for an option that fired early
(before `t_default`, or on a non-type `change`) and reports such a loss as the option's implementation, not its idea.

## Major

**M1. No noise rule, and 2's threshold sits at the noise of two 10-round medians.** Arm A's waits at Wi-Fi lost:
1 703, 1 627, 1 790, 1 956, 1 805, 555, 1 676, 1 695 ms (`summary.txt`, *measured*); without round 5, sd 110 ms, so a
difference of two 10-round medians has a standard error of about 62 ms (*derived*, 1.25 σ √(2/10)), the size of one `R`
(49–111 ms). A "less than one `R`" refutation at n = 10 is then close to a coin when the true difference is one to two
`R`. Fix (without changing §6): score 2 on the same medians and put the per-switch `fetch` duration (`T` itself, which §7
says the rows give) and its paired difference beside them; when the medians' difference is within two standard errors of
`R`, write "not decided at this n" rather than refuted or held; say the rule for every measurement before the run.

**M2. The rotation balances position, not what comes before.** Round `r` rotating five arms means each arm always follows
the same one (`change=recycle` always precedes `off`, …). Carry-over is real here: the old session's server half lives
28.7–29.0 s after a switch (§5) and the settle is 20 s, so one arm's dying session overlaps the next arm's round on the
server; the radio's state follows the previous round too (*theory*). Five arms over 10 rounds is exactly one Williams
design (each arm once after every other, twice per position), as `recycle_cells.sh` already uses. Fix: Williams order;
settle at least the old session's life (30 s) or name the overlap.

## Minor

* **m1.** `follow=failure` is put in measurement 1, and its waits "reported against §4's band for dialling at once"; it
  does not dial at once. It is measurement 2's candidate ("dial with the pair in hand first and read the transport file
  only on refusal"), and once B1 is fixed 2's decision contrast is `follow=failure` against `follow=always`; `off` reads no
  file at all.
* **m2.** PR 583's page has no `pace=` and no `askedAt` (they are on `claude/migration-official`'s page); the reading cell
  needs both. PHONE-SPLIT-DRIVER adds `pace=`; §7 should say it depends on that and on `askedAt` per frame.
* **m3.** "8 s after the page is ready" changes §5's time base (`handover.py`: from the tab's opening), the baseline every
  band in §4 is derived from; say which and why.
* **m4.** A void rerun "at the end of its cell" leaves the interleaving and meets a later, warmer phone; rerun it in the
  next round's slot of its arm, or score it apart.
* **m5.** 4's "`S + D` taken per switch from that round's `t_closed` … and `S`" gives no formula; §4 measures both `S` and
  `D` from the old path's end. Write it (e.g. `S + D = (t_default − t_end) + (t_closed − t_end)`, or the other reading).
* **m6.** CLAUDE.md's candidate rule wants an advocate per candidate before any run; `change=redial`, `change=recycle` and
  `follow=failure` are candidate designs and §7 names none (PR 583's review checked the tools, not the designs' best
  form). Name who, or say why the rule does not apply.

## Nits

* **n1.** `t_end` from `ip monitor`'s address removal may come after the OS has already moved its default on a commanded
  Wi-Fi off, so `S` may be near zero or negative (*theory*, AOSP's order not read); record the driver's stamp beside it
  and say which `S ≥ 1.2 s` is scored on.
* **n2.** C2 expects a `change` "within the window of each OS line"; give the window in seconds.

## For the owner, in plain words

The plan for the phone evening is mostly sound: it repeats the arm A setup that worked today, it checks the phone's
network log before relying on it, and it compares the options round by round on one page. Three things would make it
give a wrong answer. First, the "viewer" test measures a download of a small settings file that, on the test bench, goes
over the USB cable, not the phone's radio, so it would always say the viewer pays nothing extra. Second, every round cuts
Wi-Fi at the same moment relative to the reader's asks, so the result on "should we dial as soon as the phone says the
network changed" depends on that one moment, not on readers in general. Third, Chrome's "network changed" signal also
fires when its speed estimate moves, so the new options can be triggered at the wrong time and lose for that reason
alone; the plan must count those cases and score the right signal. Each has a simple fix written above; the fix row
applies them before any round is run.
