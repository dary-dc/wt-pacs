state: done
started: 2026-12-22 18:28 UTC
heartbeat: 2026-12-22 18:32 UTC
by: uorArHNc
outputs: findings docs/queue/DAV1D-ON-NEED-REVIEW/findings.md on claude/work-ledger; reviewed claude/dav1d-on-need 9bc229895, PR 649, not merged

## Plan

Blind review (§Reviews) of DAV1D-ON-NEED: `claude/dav1d-on-need` 9bc229895, PR 649, against its brief and plan (form (c), about 13 lines over
`av1.js`, `head.js`, `viewer.js`; rule (3) re-read on an A/A pair; both routes; first picture and bytes).
1. Measurement: protocol commit c4d370904 precedes the first counted row (git order, row timestamps vs commit time); rows are what the page
   says (arms, seeds, rounds, 162 loads, none missed); recompute every quoted number from the rows with my own script, not summary.py;
   claims inside the fixtures; any arm below its best (the a arm's build, network shaping same for all).
2. Code: read the diff; rerun the client tests; redo the mutants (probe skipped, fetch on accept, depth >10 not forcing dav1d); nothing
   outside the brief (list.js, README); look for a simpler form.
3. Findings to `docs/queue/DAV1D-ON-NEED-REVIEW/findings.md`; blockers append a fix row and its review; else "ready to merge: branch, commit"
   (not merged: the row says so).

## Resume

2026-12-22 18:30 UTC: 18:45 protocol pushed 16:41:27 before first row (push activity); every quoted number recomputed from rows (my own script) and matches; code read; finding in draft: list.js warmup of dav1d dropped for every AV1 series, unmeasured. Next: worktree /tmp/rv of claude/dav1d-on-need, client tests, mutants, findings.md
2026-12-22 18:28 UTC: claimed. Next: the brief.

## Result

Blind review of DAV1D-ON-NEED (`claude/dav1d-on-need` `9bc229895`, PR 649): one blocker, not ready to merge; nothing merged, nothing pushed to the branch.
Measurement holds: protocol `c4d370904` pushed 16:41:27 before the first counted load; 162 rows as the page says, none missed; every quoted number recomputed from the rows by this review's own script (`docs/queue/DAV1D-ON-NEED-REVIEW/recompute.py`): accepted −263/−253 ms (T 33), refused −67/−195 ms (T 63), all frames on dav1d refused, rule 3's sets identical; (c) asks no dav1d file accepted.
Code: tests pass; four mutants redone fail; one equivalent mutant (m1).
B1: `list.js` drops dav1d from the series list's warm-up for every AV1 series, so a refusing reader (Firefox, iPhone by the page's theory) and every exact AV1 series over 10 bits fetch dav1d cold after the click, where before it was cached (theory; the run opened views directly, outside its fixtures); README and `list-preload.md` left untrue. Fix: the list keeps dav1d's three files. m1: `viewer.js`'s `<= 10` guard changes nothing. m2: an 8-bit `--grey8 420` series is hinted `g8`, not `g8f`.
Appended: DAV1D-ON-NEED-FIX and DAV1D-ON-NEED-FIX-REVIEW. Findings: `docs/queue/DAV1D-ON-NEED-REVIEW/findings.md`.
Fixtures and limits: the row's (two DBT volumes, one cloud container, headless Chromium, one 20 Mbit/s 60 ms link, cold); this review ran no load. Gate here stops at prerequisites (no WASM client build); runnable steps pass by hand; `check_links.py`'s 3 unresolved links are the parent's.
Line doc `docs/lines/client.md` is on the reviewed branch: the fix row updates it.
For the owner: the change does what it claims on the view itself — a browser that can decode AV1 no longer downloads the 0.6 MB software decoder and shows its first picture about a quarter second sooner. But it also stopped the series list from fetching that decoder in the background, so the readers who do need it (a browser that refuses, or a deep exact series) would now download it after clicking instead of finding it ready. The fix is one line putting it back in the list; it is queued with its review.
