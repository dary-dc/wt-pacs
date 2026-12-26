# LIST-PROPOSAL-REVIEW: findings

*Blind review, 2026-12-26, of `docs/queue/LIST-PROPOSAL/page.md` at `fbd297dcf` (§Reviews of `queue-measure-2026-12-22.md`), as an
advocate for the messages we ship. Nothing timed here. Read against: `docs/design/evidence/list-with-a-bound.md` and
`list-every-gesture.md` on `claude/list-every-gesture` `aedff3378` and their rows (`lab/want-message/rows/`);
`docs/queue/ORDER-CLAIMS-CHECK/page.md` at `f8707e842`; `client/transport/downloader.js` at `claude/release-v0` `2c2fc1849`.*

**Verdict: two blockers, five minors.** The first line holds: the list is not proven, and the page says so.
`xrange.py` rerun on the four gestures' row files at `aedff3378`: output identical to `xrange.out`. Every §3 number from the
gestures' trial (§11's tables) and from ORDER-CLAIMS-CHECK-FIX's table was traced and matches. What ships is A4 (`askDepth: 4`
at `2c2fc1849`, PR 839 reverted, `9ac4bb5df`), as the page's *ships* column assumes.

## Blockers

**B1. Loss 1's repair is contradicted by the trial's own rows.** The page (§4 loss 1, §7): "keep today's opening, the fill
riding the dial, and send the first list only after `ready` (**theory**: then the opening is today's, byte for byte)";
§7: "a fault in how the test started, which keeping today's opening should remove". The source,
`list-with-a-bound.md` §9 *The second dial*: "In 11 of 62 L visits at r40, 4 of 36 LR and 8 of 36 R, and in none of A4's,
A\*-bound's or B's (0 of 160)". R opens with **today's** opening: its page key is `{"askDepth": 1|2, "uncountPastAsks": true}`
(rows `bounded-second.jsonl`), and `downloader.js` at `aedff3378` line 1127 uses `openingWant()` (`?want=`) only under
`cfg.wantOnWire`, else today's run. **Measured**, recounted here (first picture over 7 s, r40, `bounded-second` + `bounded-small`,
VOID left out): R 8 of 36, L 6 of 35, LR 4 of 34, A4 / A\*-bound / B 0 of 100; none at r150. So today's opening on a
server that ranks by the want re-dials as often as the list; the source names the ranks as the other candidate ("R's and LR's
are above 0, the session's own streams' priority"), and the proposed server keeps a rank. The repair as written does not
follow; loss 1 is unrepaired and its cause open. *Fix:* say so on the first line and in §4, §6 step 3 and §7; name the
candidate the rows leave (the ranks, theory); step 3's "any second dial in 60 visits" stays the test, and step 2 (the
server's rank, before the page changes) needs it too, since R had it with today's page.

**B2. The bounded trial's "list" is *less arriving*, not the whole list proposed.** `list-with-a-bound.md` §5: "**L**
(`wantOnWire: "lessArriving"`, ...)"; the rows agree (L `{"wantOnWire": "lessArriving"}`, LR `{"wantOnWire": true}`). The
page's §3 *list* column quotes L for JUMP (898 / 1 011), BURST (1 622 / 1 810), SMALL (251 / 1 182, fill 12 524 / 13 534) and
calls it "the whole list on the bounded server". The whole list there is **LR**, which also reset: JUMP 899 / 1 010,
BURST 1 616 / 1 882, SMALL jump 248 / 1 185, fill 12 504 / 13 500 (§9's table). The numbers move ≤ 4 %, and loss 2 stands in
both (1 182 and 1 185 ms against 794), but three statements built on the mapping are wrong: (a) §1 "Every measured list
number below ran on the trial's server, which raised and reset" — L's server is "the walk; a begun frame finishes"
(§5's arm table): it neither raised nor reset, so the proposed server rule **was measured** on JUMP, BURST and SMALL, with
the less-arriving message; (b) §1 "LR ÷ L 0.996–1.040 ... the reset bought nothing" — LR and L differ in the message as
well as the reset, so the ratio does not isolate the reset; (c) less arriving is the form `list-every-gesture.md` §11 finds
losing the turn on the clock (r150 1 558 ms against 4.0), which the page does not carry into these cells. *Fix:* a *list*
column from LR (whole, raise and reset) with L (less arriving, no raise) beside it where it differs; §1's sentence on which
server ran what rewritten from §5's arm table.

## Minors

**m1. Passed stops under the bound wait 8–13 ticks, not "up to 7".** §3 and §4 loss 5 quote the list's passed stops at 7
against 4 and "the last stop gains 4 → 1". ORDER-CLAIMS-CHECK-FIX's table: list "7 (13, 8)" and last stop "1 (2, 2)", at 4
frames written ahead with 2 and 1 in brackets. On the large frames the proposal's bound leaves about one frame begun ahead (2.08–2.20 MB frames against cwnd 232–758 kB,
the page's own §3 figures), so its operating point there is the bracketed columns: passed stops 8–13 against ships' 4, the last stop 4 → 2 (**model**).

**m2. The net line count omits the re-send rule.** §2: "about −92 on the page ... (the theory's items included)". The table's
own page items, +50 and +15 against −142, net −77 (**derived**); −92 is without the 15. The server's −41 is right.

**m3. The 142 / 117 lines are an older tree's count.** §2's first column says "at `2c2fc1849`", but the count is C+'s
(`docs/design/protocol-metrics.md` §5, "want-on-the-wire.md §The count"), from an earlier base, cited through
`list-with-a-bound.md` §6, not recounted at `2c2fc1849`. Say so, or recount.

**m4. The r40 small-frame jump is the bound's win, and the list gives part of it back.** §3: "251 ... wins r40". B, the bound
under today's asks (step 1), is 146 ms there (§9: "its r40 SMALL jump (146 ms against 1 144)"); L 251, LR 248, 1.7 × B. Step 3's
stopping test compares with today, so it would pass a regression against step 1. Each step's test should be read against the
step before as well.

**m5. Ships' "bytes wasted" are frames held for a turn back.** x counts a landed frame the gesture passed as waste. Under
ships those frames stay in the store; TURN-CLOCK, where they would count, ties (5.0 / 4.0 against 4.5 / 4.0 ms). The page
should say x is bytes the reader did not see *in that gesture*, not bytes no later gesture uses (true on a metered link, a
choice on an unmetered one).

## Fix rows

LIST-PROPOSAL-FIX (B1, B2, m1–m5 on the page, nothing timed) and LIST-PROPOSAL-FIX-REVIEW are appended to the queue file;
LIST-IN-THE-PRODUCT-BRANCH now also needs LIST-PROPOSAL-FIX-REVIEW done, since its build rule reads this page "as its review
leaves it".

## For the owner, in plain words

The proposal is honest that the list has not won the race it set itself. Two of its explanations do not survive a closer
look. First, it says the slow first picture seen in one test opening in six would go away by keeping today's way of
opening; but the same slowdown happened, just as often, in a test arm that already opened today's way, so the cause is
more likely the server's new way of ordering images, which the proposal keeps. Until that is found, the list risks making
the first picture slower for some readers. Second, several of its "list" figures were measured on a lighter variant of
the list, not the one proposed; the figures barely change, but which server rule was actually tested does, and in the
proposal's favour on one point (the rule it proposes was in fact run). Smaller points: under the proposed leash, images
the reader skims past wait a little longer than stated; one line count is off by 15; and on the short link most of the
small-image gain comes from the leash alone, which needs no new messages. Today's messages remain the safe default until
these are fixed.
