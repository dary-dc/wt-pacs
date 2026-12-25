# Review of ADOPTED-GAIN-OR-TRADE-CLIENT and -SERVER: five verdicts recomputed from their raw rows

ADOPTED-GAIN-OR-TRADE-REVIEW, 2026-12-25. Blind (§Reviews): this session wrote neither page (theirs `by: p1rsME1o`,
`by: MewBDEiZ`). Everything read at `claude/release-v0` `9c7399ff8`, the tip both pages read; the phone's rows at
`claude/fill-split`. Nothing on a phone, the lab host or a runner was run here: every number below is *recomputed* from
rows already committed, by the scripts beside this page (`c14.py`, `c23.py`, `c4.py`, `c12.py`, `t1.py`, `t1b.py`, each
`python3 -I <script> <release-v0 tree>`, outputs in the `.txt` of the same name; `t1-phone.txt` is `lab/phone/rows.py` at
`claude/fill-split`, run as its README says). The scripts are new and independent of each evidence page's own reader,
except the phone's.

## The five

Chosen as the brief asks: the two most in favour of a change are CLIENT 14 and CLIENT 23, the largest gains the client
page grants (−1.4 s on a lossy press, −253 to −263 ms to the first picture). Then one *bounded* (CLIENT 4), one more *gain*
on bytes (CLIENT 12) and the one *trade* that would undo a default (SERVER T1).

| # | verdict on the page | recomputed from | what the rows give | verdict here |
| --- | --- | --- | --- | --- |
| CLIENT 14, one downloader | **gain** | `lab/one-downloader-check/rows/final-1225.jsonl`, `step-1225.jsonl` | Every quoted median comes out again: press −68 ms LTE, −1 446 ms LOSS (n 11, 5); bytes on LOSS, REL 1.453–1.801 in all 12 visits, OD 1.028–1.041 in 10 and 1.94, 2.00 in two. Void: 25 of 96, **unequal by arm on LOSS (OD 12 of 24, REL 9 of 24)**. With the void visits put back the signs and sizes hold (press −1 435 ms, jump −582, step −6 ms on LOSS; step +10 ms LTE, under the 19 ms margin). The step alone, 48 visits none void: −3 [−13, +7] LTE, −14 [−44, +7] LOSS | **gain**, stands. Scope: one container, the relay, `dbts_b1`, headless Chromium; LOSS's paired n is 5 with void left out |
| CLIENT 23, dav1d on need | **gain** | `lab/dav1d-fetch/rows/2026-12-22.jsonl` | 162 loads, none missed. First picture (c − a) median of 9 pairs: −263 [range −296, −249] and −253 [−274, −194] accepted; −67 and −195 refused; every (c) load on *accepted* asked 0 B of dav1d, on *refused* 636 450 B. A/A medians +2 to +20 ms. The *failed* route (WebCodecs fails frame 3) is also faster under (c), −954 and −903 ms, not on the page | **gain**, stands. The page's own caveat stays the size of it: the dev host serves uncompressed, so where the deploy gzips about 244 kB is left to save (theory) |
| CLIENT 4, re-dials `redialMs` apart, `tries` 6 | **bounded**: "about 1 s gained on a short loss, up to about 0.4 s possibly lost on a long one" | `lab/redial-after-drop/rows/counted-fix/rows.jsonl` | 3 s loss: fix R+1.04, 1.10, 1.14 against current 1.96, 2.14, 2.15 s, **−1.04 s** at the medians. 20 s loss: fix 0.94, 1.14, 1.18 against 0.58, 0.68, 1.00 s, **+0.46 s at the medians, +0.60 s at the extremes**, not "up to about 0.4". The page's own §4 verdict explains the 20 s cell by theory: the wait is where the loss ends in a dial's cycle, 0–4.2 s with the fix against 1–5.3 s before, so three rounds on one loss length sample the phase, not a cost (*derived*, the evidence's). Unnamed on the line: with 6 tries the budget covers about 25 s against 26 s, and every fix round at 20 s was served by its last try (the evidence's §4) | **bounded**, stands; its loss number corrected in place (m1) and the budget named (m2) |
| CLIENT 12, next run after its frames | **gain** | `lab/next-run/rows/count-1223-hunk.jsonl` | 24 visits, none void. Twice: REL 10 of 12 (5 078 212 B), FIX 0 of 12. Link bytes over 9 669 305 B: 1.0502 against 1.0017. Refill FIX − REL by round −143 ms, 95 % [−219.5, −100.5] (seed 1223) | **gain**, stands. Scope: one series, the LTE stand-in, cell X, one container |
| SERVER T1, `bbr` the default | **trade**, undo provisionally | `lab/ranked-adopt/rows.jsonl` (the adoption's check), `lab/far-jump/rows/arms.jsonl`, the phone's `docs/phone-rows/raw/` | The adoption's check: A (`bbr`, ranked) against P (`cubic-restart`, shared) is faster in every LTE, LOSS and DEEP18 cell (jump A/P 0.08–0.48), ties CLEAN and DEEP103, as the ADR says. Its bytes: **the 28.8 MB sent and 13.6 MB lost against 14.4 and 0.16 is LOSS J3, not LOSS K** (median 28.8 / 13.55 against 14.4 / 0.16); LOSS K is 25.2 / 8.5 against 16.2 / 0.40, about 1.5× against 1.03× the bytes delivered (*derived*). 7 of the 15 LOSS J1/J3/K `bbr` visits lost over 1 MB (6.6–19.8), no P visit did. Far jump: sessions overflowing 1 000+ datagrams, N 29 of 40, N2 27 of 40 (56 of 80), `cubic-restart` 0 of 40 (most 797), `bbr-bound` 10 of 40: as quoted. The phone's Wi-Fi: `bbr` / `cubic-restart` 9 of 10 above 1, median 1.084, as quoted. **But it was measured 2026-11-11 at `962226e8`, on the shared-stream build, a month before the adoption**, so the page's plain words "since then we measured … on your phone's Wi-Fi" are wrong in time | **trade**, stands, and slightly stronger than the page puts it: the phone pairs were on record when `bbr` was adopted. The undo's exact form (ranked streams under `cubic-restart`) is already measured as far jump's arm C, on the release's tree `524e57ed0`: no overflow, better than `bbr` in every cell (SCROLL −471, SIL17 −812, JUMP −566 ms, RETURN −32), bytes the same; the page does not cite it (m4) |

**Raw rows' void.** Only CLIENT 14 has void visits that matter: its LOSS pairs drop from 12 to 5. They were left out,
not mixed in, and putting them back moves nothing past its margin. No page mixed void and clean visits in a number it
quotes; T1's LOSS medians mix visits that overran the queue with ones that did not, as the page itself says.

## Checked beside the five

* **The in-place corrections on PR 902** (`claude/adopted-gain-or-trade-client` `1c6651116`, docs only, 4 files): paint
  reuse is in the release (`987a442d2` is #741's merge and an ancestor of the tip); transferred frames merged 2026-12-03
  (`61c91bbf7`, an ancestor); the WebKit sentence is verbatim at https://webkit.org/tracking-prevention/ (fetched here
  2026-12-25); `networkChanged` at `9c7399ff8` sets `networkMoved` only when the type differs, and `navigator.connection`
  is undefined on WebKit, so only `offline` counts: the correction is right. Nothing outside the brief changed. Its gate
  stopped at the prerequisites in its container (no WASM build) and CI did not run, as its status file says.
* **The appended rows** match their findings: FALLBACK-SWITCH-WITHOUT-TYPE (CLIENT 2), FINGER-SCROLL-CELL (CLIENT 35),
  ADMISSION-PER-ADDRESS-WHEN-CROWDED (SERVER T2), each with a plan simplest first and its check. T1 appends no row: the
  undo is the owner's decision (`docs/transport/design.md` T1), and Sitting C is already pre-registered; that is an action
  under this file's rules, not "noted".
* **Scope of the lists** (spot check only): every commit touching `docs/defaults.md` on `claude/release-v0` since 12-01
  (35, their titles read) maps to a line of one page, a merge of lines already counted, or a doc correction. A behaviour change filed under a refactor's name would still be
  missed, as the SERVER page says of itself.

## Findings

No blocker. Minors (§Rules of this file: wording, gathered by the row that gathers minors; no fix row):

* **m1** CLIENT 4: "up to about 0.4 s possibly lost" → +0.46 s at the medians, up to +0.60 s, explained by the dial's
  phase (theory). *Corrected in place* on the CLIENT page.
* **m2** CLIENT 4: the loss not named on the line, a re-dial budget of about 25 s against 26 s. *Corrected in place*.
* **m3** SERVER T1 and the ADR: the bytes quoted as "LOSS K" are LOSS J3's. *Corrected in place* on the SERVER page;
  `docs/adr/stream-shape.md` §Adopted (the check's paragraph, "and LOSS K, where A sent 28.8 MB") carries the same slip in the
  release and wants the same one-word fix; its §Why line ("LOSS J3 AB 25.9 MB sent, 11.1 MB lost") already names J3.
* **m4** SERVER T1: the phone's Wi-Fi pairs predate the adoption (2026-11-11, shared stream); far jump's arm C is the undo's
  exact form, measured. *Corrected in place* on the SERVER page (its plain words and its evidence cell).

**PR 902: ready to merge: `claude/adopted-gain-or-trade-client`, `1c6651116`** (docs only; the gate as its status file
records it, CI did not run). This row merges nothing: no row of this file pushes to `claude/release-v0`.

## For the owner, in plain words

I took five of the verdicts the two judging pages gave and worked them out again from the raw measurements, without using
the scripts that made the original numbers. All five hold.

The two biggest wins hold up. Putting the lossless frames on the same connection really does show them faster, by about
1.4 seconds on a lossy link, with no slower scrolling. Fetching the fallback decoder only when it's needed really does save
about a quarter of a second before the first picture, where the browser's own decoder works. Not sending a frame twice
after a press holds too.

The re-dial change after a dropped connection holds. After a 3-second drop it gets the picture back about 1 second sooner.
After a 20-second drop it was about half a second later in three tries, not 0.4 seconds as the page said. That looks like
the luck of where the drop ended, not a real cost. It does cover drops of up to about 25 seconds where the old version
covered 26. I corrected that line.

The congestion-controller trade-off is real, and a little worse than the server page said. The phone test where the old
controller was faster was done a month before we switched, so the switch went against a phone result we already had. The
change the page recommends, the old controller with the newer per-frame streams, has already been measured: it was
better in every case of the far-jump test and never overflowed the link. One byte figure was quoted under the wrong test
name; I corrected that too. Going back stays your decision.
