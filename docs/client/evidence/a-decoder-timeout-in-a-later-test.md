# A decoder's timeout read by a later test: product or test?

## Decision

The downloader's tests went red once in CI (run 51802703472, `d6cd8154b`) on the test of both carriers down, whose first
`failed` message read `decoder 1 answered nothing in 10000 ms (lost 2 times)` instead of the handshake's error; the same
code was green before (run 51800546157). It decides whether a reader whose two carriers are down can be told a decoder
failed instead of the server being unreachable (a product defect, fixed in `client/transport/downloader.js`), or only the
test can see it (fixed in `client/transport/downloader.test.mjs`).

## Protocol (pre-registered 2026-12-25, by the worker that runs it)

* **Reading (done before any counted run, one cloud container, Node 22.24):** each world of the test file imports its own
  copy of `downloader.js`, but every copy posts through the one `globalThis.postMessage` into the one `posted` array, and
  a copy's timers outlive its test. A temporary log in `arm`'s timer (not committed) printed every decoder deadline that
  fired: `hang` (0.8 s) and `frozen-silent` (1.7 s) inside their own tests, as they mean to; `need` (three decoders)
  and `crash` (decoder 1 holding frames 0 and 1) at 10.7 s of a 13 s run, inside whatever test was running then.
  `crash`'s frames had been lost once with the crashed decoder, so its second loss posts exactly the message CI read.
* **Predictions.** Test, not product: on the code before the fix, red runs only when a test reading the first `failed`
  is running ~10 s into the run, each red run's reason naming a 10000 ms decoder deadline. After the fix (the two worlds
  ended by answering what they owe, and the test failing by name on any `failed` naming the default deadline), 200 runs
  green. *Refuted by:* a red run whose reason is not a leaked deadline; or a red run after the fix.
* **Runs.** `.github/workflows/both-down-flake.yml`: ten standard Linux runners (`ubuntu-24.04`, Node 22.22.0), 20
  sequential runs each, at the commit before the fix and at the fix. Rows: one per run (commit, runner, run, green or
  red, ms) and every `FAIL` line.
* **Mutation.** The fix's guard is checked by putting one leak back (`aCrashIsRecovered` not ending its world): red.

## Results (2026-12-25)

Fixture: `downloader.test.mjs` alone under Node 22.22.0, ten GitHub `ubuntu-24.04` runners, 20 runs each in sequence
(a run's mean 11.5 s); stand-in transports and decoders, no browser, no network. Behaviour only: no time here is a reader's.
Protocol pushed at `e03481e15`, before both runs.

| commit | what | runs | red | the red runs' FAIL |
| --- | --- | --- | --- | --- |
| `df5a8fa23` | before the fix | 200 (run 51809837699) | 2, both on one runner (runs 3 and 10, 11.8 s each) | `both down: quic,tcp,quic,tcp,quic,tcp, "decoder 1 answered nothing in 10000 ms (lost 2 times)", 0 remembered` |
| `d2fb27ab1` | the fix | 200 (run 51810093433) | 0 | — |

*Measured:* the red runs read exactly CI's message, and only the test of both carriers down; the other test named in the
question (six re-dials) did not go red in these 400 runs. *Derived:* 2 in 200 against 0 in 200 does not by itself
separate the two (it is the mechanism that does); the guard makes the leak deterministic: with `aCrashIsRecovered` not
ending its world (mutant), every run is red with `a world left a decoder owing a frame: decoder 1 answered nothing in
10000 ms (lost 2 times)`, twice (frames 0 and 1). The `startOnNeed` leak posts nothing (its frames are asked again, not
failed), so the guard cannot see it; ending its world removes its three timers (the temporary log shows none fire).

## Verdict

The test, not the product. A reader's page never sees it: each world here is a module copy whose timers live on in one
process, where the browser runs one downloader per worker and ends its decoders with it. The handshake error stands as
the reason when both carriers are down. Fixed in the test by ending the two worlds that left a decoder owing a frame,
and by failing by name on any `failed` that names the default 10 s decode deadline, which no test waits out on purpose.
Scope: this test file under Node; raw rows: the two runs' artifacts, copied to the work ledger at `ada0c704a` (`runs-*.tsv`, `fails-*.tsv`).
