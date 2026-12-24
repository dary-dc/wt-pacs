# ONE-DOWNLOADER-RECOUNT-REVIEW: findings (2026-12-24)

Blind review of `claude/one-downloader-trial` `84c71627d` (draft PR 771, base `claude/one-connection-trial`): the page
`docs/client/evidence/exact-frames-as-further-indexes.md` §The recount on the fixed build and §The recount's result, the rows
`lab/one-bundle/rows/recount-1224.jsonl`. Nothing was rerun; every number below is recomputed from the committed rows (derived)
unless marked read. Fixtures as the page's: one 4-vCPU cloud container, headless Chromium, software decode, the link relay,
`dbts_b1`; no phone, radio or lab host.

## The five questions of §Reviews

1. **Page before the first counted run: yes.** `12ff58838` was pushed at 2026-12-24 00:07:10 UTC (GitHub's activity log for the
   branch, `914ea66f1 -> 12ff58838`); the first counted row is stamped 00:07:23.459Z. The pre-registered section is unchanged
   after it (`git diff 12ff58838 84c71627d` on the page adds only the result); `rule.py` and `rounds.py` unchanged after it.
2. **Rows are what the page says: yes.** 1 152 rows, 0 errors, 6 void (REL 5, PR 1); DEEP18 and LTE 24 rounds, LOSS and CLEAN
   48; four orders (REL PR E PRS / PR PRS REL E / PRS E PR REL / E REL PRS PR) 72 times each, each arm 72 times in each place.
   The tree `claude/pr-stop-on-leave` `3c720971d` is that branch's tip and holds E's fix `e13999f2f`. PRS's cancel fires: its
   `exactStops` is non-zero on every XJ visit but one (LOSS 47 of 48), never on X; PR's on 1 of 192 XJ.
3. **Recomputable: yes, with one exception (M1).** `rule.py` rerun gives the three committed rule files byte for byte. The
   owner's table (press, J1, first picture, bytes as sent for each byte needed over REL's CLEAN X median 9 669 784 B, server
   CPU) recomputed independently: every cell matches; the twice-sent figures (PR, PRS 4.64 MB DEEP18, 4.18 MB LOSS; 0.46 MB
   LTE in every arm; E 0 elsewhere) match. `rounds.py` reproduces CLEAN's 24 and 108. The code counts, by the page's
   convention (no tests, no `dist/`, no manifest, no comments or blanks, nothing from `mod tests {`), recounted: PR +54 −4,
   PRS +33 −3, E client +39 −2 and server +94 −20: all match. E's 53 removed lines are read from the design page, not recounted.
4. **Inside the fixtures: yes but M2.** Times are given as this container's between interleaved arms, never a reader's wait.
5. **Arms at their best: yes.** E with its fix, PRS with its review's fix (`821466418`), on one tree, `REFILL_XJ` off for all.

## Findings

**M1 (major, not a blocker: no ruled reading or verdict moves).** E's LOSS J1 tail is misdescribed. The page and the
appended trace brief say "about a third of its 48 visits at 1.4-1.8 s, the rest 0.62-0.98 s, where PRS's lie at
0.67-1.12 s". The rows: 29 of 48 at 0.62-0.98 s and **19 of 48 (40 %) at 1.23-2.23 s** (11 within 1.4-1.8, 3 at 1.23-1.37,
5 at 1.81-2.23); PRS's 48 at 0.67-1.16 s. The owner's prose repeats the understated form. It is the one reading the page
says favours PRS, and E-LOSS-J1-TAIL-TRACE splits "tail visits against the rest" by it. *Action:* a correction line under
that row's brief (pushed with this review) so the trace uses the measured split; that row rewrites the page's tail sentences
and §For the owner in place on this branch.

**M2 (minor, wording).** §For the owner says E gives the lossless frame "no later on the lossy one". LOSS is named not
decided; at 24 rounds the rule read E's press there as failing (+158 over a margin of 122), at 48 −20 [−70, +116]. It should
say not decided, with that interval. Gathered with the tail correction above.

**m1 (minor).** The owner's table's REL "first picture" is REL's X-cell median (1 782 / 1 456 / 1 605 / 480), while the rule
pools X and XJ; the column does not say so.

## Merge check

`claude/one-downloader-trial` merged onto `claude/one-connection-trial` (`b3c5bd4cd`) in a scratch tree: one conflict, the
one-line status of E in `docs/lines/transport.md` (the branch's newer line taken); after it the line docs are within 12 288
bytes (transport 12 284), the comment budget passes, `check_links.py` shows the base's own 3 unresolved links and no new one.
Not run here: the gate's client and server steps (no product code changed by this row; the code was reviewed by its own rows).

Ready to merge: `claude/one-downloader-trial`, `84c71627d` (into `claude/one-connection-trial`; the line-doc conflict as above).
