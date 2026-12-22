state: done
started: 2026-12-22 17:24 UTC
heartbeat: 2026-12-22 17:31 UTC
by: pt7yducR
outputs: claude/image-push-retry 5a67c7180, PR 644

## Resume

2026-12-22 17:26 UTC: 5a9247835 on claude/image-push-retry: deploy/push-image.sh (4 tries, 10/30/60 s) + test (mutated, 4 mutants caught), fail-fast false, README line. Next: gate --quick (no docker daemon here), dev server build by recipe (running), web dev set, then draft PR into claude/release-v0.
2026-12-22 17:25 UTC: Cause read: every push failure since 12-16 (8 of 8 read) is ghcr 'unknown blob'; run 49898471930 failed so on attempt 2 and passed on attempt 3, same commit. Next: retry each push + fail-fast false on claude/image-push-retry, then dev build check.
2026-12-22 17:24 UTC: claimed. Next: the brief.

## Result

Cause (measured, from the runs' logs): all 8 push failures of image.yml's 40 runs, 2026-12-16 to 12-22 (822bfd511, 55da266aa, 524e57ed0 among them), end in the registry's "unknown blob"; run 49898471930 failed so on attempt 2 and passed on attempt 3 at the same commit. A registry refusal that passes, not ours; its cause inside the registry is unknown.
Fix: claude/image-push-retry 5a67c7180, draft PR 644 into claude/release-v0. deploy/push-image.sh tags then pushes up to 4 times, 10/30/60 s apart, and a lasting refusal still fails the step; image.yml gets fail-fast: false (manifests still need both platforms). No new permission or secret. Test deploy/push-image_test.sh (stub docker and sleep, in the gate): passes, 4 mutants each fail it.
Dev images after the telemetry move (30328a36f): built by their recipe with no docker daemon here: the dev server from the Containerfile's workspace file set with "telemetry lab-levers lab-classify lab-frame-cache" builds (x86_64, Rust 1.97.0, one deprecation warning); the dev web set (WEB_SET=dev) gives 58 files with the seven lab/ modules, and web-files_test.sh passes. Not run: the images themselves, arm64, the wasm client (no wasm-pack here), the full gate (stops at that prerequisite; log in IMAGE-PUSH-RETRY/gate.log), and the workflow, whose first run is the next push to claude/release-v0 after merge.
Theory, untested: a refusal that passes within about 100 s no longer fails a run.
For the owner: the image builds were failing because the image registry sometimes rejects an upload with a "unknown blob" error and accepts the same upload a little later. The workflow now retries each upload three more times before giving up, and one machine's failure no longer stops the other machine's uploads. A failure that persists still turns the run red. The review (IMAGE-PUSH-RETRY-REVIEW) is next; after its merge, the next run on the release branch is the real check.
