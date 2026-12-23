state: done
started: 2026-12-23 12:59 UTC
heartbeat: 2026-12-23 13:11 UTC
by: udmPAyYq
outputs: claude/deploy-from-zero, fcdca3a34, PR 740

## Resume

2026-12-23 13:09 UTC: page pushed: claude/deploy-from-zero 7ef27a6be (docs/design/deploy-from-zero.md + inventory, survey); next: gate --quick --no-browser, line doc, draft PR into claude/release-v0, ledger done
2026-12-23 13:05 UTC: evidence, survey, README map and the need read into scratch notes; inventory of deploy/ still running; next: write docs/design/deploy-from-zero.md on claude/deploy-from-zero
2026-12-23 13:03 UTC: branch claude/deploy-from-zero pushed at d38be878b; evidence read (first-visit, udp-443, PR 727) into scratch notes; inventory, survey, README map still being read; next: write docs/design/deploy-from-zero.md
2026-12-23 13:00 UTC: claimed 12:59; branch claude/deploy-from-zero from claude/release-v0 d38be878b (not yet pushed); next: read evidence (first-visit-round-trips on claude/first-visit-h3-fair, udp-443 on claude/first-visit-443, PR 727), inventory deploy/, write docs/design/deploy-from-zero.md
2026-12-23 12:59 UTC: claimed. Next: the brief.

## Result

`docs/design/deploy-from-zero.md` on `claude/deploy-from-zero` `fcdca3a34`, draft PR 740 into `claude/release-v0`, with `inventory.md` (every piece, file:line) and `survey.md` (comparable servers, quoted). A reading: nothing built or changed.
Need: 13 reader and 15 operator requirements, each traced to who asked; no one asked for an update that keeps sessions, or for backups of the series.
Today (counted): 3 containers (2 used), ports TCP 80/443/4433 and UDP 4433, 840 deploy-path lines plus an 883-line seccomp profile and an 80 kB README; first deploy 11 steps, 9 manual; second deploy one command. CI 290–401 s (measured); first pull about 63 MB, second about 7.7 MB (measured once); deploy.sh's time not measured.
Options: A one binary serving page, series and transport on TCP+UDP 443; B that binary under systemd; C one container (set aside: no fewer pieces); D two containers trimmed, nginx HTTP/3 for the page plus the dial hint.
Proposed, provisional: D now (measured parts, no product code); A+B as the target, the only shape taking both first-visit gains (page −0.99, dial −1.01 round trips, measured apart on the stand-in resolver, headless Chromium, one container) without the UDP 443 conflict. Its unknown: whether wtransport 0.7 answers an ordinary HTTP/3 GET on its endpoint.
Remove whatever the option, each with proof of non-use: the `exact` service (lab only), nginx's WebSocket tunnel (unused in production), the prebuilt-server files, the untried SELinux module. The isolation headers are in use: consumer.js:245 throws without them, though only lab paths use SharedArrayBuffer.
Defects found, why no fix row: the README and nginx comment say the page "degrades silently" without isolation (it fails), and the README names ledger rows about 26 times. Both are doc wording a reader never sees and fall inside the README rewrite (§5: about 19 kB of the 80 is an operator's), which waits on the owner's choice.
Gate: `--quick --no-browser` stopped at its prerequisites (the WASM client's pkg is not built in this container, not built here by rule); the repo steps run alone: links clean for these files, no personal path, line docs within 12 288 bytes on the merged tree. CI's gate does not run on this branch or base.
For the owner, in plain words: today a page visit touches two containers, four ports and a certificate tool. One program could serve the page and the images on the web's usual port, renew its own certificate, and run as a plain service, with no containers. That saves a round trip or two on a first visit and removes most of the moving parts, but it is new server code. Trimming today's setup is safe now. Owner decisions: which option to pursue; keep or drop the deploy agent; keep or drop the isolation headers and their guard; whether the README is cut to the operator's part.
