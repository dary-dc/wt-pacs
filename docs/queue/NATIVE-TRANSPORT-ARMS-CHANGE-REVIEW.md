state: done
started: 2026-12-25 23:41 UTC
heartbeat: 2026-12-25 23:45 UTC
by: 2WSZqcSY
outputs: findings docs/queue/NATIVE-TRANSPORT-ARMS-CHANGE-REVIEW/findings.md (ffe8abbd8); fix rows SWITCH-CLIENT-KEEP-ON-LOST and its review; PR 925 not merged

## Resume

2026-12-25 23:42 UTC: Claimed; reading §12 and its rows on claude/native-transport-arms-change e18b94876 (worktree /tmp/claude-0/rv). Next: platform clients' documented settings, recompute rows, findings in docs/queue/NATIVE-TRANSPORT-ARMS-CHANGE-REVIEW/findings.md.
2026-12-25 23:41 UTC: claimed. Next: the brief.

## Result

Blind review of claude/native-transport-arms-change e18b94876 (draft PR 925), §12 of docs/transport/evidence/native-transport-arms.md: one blocker, five minors, not merged (the brief).
Holds: §12 pushed (7a511234d) and amended (1d974a23a) before counted run 51855914214, which ran on 1d974a23a; 140 counted visits, every number in §12.6 recomputed from rows/counted/ to its printed digit; F and every frame's length and digest consistent across all 146 visits; two mutants on the rule redone, each caught; the code tests pass; nothing outside the brief changed.
Settings as documented: HttpEngine HTTP/3 sets setDefaultNetworkMigration ENABLED, the docs' setting for a default-network change (path-degradation setters do not apply); HttpEngine HTTP/2 has none for TCP; OkHttp HTTP/2 and WebSocket lack pingInterval (default 0, "may detect connectivity failures"), which moves nothing here (errors came 0-74 ms after onLost, derived): m1.
B1: the switch-client reconnect's 30 s keep on Wi-Fi lost was found and left to the owner without its fix row (the file's same-day rule). SWITCH-CLIENT-KEEP-ON-LOST and its review appended (ffe8abbd8).
Minors m2 to m5 (wording): HE3-off meets the same rule, so L-HE3 holds whatever HttpEngine's migration setting; the 0.08 s margin meets the bar in 69% of bootstrap resamples (derived); cite HE3-off's 0/10 beside the mutant's 0/3; the failed pilot run named; why HE3 moved in half still not read.
Findings: docs/queue/NATIVE-TRANSPORT-ARMS-CHANGE-REVIEW/findings.md. Fixtures: one Android 16 emulator on a GitHub runner, ~1 ms path, 20 Mbit/s, Wi-Fi lost with cellular up; no phone time.
For the owner, in plain words: the measurement was done right and its numbers check out. Android's own HTTP/3 client is set the way its documentation says for a network change. The verdict that an app could rely on it holds only narrowly, and holds just as well with its migration switched off, because it is the app asking again that finishes the download. Our own test client wastes 24 s when Wi-Fi is lost, and the change row should have queued that fix; this review queued it.
