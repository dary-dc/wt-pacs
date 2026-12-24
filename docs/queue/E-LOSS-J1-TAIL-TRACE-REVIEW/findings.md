# E-LOSS-J1-TAIL-TRACE-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/one-downloader-trial` at `c355f10b1` (draft PR 771, into
`claude/one-connection-trial`): `docs/client/evidence/exact-frames-as-further-indexes.md` §E's LOSS J1 tail traced, its
rows `lab/one-bundle/rows/tail-{trace,check,bound}-1224.jsonl`, `tail.py`, `tail-trace.patch`. Nothing rerun: every figure
below is derived from the committed rows. Reading script beside this file: `press.py`, its output `press.txt`.

## The §Reviews questions

1. **Pushed before the first run: yes** (commit times; push times not read). Trace protocol `896618566` 02:15:55, first
   visit 02:16:04; ES check `dd481e4c2` 02:20:06, first visit 02:20:15; the bound `9aed86c99` 02:24:38, first visit 02:24:59.
   None of the three is a counted run, as the page says.
2. **The rows are what the page says: yes.** LOSS XJ, `dbts_b1-q8-g8`, interleaved: trace E 12 (1 void) / PRS 12; check
   ES, E, PRS 12 each, none void; bound E 12 / PRS 12 (1 void).
3. **Recomputable: yes.** `tail.py` on each rows file gives the committed `.txt` byte for byte. Checked against the page:
   bursts (PRS 6 of 12, lost 692-1 772, J1 1.07-1.26 s; E 9 of 11, 380-5 424, 1.12-2.14 s), the outside ranges, cwnd at the
   jump 0.4-1.2 MB, packets sent 1.0-8.6 k against 0.9-3.2 k, 49 before 48 in 4 bursts, 48's first byte +115-180 ms (+317,
   +320); ES's stop at +48-81 ms in 11 of 12, J1 over 1.2 s in 4 / 7 / 0 of 12, the 638-3 876 losses (8 of 9 over 2 500),
   PRS's worst 1 249-1 818, the two late-ask visits; bound cwnd 0.16-0.32 MB, at most 28 lost, medians 0.69 / 0.68 s; link
   bytes 5.6-6.4 MB against up to 17.5 MB. The path's 0.4 MB is LOSS's `--delay-ms 20 --rate-kbit 20000 --queue-pkts 200`
   (derived). All hold.
4. **Inside the fixtures: yes,** but the mechanism sentence (M1) says more than the rows show.
5. **An arm below its best: no.** E and PRS are each at their recount build; ES is a check arm; the bound is applied to both.
6. **Outside the brief: nothing.** No product code; `design.md` one line, `docs/lines/transport.md` one line. Merged onto
   `claude/one-connection-trial` (scratch tree): one line-doc conflict in `docs/lines/transport.md` (the branch's line
   taken, as the recount's review did), then 12 282 bytes, within 12 288; `comment_budget.sh` ok.

## Blocker

**B1. The brief's correction is not applied.** The brief carried, from 02:11 (`1494d845e`, while this row ran to 02:28 and
pushed six times), "split the tail at 1.2 s, and correct the page's tail sentences and §For the owner in place (with M2
there: LOSS's press not decided, −20 [−70, +116])". The page still says "about a third at 1.4-1.8 s, the rest 0.62-0.98 s,
where PRS's lie at 0.67-1.12 s" (§The recount's result), the same in §E's LOSS J1 tail traced's *Why*, "about a third of its
jumps there took 1.4 to 1.8 s" and "no later on the lossy one" in §For the owner. The rows (`recount-1224.jsonl`, LOSS XJ,
recomputed here): E 29 of 48 at 0.62-0.98 s, 19 of 48 at 1.23-2.23 s; PRS 48 of 48 at 0.67-1.16 s. The owner's paragraph
is where the owner reads it, so this is the decision text misstating its rows.

## Majors

**M1. The cwnd was not built by the exact frame's 2 MB.** The verdict says the jump shares "the congestion state the exact
frame's 2 MB built from the press, a cwnd about twice what the path holds" (also §The check's result). The rows (`press.txt`,
trace and check, derived): under E and ES the view connection's cwnd at the exact frame's write is already 0.44-0.98 MB in the
16 burst visits (0.32-0.45 MB in the 17 others), and at the jump it is 0.96-1.47 times that; 19-277 packets are lost
between. PRS's view connection, which never carries the exact frame, reaches 0.49-1.11 MB at the jump in its 14 visits losing
over 400. So the overshoot is the controller's on the visit's earlier transfers, in both arms; under E the exact frame's
2 MB is then sent at that inflated cwnd on the connection the jump uses, under PRS on its own connection at 0.25 MB. The
verdict ("one connection's, made by the controller") stands and is if anything firmer; the mechanism sentence is to be
corrected in place to what the rows show, labelled theory where it is.

**M2. PRS's loss figures are its view connection's only.** `serial` is the view server's log (`tail-trace.patch`:
`row.serial` from `LOG[view]`, `serialExact` for PRS's exact server). Over the jump PRS's exact connection lost at most 40
packets at a cwnd of 0.25 MB (`press.txt`), so the comparison holds; the page should say which connection each count is.

## Minors and nits

* m1. The new heading names the queue row ("row E-LOSS-J1-TAIL-TRACE"): `CLAUDE.md` §Names keeps row names out of `docs/`
  (§J1 traced's heading has the same, older).
* n1. ES's burst rate (3 of 12, the late-ask visit aside) against E's (6-7 of 12) is not resolved at 12 visits; "keeps E's
  tail" holds by the refutation registered (ES past 1.4 s), not as equal frequency. One clause would say so.
* n2. One E row of the check has `linkBytes` 0; the "up to 17.5 MB" stands.

## Verdict

One blocker (B1, wording the brief required), two majors (M1, M2: the page's mechanism and a label). The verdict, its
scope and "nothing in E to fix" stand on the rows. Fix rows appended: E-LOSS-J1-TAIL-TRACE-FIX and its review. Not
ready to merge until the fix's review; not merged here (the row says "not merged").

Fixtures and limits: one 4-vCPU cloud container, headless Chromium, software decode, the link relay's LOSS form, `dbts_b1`;
12 uncounted visits an arm a run; this container's times between interleaved arms, never a reader's wait; no phone.
