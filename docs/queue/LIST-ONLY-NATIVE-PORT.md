state: done
started: 2027-01-02 11:54 UTC
heartbeat: 2027-01-02 12:39 UTC
by: bMq2ULP1
outputs: claude/ordered-list-only, 8e382b232b, PR 1110

## Plan
Decided by the brief: the list (`want {order, resend}`) is the only ask; the page's `client/transport/downloader.js` is the reference; done = CI's `gate (native)` and `gate (lab)` green beside product on PR 1110.
1. Native client (`client/native`): `Session::ask`/`fill` become one `Session::want(order, resend)`; each caller (view.rs, window.rs, main.rs) sends its whole list whenever it changes, never for a landing, as the page does; a frame had on this connection and needed again goes in `resend`, once. Simplest first: keep each caller's existing order and turn it into the list it already implies.
2. Lab harnesses the gate builds (window-harness, disk-access-bench, then whatever the gate reaches next): port each ask to a one-list `want`; remove a harness only if it measured nothing but the old asks and no product code or guide uses it, named in the result.
3. Checked by: `cargo test -p native-client`, the gate's lab cargo line, then `scripts/gate.sh --parts native,lab` locally (a step the container cannot run named), and CI on PR 1110. Every new or changed test mutated once.
## Resume

2027-01-02 12:38 UTC: CI at 8e382b232b: gate (native) and gate (lab) green, product running. Next: product's result, then done.
2027-01-02 12:18 UTC: Smoke-run on a local server (40 frames x 50 KB, debug builds): native-fill, cold_fill, fill_load, fill_order, first_ask, cold_open, ask_during_fill, idle_sessions, window-harness, switch-client, server_ab all deliver; server_ab fixed to read a uni a frame (5093328165). Next: read CI (gate native, gate lab) on PR 1110 at 5093328165.
2027-01-02 12:13 UTC: Docs pushed (fa12ca67a6); local gate --quick --parts native,lab OK (decode, paint, window steps skipped: no ingest build, no lavapipe). Next: smoke-run harnesses on a local server; read CI on PR 1110 for gate (native) and gate (lab).
2027-01-02 12:08 UTC: Lab ported (457c6c401b): fod::want, window-harness, server_ab, switch-client, recv-cost; lab workspace checks, gate's lab cargo line green. Next: smoke-run harnesses against a server, then scripts/gate.sh --parts native,lab --brief, then CI on PR 1110.
2027-01-02 12:01 UTC: Native client ported (b3a7fca227: Session::want, Asking on lists, mutated). Next: lab harnesses: window-harness (client.rs, stall.rs, bins), disk-access-bench server_ab (pgo_build.sh uses it), then the gate's lab cargo line; cd lab && cargo test --locked -p window-harness -p disk-access-bench ...
2027-01-02 11:54 UTC: claimed. Next: the brief.

## Result

Done. On `claude/ordered-list-only` (PR 1110, draft, not merged) the native client and every lab Rust harness speak the list: CI at `8e382b232b` has gate (native), gate (lab), gate (product), deploy and gate-passed green; native ran with nothing skipped (decode, `view::` tests, painter, window under Xvfb).
* `fod::want` builds a list from frames in order, the page's `ranges` (tested, 3 mutants killed; an equivalent one noted in the commit).
* Native: `Session::want(list, resend)` replaces `ask`/`fill`; the downloader sends the view's want as one list whenever it changes but by a landing, a frame had on the connection resent once, a kept frame read and never listed (`view::tests` rewritten, 7 mutants killed). The window's `--asks` is gone; `DEPTH` is `JOBS_HELD` for the trial apps' cores.
* Lab: window-harness (its depth loop lists every frame still owed), its bins, `server_ab`, `switch-client`, `recv-cost` ported. No harness removed.
* Found and fixed, not caused by lists: `server_ab` accepted one media stream before asking and hung (the server writes a stream a frame, on the base too), so `scripts/pgo_build.sh`'s training could not run; it now reads a stream a frame and pairs an envelope with its frame's oldest open ask.
* Behaviour only, no timing claimed: smoke runs on a local server, 40 random 50 KB frames, debug builds, one container; every harness delivered every frame asked. Not run: `rebind_probe` and `first_ask`'s blackout states (they need the relay), the stall path of window-harness.
* Docs: `docs/native/README.md` corrected in place (`--asks`), switch-client README, transport line doc.
In plain words: the native client and the lab's measuring tools were still sending the two old kinds of request, which the server on this branch no longer understands, so they did not build. Now they send the one list the page sends, and CI builds and tests all three parts green. Adopting lists only is still yours.
