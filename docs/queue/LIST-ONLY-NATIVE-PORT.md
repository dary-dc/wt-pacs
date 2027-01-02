state: started
started: 2027-01-02 11:54 UTC
heartbeat: 2027-01-02 11:54 UTC
by: bMq2ULP1
outputs: (none yet)

## Plan
Decided by the brief: the list (`want {order, resend}`) is the only ask; the page's `client/transport/downloader.js` is the reference; done = CI's `gate (native)` and `gate (lab)` green beside product on PR 1110.
1. Native client (`client/native`): `Session::ask`/`fill` become one `Session::want(order, resend)`; each caller (view.rs, window.rs, main.rs) sends its whole list whenever it changes, never for a landing, as the page does; a frame had on this connection and needed again goes in `resend`, once. Simplest first: keep each caller's existing order and turn it into the list it already implies.
2. Lab harnesses the gate builds (window-harness, disk-access-bench, then whatever the gate reaches next): port each ask to a one-list `want`; remove a harness only if it measured nothing but the old asks and no product code or guide uses it, named in the result.
3. Checked by: `cargo test -p native-client`, the gate's lab cargo line, then `scripts/gate.sh --parts native,lab` locally (a step the container cannot run named), and CI on PR 1110. Every new or changed test mutated once.
## Resume

2027-01-02 11:54 UTC: claimed. Next: the brief.

## Result
