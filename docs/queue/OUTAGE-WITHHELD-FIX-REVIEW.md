state: done
started: 2026-12-06 17:10 UTC
heartbeat: 2026-12-06 17:24 UTC
by: Be983D6Y
outputs: findings here; raw in docs/queue/OUTAGE-WITHHELD-FIX-REVIEW/ (rows of 3 O-60 runs, read.txt, printed.txt, mutants.txt); nothing merged
## Resume
Done 2026-12-06 17:24 UTC. Nothing to resume. Reviewed claude/outage-withheld at e9bf6edbe; no blocker. Nothing merged (the brief names no merge).
## Result
**No blocker.** Shape A stands; three minor findings, none owed before RELEASE-V0-GATHER takes the branch.
1. **The shape against B** (read from the code before the evidence page): A is the smaller and the right one. B's trigger (`resumed`)
   is never posted after `resume()` gives up, and `withheld` is never cleared, so B needs a dial while the reader is still and an
   un-withhold: A with more state. A also matches the exact ask's rule (Amendment 13). The fix's removal list is accurate.
2. **The test** fails on the parent (seen: loss 1, one want a frame); my mutant R1 (the timer never cleared) is killed. **m1**: my
   R2 (the *current* slice withheld when lost) survives: no test loses the slice under the reader, the case a reader sees. Not a
   blocker (the fix has no branch on the current slice), but a one-line case belongs in the first test.
3. **Cell O 60 s rerun** on the kit's rig, rebuilt here (g1024 FRAMES=50 packed to 82 006 814 B, the fix row's size), *measured*,
   fix / parent / fix alternated, one run each: fix back 5.9 s and 5.4 s after the link returned, 0 withheld, fill completed both;
   parent 40 withheld, fill not completed, 1 600 refusals at 32.5 s. Waves on the fix 28.3, 33.5, 38.9, 44.5, 50.5, 57.6 s (the row's
   28.3 … 58.7): reproduced. One dial a run closed by the client's 5 s `dialMs` while throttled, as the row's theory says.
4. **The throttle**: the row's quotes checked verbatim at chromium/src `main` today (`web_transport_throttle_context.cc`, the 60000
   cap, `RandDouble() + 0.5`, `Minutes(5)`, the unpenalised cancel; `features.cc` fine-grained off). During an outage the browser
   bounds the dials (13 in 300 s, measured by the row). **m2** (*derived*, not measured): a success removes only its own pending
   entry (`OnHandshakeEstablished` queues 10 ms), so every failed dial still counts for 5 min after the link is back: after O-300
   about 13-15 pending, so a handover within ~5 min of a long outage's end waits 20-90 s for its re-dial (parent: no recovery at
   all). A cell for SURVIVAL-DEVICE-RUN: O-300, then H1 60 s after the link returns.
5. **m3** (nit, pre-existing): the lost branch emits `failed` with the raw index (`#n + i` for a level's whole frame); the
   withhold branch emits `i % #n`.
Comment budget ok; controller 72/72, downloader tests ok on e9bf6edbe.

**Fixtures and limits**: one 4-core cloud container, Chrome for Testing 158.0.8127.88 headless, loopback relay 8 Mbit/s 10 ms, drop
mode (dials end at 4 s); synthetic g1024, 50 frames, opened exact (no AV1 view); `survival.py` from `claude/device-round-mobile`
`6e3df3bbb`; one O-60 run a variant-slot, three runs. Not a phone, a real link, dbts_b1, O-10, O-300 or H1 (the row ran those).

**For the owner, in plain words.** The fix makes the viewer keep asking for slices lost in a network outage instead of giving up
on them after one try. I checked it without reading the author's reasoning first and reached the same design: it is the simpler of
the two options and removes more code than it adds. I reran the one-minute outage myself, alternating old and new code: the old
code left 40 of 50 slices blank for good, the new code left none and finished loading about 5 to 6 seconds after the network came
back, matching the author's numbers. Chrome itself limits how often a page can retry a dead connection, so the retries cannot flood
anything. One thing to know, worked out from Chrome's code but not measured: Chrome remembers failed attempts for five minutes, so
right after a long outage a second, unrelated network change could take up to a minute and a half to recover from. One test case
is missing (the slice you are looking at being lost); worth adding, not urgent.
