state: done
started: 2026-12-08 18:08 UTC
heartbeat: 2026-12-08 18:30 UTC
by: rjZckRyA
outputs: claude/v0-test-gaps-client-2 at a12cca33a, from claude/release-v0 4c45b8e42 (tests only, a comment-budget fix of the test it touched, docs/lines/release.md); no PR, not merged (RELEASE-V0-GATHER-3 takes it once reviewed); rows in docs/queue/V0-TEST-GAPS-CLIENT-2/
## Resume
Done. Next: V0-TEST-GAPS-CLIENT-2-REVIEW. To replay: a checkout of the branch, then from its root
NODE_PATH=$(npm root -g) python3 <ledger>/docs/queue/V0-TEST-MUTATION-CLIENT/run.py <ledger>/docs/queue/V0-TEST-GAPS-CLIENT-2/spec.json OUT.jsonl
(J1 is expected to survive; J2 to J5 to be killed). J1's cells: copy av1-frame.js to av1-frame-mut.js with the mutant applied, then node j1.mjs <repo root>.

## Result

Each surviving mutant J1 to J5 of docs/queue/V0-TEST-MUTATION-CLIENT.md, re-run first on claude/release-v0 4c45b8e42: all five survived there
(mutants.jsonl, the first five rows; every test passes unmutated). *Measured*, each mutant applied as one literal replacement and its test run:

| mutant | test, on the branch | before | after |
| --- | --- | --- | --- |
| J2 (F8) `button.onclick = toggle` deleted | client/viewer/fullscreen.test.mjs: the button's own press enters full screen | survived | killed |
| J3 (SP4) `dialled?.downloader?.terminate()` deleted | lab/page-open/stale-port.mjs: no downloader worker left 1 s after the refusal (Playwright's worker events) | survived | killed |
| J4 (C8) the slice under the hand not first | client/view/controller.test.mjs: keep-ahead, groups of 4, slices 1 and 2 exact, back on 2 from 12: 2 is asked before 1 | survived | killed |
| J5 (VW3) `refuseUnstartable(config)` deleted in `View.dial` | client/view/view.test.mjs: an unknown codec and a group with no frame count refused by name, no worker made | survived | killed |
| J1 (AV5) `!f.signed` dropped from the native-copy guard | none: equivalent on every payload the header allows | survived | survived |

**J1, corrected.** The trace said the copy would write wrong pixels. *Measured* (j1.mjs, j1-rows.txt): signed, offset 0, unsplit, bits 1 to 12 at
their depth (8, 10, 12), every value 0 to 2^depth − 1: 48 cells, the pixels identical in all 48. The two paths differ only in the reported range,
and only for decoded values above 2^bits − 1, which a payload of `bits` cannot hold (a decoder bug or a corrupt stream). *Derived*: a wrap needs a
value of 32 768 or more in a 16-bit heap, and an unsplit top is at most 12 bits. So no in-contract test can kill it; none was added.

**Found, not fixed** (tests only): a dialling link to the served port with nothing listening fails its connect and leaves its downloader worker
running (stale-port.mjs's second case, *measured*: 1 still running 1 s after the error). viewer.js's connect failure path (the `catch` after
`view.connect`) does not terminate `dialled.downloader`. Minor: the page has already failed; the worker holds memory and no session.

Gate: `scripts/gate.sh --quick` green on the branch (60 steps, 586 s; 22 skips as the gate lists them: no decoders' rebuild, no docker, no nginx, no
fetched stacks, no cargo-audit). Fixtures and limits: unit tests with their own fakes; one headless Chromium (Playwright's) for stale-port with no
series server; one cloud VM; no phone, no other browser.

**For the owner, in plain words.** The earlier mutation run broke the release's new client code on purpose and found five small breaks that no test
noticed. Four now have a test that catches them: the full-screen button actually being wired, the background downloader being stopped when a stale
link is refused, the slice you are looking at being fetched lossless before its neighbours, and a link that cannot work being refused before it
starts anything. The fifth turned out to be harmless. The earlier note said it could show wrong pixels on signed images. I ran every case the file
format allows and the pixels were always the same, so no test can catch it and none was added. One new small leak came up on the way: when a link's
connection fails outright, its downloader is left idle in the background. Nothing you see changes. You have no decision to make.
