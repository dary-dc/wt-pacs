# PAGE-FAILURES-SHOWN-FIX-2, raw rows (2026-12-25)

`downloader-loaded.tsv`, made by `runs.sh` in the repository's root: `head` is `client/transport/downloader.test.mjs` at
5ecead08a (answerAll in six worlds), `reverted` the same file at 93d1a4300 (before it), the product the same for both.
`spread`: 8 bash busy loops on the 4 cores; `pinned`: the test and the 8 loops all on core 0 (`taskset -c 0`), about a
ninth of a core for the test. One Linux container, 4 cores, node 22.24.0.

The held run (not in the tsv, by hand, not committed): `downloader.js`'s deadline reason given the world's import tag and
its records, and the test held 11 s before `process.exit`, unloaded: before the fix 19 leaked deadlines from six worlds
(group-crash, group-late-ack, cache-lost, cache-lost-group, cache-lost-mid, cache-keep-group-fails), after it none.
