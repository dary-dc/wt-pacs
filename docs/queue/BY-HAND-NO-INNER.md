state: done
started: 2026-12-24 04:17 UTC
heartbeat: 2026-12-24 04:31 UTC
by: sorxuE5A
outputs: claude/host-by-hand, f5435574f, PR 758

## Resume

2026-12-24 04:28 UTC: f5435574f pushed (evidence §The reports with no hop, release line); PR 758 body updated; run 51508537986 green on four, mutants as expected; gate stops at the WASM prerequisite here (log in ledger), gate.yml does not run on this branch. Next: read by-hand run on f5435574f, then ledger.py done.
2026-12-24 04:23 UTC: Run 51508124300 red on 3 x86 runners from the proof's own hops() (cat of an absent log under pipefail), fixed at 58a49f944; mutants rebased on it and rerunning. Next: read the three runs, then evidence section, line doc, PR 758 body.
2026-12-24 04:22 UTC: Run 51508124300 red on 3 x86 runners from the proof's own hops() (cat of an absent log under pipefail), fixed at 58a49f944; mutants rebased on it and rerunning. Next: read the three runs, then evidence section, line doc, PR 758 body.
2026-12-24 04:20 UTC: fe4a9c5ea pushed on claude/host-by-hand (page drops INNER; proof NEW=8d8f81d40, back to OLD checked unkept). Mutant branches claude/host-by-hand-no-inner-mutant-{listen,receiver} pushed. Next: read the three by-hand runs (gh api actions/workflows/by-hand.yml/runs), then server-alone.md section, line doc, PR 758 body.
2026-12-24 04:18 UTC: Taken 04:20; release-v0 holds PR 772 at 8d8f81d40, image.yml green there. Next: on claude/host-by-hand drop INNER from deploy/BY-HAND.md and by-hand.yml (NEW=8d8f81d40), push, read the by-hand run, then the two mutants.
2026-12-24 04:17 UTC: claimed. Next: the brief.

## Result

Done. `claude/host-by-hand` at `f5435574f`, PR 758 (draft, into `claude/deploy-from-zero`) updated with its body. `deploy/BY-HAND.md`
drops `INNER`: the site's one listen is `LISTEN ssl`, `TLS_LISTEN` the `H2` and certificate lines, no port rewrite; step 1 checks 4433
alone and adds `upstream visit_report_body` to the host's names; `COMMIT` is 8d8f81d40 or later; §A host whose nginx another program
manages says the reports need no port or hop and `H2` stays empty without the module. `by-hand.yml`: `NEW` 8d8f81d40, `inner` out,
the ARM64 runner keeps the host's own `127.0.0.1:8765` with an access log; after the way back to `OLD` (d38be878b, old receiver) a
report is checked not kept, and the second update's reports kept. *Measured*, run 51508537986 at `58a49f944` and 51509238668 at
`f5435574f`, four runners green each: under `NEW` reports kept and 0 hops to the host's 8765; back on `OLD`, 502 (x86-64) or 200 from
the host's 8765 (ARM64), nothing kept; Chromium 3/3 exact over WT and WS; host as found. Mutants: plain listen kept on 8765 green;
`NEW` = f893d7743 (old receiver) red at the first report. The first run (51508124300) was red from the proof's own log count, fixed.
Evidence `docs/design/deploy-from-zero/server-alone.md` §The reports with no hop; raw rows `docs/queue/BY-HAND-NO-INNER/`.
`scripts/gate.sh` stops here at the WASM prerequisite (log kept); `gate.yml` does not run on this branch; comment budget and line-doc
sizes pass on the merge onto `claude/deploy-from-zero`. Limits: CI runners, not a host; a host whose site an older page rendered keeps that file.
For the owner: the by-hand page no longer opens a second local port for visit reports; reports work with one listen, proven on four
machines. Going back to an image older than 8d8f81d40 with this page loses reports until the next update, which the page now says.
