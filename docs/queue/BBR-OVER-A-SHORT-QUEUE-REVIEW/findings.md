# BBR-OVER-A-SHORT-QUEUE, reviewed blind

Reviewed 2027-01-02 by a session that wrote none of the work: `docs/queue/BBR-OVER-A-SHORT-QUEUE/page.md` (ledger), `claude/bbr-bound-delivered`
`6c9a782fb4` (draft PR 1117 into `claude/ordered-list-only`), against the row's brief and plan in `docs/queue-list-2026-12-30.md` and §Reviews of
`docs/queue-measure-2026-12-22.md`. Nothing was run on a link. Labels: **read**, **rerun** (this session), **derived**.

## What holds

* **The rows.** `drops.py` and `steps.py` rerun on `lab/want-message/rows/against-today.jsonl` at `44aaa7deb7` and
  `lists-only-against-today.jsonl` at `382e57a91e`: byte-identical to `drops.txt` and `steps.txt` (rerun).
* **The model.** `run.sh` rerun from scratch (quinn-proto 0.11.19 crate, sha256 checked; both patches from the ledger): 664 rows, identical to
  `model.tsv` after sorting (rerun). Every figure of the page's §3 table and the rate-change figures (0.925, 0.925, 0.659) read back from it.
* **The sources.** The draft's §5.3.1.3 sentence is verbatim at lines 2044–2048 of the fetched draft, sha256 `2647ced7…6124ab9` as stated.
  quinn-proto 0.11.19: `pacing.rs:92` verbatim; `bbr/mod.rs` has `self.cwnd += bytes_acked` (330), the recovery window only
  `&& self.mode != Mode::Startup` (488), `max_ack_height` added to the target (316), `check_if_full_bw_reached` (372) (read).
  The link-conditions figures are verbatim at `docs/transport/link-conditions.md` 34–35, and 405 − 17 ≈ 390 ms, 116 − 5 ≈ 110 ms (derived).
* **§1's arithmetic.** 2.5 MB/s × 150 ms = 375 KB, + 170 × 1 450 B = 621 KB; 2 R m = 750 KB; r40 200 against 346 KB (derived, rechecked).
* **The code.** The diff is the brief's: one field and its store removed, one line changed, the module line, three tests. Merges cleanly onto
  `claude/ordered-list-only`'s tip `8e382b232b`. `loss_bound` tests 8/8 (rerun). The parent's rule with the new tests: 2 fail (M3 redone).
  M1 (delivered + lost) and M2 (floor alone) redone: 2 fail each. A new mutant, M4 (the bound doubled): 3 fail. No simpler form found:
  the fix already removes a field.
* **The verdict on (a) and (b).** No `BbrConfig` setting but `initial_window` (read). A queue shorter than m is a tail by the sourced data.

## Blocker

**B1. The fix's cost is stated as none; its own model rows show one, and its gain is only on the link (a) rules a tail.**
The page's §4 (c) says "built because it costs nothing found", the evidence file "use after a fall unchanged", the owner's paragraph "without
slowing anything down". `model.tsv` (rerun, identical) shows, `bbr-bound` → the fix:
* r150, 0–2 s, the link's use: **0.718 → 0.677** with PR 1108 (n), 0.808 → 0.795 published (u), the same for 1.64 MB and 50 KB frames.
  0.041 of 2 s is ≈ 80 ms of the link's time in the first 2 s (derived); the model gives no frame's time, and the fix has not run on the relay.
* r40, published sampler, 2–12 s loss: **5.0 → 11 %** (the page says so, but calls it moot because of PR 1108, which is not merged: the
  sampler that ships today is the published one, and r40 is a link that counts).
* Its gains: r150 only (31 → 22 % and 4.7 → 2.0 % with n; 0–2 s queue 52 → 40 ms), and r40 after a rate fall with u (7.9 → 2.7 %).
  r40 with n and c725 are unchanged.

So, inside the model, the fix trades a slower first 2 s on r150, and more loss on r40 with today's sampler, for less loss on r150, a link
the page itself says nothing is built for (the owner's rule of 12-31). It is sound as stated only on top of PR 1108, and even there it has a cost.
The claim, the evidence file, the `design.md` line and the owner's paragraph must say the trade; PR 1117's body must say it is not to be
taken without PR 1108.

## Minors (into the same fix, since it rewrites these lines)

* **m1. The draft's rule, scoped.** §5.3.1.3's rule is set once, when Startup exits on loss. In ProbeBW the draft keeps
  "BBR.inflight_longterm = max(RS.tx_in_flight, BBRTargetInflight() * BBR.Beta))" (§5.5.10.2, lines 3442–3443), the in-flight when the acked
  packet was sent, nearer the old rule. The fix applies the Startup rule to every lossy round, so past Startup it departs from the draft,
  and the 4.7 → 2.0 % is that departure's. "The rule the BBR standard's draft gives" (owner's paragraph) holds for Startup only.
* **m2. §2's ranges drop cells.** "79–238 in the next 3 s" omits today's SMALL (T, TS: 0). r40's first drops "at 0.30–0.46 s (medians)" omit
  0.62, 0.75, 4.63, 8.39 and 8.89 s. "Almost none come later" at r40 is contradicted by `drops.txt`'s 5 s+ medians: BURST TS 1 577, BURST D 479,
  SMALL L6 446, SMALL D 440, NORMAL TS 329, NORMAL L2 316.
* **m3. "Under the list 0.68–0.79 s" omits D**, the first trial's list arm (`?list=1`), whose medians are 1.01–1.09 s, as today's; only
  L2 and L6 come earlier, so "because the list asks for everything at once" is not what the rows show.
* **m4. The reader's cost picks rows.** "+75 to +270 ms (n 4–8)" is the list's JUMP, JUMPS, RETURN and today's JUMP; today's JUMPS is +48
  and today's RETURN −242 ms (n 3). Not randomised, as the page says: the honest range is −242 to +267 ms, not a cost shown.
* **m5. The line doc's trim** (size rule) also drops two facts: the candidate's `lab-levers` pointer and "a decision page next" for stacks.

## Outside the brief (pre-existing, owned)

`a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank` fails 2 of 3 runs on the fix and 3 of 5 on its parent `457c6c401b`
("20 of 48 fill streams had bytes when the ask ended", rerun, this container): not the fix's. It is already owned by the
`cubic-restart` investigation in `docs/queue-measure-2026-12-22.md` (B2 there); the author's `gate.log` caught a passing run.

## Fixtures and limits

The author's: the Python relay with tail drop at 20 Mbit/s, headless Chromium in one 4-core container, quinn's published sampler in the rows;
the model at MTU 1 200 (r150 holds 579 KB there), an ACK every 2 packets, no random loss, and a Startup that loses less than the rows'.
This review reran the scripts and tests in one cloud container; no relay, no phone, no gate (the fix's CI is PR 1117's).

## Verdict

**Fix rows**: BBR-OVER-A-SHORT-QUEUE-FIX (B1, m1–m5, no code change) and its review, appended to `docs/queue-list-2026-12-30.md`.
