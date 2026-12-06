state: done
started: 2026-12-06 03:06 UTC
heartbeat: 2026-12-06 03:40 UTC
by: y5t11zVJ
outputs: findings here; rows in docs/queue/TELEMETRY-ONE-STEP-FIX-REVIEW/ (check-tip.txt, check-parent.txt, mut-page.txt, mut.txt, mut-extra.sh and .txt, probe-fix.mjs and .txt, gate-quick.txt). claude/telemetry-one-step at 9e3e25166 read; nothing pushed to it; not merged (for the release after)
## Resume
Done 2026-12-06 03:40 UTC. Nothing to resume.

## Result

Blind re-review of `133924314..9e3e25166` (5 commits, 9 files) against its brief. **No blocker. B1, m1, m2, m3 closed. Two new minors; M2 stays the owner's.**

**B1 closed.** `sendFilled()` now returns unless the fill has ended *and* telemetry is on *and* it has not sent, and is called from both `progress` and
`sending()`, so it fires at whichever comes last, once. Read case by case: a kept *Send* (applied after the host's offer) sends at the later of the
two; a *Send* pressed after the fill sends at the press; the address (on before the fill) sends at the fill and not again; off then on after the fill sends
nothing more (`fillSent` is set before the await). *Measured*: `check.mjs` 48/48 on the tip; the parent's `viewer.js` fails 7 lines (the two new ones and
five that follow from them). The review's own probe re-aimed (`probe-fix.mjs`): **8 of 8** kept-*Send* visits sent exactly one line while visible and two in
all, at 24 frames (fill 140-238 ms, the fill first) and 600 frames (fill 503-588 ms, the choice read first); it was 2 of 4 skipped before. Mutants:
`mut-page.sh` 6/6 and `mut.sh` 11/11 killed; three of this review's own killed too (the fill's send with telemetry off; not tried at the fill; sent before the
fill ends; `mut-extra.sh`).
**m1 to m3 closed**: `fill.sh` passes `--telemetry`; `kindOf` above the overlay's doc comment, which sits on `about`; the line doc names `?telemetry=1`.
**Gate** `--quick` green on 9e3e25166 (52 steps, 742 s; skips as listed in `gate-quick.txt`). The ADR §8 corrected in place with its date and what it read.

**New minors, not blocking.** n1: `docs/defaults.md` line 168 still lists `?metrics` (*1 shows the live panel*, pointing at `viewer.js:219`), an address the branch
removed; the row should read `?telemetry`, its default and its pointers re-read (the original brief's "the old names gone"; missed by both earlier rows). n2:
`sendFilled()` sends after `await view.telemetry()` without looking at `visit.sending` again, so an *off* pressed during that one worker round trip
(milliseconds) still sends the fill's report once. Theory, not observed; one condition after the await closes it. Both are for whoever carries the branch
into the release (RELEASE-1207), or a fix row if the coordinator prefers.
**M2, the owner's, unchanged**: `?telemetry=1` still sends over a kept *Don't send*; no owner word on the ledger.

*Fixtures*: one cloud container, headless Chromium (SwiftShader), nginx 1.24, loopback, 24 and 600 copies of the contract's grey 16-bit HTJ2K frame. No phone,
no real link, no Firefox or WebKit; nothing timed (a once-a-visit path).

**For the owner, in plain words.** The fix does what it says. The page sends its "finished loading" report once per visit, at the later of two moments: the
series finishing, or telemetry being switched on (by your earlier *Send*, by a press, or by the link). Before, if loading won that race the report was
skipped; in my 8 tries with a remembered *Send*, on a short and a long series, every one sent it, exactly once. The automatic tests fail on the old page and
pass on the new one, and breaking the new lines on purpose makes them fail. Two small things are left: a settings table in the documents still lists the old
`?metrics` switch, and in theory turning telemetry off in the few milliseconds while that report is being assembled would not stop it. Your question stands:
should a browser where someone once pressed *Don't send* ignore a `?telemetry=1` link? The reviews recommend yes.
