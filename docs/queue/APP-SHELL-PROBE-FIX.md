state: done
started: 2026-12-21 16:00 UTC
heartbeat: 2026-12-21 16:29 UTC
by: HtYawXxE
outputs: claude/app-shell-probe, 1b7707083, PR 584 (draft, not merged)

## Resume

2026-12-21 16:28 UTC: README and line doc pushed 1b7707083. Running scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/APP-SHELL-PROBE-FIX/gate.log. Next: PR 584 body, result, ledger done.
2026-12-21 16:27 UTC: 17:20 page/serve/smoke pushed e0065da0f; Kotlin 5 mutants and JS 5 mutants killed (/tmp/claude-0/mutate.sh). Next: README, line doc, PR 584 body, result.
2026-12-21 16:15 UTC: 16:45 Kotlin fixes pushed ec6fd0ad1; page/serve/smoke written, smoke passes; running Kotlin mutants (/tmp/claude-0/mutate.sh). Next: JS mutants, README, line doc, PR 584 body.
2026-12-21 16:01 UTC: 16:10 claimed, code read at 5b1e7a76b; SDK fetching. Next: EchoServer IOException + tests, page port/listener/stream, flavors for W2, smoke negative control.
2026-12-21 16:00 UTC: claimed. Next: the brief.

## Result

APP-SHELL-PROBE-REVIEW's findings closed on `claude/app-shell-probe` (PR 584, draft, not merged) at 1b7707083; m5 and m7 (the theory's) left.
B1: a load with DIP and an empty allowlist (I3); two builds, `cleartextAllowed` and `cleartextDefault` with no cleartext attribute (W2), each row naming its build and the platform's cleartext answer for 127.0.0.1; a `/stream/` body of 16 x 64 KiB chunks 100 ms apart, the page timing each chunk against the end (S1).
M1: a `WebMessageListener` echo through `JavaScriptReplyProxy.postMessage(byte[])`. M2: the page posts the buffer itself, one copy (not a `Uint8Array`: the app end reads ArrayBuffers only). M3: a peer gone without a close frame no longer throws on the echo thread.
m1 port only with ArrayBuffer support; m2 ping and close tested; m3 smoke runs both message carriers against page-side echoes plus a one-byte-changed load; m4, m6 in README §Limits, the port wait now starts when the page needs it.
Checked (measured, 2026-12-21, this cloud container, 4 cores, JDK 21, Gradle 8.14.3, SDK 36/35.0.0): both APKs build, 6 unit tests pass; 5 echo mutants and 5 page/server mutants each fail; desktop smoke exits 0 in HeadlessChrome 158 (function only, no Kotlin exercised; rates are stand-ins', not measurements). Rerunning smoke within ~60 s fails on the echo port's TIME_WAIT here (README says so).
Not run: `scripts/gate.sh --quick` stops at the missing WASM build (no wasm-pack, not installed); no CI runs on PRs into `claude/release-v0`; comment budget passes. Nothing on a phone.

In plain words: the app can now run every Android check the theory set in advance except the shared-buffer one, which needs an alpha library. It can tell whether the isolation setting is what turns isolation on, whether the loopback socket works without the cleartext permission, and whether the app can stream to the page; it measures the reply-proxy path the theory names; and an interrupted run no longer crashes it. The second review checks this before the owner's phone run.
