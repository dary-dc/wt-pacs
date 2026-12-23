# WT-START-MODE-REVIEW: findings on PR 703 (`claude/wt-start-mode` 7b13f68b2)

Blind review, 2026-12-23, by a session that wrote none of the work (`by:` f7HFwkgy; WT-START-MODE's was 2PjQsuY5).
Read against the brief (`docs/queue-measure-2026-12-22.md` §WT-START-MODE), §Reviews, and the page
`docs/transport/evidence/late-quic-start.md` at 7b13f68b2. Recomputation: `recompute.py` here, run on the branch's
`lab/wt-start-mode/rows/` (rows and gzipped controller traces).

**Verdict: no blocker. Ready to merge: `claude/wt-start-mode`, 7b13f68b2, into `claude/fast-link-run`**, with the
line-doc conflict resolved as m1 says (a text merge of two entries; nothing else conflicts).

## What holds (each checked here)

* **Page before rows.** §1–§3 at 589656956 and §4 at 17abb6bce are ancestors of run 51221572506's head 110b26336
  (created 01:46:21Z); §7 at 70f7bb7b5 is the parent of run 51225691930's head 7fef49c07 (02:12:06Z), whose only change
  is `plan.json`. The cancelled run 51221473115 (8ca375216) and the smoke 51219355388 have no counted row. Every row
  cites its page (17abb6bce, 70f7bb7b5) and the seed `wt-start-mode-2026-12-23`; the arms alternate in a seeded order.
* **Rows are what the page says.** Run 2: 40 visits, 20 WT (banner `telemetry=compile-time`), 20 WTu
  (`telemetry=absent`), both kinds, no failure, cell 1000-40, `congestion=bbr` in every banner.
* **Numbers recomputed (measured, from the rows).** Run 2: WT 16 of 20 slow, F0 median 197 · 500 ms; WTu 11 of 20,
  196 · 515; Fisher two-sided p = 0.176 (derived). Plain F: WT 467–472 fast, 822–896 slow (one 1 237); WTu 446–503,
  808–871. Run 1: 1 of 40 slow; Chrome's socket drops 3 843–11 763 a visit; Chrome's IO ms a MB median 16.1 (run 2:
  4.6–5.7; FAST-LINK-RUN's 1000-40 WT/WT′ rows: 4.6). `split.py` regenerates `split-run-1.md` and `split-run-2.md`
  byte for byte; `rereduced.jsonl` matches the original rows in every field the originals have.
* **(e) shown, and specific to ProbeRtt** (the signature as coded counts window < 1 MB, not the mode; recomputed with
  the mode): in each of the 15 slow visits BBR sat 213–257 ms in `ProbeRtt` at a window under 1 MB before frame 0; in
  each fast visit 3–4 ms. Every visit, fast or slow, enters ProbeRtt at ~81–82 ms with a 5 304 B window; the next
  bandwidth samples set ~11 MB in fast visits and 117–290 KB in slow ones.
* **Source, quinn-proto 0.11.19** (the crate from crates.io, `src/congestion/bbr/mod.rs`): the quotes of §6 are
  verbatim (`.unwrap_or(true)` in `is_min_rtt_expired`, `K_PROBE_RTT_TIME: Duration = Duration::from_millis(200)`,
  `K_MODERATE_PROBE_RTT_MULTIPLIER: f32 = 0.75`, `PROBE_RTT_BASED_ON_BDP: bool = true`); `BbrConfig::build` is
  passed `_now` and does not use it, so the proposed patch is as described (it threads `now` into `Bbr::new`: two or
  three lines, not one).
* **Scope.** The verdict names Chrome 158, quinn-proto 0.11.19 `bbr`, 1 Gbit/s · 40 ms, a kernel shaper, GitHub's
  runners, and lists what is not measured. Times are compared only within a run. The design.md item says *measured,
  runners*.
* **Arms at their best.** WTu is FAST-LINK-RUN's untraced build; the traced arm cannot be below it by more than the
  draws allow (p 0.18), and the page says one rate is not ruled out rather than claiming the trace is free.
* **Code.** Nothing in `server/src` or `patches/`; the changes are `lab/` (run.mjs `--trace`/`--net-log`/
  `--server-untraced`, arm WTu; `lab/wt-start-mode/`; `cc_trace.rs` gains `start_ns` and `latest_us` with a test),
  the new workflow (push to its own branch only, `contents: read`, no secret, actions pinned by commit), one gate step,
  the page, design.md's open item and the line doc. `reduce_test.py` passes; comment budget ok on the merged tree.
  No simpler form found: the reducer is one file a stage, the split one file.
* **The owner's second item** (design.md §Decided names `cubic-restart`; `server/src/main.rs:60` says "BBR is the
  default controller" and tests it) is confirmed and already carries its correction note in the queue file.

## Minors (no fix row of their own; for the row that gathers minors)

* **m1, the line doc.** `claude/fast-link-run` moved after the branch point (FAST-LINK-RUN-FIX, 2a5edbc5a..2d42a6871);
  merging conflicts in `docs/lines/transport.md` only. Resolved as both entries (FIX's text for the fast-link item, then
  this row's new entry), the file is 12 374 B, over the gate's 12 288 B line-doc step: trim ~90 B at the merge.
* **m2, the mechanism is two-part (measured, these traces).** §8 and design.md say the slow visit "holds ~117 KB a
  round trip until ProbeRtt ends … and BBR's window grows" / "for its 200 ms". In every one of the 15 slow visits BBR
  leaves ProbeRtt (297–341 ms) into **ProbeBw**, not Startup, and spends another 108–166 ms under 1 MB climbing from
  its low estimate; every fast visit leaves into Startup. Source: `check_if_full_bw_reached` runs on every round
  start while `!is_at_full_bandwidth`, in ProbeRtt too, so three capped rounds without 25 % growth declare the pipe
  full. About a third of the slow visit's small-window time is after ProbeRtt. The proposed patch removes both parts
  (theory: no start ProbeRtt, no capped rounds); the held fix row should read the exit mode (note added to its brief).
* **m3, fast visits pay at ProbeRtt's exit too (measured, 4 visits).** Leaving ProbeRtt at 291–357 ms the window falls
  from 9.6–11.5 MB to ~255 KB with 5–9 MB in flight (back over 1 MB within 6–16 ms). After frame 0 and small here;
  the patch would remove it too. Not stated on the page.
* **m4, mutants.** Of six redone here, three survive: `split.py`'s "shown" rule without its fast-visit cap
  (`nf <= SHOWN_IN_FAST * …`), the slow threshold `>=` → `>`, and `reduce.py`'s interval window taken from its end
  row instead of its start. None moves this run's verdict (0 fast marks; no F0 at exactly 350 ms), but the rule
  that decides "shown" has no test.
* **m5, wording.** §7 calls the change "one line"; it is two or three (`build` must pass `now` to `Bbr::new`).
