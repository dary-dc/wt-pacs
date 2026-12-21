state: done
started: 2026-12-21 13:54 UTC
heartbeat: 2026-12-21 14:09 UTC
by: RBH7qrVm
outputs: claude/release-minor-fixes 22729b828, PR 580

## Resume

2026-12-21 14:07 UTC: all findings closed through 5fe8835c6; next: gate --brief --log to ledger, PR, release line doc, done
2026-12-21 14:04 UTC: RBC m1 check pushed c8de3650a; m3 --who and m1 run via series-check on dev-server, each mutant fails; next: run lab/visit-report/check.mjs (nginx installed in container) for m4+RBC m2, then defaults.md, transport.md
2026-12-21 13:56 UTC: m3 fixed ab8bf235a (steps.leave on cine start; node test fails on old code; telemetry-check --who extended, not yet run); next: run telemetry-check --who vs dev-server once cargo build of series-server ends, then m4
2026-12-21 13:55 UTC: m1 test pushed 7d77ddacf (3 mutants fail it); next: m3 cine-closes-step test in client/viewer
2026-12-21 13:54 UTC: claimed; branch claude/release-minor-fixes from release-v0 0318beb2d; next: m1 MOST_STEPS test, m3 cine test, m4 check.mjs, RBC m1-m3, transport.md
2026-12-21 13:54 UTC: claimed. Next: the brief.

## Result

Done: `claude/release-minor-fixes` 22729b828, draft PR 580 into `claude/release-v0`; RELEASE-MINOR-FIXES-REVIEW merges it.
SCROLL-REPORT-REVIEW m1: `MOST_STEPS` tested in node; three mutants each fail it.
m3 fixed: starting cine leaves the open step (`steps.leave()`). Reproduced on the old code: in the browser check (`--who`), a step and cine pressed together got a 1 ms wait from cine's own paint. With the fix the step keeps null. Node test and browser check both fail on the old code. ADR §8 notes it.
m4: `lab/visit-report/check.mjs` updated, not removed (`mut-page.sh` runs it; the README and ADR cite it). It now uses the page's schema and byte cap, and its browsers pose as a person's. Run whole against nginx 1.24, installed in this container for this check only: ok. Dropping the pose fails 10 checks. The widest line is 32 804 bytes, measured; the README's 32.8 kB was derived.
REPORTS-BY-CHOICE-REVIEW m1: `telemetry-check --kept 1` holds the host's answer and hides the page: one send at the hide. The page's sends are answered in the browser, so CI's rate limits are not spent. A mutant fails it.
m2: the label now says VISIT_REPORTS=0. m3: the defaults.md row points at the right code.
`docs/lines/transport.md`: the cellular sitting has left the owed list; a pointer to its rows is in §Pointers.
Fixtures: the contract's grey 16-bit frame, in 3- and 24-frame series. One headless Chromium in one cloud container, loopback, dev-server and nginx, nothing timed.
Not run here: `scripts/gate.sh` stops at the WASM prerequisite (`gate.log`). CI on the PR is the gate.
For the owner: the telemetry report no longer counts cine's picture as the wait for a slice you stepped to just before pressing play. The other changes are tests and docs. Nothing changes what users see.
