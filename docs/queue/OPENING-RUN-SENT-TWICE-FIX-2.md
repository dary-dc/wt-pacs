state: done
started: 2026-12-23 20:07 UTC
heartbeat: 2026-12-23 20:22 UTC
by: HzA7eaka
outputs: claude/opening-run-sent-twice, a67b04bda, PR 774

## Resume

2026-12-23 20:19 UTC: Rerun done and pushed a67b04bda: FIX 0/12 twice, REL 10/12, -143 ms [-220,-100]; next: scratch merge onto release-v0 + gate, PR 774 body, done
2026-12-23 20:16 UTC: Smoke pushed 6b2f67089; counted run: cd /home/user/rig/rel, DIR absolute, RUNS=12 OUT=/home/user/rig/count.jsonl; then copy to lab/next-run/rows/count-1223-hunk.jsonl, summary.py
2026-12-23 20:09 UTC: Rerun pre-registered at 5738c1182 (protocol's Correction); tests at 6c3b8341a; rig building in /home/user/rig; next: smoke, then 12 rounds into lab/next-run/rows/count-1223-hunk.jsonl
2026-12-23 20:09 UTC: m1 done (two tests, mutated: owed&& dropped, i>from) at 6c3b8341a; building the rig in /home/user/rig (rel, fix trees at 2f051f131; fix = log.patch + the fix's hunk); next: data, tools, demo-series, 12 rounds REL,FIX
2026-12-23 20:07 UTC: Claimed 20:07; next: build the FIX tree as 2f051f131 + log.patch + the fix's hunk only, rerun REL vs FIX LTE X 12 rounds per lab/next-run/README.md
2026-12-23 20:07 UTC: claimed. Next: the brief.

## Result

B1 and m1 closed on `claude/opening-run-sent-twice` `a67b04bda` (PR 774 updated, draft, into `claude/release-v0`).
B1: the FIX tree is now the trial's `2f051f131` + `log.patch` + the fix's 7-line hunk alone (README); the page corrected in place, the 12-23 rows kept and labelled as the release's downloader against the trial's; rerun pre-registered at `5738c1182` before its first counted visit.
Measured, REL against FIX interleaved, LTE stand-in, cell X, 12 rounds, none void: frame written twice 0 of 12 visits (REL 10 of 12, frame 14); bytes 1.002× sent for each byte needed (REL 1.050×); refill end FIX − REL −143 ms [−220, −100] against +40 ms. First outcome: the fix proposed as it stands.
Fixtures and limits: `dbts_b1-q8-g8`, a relay stand-in for LTE, headless Chromium, a 4-core cloud container (servers' CPU at most 0.1 s a visit); times only between the arms; nothing on a phone or real cellular link; the release's own downloader shown by unit tests only.
m1: two tests (a run's first frame landing last; a frame no longer owed), each killing its mutant (`i > from`; `owed &&` dropped).
`docs/client/design.md` Decided row, `docs/ARCHITECTURE.md` wrap (m2), line doc updated. Gate on the scratch merge onto `claude/release-v0` stops at its prerequisites (no wasm-pack here); by hand there every client test, the comment budget and the line-doc size pass (`docs/queue/OPENING-RUN-SENT-TWICE-FIX-2/gate.log`).
For the owner: the first check compared the fixed downloader of the release against the older trial's downloader, so its win could have come from other changes. Rerun with only the fix changed, the result holds: nothing is sent twice, about 5 % fewer bytes, and the fill ends sooner. Next: its review.
