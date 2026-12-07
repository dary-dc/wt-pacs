# V0-README-RUN

state: started
by: promo-V0-README-RUN
target: `origin/claude/release-v0` `77ee2a51e`, `README.md` followed from a fresh clone
(`git clone --branch claude/release-v0`) in a scratch directory under `wt-pacs-promo/`

## Host and its limits

Fedora, Rust 1.97, Python 3.15, docker and podman present; **no `openssl`, no `node`, no `nginx`, no `go`** on PATH.
So §Quick start steps 1 (the client builds need node), 2 (`gen_dev_cert.sh` needs openssl: exit 127) and 5 (the gate)
could not run here; those are missing prerequisites the README lists, not README faults. No browser step run.

## Steps run

* Step 3: `cargo run -p pack-series ...` wrote `us_cine_smoke.sbnd` (3 frames, 151 bytes) and `git status --short`
  was empty after it: "packing it again writes the same bytes" holds.

## Findings

### F1 (minor) — the order of the two terminals breaks the page once the dev certificate is in its last day

`README.md` §Quick start step 4 and §The viewer on a DICOM series start `series-server` in Terminal 1, then
`server/dev-server.py` in Terminal 2. `server/dev-server.py:157-159` runs `gen_dev_cert.sh --if-needed` at start
when `--transport` is not given, which re-mints `server/dev-cert/{cert,key}.pem` and rewrites
`client/dev-transport.json` when the certificate ends within a day (`server/scripts/gen_dev_cert.sh:10-12`). The
server already loaded the old pair (`server/src/transport/server.rs:91-94`) and never reloads it.

Trace: step 2 on day 0 (valid 10 days); on day 9+, follow step 4 as written: the server serves the old leaf, the
static host renews, the page reads `/wt/dev-transport.json` with the new `cert_sha256`, pins it, and the
WebTransport handshake fails against the old leaf. The README's §The viewer on a DICOM series even says the static
host "makes the dev certificate when it is missing or ends within a day" without saying to start it first. Same
trace with the certificate missing in that section: the server exits on "load TLS identity", the static host then
makes it. `scripts/demo-pair.sh:21` does it right (renews before any server starts) and the README says so for §Demo.
Verified: by reading the three code sites above (static trace, inputs: a certificate with < 86400 s left); not run,
no openssl here. Fix direction for the coordinator: start the static host first, or run
`./server/scripts/gen_dev_cert.sh --if-needed` before Terminal 1.

### F2 (minor, front door) — §The viewer on an Android phone, steps 3 and 3b: every session refused 403 by the origin check

`README.md` §The viewer on an Android phone, step 3 (and 3b) has the phone load the page through `adb reverse` at
`http://127.0.0.1:8765` (step 4) while `target/phone-transport.json` makes it dial `https://$LAPTOP_IP:4433/`, and
starts `target/release/series-server` with no `--allow-origin`. With an empty list the server admits a page only when
its `Origin` host is the host dialled (`server/src/transport/origin.rs`, `Origins::new(&[])`; the test
`by_default_a_page_on_the_dialled_host_is_admitted` refuses `http://localhost:8765` dialling `127.0.0.1:4433`, the same
shape). Inputs: `Origin: http://127.0.0.1:8765`, authority `192.168.42.x:4433` -> refused, 403; the status line stays
at `received 0`, and the step-4 troubleshooting (tcpdump: "packets but no session, the firewall or the server")
points away from the cause. ENDPOINT-ORIGIN-FIX fixed this for `scripts/demo-pair.sh:35-36` (lists the page's
origins whenever `DIAL` differs from `BIND`) and §Demo's phone block, which goes through it; the hand-run steps 3/3b,
which do not go through it, were left as before. Verified: static trace against the admit rule and its own test
table; not run on a phone. Fix direction: `--allow-origin http://127.0.0.1:8765 --allow-origin http://localhost:8765`
on each server line of steps 3 and 3b, or point the section at `DIAL=$LAPTOP_IP scripts/demo-pair.sh`.

heartbeat: 2026-12-07 23:45 UTC, F2 written; reading on
