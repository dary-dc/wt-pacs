state: done
started: 2026-12-25 05:09 UTC
heartbeat: 2026-12-25 05:09 UTC
by: 89MTvetP
outputs: none: verdict against the list, nothing built

## Resume

2026-12-25 05:09 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25, not fine: the trial's reviewed verdict is against the list, so by the brief nothing was built (no branch, no PR).
What it says (LIST-UNHELD-TRIAL `ce02abf54`, PR 856; its review done, verdict stands; corrected in place by LIST-UNHELD-TRIAL-FIX `a209e6339`): the list unheld is refuted in 6 of 8 cells, none on bytes once the page's re-asking is set aside; it rests on RETURN's messages (more up than today's on both links) and r150's jump (3.56 s against 1.88 s for today's messages at the smaller depth, the started frames' bytes in front of the wanted one). Today's messages stay.
Scope (measured there, not here): one 4-core cloud container, headless Chromium, the relay at 20 Mbit/s with a 170-packet queue, links r40 and r150, 2.15 MB frames; groups of 8 and small frames not run; no time is a phone's.
Smallest change to today's messages it supports: the depth of asks set by the link (arm A*, measured there: a jump 0.90 against 1.73 s at r40, 1.88 against 3.54 s at r150), with a floor so a short link does not lose its slowest step (A*'s depth of 1 at r40: 1.45–1.51 against 0.85–0.99 s). ~~That change is already ASK-DEPTH-BY-LINK (PR 839), whose FIX-2 (the NaN depth on a zero trip) is due; nothing new is appended.~~ *Corrected 2026-12-25 (WANTED-LIST-IN-PRODUCT-REVIEW B1, by ASK-DEPTH-BELOW-FOUR):* PR 839 alone clamps the depth to [4, 16], so it is 4 on these frames; ~~the change is PR 839 with the floor 2 once the link is timed, ASK-DEPTH-BELOW-FOUR (PR 874; measured there: the jump behind a scroll 0.62 of 4's at r40, 0.86 at r150).~~ *Corrected again 2026-12-25 (ASK-DEPTH-BELOW-FOUR-FIX):* twelve r150 rounds do not settle that floor (the jump 0.861, interval 0.742–0.936 against the bar 0.90; the scroll's sum 1.079, 1.075–1.102 against 1.10), so it stays 4 and PR 874 is closed: the trial's halved jump is not carried into the product.
Not waited for: LIST-UNHELD-TRIAL-FIX-REVIEW is started, not done; the fix's derivation keeps the verdict, so this row's reading is final unless that review reverses it.
No line doc changed: the row has no output branch. No gate run (no code). CI did not run.
For the owner: the final check on your list came back against it. Raced fairly against today's messages, the list lost where it matters: after a jump on the slower link the image you want waits behind the images the server had already begun, and it sends more messages up. So the list is not merged and today's messages stay. The one change the same trial does support is asking for fewer images at a time on large images, which halved the wait after a jump in the trial; *corrected 2026-12-25:* the pull request that sets the depth by the link still asked 4 at a time on large images, so that change was its own pull request (874); *corrected again 2026-12-25:* a longer run could not show its gain on the slow link reliably and its scroll took about 8 % longer, so it was closed and the depth stays at 4 on large images. Against that depth by the link, not today's 4, is where the list's jump lost.
