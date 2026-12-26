# CONTROLLER-DECISION-REVIEW: findings

*2026-12-26, blind (CONTROLLER-DECISION by `DiXwutBA`; this review by `dKU72ZHF`, which wrote none of it). Reviewed: the page
`docs/queue/CONTROLLER-DECISION/page.md` at ledger `4b061a6d6`; PR 955, `claude/controller-decision` `a00a8d076` into
`claude/controllers-by-spec`. Nothing built, run or timed: theory, sources and arithmetic. Labels as the page's: (S) a source's
words, (D) arithmetic shown, (M) a measurement on file, theory.*

**Verdict.** The first line stands: **the release should start with `cubic-restart` in place of `bbr`**. Each option's
advocate below makes its best case, and none of those cases beats it on the evidence on file. Two blockers sit in what the page tells
the owner gets worse. B1 is a derived figure 3× too high. B2 is a measured cost the page leaves out. They correct the page and do not
move its first line. CONTROLLER-RELEASE-DEFAULT can start now from this file: its "what gets worse" carries B1's corrected figure and
B2's cost. **PR 955: ready to merge: `claude/controller-decision`, `a00a8d076`** (no blocker; m1 and m2 go to the fix row).

## Checks done

* **The 2481 run, re-read at source** (the PR page and its linked gist, read through a page fetch 2026-12-26, so quotes are as the fetch rendered them; GitHub's API is out of this
  session's scope). Every figure in the page's §2–§3 and PR 955's table matches: 19.0 (16.0–22.5) · 98.9 · 2.9 at 1 %,
  14.1 · 99.0 (22.2 %) · 1.9 at 2 %, the policer's 17.0 · 50.6 · 0.23 % (50 Mbit/s) and 5.9 · 51.8 · 0.07 % (200), the
  shallow shaper's 19.8/33.4 · 32.5/39.1 · 112.8/130.1 ms, and the quotes ("I ran this PR (head `0ebaf7e2`) against main
  (`620e559d`) in a shaped lab"; "four variants ran in parallel in separate netns on a shared host, so ranges are wider than
  on an idle machine"; "The policer is a pure token bucket without a queue"; the AI-assistant sentence). The commenter is
  marked "Contributor", not a maintainer (S).
* **draft-07's words, re-read at source** (`draft-ietf-ccwg-bbr-07.txt`): §5.5.10.2 "and the flow is not application limited";
  §3.8 "does not deal well with persistently application limited traffic"; §5.5.4 "By default, the estimator discards
  application-limited samples, since by definition they reflect application limits"; §4.1.1.3 "it marks all bandwidth
  samples for the next round trip as application-limited"; §5.3.3.8.3 "a non-application-limited round trip"; A.22 step 3
  "the bandwidth samples during this round are marked as application-limited and are lower than BBR.max_bw". All verbatim.
* **Arithmetic recomputed.** Mathis at 100 Mbit/s, 50 ms: 1.22 × 1 452 × 8 = 14 171 b; ÷ (0.05 × 0.1) = 2.83 Mbit/s at 1 %,
  ÷ (0.05 × 0.1414) = 2.00 at 2 % ✔. 1 ÷ (1 − 0.255) = 1.34 ✔. Fills: 34.3 MB × 8 ÷ 54.7 · 17.3 · 5.5 Mbit/s = 5.0 · 15.9 ·
  49.9 s ✔ (`controllers.md` line 96, 131). A 2.1 MB jump at 0.1 %: 16.8 Mb ÷ 17.3 = 0.97 s ✔; alone 0.163 s + 26 ms = 0.19 s ✔.
  **At 1 %: ✘, see B1.**
* **Measured cells re-read at their pages** (`claude/controller-decision`): `design.md` T1 "9 of 10 pairs", "56 of 80"
  (line 121–122, 234); `design.md` line 113 "2.4–3.4 × the server's CPU"; `stream-shape.md` line 467 "14 of 30 `bbr` visits
  lost 4.2 to 17.4 MB"; `transport-conclusions.md` line 2044 "4.6–6.6 s off", line 586 "+375 ms over `bbr` paired";
  `short-transfers-against-http3.md` line 169, 210 "39 %"; `stream-shape.md` §Adopted "240 000 bytes (`BbrConfig::default`,
  200 x 1 200)"; `tuning.rs` `factory`: Cubic's window from `CubicConfig`, BBR's from `BbrConfig`, unless
  `--initial-window-bytes` is set ✔.
* **PR 955's diff:** `controllers.md` +43 lines, one sentence in `design.md`, one word in the line doc; no queue-row name in
  any added line. The link check (`scripts/check_links.py`) finds 3 unresolved links at the PR's tip and the same 3 at its parent
  (`docs/av1/queue.md`, `docs/cloud-queue.md`), none from this change. The line docs are within 12 288 bytes. The full gate stops at
  its WASM prerequisite here (`gate.log`), as the decision row's did. CI did not run: the PR goes into `claude/controllers-by-spec`.

## The advocates (the first question: the release now)

* **`bbr` as it is.** *Best case:* it is the shipping default since 12-11; ranked streams were adopted under it and cost
  nothing there in 30 readings (M); its 240 kB first flight beat a warm nginx by 39 % (M); its fill at 1 % random loss is
  0.11–0.12 of Cubic's (M). *Answer on file:* the lifetime-maximum window is a defect present on every link (S, code page
  §1), its far-jump cost was measured on links with no random loss (56 of 80, ×2, M), and the owner's word excludes it. The
  advocate's strongest point is the ranked-streams coupling, and the page does not answer it: **B2**.
* **`bbr-bound`.** *Best case:* 1.12–1.13 sent per byte against `bbr`'s 2.1× (M), with BBR's random-loss fill kept under a
  2 % bound. Its failed rule (+375 ms at 4 %, M) was read before the first-round floor fix on `claude/bbr-bound-first-round`,
  which has not been rerun: it may have lost to its build. *Answer:* the bound leaves quinn's lifetime filter in place, so the
  far-jump queue defect stays (S). The exclusion holds on that, not on the failed rule: **m3**.
* **quinn BBR + PRs 3101, 3102.** *Best case:* the estimators repaired upstream. *Answer:* not built, no upstream review,
  and the pacer still ignores the rate (S). For the release that would be a trade for a gain nobody has measured, so the page's
  answer holds.
* **`cubic` (stock).** *Best case:* quinn's stock code, byte for byte, with none of our lines. *Answer:* the restart's
  −4.6 to −6.6 s after a dropped blink, and a tie otherwise (M). The page's answer holds.
* **NewReno.** The page's plan names it, and the frame leaves it out. In theory it has Cubic's random-loss rate or worse,
  overflows the buffer (350–725 ms, `controllers.md` line 26), and has no restart: dominated. One row would say so: **m4**.
* **`cubic-restart`.** The page's case. It holds on every cell the page lists, but not on every cell measured (B2).

## Blockers

* **B1. The jump at 1 % random loss is 3× too slow on the page.** §3 says "at 1 %, ~9.8 s (D: 1.72 Mbit/s)". "Judged by
  the rule" says "~10 s at 1 %". But `controllers.md` (lines 96, 131) derives Cubic's rate on the cellular median as 5.5 Mbit/s
  at 1 %, and the page's own 0.1 % figure (17.2) scales by √10, not by 10. So 16.8 Mb ÷ 5.5 Mbit/s = **~3.1 s** (D). The figure
  overstates Cubic's cost, so the first line stands, but the figure feeds CONTROLLER-RELEASE-DEFAULT's "what gets worse".
  *Fix:* correct both places in place, dated.
* **B2. The page leaves out a measured cost of `cubic-restart` with ranked streams, the release's shape.** `stream-shape.md`
  §Asks first: under Cubic, ranked streams made DEEP18's fill after a jump **×1.06–1.12** worse (J3 ×1.057–1.064, J1 ×1.071–1.120) (M, 2026-12-02; reproduced
  ×1.074 [1.062–1.094] on 12-10). That cost kept ranked streams out of the 12-04 release. §Adopted took them on 12-11 *with*
  `bbr`, under which the pair cost nothing in 30 readings. The page's "`cubic-restart` is better on every measured cell" is
  false there. Its "what gets worse" omits the cost, and K1 has no deep-FIFO form. *Theory (this review):* the cost does not
  overturn the first line. It is one cell (18 Mbit/s, an 800 ms FIFO, no random loss), against `bbr`'s ×2 far jump in 56 of 80
  sessions and its 2× bytes. The page still owes the owner both, side by side. *Fix:* name the cost in §3 and in "what gets
  worse"; add DEEP18's fill after a jump to K1, `cubic-restart` against `bbr` under ranked streams, with a refuting
  prediction; the plain prose says it in a sentence.

## Minor

* **m1.** "25.5 % of its packets lost at the queue" (page §2, §3; `design.md`'s added sentence "25 % … lost at the queue"):
  the gist's 25.5 % is "Packets lost in network", measured at the sender and including the 1 % netem loss. Its own words:
  "For main BBR the loss above 1-2% is queue overflow" (S). So ~24.5 % is at the queue. PR 955's table says "lost in the
  network" and is right there.
* **m2.** The run's other cells are left out: "1 Gbit/s, 100 ms RTT, 0.01% loss: BBRv3 631 Mbit/s, main BBR 805, Cubic 28"
  (S; Mathis 14.2, D), "Throughput 97–99% for all three" on the shallow shaper, main BBR's "one run at 122 ms", and the
  caveats "Startup exit on loss was not measured" and "not checked whether the tested head is the one the review referred to".
  PR 955 can now say the figures were re-read at source on 2026-12-26.
* **m3.** `bbr-bound`'s exclusion should rest on the lifetime filter, saying its rule's failure predates the unrerun
  first-round fix.
* **m4.** NewReno: one row in the frame, or one line saying why it is not there.
* **m5** (for CONTROLLER-RELEASE-DEFAULT, not this page). `docs/defaults.md`'s `--initial-window-bytes` row reads "quinn's
  12 000", but under the `bbr` default the window is `BbrConfig`'s 240 000. The row becomes true again with the change, and
  that row should say so.

## For the owner, in plain words

The decision's recommendation holds: go back to Cubic with our restart. I checked the outside test it relied on at its
source, and every number matches. It also gets two things wrong about what you would give up. A jump on a network that randomly
loses one packet in a hundred takes about 3 seconds under Cubic, not 10. And it forgets one measured cost: our per-frame
streams made the download after a jump 6–12 % slower under Cubic on a slow link with a very deep buffer. That cost is why we
adopted them only together with BBR. It is small beside BBR's doubled jump wait and doubled bytes, but you should see both before
you decide. One fix row corrects the page.
