state: done
started: 2026-12-22 03:15 UTC
heartbeat: 2026-12-22 03:18 UTC
by: QVWtLRyM
outputs: claude/work-ledger 77039798c, docs/queue/COMPLEXITY-SUMMARY/page.md, no PR

## Plan

Decided by the brief: one page for the owner, `docs/queue/COMPLEXITY-SUMMARY/page.md` on `claude/work-ledger`; no code, nothing run.
1. Inputs: `docs/queue/COMPLEXITY-DEFENCE/page.md` and its five area pages (the marks), the five skeptic pages for each mechanism's
   cost and benefit; nothing re-measured.
2. Candidates: the mechanisms marked "the skeptic holds" or "only an experiment tells"; at most 12, ranked by cost over benefit as the
   skeptics ordered them, correctness/data-loss/security guards excluded (judged by the failure they stop, so they stay).
3. Each: what it is, what it costs (lines, states, defects), what a reader would lose, the proposal, and where it falls under the
   draft bar (keep if it prevents a wrong picture, lost data, a hole or a dead session; or saves >= 100 ms or 10 % of a wait, measured;
   or saves more than it costs) and which number would move it.
4. Then the doubted ones the defence held, one line each; then the experiments that would move most candidates.
Checked by: every number traced to the defence or skeptic page it came from; no file needed to read the page.

## Resume

2026-12-22 03:16 UTC: inputs read (defence page + five area pages + skeptic costs); twelve chosen. Next: write docs/queue/COMPLEXITY-SUMMARY/page.md in /tmp/wt-ledger, push, ledger.py done.
2026-12-22 03:15 UTC: plan pushed; reading the defence page and its five area pages. Next: draft docs/queue/COMPLEXITY-SUMMARY/page.md in /tmp/wt-ledger, push, done.
2026-12-22 03:15 UTC: claimed. Next: the brief.

## Result

Done: `docs/queue/COMPLEXITY-SUMMARY/page.md` (work-ledger 77039798c), from the five skeptic pages and the defence, read at `claude/release-v0` `aa8e4958e`; nothing run, built or edited.
Twelve candidates in full, each with what it is, cost, what a reader loses, proposal, where it falls under the draft bar and the number that would move it.
Six go with nothing lost to a reader: the second (Rust) ingest and its harness, lab code inside the product, the lab and native steps in the gate (~3 min a push) and the nightly job, `bbr-bound`, the repeated-Initial patch, code with no producer or caller.
Two need a direction: the QUIC/WebSocket race (remove, or wire an automatic fallback); the lossless AV1 route (serves no series).
One change passes on both counts: ES-module dav1d glue and dav1d fetched on refusal (drops `'unsafe-eval'`; first picture -128 ms measured on a desktop host).
Wait on a run: io_uring and its deploy surface (P0 on the deploy target), four tile slots, `cubic-restart` (one Wi-Fi rerun), the resumable upload (a site's drop log).
Then 14 smaller open questions and the defence's holds, one line each, and the four runs that settle most.
Limits: no number on a phone over cellular; one home Wi-Fi evening; containers and the relay otherwise; defect counts are floors.
Owner decision: set the bar (draft: keep a guard of picture, data, security or session; or >= 100 ms / 10 % measured on target links; or a larger cost saved elsewhere), and say which ingest is the product.
