state: done
started: 2026-12-22 17:24 UTC
heartbeat: 2026-12-22 17:37 UTC
by: KnFaFNy5
outputs: claude/web-image-slim c8622f8a6, PR 647; ledger docs/queue/WEB-IMAGE-SLIM/

## Resume

2026-12-22 17:26 UTC: registry sizes and gate.log in docs/queue/WEB-IMAGE-SLIM (14b8b0b38; gate here stops at prerequisites: no wasm-pack, no docker daemon); waiting on CI run 51122737367 (web-base-check); next: rows into docs/queue/WEB-IMAGE-SLIM/, draft PR into claude/release-v0, done
2026-12-22 17:26 UTC: f63049f1b base repinned to alpine-slim, 091b0b360 web-base-check workflow pushed on claude/web-image-slim; next: read its run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/web-image-slim), registry sizes in docs/queue/WEB-IMAGE-SLIM/, gate, draft PR into claude/release-v0
2026-12-22 17:24 UTC: claimed. Next: the brief.

## Result

Done: `deploy/Containerfile` web stage `FROM nginx:1.29-alpine-slim@sha256:c9366b8c…` (1.29.8), `deploy/README.md` §9 names the new pin; draft PR 647 into `claude/release-v0` (`claude/web-image-slim` at `c8622f8a6`). No tool was missing, so no `apk add`: the slim base's 7 layers are the alpine base's first 7, so the nginx binary and envsubst are the same bytes (`nginx -V` identical in both built images). The alpine base adds one layer: the unloaded modules plus curl and CA certificates, which the container never uses. Its healthcheck uses busybox wget, and the WebSocket proxy does not verify its upstream.
Measured, registry manifests (2026-12-22 17:40 UTC, `docs/queue/WEB-IMAGE-SLIM/registry/`): base compressed parent/fix amd64 25 988 195 / 5 739 706 B (−20 248 489), arm64 25 814 363 / 6 095 864 B (−19 718 499). The product's layers are the same in both.
Measured, CI run 51122737367 at `091b0b360` (`.github/workflows/web-base-check.yml`, rows and logs in `docs/queue/WEB-IMAGE-SLIM/ci/`): gate.yml's deploy job with the same steps and image.yml's build and lab-absence check on amd64 and arm64 (no push), all green. The web image unpacked parent/fix: amd64 63.8 / 14.4 MB, arm64 63.1 / 14.8 MB. Start to the first 200 on `/`, 10 each, interleaved with seed 20261222: medians amd64 158.5 / 153.0 ms, arm64 121.5 / 129.0 ms. All 40 starts answered 200 and the ranges overlap, so it is a tie, not an ordering. These are runner times only, never a host's.
Not run here: `scripts/gate.sh` stops at its prerequisites (no docker daemon, no wasm-pack; `gate.log`). CI's deploy job stands in for its deploy-image steps. The workflow's own guards (the FROM grep, the `nginx -V` diff) were not mutated.
For the owner, in plain words: the web container now starts from the small official nginx image instead of the full one. It is the same nginx program, minus about 20 MB of add-ons the site never loads. Viewers see no difference. A server pulling the image for the first time downloads about 20 MB less, and the container carries less unused code. The PR's check workflow can be dropped before the merge.
