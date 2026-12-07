state: done
started: 2026-12-07 04:10 UTC
heartbeat: 2026-12-07 04:11 UTC
by: wuBcRKJa
outputs: this file (findings). Read: claude/window-size-trade 68c2817a4 (git diff fce672693..68c2817a4: window-size.md, design.md, lines/client.md, nothing else), the code at ab2cc0fb0 (client/view/controller.js, client/view/store.js, client/decode/frame-buffer.js, docs/client/design.md, docs/client/evidence/navigation-memory.md §7.1), docs/queue/ROUND2-MEMORY-READ.md item 3, claude/window-v1 docs/design/window.md. No merge, no PR, nothing pushed to the row's branch.
## Resume
Done 2026-12-07 04:11 UTC. Nothing to resume. No blocker open: PHONE-ROUND-PREP's need on this re-review is met.
## Findings

**B1 closed.** Re-derived at ab2cc0fb0: at G 1, `wantFrom` orders c, c+1, c-1, ... so W 15 wants 7 behind and 7 ahead, W 8 wants 3
behind and 4 ahead; the store's `#farthest` ranks a frame outside the want first, then by 2|k - near| + (k < near), so a frame
behind goes before one ahead at the same distance, and a forward step leaves c-4 held until c+4 arrives: "3 or 4" holds. At G 8
`nearestGroups` keeps max(2, floor(w/8)) = 2 groups for both W 8 and W 15 and the store's budget is max(w, 16) = 16 for both: one
store, as stated. The three places B1 named (§5, design.md §Open's line, *In plain words*) and §3 now say the cell could not tell
W 8 from W 15, by construction; the d 4-7 cost is labelled *derived* (~25 ms paint against ~300 ms here, ~0.15 s at 134 ms). Each
old sentence kept as *Was*.

**B2 closed.** §1.5's quote of ROUND2-MEMORY-READ item 3 is verbatim (one pointer elided as [...]); frame-buffer.js's doc line and
design.md line 259 ("*2026-12-03*: on `claude/memory-churn` transferred frames are the default ...") are verbatim at ab2cc0fb0;
navigation-memory.md §7.1's numbers match the table (transfer arm 884-901 decodes, peak 848-1 002 MiB PSS; shared 90 s peak
5 036-9 141 MiB; W 15 of `dbts_b1`, 3 rounds, headless Chromium). "Never a kill" is scoped *theory, not measured for a sliding
window* in §1.6, §5 and the plain words. §4's sliding arm (S-transfer G 1 W 30, 0 -> 49 -> 0 at 10 a second, 10 passes; S-shared
the positive control; prediction and refutation stated) is committed in 68c2817a4; the branch holds no phone row for this cell
(`lab/window-size/rows/` has only the cloud rows of 12-07): pre-registered before any phone row. Checked: W 30 x 17.04 MB = 511 MB;
a one-way pass releases and decodes again 50 - 30 = 20 frames; W 30 is also the rule's 512 MiB budget for 4 and 6 GB phones, so the
arm tests that budget sliding. That 1 GiB sliding needs a larger fixture is stated as owed.

**N1 closed.** `claude/window-v1` `docs/design/window.md` §The experiences, today and proposed (line 136-137) reads "a phone that
decodes ~22 view slices a second over three decoders and 134 ms for one (measured, one phone)".

**N2 closed.** The group clause is dropped from the rule and named a second change; at ab2cc0fb0 `nearestGroups` with toward = +1
ranks the group ahead g nearer, so after a forward walk it keeps the reader's group and the one ahead: as stated.

**Nothing else changed**: the diff touches only window-size.md, design.md's one line and lines/client.md; docs only, no code, gate not
owed; no test added, so nothing to mutate.

**n1 (nit, not blocking):** §1.5 quotes item 3's "a collection nothing triggers"; `navigation-memory.md` §7.1, which the same bullet
cites, measured that a collection does fire, late (about 31 s into a shared load). A clause there would keep the quote from reading
as current fact. Left to the next edit of the page.

## Result
WINDOW-SIZE-TRADE-FIX-REVIEW done 2026-12-07 04:11 UTC: no blocker; B1, B2, N1, N2 closed, each checked at its source (the code at ab2cc0fb0 re-derived,
ROUND2-MEMORY-READ and frame-buffer.js and design.md quoted verbatim, navigation-memory.md §7.1's numbers matched, window.md's pointer
found); the sliding phone arm committed before any phone row; nothing else changed. One nit: a quoted "nothing triggers" that §7.1
since qualified. Fixtures and limits: the row's (one 4-vCPU cloud host, software decode, `dbts_b1` 50 slices); the cited memory rows
are headless Chromium on a cloud host, not a phone; this review ran nothing.
For the owner: the corrected page now says what it can and cannot show. The test could not tell today's memory from half of it,
because it stepped back farther than either reaches; by arithmetic, half would make short steps back wait about a decode. Whether a
1 GB window is safe from the phone killing the tab is a prediction resting on the product's switch to ordinary buffers, which stayed
under about 1 GB on the cloud machine; the phone round now carries a sliding test, with the old buffers as a control, written down
before it runs. No decision for you.
