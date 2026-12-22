state: done
started: 2026-12-22 03:02 UTC
heartbeat: 2026-12-22 03:12 UTC
by: EhQbPeUz
outputs: claude/work-ledger 4c4ae1103, docs/queue/COMPLEXITY-DEFENCE/page.md, no PR

## Plan

Decided by the brief: a defence page, no code edited, nothing run on a phone or the lab host.
1. Inputs: the five skeptic pages (`docs/queue/COMPLEXITY-{SERVER,CLIENT,DECODE,INGEST,BUILD}/page.md`) and only them for the
   skeptics' reasons; the code and history at `claude/release-v0` `aa8e4958e` (the tip they read).
2. Scope: every mechanism a skeptic says does not pay, or whose benefit it says is missing (full rows and one-liners alike);
   "pays, proof on file" one-liners are not argued.
3. Per mechanism: the commit that added it (`git log -S`/`--follow`), the row or evidence file that measured it, the case the
   skeptic missed, what broke before it existed; a mark: skeptic holds / defence holds / only an experiment tells (which one).
4. Numbers in both pages checked against their source; each wrong one corrected with the source quoted.
5. One section per area, written in parallel (one subagent per page), each pushed as it lands under
   `docs/queue/COMPLEXITY-DEFENCE/`; then `page.md` assembles a verdict table (mark counts, the experiments named) for COMPLEXITY-SUMMARY.
Checked by: every mark cites a commit or a doc path at `aa8e4958e`; a spot-check of five cited commits and numbers by this session.

## Resume

2026-12-22 03:11 UTC: build, ingest, decode, server pushed (d3ba2c1ae); client defender still writing. Spot-checks 1-3 ok. Next: push client.md, assemble page.md, done.
2026-12-22 03:10 UTC: build, ingest, decode pushed (194ad390b); server, client still writing. Spot-check 1 ok (DECODE-OVERLAP-MEASURE fill -15/-12/-19 %). Next: push the rest, assemble page.md, spot-check, done.
2026-12-22 03:09 UTC: build.md, ingest.md pushed; server, client, decode defenders still writing. Next: push each, assemble page.md, spot-check, done.
2026-12-22 03:09 UTC: build.md pushed (ade41b7d2); four defenders (server, client, decode, ingest) still writing in /tmp/wt-ledger/docs/queue/COMPLEXITY-DEFENCE/. Next: push each, assemble page.md, spot-check, done.
2026-12-22 03:03 UTC: 03:15 plan pushed; five defenders (one per skeptic page) writing docs/queue/COMPLEXITY-DEFENCE/{server,client,decode,ingest,build}.md in the ledger work tree /tmp/wt-ledger, read at aa8e4958e (repo unshallowed). Next: push each section as it lands, assemble page.md, spot-check five citations, ledger.py done.
2026-12-22 03:02 UTC: claimed. Next: the brief.

## Result

Done: `docs/queue/COMPLEXITY-DEFENCE/page.md` (work-ledger 4c4ae1103), with one page per area beside it; read at `claude/release-v0` `aa8e4958e`, full history; nothing built, run or edited.
88 doubted mechanisms marked: the skeptic holds 28, the defence holds 38, only an experiment tells 22 (each experiment named with its arms).
Defence's strongest: the 15 s per-ask waiter (the 3 s stall watch doubles and never resets: 24 s after three firings); the decode overlap
(three decoders measured the fill -15/-12/-19 % at 1x, not the +3.5 % slower the skeptic quoted from a one-decoder run; missing from docs/).
Skeptic holds on, among others: the repeated-Initial patch, bbr-bound, the planner's served set, the QUIC/WebSocket race, the nightly timing job.
Numbers corrected in both directions, sources quoted; one at its source: disk-access.md:140's "56-75 % of a miss" is a CPU cut on the sandbox, a tie on the workstation.
Experiments that settle most: P0 on the deploy target (server 6, build 2); one Wi-Fi bbr vs cubic-restart rerun; a phone on Wi-Fi, view vs level and HTJ2K vs AV1.
Checked: five citations spot-checked against the tree, all as written.
Limits: no number measured on a phone over cellular; one home Wi-Fi evening; containers and the relay otherwise; defect counts from commit messages are floors.
No line doc changed: the output is on the ledger, with no output branch.
Owner: COMPLEXITY-SUMMARY is next; the 22 experiment marks wait on runs you choose.
