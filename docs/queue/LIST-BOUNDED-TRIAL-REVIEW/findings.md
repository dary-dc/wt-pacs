# LIST-BOUNDED-TRIAL-REVIEW, 2026-12-26: findings

Blind (the trial's status file names `by: pvQt9vJx`; this review `Y6pB8ng4`). Read: `claude/list-bounded` at
`359e7e706` (PR 891, draft into `claude/messages-by-metrics`), `docs/design/evidence/list-with-a-bound.md` §§5, 8, 9,
`lab/want-message/run.mjs`, `bounded.py`, `client/viewer/head.js`, the trial's own commits under `server/` and `client/`.
Not merged. Fixtures as the trial's: one 4-core cloud container, headless Chromium, one userspace relay at 20 Mbit/s each
way (r40: 20 ms each way, r150: 75 ms), 170-packet queue, no loss, `dbts_b1`'s 50 sizes padded and 600 × 50 000 B for
SMALL; no time here is a phone's.

## What holds

* **Page before rows.** §5 at `a44994911` (12-25 14:58), its amendment at `f11b30f14` (17:38); the first counted row
  `daf10fa84` (19:22). The amendment's correction `6c77ebed0` (20:39) came during the first set but touches only R and
  LR, built after it (`5ce31edb8`, 23:46); the second set's first row `75b240f0d` (12-26 00:30). Held.
* **The table recomputed** by a script of my own (not `bounded.py`), the same counting rule: every median of §9's table,
  and the recheck's, to the millisecond; the deciding ratios with an independent resampler (seed 7): r150 JUMP L ÷ A*-bound
  0.950 (0.708–1.409), r150 BURST 0.678 (0.634–0.725), r40 BURST L ÷ A4 0.378 (0.368–0.386), LR ÷ L r150 JUMP 1.000
  (0.707–1.098), R ÷ LR r40 BURST 2.148. The second dials: L 11 of 62 at r40, LR 4 of 36, R 8 of 36, A4, A*-bound, B 0
  of 160, as §9 says. Voids per arm as §9 says (A*-bound r150 SMALL 3 of 10 counted).
* **The verdict by the rule as written** (L refuted by the advocate's 0.90 bar on r150 JUMP; LR by its own rule; outcome
  (1)) stands on these rows and on every finding below.
* **Code.** The lab levers' tests rerun green (`cargo test --features lab-levers --lib lab_levers`, 7). Four mutants
  redone, each killed: the raise never taken (3 fail), a reset of streams with bytes sent (2), the bound `>` for `>=`
  (1), `make_room` resetting the highest rank first (1). `downloader.test.mjs` green.

## B1 · The rig charges the lab levers' load to every arm that has a page key, and the page credits it to the bound

`run.mjs` line 236 appends `&opts=` only when the arm has a lab key. `client/viewer/head.js` then imports
`/lab/viewer/levers.js` (3 module levels) **before** the metadata fetch, and the page's HTTP runs through the relay
(`--tcp 9700:8765`), so every keyed arm pays those round trips before its first byte is asked. **Measured** (the rows,
first picture medians, counted visits): in all three sets the split is exactly by the key —

| set | no key | keyed |
| --- | --- | --- |
| first (`bounded-steps`) | A839 r40 1 686, r150 4 436 | A4 1 948 / 5 356, L 1 950 / 4 817 |
| second (`bounded-second`) | B r40 1 664, r150 4 419 | A4, A*-bound, L, R, LR 1 906–1 916 / 5 302–5 400 |

about 6 RTTs at both links (*theory*: the module chain's fetches and the first one's connection). So §8's "A839's first
picture earlier, not explained" and §9's "B earlier (not explained)" are the rig, and the owner's paragraph ("the leash
alone … made the first picture appear sooner") and the verdict's "what it shows" credit the bound with the rig's cost.
By §5's rule as written, L's first picture in §8 is 264 ms (> one RTT) later than A839's, for the same reason. The
verdict does not move; a claim put to the owner is wrong, and `lab/want-message/` is the rig LIST-GESTURES-TRIAL runs
"what ships" on, without a key.

## M1 · B is not the pre-registered B

§5: B is "A + 839 with the bound"; the amendment maps A + 839 to A*-bound on the merged tree. The rig's B is
`[{}, "bound-cwnd"]`: no `askDepth` key on a tree without PR 839, so depth 4, i.e. **A4 + the bound** (`run.mjs` line 11
says so; §9 does not). Against the pre-registered comparator B is 1.59 × A*-bound on r150 BURST (1.545–1.689) and 0.83 ×
on r40 BURST, so "B ≈ A + 839 on JUMP and BURST" was not tested as written; B ÷ A4 (its own message) is the bound-alone
reading and it holds. §9's "Held: B ≈ its asks" must name the substitution.

## M2 · A product path changed outside a lab key

`9825299b5` (`client/transport/ts/frame-session.ts`, the stream pump's `catch`): a read that throws after a frame's head
now deletes it from `arriving` and from the fill's `pending` and calls `notLanded`, on every session. `notLanded` is set
only on the want path (`downloader.js` `serveWant`, lab key `wantOnWire`); on today's asks it is the default no-op, so a
fill frame cut after its head (a session closed under it) leaves `pending` silently and is never passed to the fill's
`onError` at close (*theory*; not reproduced here). The brief says lab code only.

## Minors (none blocks; gather at the end)

* **m1.** Rows' labels: R's `congestion` reads `bbr` and LR's `underCwnd` false, derived from the server key's name
  (`rank`, `…-rank`); the servers ran `bbr-bound` and, for LR, `--begin-under-cwnd` (`run.mjs` `LEVERS`). `bounded.py`
  does not read them.
* **m2.** §9 "x: 1.000 for A4, B, L and LR in every cell": on SMALL A4 is 1.079 (r40) and 1.066 (r150), B 1.010 and
  1.033. The R reading ("R lost to A*'s page") is the stronger for it: today's page writes twice there at depth 4 too.
* **m3.** The Result's "its fill 0.53 x A4 at r150" compares against an arm below its best: depth 4 × 50 kB is under
  r150's path (*theory*: 150 ms × 20 Mbit/s ≈ 375 kB); against the better, A*-bound, 0.94 (3 visits). §9 gives both.

## Fix rows

LIST-BOUNDED-TRIAL-FIX (B1, M1, M2) and LIST-BOUNDED-TRIAL-FIX-REVIEW, appended to `queue-measure-2026-12-22.md`;
LIST-GESTURES-TRIAL now also needs the fix review (it runs on this rig). Not ready to merge.
