state: done
started: 2026-12-03 13:06 UTC
heartbeat: 2026-12-03 13:11 UTC
by: 66qsWDe5
outputs: claude/window-v1 07b1e4011 (ask-model.md §13.7 O1 (e), §13.6 idea 11, §13.14 M1/M2 in place, §13.15), bf97d8e55 (docs/lines/client.md); docs only, no PR (the brief's output is the branch)
## Result
Theory only: nothing built or run, no fixture opened; code read at claude/eval-release c5b811b9b; S1 and S8 fetched again (IHE RAD TF-2 Rev 23.0, sha256 23b6e028..., the same). Fixtures named are the numbers already measured: dbts_b1 (50 slices, view 23.2 MB), one phone (~21 view slices a second from the cache, D; decode 133-135 ms, M), no breast clip stored without loss.
1. Speed, not input, would tell the two apart: by input alone the phone (slider only) has no scroll. V's candidates: the device's paint rate (that is (a), what S1's note forbids: refused); the display's refresh (60 Hz, A: on the phone changes almost nothing); the fastest measured paces, 25-30 a second at detection (S4) and DBT cine at 25 fps (S-T), which are paces readers read at. No source read gives a speed past which a slice is unseen: any V is A.
2. S1 (DBT) allows no acceleration; the basic review profile leaves mammography to its own. (e) on a DBT view departs from S1. For a clip, (e) is S8's "detection of the rate of mouse movement" and meets S8 whole (the skip read from the contrast, D).
3. Past V: the reader's frame at rank 1, path not asked, passed frames leave the decode queue, label names the painted frame plus a "passing" mark (T). On slowing: (d) again, no hole ahead; the fast leg's slices stay unshown; ~5 slices pass in the slowdown at a 0.15 s window x 30 (T, A).
4. Cost: a clock, V, its window, a mode, a label mark, tests. (d)'s far-end cost 50 / 21 = 2.4 s on the phone (D); a jump (End, a slider tap) ~0.3 s (D).
5. Recommended: no (e). DBT: (d) for wheel and keys; the thumb as today (one slice an event a scroll, faster a jump). Clips: S8's modifier-key form if wanted, not in this release. Other side stated. Idea 11 kept refused. Owner's choice (O1).
Gate not run: docs only, nothing merged.

In plain words, for the owner: past some speed, should the viewer stop showing every slice? The standard for DBT says no in plain words: if the screen cannot keep up, show every slice rather than scroll faster. The only measured fast speeds, 25 to 30 a second, are speeds at which radiologists found things, and no source says there is a speed past which a slice is invisible, so any line would be a guess. The reader who wants the other end of the stack already has a jump: about 0.3 s on the phone against 2.4 s of scrolling. Your point does bite on the phone's slider, and there today's viewer already treats a fast drag as a jump; the recommendation is to keep that, and to give ultrasound clips a modifier-key fast scroll later if wanted.
## Resume
Done. WINDOW-V1-FAST-REVIEW is next (blind, by a session that wrote none of §13).
