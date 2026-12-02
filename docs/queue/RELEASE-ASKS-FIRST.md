state: started
started: 2026-12-02 16:26 UTC
heartbeat: 2026-12-02 16:38 UTC
by: XdygGod7
outputs: claude/release-asks-first (from claude/eval-release 5d0d454cc): server change and tests pushed; timing next
## Resume
Brief read: #39 is `--stream-mode per-frame-asks-first` (page-runs §Transport results: WT-AF AD x0.780/x0.535, CR x0.676
vs WT-TS, the shared default). Plan: (1) server: per-frame streams with asks ranked first become the only QUIC media
path; `--stream-mode`, `StreamMode`, `Media::Shared`/`SharedAsksApart` and the lab `--ask-stream-priority` go; tests read
per-frame; lab scripts drop `--stream-mode`. (2) timed interleaved, parent 5d0d454cc vs the branch, adapting
`claude/window-v0-timed:lab/window-v0/jump.mjs` to two servers (cells J1, J3, S, fill; CLEAN, LTE, LOSS) on
dbts_b1-q8-g8 + exact. Fixtures building with /tmp/claude-0/fixtures.sh (demo-series.sh's steps, dbts_b1 only) into
/home/user/demo-series. (3) draft PR into claude/eval-release, append RELEASE-ASKS-FIRST-REVIEW.
Worktrees: /home/user/rel (branch), /home/user/ledger (work-ledger).
## Result
