state: done
started: 2026-12-22 22:57 UTC
heartbeat: 2026-12-22 23:01 UTC
by: zP99Yhra
outputs: docs/queue/ONE-DOWNLOADER-REVIEW/findings.md at 8bb97b8e3; reviewed claude/one-downloader 0166a665e, PR 672; not merged

## Plan

Decided: whether `docs/client/evidence/one-downloader.md` (PR 672, `claude/one-downloader` `0166a665e`) holds, blind (this session wrote none of it).
1. Every quote and number traced to its source at its commit (view.js, viewer.js, downloader.js, WIRE, ARCHITECTURE, api-v0 §6, the cited evidence files); every line count recounted.
2. An advocate for each option (a) one worker two sessions, (b) one session naming the series, (c) second session on first press, (d) today: each argues its option at its best against the page; where the page puts an option below its best, that is a finding.
3. Theory, derived and measured labelled; the trial's refutation checkable; the brief's per-option items all answered; nothing outside the brief changed (design.md one Open line, lines/client.md).
4. Blockers append a fix row and its review; else "ready to merge: branch, commit", not merged.
Findings in `docs/queue/ONE-DOWNLOADER-REVIEW/findings.md`.

## Resume

2026-12-22 23:00 UTC: sources traced at 524e57ed0/050087d5b/6941f78f6/823a5b45f/ecc286040; advocates (a)-(d) done; next: findings.md in docs/queue/ONE-DOWNLOADER-REVIEW, judge blocker, fix rows if any
2026-12-22 22:57 UTC: claimed. Next: the brief.

## Result

Done, blind, one blocker; not merged: `docs/queue/ONE-DOWNLOADER-REVIEW/findings.md` (work-ledger `8bb97b8e3`), on `claude/one-downloader` `0166a665e` (PR 672).
Read at the commits the page names (`524e57ed0`, `050087d5b`, `ecc286040`, `6941f78f6`, `823a5b45f`): every WIRE, deploy, api-v0 §6 and design quote found; the link ceiling's and the predictions' numbers as quoted; (c)'s dial arithmetic recomputed (0.15-0.68 s, 1.7 s, 0.06-0.08 s, derived); the trial runnable as named (the relay takes `--congestion bbr`).
Advocates, one an option: (a) stands at its best (AV1 view and HTJ2K exact share no decoder; the pause is already one message); (d) fair; (b) below its best on the WebSocket row (m4); (c) below its best (B1, m1).
B1: the page says the exact decoder is "already lazy under `decodersAtStart: false`"; at `524e57ed0` no such setting exists, and on `claude/idle-decoders` it is a lab setting "proposed as the default, not made". So today (c) would also spare the never-pressing reader the exact decoder (4.3 MB, measured there on `dbts_a1`, loopback), and §4's framing is wrong. The verdict on (c) rests on the dial and may stand.
m1 (c) opened at the earlier of the fill's end and the press, unnamed; m2 J closed on a hash-pinned-certificate reason only, the in-repo Chromium source (no pooling for WebTransport) not cited; m3 S5 cited for "across sessions"; m5 the trial's port onto the pause's tree and the relay's own `--congestion bbr` unnamed. n1, n2 nits.
Action: ONE-DOWNLOADER-FIX and ONE-DOWNLOADER-FIX-REVIEW appended to `docs/queue-measure-2026-12-22.md`.
Fixtures and limits: nothing run; reading only; the page's own fixtures (link ceiling relay forms, `dbts_b1` Cubic relay, `dbts_a1` loopback) unchanged; no phone or radio. Gate not run (docs only, no CI run on the branch); `docs/lines/client.md` left to the fix row (not this row's branch).
For the owner: the page's answer holds in outline: two downloaders exist because the wire names one series per connection, and only one connection carrying both could make Lossless faster on a busy link. One fact is wrong: it says the lossless decoder already starts only on the first press; it does not, so opening the lossless connection late would save a little more memory than the page says. The fix row corrects that and four smaller points before anything merges.
