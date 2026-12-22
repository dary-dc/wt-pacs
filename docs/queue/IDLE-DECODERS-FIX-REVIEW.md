state: done
started: 2026-12-22 17:50 UTC
heartbeat: 2026-12-22 17:55 UTC
by: HMDFDEr5
outputs: findings docs/queue/IDLE-DECODERS-FIX-REVIEW/findings.md (claude/work-ledger e81b9b6fc); PR 646 not merged; IDLE-DECODERS-FIX-2(-REVIEW) appended

## Plan

Decided: whether PR 646 (`claude/idle-decoders`, cf833b696) is ready to merge or needs fix rows. By §Reviews, blind:
(1) the page `docs/client/evidence/idle-decoders.md` pushed before the first counted row (git history of page vs rows);
(2) the 24 rows against the page's protocol (arms, order, seed, T, fixtures); (3) the numbers recomputed from the rows
independently of `summary.py`; (4) the verdict and plain prose inside the fixtures; (5) each arm at its best (today's
arm not handicapped by the harness, idle arm's T and restart path fair); (6) code: tests rerun, mutants redone, nothing
outside the brief changed, the simpler form looked for. Ends "ready to merge: branch, commit" or appends fix rows.

## Resume

2026-12-22 17:52 UTC: 18:05 UTC: measurement checked: page 116739af4 pushed 1 min before first row, harness unchanged after it, 24 rows recompute (seeded order matches), no misses. Next: code - tests rerun, mutants redone, a group continued after the pool ends (AV1 G 8), simpler form.
2026-12-22 17:50 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/idle-decoders` `cf833b696` (draft PR 646): **not ready to merge**; findings `docs/queue/IDLE-DECODERS-FIX-REVIEW/findings.md`.
Measurement holds: page `116739af4` pushed 1 min before the first row, harness unchanged after it; 24 rows in the seed's exact order, no miss; every number recomputed from the rows without `summary.py` (3/38.7 MB and 3/95.2 MB vs 0/0; `dbts_b1` jump +89.2 ms paired median, 5 of 6 slower, bar 128.3 ms); P3 reported refuted as registered.
B1 (blocker, measured with the unit suite's stand-ins, `group-probe.mjs`): under `idleDecoderMs`, a group's next frame on the wire longer than T fails ("frame 0 of its group did not decode") once the pool has ended; today it decodes. `idle()` misses `holdsAGroup`; adding it (tried, not pushed) fixes the probe, suite green; nothing changes at `groupLength` 1, so the page's rows stand.
m1: no test holds a frame dispatched during T (both guards removed together, the suite stays green). m2: `startPool`'s `startOnNeed` clause untested. n1 (derived): the noise bar is set by one round; 5 of 6 slower is sign-test p ≈ 0.11.
Mutants redone: the page's five killed, plus one; tests green at `cf833b696`. Gate not run here (the fix row runs it).
Fix rows appended: IDLE-DECODERS-FIX-2 and its review (queue-measure-2026-12-22). The client line doc on `claude/idle-decoders` is left to the fix row (not this review's branch).
Fixtures and limits: unit stand-ins only for B1 (no browser, no AV1 series run); the measurement's own as its page.
In plain words: the experiment was done properly and its numbers check out. But the setting has a bug the experiment could not see, because its test series has no frame groups: on the normal (AV1) views, if the network pauses for longer than the idle time in the middle of a group, the next frame is thrown away instead of shown. The fix is one condition and a test; until then the setting should not become the default.
