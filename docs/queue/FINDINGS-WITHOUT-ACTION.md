state: done
started: 2026-12-22 15:26 UTC
heartbeat: 2026-12-22 15:36 UTC
by: FoBhF7Ja
outputs: claude/work-ledger 9c6628261: docs/queue/FINDINGS-WITHOUT-ACTION/page.md; six fix rows appended

## Resume

2026-12-22 15:27 UTC: claimed; sweeping docs at release-v0, studies, queue Results in five read-only shards; next: page.md at docs/queue/FINDINGS-WITHOUT-ACTION/page.md, fix rows into queue-measure-2026-12-22.md
2026-12-22 15:26 UTC: claimed. Next: the brief.

## Result

Read, not run: `docs/` at `claude/release-v0` 822bfd511, studies at `claude/release-gather-studies` 55da266aa, queue Results 2026-11/12 at bfd8d9a2c; every kept finding checked in the code at 822bfd511. Page: `docs/queue/FINDINGS-WITHOUT-ACTION/page.md` (9c6628261).
Owner's example (quinn's pacer leaves BBR window-limited): decided against already (`transport-conclusions.md:3036`, "a pacer patch alone") and inside SENT-BYTES's plan; its spurious-loss evidence passed to SENT-BYTES.
Six fix rows with reviews appended to this file, needing FINDINGS-WITHOUT-ACTION-REVIEW done, ranked by reader gain:
1 STALL-FROM-OLDEST-ASK: a dead path found at 6.45 s not 3 s at a reading pace (measured, loopback), and the stall's doubling never reset.
2 EXACT-PAUSES-FILL: Lossless during the download waits 1.3-1.7 s (measured, relay); the owner's pause never built in the product.
3 REPLACED-DECODER-GROUP: a decoder lost mid-group withholds the rest of its group (measured, one phone, 29 of 50).
4 DAV1D-ON-NEED: dav1d fetched on every AV1 page; form (c) -128 ms first picture, 243 kB gz (measured, one cloud host).
5 DECODER-REPIN: emscripten 6.0.x decodes projections x0.85-0.93 (measured, one cloud host, six cells not conclusive).
6 LIST-CONNECT-WORKER: a failed connect from the list leaves its worker running (derived).
Sixteen more, one line each with what decides them (page §The rest). No line doc changed: the output is this ledger page.
Fixtures and limits: those of each source, named on the page; nothing timed here; queue Results before 2026-11 not read; "no row" is a grep of every queue file.
Owner decisions: the 100 ms initial RTT default (draft #41) and PGO in the image each wait only on your yes; resume-by-offset and the close-code capsule wait on your word to design.
