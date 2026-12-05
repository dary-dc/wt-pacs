state: started
started: 2026-12-05 22:47 UTC
heartbeat: 2026-12-05 22:50 UTC
by: PcMG48hy
outputs: claude/native-off (from claude/release-2026-12-04)
## Resume
2026-12-05 22:50 UTC: code pushed on claude/native-off at 5413f0d3c (the flag --raw-quic, off; client/native out of default-members; test
the_default_server_refuses_the_native_alpn; native tests and client/paint/window.mjs pass --raw-quic). Mutants run: always offered
kills the new test; never offered kills the two raw server tests and two native tests. Next: docs/WIRE.md, docs/native/README.md
§8.1, docs/glossary.md, deploy/README.md, docs/lines/native.md; then scripts/gate.sh --quick.
