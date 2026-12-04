state: started
started: 2026-12-04 09:26 UTC
heartbeat: 2026-12-04 09:28 UTC
by: cWiBXzz1
outputs: findings here; reviewing claude/report-first-picture at b2a80b61e
## Resume
Raw rows in docs/queue/REPORT-FIRST-PICTURE-FIX-REVIEW/probes.txt. Done so far: the diff read (b2a80b61e on 5c0a509a8); dev-server.test.py 16 OK; six mutants of the filter (two survive: [12]\d* and [0-2]); the dev server and the template's nginx (1.24, installed here) probed live on schema 1, 2, 3, 12, 0: identical, 1 and 2 kept. Next (building wasm-pack 0.15.0 and the WASM client first, README §Prerequisites): scripts/gate.sh --quick on b2a80b61e (detached checkout), then write the verdict here.
