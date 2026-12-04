state: started
started: 2026-12-04 09:46 UTC
heartbeat: 2026-12-04 09:51 UTC
by: Lco9fGkP
outputs: claude/open-dial-first (881ffe0c0 and on), from claude/release-2026-12-03 1d02a7188
## Resume
Built at 881ffe0c0: client/viewer/dial-link.js (the link's fields: port, n, size, bits, lossy, fp; AV1 views only, which carry no digests), View.dial in client/view/view.js (the downloader dialled before the view exists), viewer.js dials before awaiting the metadata and checks the link against it before anything is painted, list.js writes the fields where /wt/dev-transport.json names this host with no pinned hash, head.js skips the transport file and preloads the AV1 decoder at once.
Next: dial-link.test.mjs and list tests, mutants; viewer check (client/viewer/run_check.sh); docs/client/evidence/open-dial-first.md with the cell; then the cell (OPEN-FROM-LIST section 5) if this host keeps time.
