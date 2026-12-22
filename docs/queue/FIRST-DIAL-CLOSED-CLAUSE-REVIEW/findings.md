# FIRST-DIAL-CLOSED-CLAUSE-REVIEW: findings

Blind review of `claude/first-dial-closed-clause` at `2078a05de` (draft PR 686 into `claude/release-v0`), over
`b8436ca0f` (#681), against FIRST-DIAL-CLOSED-CLAUSE's brief and plan and §Reviews of `docs/queue-measure-2026-12-22.md`.
2026-12-22, a cloud container, headless Chromium, the dispatch rig's fake transport: **behaviour only, no time quoted**.

## What changed

`client/contract/dispatch-rig.ts` (the clause `aClosedClientTriesNoFurtherFirstDial`, `begin`'s `linked` option and
`linkedPort`, `begin` returning `worker` and `port`) and `docs/lines/transport.md`. No product file, nothing else.

## Claims rerun (measured)

| run | dispatch over TS | the clause |
| --- | --- | --- |
| tip `2078a05de` | 757/757 | passes |
| mutant A: `closed \|\|` dropped in `firstDial` | 756/757 | the only FAIL: "(3 dials)" |
| mutant B: `closed = true` dropped in the `close` handler | FAILs | FAIL "(2 dials)", beside "close during a re-dial: and that session is closed" |
| the clause alone, tip, 3 runs more (`only=`) | — | passes 3/3 |

Type-check (the gate's four `tsc` runs): clean. `comment_budget.sh`: ok. `check_links.py`: the same 4 unresolved on the tip
and on `b8436ca0f`, none from this branch. Not run here: the WASM client's rigs (`wasm-pack` absent in this container, so
`run_browser.sh` refuses every rig at its pkg check; the TS rig was run as that script runs it, by
`drive_page.cjs` on `page.html?rig=dispatch&client=ts`) and the gate whole. CI shows no run on `2078a05de` (none is
triggered by a branch outside `claude/release-*`).

## Read against the brief

* The departure from the brief holds, read in the code: a refused first dial (`refuseDials`) fails at once and
  `firstDial` tests `closed` only then, before its `sleep(redialMs)`, so a `close` landing after the refusal cannot reach
  that test; a hung dial (`hangDials: 1`, failing at `dialMs` 150) lets the `close` land first. Over the rig's own Worker
  port the client ends the worker on `closed`, so the linked port, as the view worker holds one, is what keeps the
  worker alive to count a later dial.
* The rig change is the smallest the clause needs: `linked` is off by default and every other clause still passes.
  `connect.catch` now terminates `worker`, as it did before for the unlinked case (`port` was the worker).
* Simpler form: none found. The clause posts `{ kind: "close" }` on the port rather than calling the client's `close()`,
  because the client does not exist until the first dial resolves; this is said by the clause's own setup.
* The line doc's trim (needed for its 12 288-byte step) drops queue-row names (§Names) and lists moved to their PR
  bodies; nothing in it contradicts the evidence pages. It will conflict with STALL-PAGE-HANG-FIX-2's trim of the same
  file, as the row's result says.

## Blockers

None.

## m1: a close during the wait between first dials still dials once more (measured; the product, not this PR)

The departure above points at it: `firstDial` checks `closed` only when a dial fails, not after its `sleep(redialMs)`.
A probe (scratch, not pushed; text below): first dial refused, `redialMs` 600, `close` posted 100 ms after the refusal,
dials counted 1000 ms later: **2 dials, 3 of 3 runs**. The second dial reaches the server; it is refused here, and in the
product, if it opens, `openSession`'s `closed` test closes it (one handshake for nothing). With
`if (closed) throw e;` after the sleep in `firstDial` (`client/transport/downloader.js:891`), the probe passes 2 of 2
runs and the clause still passes. What it costs a reader: nothing seen; the server and the network pay one handshake for
a viewer closed during a failing start. Appended: FIRST-DIAL-CLOSED-WAIT-FIX and its review.

```ts
async function probeCloseDuringTheWait(DownloaderClient: DownloaderCtor, check: Check) {
  const survival = { ...QUICK, redialMs: 600 };
  const { fake, worker, port } = begin(DownloaderClient, { decode: false, survival, refuseDials: 1, linked: true });
  await until(async () => (await fake.dials().catch(() => 0)) >= 1);
  await settle(100);
  port.postMessage({ kind: "close" });
  await settle(survival.redialMs + 400);
  const dials = await fake.dials();
  check(dials === 1, `probe: a close during the wait between first dials (${dials} dials)`);
  worker.terminate();
}
```

## Verdict

Ready to merge: `claude/first-dial-closed-clause`, `2078a05de`.
