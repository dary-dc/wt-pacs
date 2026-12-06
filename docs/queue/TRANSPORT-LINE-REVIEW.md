state: done
started: 2026-12-06 05:26 UTC
heartbeat: 2026-12-06 05:29 UTC
by: oqmxjN8p
outputs: findings here; TRANSPORT-LINE-FIX and TRANSPORT-LINE-FIX-REVIEW appended to docs/queue-2026-11-30.md; nothing pushed to claude/transport-line
## Resume
Done 2026-12-06 05:29 UTC. Nothing left; TRANSPORT-LINE-FIX is due (blockers B1, B2), then its review. No merge (the branch joins RELEASE-1207).

## Result

Blind review of `claude/transport-line` at `fd0c9a912` (one commit on `main` `ab2cc0fb0`, docs only: `docs/lines/transport.md`
new, `codecs.md`, `client.md`, `README.md` of `docs/lines/`), and of the `V0-INVENTORY.md` §1 edit in `5682cb160`. **Two blockers.**

**B1, stale release state (blocker).** T8 says LOSSLESS-BACK's fix is "not in a release"; T10 and §PRs call PRs 491 and 492
"drafts, for a release after". All three were merged into `claude/release-2026-12-07` (draft PR 494, *Release 2026-12-07*) on
2026-12-05 19:47-19:50 UTC (`7184f3a3e`, `fec723045`, `ccb0683c5`), six hours before the line was written; its header verifies
against `main` and `claude/release-2026-12-04` only. The line joins that same release, so it would land saying something false about
it. (`claude/exact-levers` is in no release: that line is true.)

**B2, the gate's link check fails (blocker).** `python3 scripts/check_links.py` exits 1 on the branch, 2 unresolved:
`transport.md:90`, `lab/transport-arms/` and `docs/reviews/transport-arms.md`, which in `codecs.md` on `main` carried their
`claude/transport-arms:` prefix; `main` has 0 unresolved. `scripts/gate.sh` runs it. TRANSPORT-LINE's result says "0 unresolved".

**Checked and true.** The figure against the code: two sessions on 4433/4434 (`deploy/compose.yml`), `request_frame`,
`stream_frames`, `end_stream` and the `[4 B len][4 B index][frame]` envelope (`docs/WIRE.md`), an ask ending the fill with no
resume by default (`fill_resumes` false, `server.rs:175`), the exact series on a downloader of its own (`view-worker.js:101`),
`downloader.js:29` (`stallMs` 3000, `dialMs` 5000, `tries` 5), the endpoint's defaults (`transport/design.md` §Decided).
Every number of §Open at its source: T1 (`congestion-controller.md` 0.11-0.12, 9 of 10), T2 (`exact-levers` README −708
[−916, −265], −165, +202), T3 (`wire.md` 2.8 s, 0.08 s; `ask-during-a-fill.md` ×0.320-0.900, +45 ms; PR 473 ×0.15-0.58,
×1.062-1.071, seven cells ×1.057-1.120, 7.8 %), T4 (×3.51, ×4.59), T5 (×0.15-0.49), T6 (WS-VS-WT-CELLS; 4 004 ms;
3-5 %, 2016), T7, T8 (`base::Minutes(5)` on `claude/lossless-back`), T9 (bug 319818, 16 MB), T10 (PR bodies: 0.97, 0.90,
2.8, 434 KB on an empty cache), T11 (77, 97, 357, P1-P8), the 216 dials in Chromium 141. Nothing moved was lost: every
sentence removed from `codecs.md` and `client.md` is in `transport.md` or pointed at (the GET path, the `bbr` reading, the
cellular arm, #391, #403); the moved text drops the row name TRANSPORT-PAGE and the label WT-TS. No row name in `docs/` beyond
ledger paths, as `main` already cites. The inventory's four corrections match their sources; every owner row it names exists.

**Minors** (the fixer's judgement). **M1, structure:** `CLAUDE.md` §Docs makes a line file "the work only … No design, no
results"; the figure, §Decided and §Open's evidence are design and results, whose home is `docs/transport/design.md` (*What it is*,
*Decided*, *Open*). The brief asked for them here, so not a blocker; the coordinator decides whether §Open moves to the design page
and the line points at it. **M2, T2's scope:** "−28 to −33 %" is the unshaped link only (`transport-conclusions.md` §3, *A 32-packet
initial window*); the same page finds +12 to +25 % on a 250 KB ask behind a 10-packet queue (its summary table), the trade the
question is about. **M3:** `codecs.md`'s *Last verified* line still reads 2026-12-02 after the move.

Fixtures and limits: a reading, nothing run but the link check (`scripts/check_links.py`, this container) on the branch and on
`main`; sources read at `main` `ab2cc0fb0`, `claude/exact-levers`, `claude/lossless-back`, `claude/release-2026-12-07`
`972b5fe3b`, the ledger and PR bodies 473, 491, 492 as of 2026-12-06 05:30 UTC.

**For the owner, in plain words.** The new transport page is accurate where it counts: its drawing of the wire matches the code,
and every number in its eleven open questions matches the study it comes from. Two things must be fixed before it joins the
release. First, it says three improvements (re-reaching a server after an outage, opening the connection earlier, fetching the
viewer's code from the list) are not in any release yet, but they were gathered into the 12-07 release the evening before; the
page would land inside that release saying the opposite. Second, two file references lost their branch name when moved, so the
repository's link check, part of the gate, fails. Both are a few lines; a fix row is queued. Also worth your eye: the project's
rules keep line pages to the work and put designs and results on the subject's design page, and this page holds both, as its
brief asked; whether to move the open questions there is the coordinator's call, not a decision asked of you.
