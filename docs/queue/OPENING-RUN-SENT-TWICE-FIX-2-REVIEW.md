state: done
started: 2026-12-23 20:24 UTC
heartbeat: 2026-12-23 20:28 UTC
by: mKRg25us
outputs: docs/queue/OPENING-RUN-SENT-TWICE-FIX-2-REVIEW/findings.md at 9b5a61f98; reviewed claude/opening-run-sent-twice a67b04bda, PR 774 ready to merge

## Plan

Decides: whether `claude/opening-run-sent-twice` at `a67b04bda` (PR 774) is ready to merge into `claude/release-v0`.
1. Diff the branch against its base: only the downloader's trigger, its tests, the page, `lab/next-run/`, the design and
   line docs change.
2. FIX tree: rebuild it as the README says; its `downloader.js` against the trial's `2f051f131` equals the fix's hunk
   (plus `log.patch` as REL has it); REL's tree the same less the hunk.
3. Pre-registration: the correction's commit before the first counted rerun row's time.
4. Rows recomputed independently from the rerun's jsonl: frames written twice, bytes per byte needed, refill end, paired
   difference with a bootstrap.
5. Mutants: M1-M5 against the branch's tests, M2 and M4 now killed by the new tests.
6. Scratch merge onto `claude/release-v0`: client tests, comment budget, line-doc size. Ends "ready to merge" or fix rows.

## Resume

2026-12-23 20:24 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: `claude/opening-run-sent-twice`, `a67b04bda` (PR 774, draft, into `claude/release-v0`).
B1 closed: the FIX tree built as the README says differs from REL's trial tree (`2f051f131`) in `downloader.js` by the fix's hunk alone.
Pre-registered: `5738c1182` pushed 20:09:52Z, before the first counted visit (20:16:30Z).
Rows recomputed independently (24 visits, none void): frame written twice REL 10 of 12, FIX 0 of 12; 1.050× against 1.002× sent for each byte needed; refill end FIX − REL −143 ms [−219.5, −100.5], every round negative.
Mutants M1-M5 all killed; M2 and M4, which survived the last review, now killed by the two new tests.
Scratch merge onto `claude/release-v0`: clean, 29 client test files pass, comment budget and line-doc size hold; the whole gate not run here (no WASM build) nor by CI on this commit.
Minors m1-m3 (a CPU bound quoted from the first rows, the client line doc 6 B under its limit, the gate unrun): `docs/queue/OPENING-RUN-SENT-TWICE-FIX-2-REVIEW/findings.md`.
Fixtures and limits: `dbts_b1-q8-g8`, the LTE stand-in, cell X, headless Chromium, one cloud container; times only between the arms; nothing on a phone.
For the owner: with only the fix changed, the downloader no longer sends a frame twice, sends about 5 % fewer bytes and finishes the fill sooner on the test link. The change is small and every part of it is tested. It can be merged into the release.
