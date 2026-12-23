# Mutants on the gathered commit 152e09a36 (local, node 22, Chromium 1243 headless; behaviour, no time)

downloader.test.mjs (the suite's fakes), client/transport/downloader.js:
- tip: passes
- networkMoved cleared after resume's connect returns: 2 failed
- the clear in adopt instead of resume: 4 failed
- never cleared: 6 failed
- the release's downloader.js (f893d7743): 6 failed

crafted.mjs (headless Chromium, TS bundle built), client/viewer/head.js:
- tip: passes
- dialling ignores WebTransport: exit 1
- the client choice ignores WebTransport: exit 1
- the choice inverted: exit 1
- WebTransport always taken as present: exit 1
