state: done
started: 2026-12-09 14:27 UTC
heartbeat: 2026-12-09 14:53 UTC
by: NjAnx1ob
outputs: findings in this file; API-V0-GATHER-EARLY-REVIEW/gate-d5ec80742.txt, rebuild-and-absence.txt, mutant.txt; claude/release-v0 read at d5ec80742, not changed; nothing merged, no PR, HOST-LOCK not held
## Resume
Done 2026-12-09 14:53 UTC. No blocker; nothing left. API-V0-GATHER (from 12-10 08:00) may take m1 below.
## Result

**No blocker.** `claude/release-v0` at `d5ec80742` (API-V0-GATHER-EARLY's five merges over `5ae01d87e`, tip unchanged since):
1. **Each merge at its reviewed commit** (*read*): the second parents are `88d9dcf9d`, `5960c0173`, `c912e4277`, `6add0b78d`, `edb069901`,
   the commits API-V0-D1-, VIEWER-REFUSALS-, CLIENT-DOC-POINTERS-, V0-SIMPLIFY-CLIENT- and V0-SIMPLIFY-SERVER-REVIEW read, each "no blocker".
2. **The resolutions** (*read*, `git show --remerge-diff`): `consumer.js` keeps D1's port-only downloader and `connect(url, certHash, opts)`
   (D1 dropped the `= {}`), with the pointers' new text; `viewer.js` keeps `levers.opts` (VIEWER-REFUSALS) with the new pointer;
   `av1.test.mjs` keeps v0-simplify-client's fresh-buffer test and drops `gen` (gone with D1) and the `release()` calls (the kept buffer's,
   gone with S1; no picture `release` left in `client/`); `docs/lines/client.md` both sides. Every line each branch added is in the tip
   but those the resolutions name (checked line by line); 20 of the 21 repointed comments verbatim, the 21st carried by D1's rewording of
   the same line with the same pointer; no `frame-path.md` pointer, `opts.worker`, `copyBuffer` or `lab.opts` in `client/`.
3. **Mutant** (*measured*): a copy buffer kept across frames in `av1-webcodecs.js` fails 3 of the resolved test's 720 checks (`mutant.txt`).
4. **Gate** (*measured*, `PYTHON=.venv/bin/python scripts/gate.sh`, fresh worktree): every step green through the dependency audit, the
   ingest's end to end and the perf counts (9 as the baseline), then the decoders' rebuild failed on **Docker Hub's 429**, as the gather's
   did. Re-run by hand from the same pinned digest pulled through a public mirror: **rebuilt to the committed bytes**; the three absence
   checks after it OK (`rebuild-and-absence.txt`). So the whole gate is green on the tip, the rebuild by that one substitution.
   Skipped by name: native painter and window (no lavapipe, Xvfb), stacks end to end (fixtures not fetched), cross-codec arm and Firefox,
   the link profile's namespace test (no root netem), the web host's check (no nginx).
5. **m1** (minor, from D1, not the gather): `lab/page-open/README.md` line 170 still says "`consumer.js` takes `opts.worker`", gone with
   D1; one line for API-V0-GATHER. **n1**: the decoders' rebuild depends on Docker Hub's anonymous limit, failing twice today in the cloud.
   **n2**: the audit reports lab-only advisories in `lab/metadata-store/update-link/Cargo.lock` (quinn-udp 0.5.15, rustls 0.23.45), by design not failing.
Fixtures and limits: the gate's own (3-frame 16-bit grey viewer series, SwiftShader, the contract's fake sessions, 24-frame perf series, the
ingest's synthetic DICOM); one 4-vCPU cloud container, headless Chromium only; nothing timed, none owed (no merge moved opening code).

**For the owner, in plain words.** The five pieces merged into the release branch this afternoon went in exactly as their reviewers saw
them, and where two pieces touched the same lines the merge kept both intents correctly: I read each overlap and deliberately broke the
one test the merge rewrote, and it caught the break. The full check suite passes on the branch; the one step that rebuilds the image
decoders could not download its base image from Docker Hub (a rate limit), so I fetched the identical image, by its fixed fingerprint,
from a public mirror, and the rebuild matched the committed files byte for byte. One stale sentence in a lab note is left for the later
gather. Nothing asks a decision of you.
