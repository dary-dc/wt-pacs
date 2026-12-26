# CONTROLLERS-BY-THEIR-SPEC-FIX-2-REVIEW: findings

*Blind review (session p37M1uN3; it wrote none of the page, its reviews or fixes), 2026-12-26, of
`claude/controllers-by-spec` at `ac59e1f0f` (draft PR 941 into `claude/release-v0`) against
`docs/queue/CONTROLLERS-BY-THEIR-SPEC-FIX-REVIEW/findings.md` B1, m1, m2 and the fix's brief. Not merged. Theory only:
nothing was timed. (S) a source's own text; (D, review) derived here, with the script named.*

## What was checked, and how

* **Nothing else changed.** `c83313226..ac59e1f0f` touches two files, `docs/transport/controllers.md` (+30 −12) and
  `controllers.py` (+6 −6); every hunk maps to B1, m1 or m2. Author and committer as `CLAUDE.md` names; no trailer.
* **B1 closed by the brief's option (a).** The bound is gone from all five places the finding names (§BBRv3 *Settles at*,
  §The owner's assumption *Lossy*, §Where theory cannot order, the plain prose's two phrases) and from the script's last
  column with its constant `BBR3_HEADROOM`; `git grep` finds "5–6 %" only inside the dated corrections. The reason given is
  the one the brief asks for. Quotes fetched again 2026-12-26 from draft-ietf-ccwg-bbr-07 (`addbcf4b687b`, the page's
  prefix), matched on the whitespace-normalised text, **all verbatim and in the sections named**: `ResetShortTermModel()` in
  `StartProbeBW_REFILL()` and `growth_this_round = 1 << BBR.bw_probe_up_rounds` (§5.3.3.9); "the following ProbeBW_UP phase
  is a brief "precautionary bandwidth probing" phase that lasts only until C.inflight reaches BBR.inflight_longterm"
  (§5.3.3.6); `max(RS.tx_in_flight, TargetInflight() * BBR.Beta)` (§5.5.10.2); `TargetInflight()` "return min(BBR.bdp,
  C.cwnd)" (S, the pseudocode just above §5.3.3.9; the page names no section for it, which is right). Option (a) needs the
  owner's-assumption verdict to need no size: it states a direction only (v1 keeps more under 1–3 %), so (a) stands.
* **The claim recomputed independently** (D, review): the floor 0.7 × min(BDP, cwnd), CRUISE at 0.85 of it, is 0.595 BDP,
  41 % of the rate given up while it binds; the short-term bound's cut in lossy CRUISE (§5.5.10.3, `inflight_shortterm =
  max(inflight_latest, BBR.Beta * BBR.inflight_shortterm)`) can go below it, so "40 % or more" holds as the scale. The
  previous review's packet model (`v3rounds.py`, rerun here unchanged) gives 20–25 % at 1 % and 34–40 % at 1.5 %, inside
  the stated range. The probe-cut numbers rerun from `controllers.py` at `ac59e1f0f`: 0.334–0.407 at 1 %, 0.225–0.276 in
  one round, 0.031–0.076 at 0.5 %, 0.000–0.001 at 0.1 %: the page's 33–41 %, 22–28 %, 3–8 %, none.
* **m2 closed.** The page now says the simulation takes §5.5.10.2's prose ("an ACK covers data sent in one of the
  accelerating phases (REFILL or UP)", S) and names the pseudocode's per-lost-packet test armed at UP's start
  (`/* After one round of REFILL, start UP */`, `BBR.check_probe_loss = true`, S, §5.3.3.9). "The two readings count
  nearly the same packets" is labelled theory and agrees with the pseudocode: no test runs in REFILL itself.
* **m1 closed as asked.** The new assert pins `inflight_too_high`'s first window (3 > 2.98 at n = 149). The previous
  review's `mut_review.py` on `ac59e1f0f`: 17 killed, the three window mutants among them; four survive, all equivalent
  on every printed value (as before). Seven mutants of this review's own (`mut_own.py`): five killed, two survive (minor
  n1 below).
* **On the tree merged onto `claude/release-v0` at `2c2fc1849`** (no conflict): `scripts/check_links.py` 3 unresolved, all
  outside this PR (`docs/av1/queue.md`, `docs/cloud-queue.md` ×2); `scripts/comment_budget.sh` ok;
  `docs/lines/transport.md` 12 273 B ≤ 12 288. CI on `ac59e1f0f`: gate (lab), gate (native), parts, deploy success;
  gate (product) still running at 02:54 UTC. The local gate was not run (docs and a doc script only).

## Blockers

None.

## Minors (wording only: for the row that gathers them, no fix row)

* **n1.** `check()`'s narrowed docstring, "a mutation moving a printed value fails one", still overclaims by a hair:
  `window += lost[i] - lost[i - n + 1]` survives and moves three printed cells by ≤ 0.002 (0.076 → 0.078 and the like);
  `rng.random() <= p` survives as an equivalent. No rounded figure on the page moves. Pre-existing and also below
  every rounded figure: the sliding window's last position is never tested (`return False` after the last slide);
  testing it moves cells by ≤ 0.001.
* **n2.** The line doc `docs/lines/transport.md` carries no entry or date for this fix (the procedure's step 7); its size
  leaves 15 B, so a line there means trimming another.
* **n3.** "Between nothing and 40 % or more" is the brief's option (a) as allowed, but wide; the previous review's
  model (20–25 % at 1 %, prose reading) would narrow it if the decision ever needs a size (option (b)).

## Verdict

Ready to merge: claude/controllers-by-spec, ac59e1f0f. B1, m1 and m2 closed as the findings ask; the claim recomputed
and inside its range; nothing else changed. Not merged here (the row says not merged).
