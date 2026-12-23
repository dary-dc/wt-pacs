# ws-controller: the server's own WebSocket controller on a host whose default is `cubic`

The run of [`docs/transport/evidence/tcp-controllers.md`](../../docs/transport/evidence/tcp-controllers.md) §12 on GitHub's
`ubuntu-24.04` runners, `.github/workflows/ws-controller.yml` (on a change of `plan.json` on `claude/ws-controller-run`).
The driver, fixture and checks are [`lab/htj2k-transports/`](../htj2k-transports/README.md)'s, its arms `WS-host-cubic`,
`WS-host-cubic'` and `WS-asked-cubic` through `ws-dials.ts`; the timeouts are `lab/tcp-controllers/timeouts.json`.
Nothing here is a result.

| file | what |
| --- | --- |
| `plan.json` | the workflow's mode (`off`, `smoke`, `counted`), forms, runs, the page's commit, the job minutes and the driver's `args` |
| `summary.py OUTDIR ROWS…` | §12's tables: per form, metric and pair the median ratio and `aa_rule.py`'s verdict; per arm the readings, the sockets' controller, and each re-dial with the close before it |
| `rows/` | the rows, committed as they land |
