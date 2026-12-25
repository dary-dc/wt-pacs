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
Smallest change to today's messages it supports: the depth of asks set by the link (arm A*, measured there: a jump 0.90 against 1.73 s at r40, 1.88 against 3.54 s at r150), with a floor so a short link does not lose its slowest step (A*'s depth of 1 at r40: 1.45–1.51 against 0.85–0.99 s). That change is already ASK-DEPTH-BY-LINK (PR 839), whose FIX-2 (the NaN depth on a zero trip) is due; nothing new is appended.
Not waited for: LIST-UNHELD-TRIAL-FIX-REVIEW is started, not done; the fix's derivation keeps the verdict, so this row's reading is final unless that review reverses it.
No line doc changed: the row has no output branch. No gate run (no code). CI did not run.
For the owner: the final check on your list came back against it. Raced fairly against today's messages, the list lost where it matters: after a jump on the slower link the image you want waits behind the images the server had already begun, and it sends more messages up. So the list is not merged and today's messages stay. The one change the same trial does support is asking for fewer images at a time on a slow link, which halved the wait after a jump; that is already being finished as its own pull request.
