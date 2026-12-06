state: started
started: 2026-12-06 02:36 UTC
heartbeat: 2026-12-06 02:41 UTC
by: eWdmcBpW
outputs: claude/deploy-plain-http at 51f62f73c (from claude/release-2026-12-07 972b5fe3b), in progress
## Resume
51f62f73c and the line doc pushed. nginx listens on 127.0.0.1:8765 inside web when /tls holds a certificate (HTTP_LISTEN), HSTS max-age=31536000 by `map $https`, the deploy job's step with a test certificate, README (RFC 6797 quoted, the checks table). Probed by hand with the pinned nginx image, fix and parent (scratch probe). Next: the whole compose build here and the new CI step run against it; gate --quick; the line doc; the draft PR into claude/release-2026-12-07; the result.
## Result
