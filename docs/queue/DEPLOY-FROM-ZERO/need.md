# deploy/README.md: map and the need

Read at `claude/deploy-from-zero` = `origin/claude/release-v0` = `d38be878b`, 2026-12-23. Read-only. Host names, addresses,
domains and registry accounts are written `<host>`, `<addr>`, `<registry>`. Row names in CAPITALS (e.g. DEPLOY-CMD) are
**internal work-ledger queue rows**, flagged as such; per CLAUDE.md §Names they must not land in `docs/`.

---

## Task 1: the map

`deploy/README.md` is **80 426 bytes, 886 lines, 19 headings**. Sizes are from the heading to the next heading (a `##`'s
size excludes its `###` children), counted by a python split on `^#{1,6} ` outside code fences.

Classes: **(a)** operator: deploy / update / renew / roll back / diagnose; **(b)** rationale, history, measurement: belongs
in `docs/<subject>/` (design.md or evidence/) by CLAUDE.md §Docs; **(c)** lab or developer; **(d)** duplicated elsewhere.

| line | bytes | heading (verbatim) | class | what is in it; what an operator keeps |
| ---: | ---: | --- | --- | --- |
| 1 | 291 | `# deploy` | a | two-sentence intro. Keep. |
| 7 | 5 247 | `## From an empty host to the internet` | a, part b | Prereqs, the 3-command block, what `host-setup.sh` and `deploy.sh` do, build-on-host fallback with manual roll back, logs, stop. **b:** the "*Shown* by `deploy_test.sh`… a roll back has not run on a real host" tail of the deploy.sh paragraph (~600 B of its 1 696); the clone-size measurement "77 MB … 211 MB … 15.2 s … 13.2 s" (387 B, an evidence row). **Obsolete:** "A clone checked out at a commit whose `deploy.sh` has no hand-over yet (before `claude/deploy-own-script`)…" (252 B; names a work branch; the demo host's clone already hands over, per the ledger's coordination Resume 2026-12-18 18:10). Operator keeps ~3.8 kB. |
| 71 | 7 193 | `### Why each step` | b (mostly), c, d | Eight bullets of rationale with verbatim sources: RFC 6797 quotes for HSTS (954 B), docker-vs-ufw quotes (934 B), certbot hook quotes + the 108–128 ms re-dial measurement (renewal bullet 2 482 B), ARM64 "*Shown* 2026-12-16 (image run …)" (992 B). "The lab host keeps `lab/host/deploy.sh`" is **c** (308 B). Host network bullet **d** with `docs/transport/network-mode.md`. Operator needs ~1 kB: which ports and why 8765 is closed when TLS is on; `deploy/renew.sh <dir>` by hand; "a host without [the hook] serves its certificate until it expires"; the certificate must be from a public authority (QUIC refuses an unknown root). |
| 136 | 4 067 | `## Deploying from a session` | a (install block), b, d | The deploy agent: request/answer protocol, scrubbing, trust model (2 663 B of prose: design, **d** in part with `docs/design/lab-host.md` §2–§4 and with `docs/deploy/design.md` *What it is* on `claude/main-by-pr-design`, not on this branch), then the root install block (1 372 B, **a**). "*Shown* by `deploy/agent_test.py` …; not yet installed or run on a real host." Operator keeps ~1.8 kB (install + how to ask + where answers land). |
| 182 | 3 014 | `## The checks from outside` | a | The check table with "if not" column: the best diagnosis material in the file. The `$WHOLE` memory-window explanation (~800 B) can shrink to one line. Keep ~2.5 kB. |
| 204 | 5 246 | `## What goes wrong` | a (2 274 B), b (2 947 B) | Six failure bullets are **a**. Then two evidence paragraphs: "*Run 2026-12-03 in a cloud container*…" (1 800 B, names a test domain and a documentation address, the Chromium NSS/QUIC finding) and "*Renewal, run 2026-12-06 in a cloud container*…" (1 147 B, `lab/cert-swap/rows/2026-12-06.tsv`): **b**, an evidence file. Keep ~2.3 kB. |
| 256 | 2 098 | `## The shape` | b (design "What it is"), a (diagram) | ASCII diagram + "**nginx is not in the transport's path and cannot be.**" rationale + raw-QUIC note. By CLAUDE.md this is `docs/deploy/design.md`'s *What it is*. Operator keeps the diagram (~900 B). The diagram still says "start: a new certificate (10 days)" in the server box only, not the supplied-certificate mode. |
| 282 | 2 552 | `### The WebSocket on 443` | b, d | Why the WebSocket goes through nginx on 443: nginx timeouts quote, `Host` forwarding, one-address-behind-nginx admission caveat. **d:** `docs/WIRE.md` §The WebSocket mapping, `docs/CLIENTS.md`. **§Names violation:** cites `claude/work-ledger:docs/queue/UDP-PORT-REACH.md` §Correction and its "H2 and H3" (a queue row file). Operator needs one line: published mode tunnels `wss://<host>/id/`, host-network mode dials TCP 4433. |
| 307 | 6 041 | `## Run it, on one host` | c (local run), a (variable table), d | Local `compose build` + `up` (c: developer; the demo path is `deploy.sh`, which never builds). Optimal-quality `pair` profile, *Several series* mechanics (series-root internals, ~1 kB, b/c). "owner's decision D2, 2026-10-21" (an internal decision label). The **variable table** (2 595 B) is **a**, and **d** in large part with `docs/defaults.md` rows 81–92 (`RESTART_AFTER`, `WT_URL`, `VISIT_REPORTS`, `PUBLISH_ADDR`, `TLS_PORT`/`TLS_DIR`, `MEMLOCK`, `NOFILE`, `SERVER_CPUS`). Keep the table (~2.6 kB) and `EVERY_SERIES` / `SERIES` (~400 B). |
| 381 | 1 883 | `### With podman, rootless` | c / optional a, b | Alternate runtime; `deploy.sh` and `host-setup.sh` are docker-only (`docker compose` refused otherwise), so this is not the deploy path. "Checked 2026-11-09 on Fedora 45…" (b). Operator on podman keeps ~1 kB; a docker operator none. |
| 408 | 1 490 | `## A server compiled outside the image` | c | Pinning the compile to cores; `Containerfile.prebuilt`; `build-arm64.sh`. Lab-host / developer. 0 for the operator. |
| 429 | 2 953 | `## Dev and prod images` | c, b | What CI pushes (`<commit>`, `-dev`, `-stats`), the lab gate, the registry `unknown blob` measurement ("of `image.yml`'s 53 runs … 8 ended failed", **b**), the lab-absence checks (c). Operator needs one line: deploy runs the prod tag; exit 3 means CI has not built it. |
| 466 | 10 266 | `## The ten fixes, and why` | b (history), part a | The largest section. "A container test … found each one (the deployment test, queue row 92)". Fix 2 *Stop* alone is 3 377 B of measurement narrative with a struck-through claim corrected in place (row 270) — an evidence file. Fixes 3–10 are design rules (b). Then "**What the web image carries**", "**Only what the page loads is reachable**", "**What must be preserved exactly**" (COOP/COEP/CORP), the CSP and `frame-ancestors` (3 525 B): design rules → `docs/deploy/design.md` *Rules*, with the CSP measurement in evidence. **§Names violations:** row 92, 270, 277, BUILDCACHE, DECODERBUILD, IMAGESLIM, VIEWERLOCK, `#289`. Operator keeps ~300 B: "after a deploy a browser may run the previous build's modules; check in a private window" (already in What goes wrong). |
| 584 | 3 306 | `## The checks` | c | `check_equivalence.sh`: what it asserts, mutations. Developer/gate material. **d** in part with `README.md` (line 140) and `docs/CLIENTS.md`. Row names VIEWERLOCK, IMAGESLIM. 0 for the operator. |
| 624 | 4 649 | `## Verified (2026-10-09)` | b | Pure evidence: image sizes, cold build 114 s, rows IMAGESLIM, BUILDCACHE, WASMIMAGE, VIEWERLOCK with dates and mutations, a Firefox tarball SHA-256. All row names (§Names). 0 for the operator. |
| 682 | 12 327 | `## Container settings` | b (mostly), d, part a | Row 199/208/216/231 theory and measurement of `RWF_NOWAIT`/io_uring under containers; the per-runtime seccomp default table (2 390 B, sourced); kCTF rationale and "**The owner took it on 2026-10-14** (queue row 231)"; memlock per-uid findings; CPU-limit derivation from tokio/Rust sources; Kubernetes notes (nobody asked); "Proposed, not built" list. **d:** `docs/adr/disk-access.md` §1, §5, §6 (*Measured in a cloud container*, *In a container*). Operator keeps ~1 kB: the compose block, `error setting rlimit` → lower `MEMLOCK`/`NOFILE`, banner `read_ring=` / `read_fast_path=`, `SERVER_CPUS` is a guess, SELinux hosts lose the ring. |
| 814 | 2 924 | `## Health` | b, part a | The probe's design, what it proves/misses/costs, Docker restart-policy quotes, three watcher options none built. Should be `docs/deploy/design.md` *Open*. Operator keeps ~500 B: `docker compose ps` unhealthy; nothing restarts it; restart by hand. |
| 844 | 2 394 | `## Visit reports` | a, b, d | `VISIT_REPORTS`, the read/empty commands, "Nothing removes a line" (**a**, ~1 kB). Receiver limits and worst-case-a-day derivation (**b**, **d** with `docs/adr/telemetry-in-production.md` §7–§8, which already points back here for "the operator's cap"). |
| 871 | 2 467 | `## Open` | b | Open questions table, three of seven rows closed and struck through (history). Belongs in `docs/deploy/design.md` *Open*. Row names 231, 262, BUILDCACHE; "decision D2". "**A measurement flag.**" at its foot is lab material (c). 0 for the operator. |

### Totals by class (approximate, from the per-paragraph counts)

| class | bytes | share |
| --- | ---: | ---: |
| (a) operator | ~19 kB | ~24 % |
| (b) rationale / history / measurement | ~45 kB | ~56 % |
| (c) lab / developer | ~11 kB | ~14 % |
| obsolete or duplicate-only | ~5 kB | ~6 % |

(Overlap: much of (b) is also (d); the largest duplicates are §Container settings ↔ `docs/adr/disk-access.md` §6, the variable
table ↔ `docs/defaults.md`, §Visit reports ↔ `docs/adr/telemetry-in-production.md` §8, §Deploying from a session ↔
`docs/design/lab-host.md` §2–§4, host network ↔ `docs/transport/network-mode.md`.)

### Operator README estimate

| keep | bytes |
| --- | ---: |
| intro + the three commands + what `host-setup.sh` / `deploy.sh` do + build-on-host fallback | ~4.1 kB |
| ports, certificate, renewal by hand (from §Why each step) | ~1.0 kB |
| the deploy agent: install, ask, read the answer | ~1.8 kB |
| the checks from outside (table) | ~2.5 kB |
| what goes wrong (bullets) | ~2.3 kB |
| the shape (diagram only) | ~0.9 kB |
| variables table + several series | ~3.0 kB |
| container limits, health, visit reports: what to do | ~2.5 kB |
| podman (optional) | ~1.0 kB |
| **total** | **~19 kB (range 15–22 kB)** |

About a quarter of today's 80 kB. If the variable table moves wholly to `docs/defaults.md` (it is already mostly there) and
podman becomes a pointer, ~14 kB. The rest moves to a new `docs/deploy/` home (`design.md` exists only on
`claude/main-by-pr-design`, PR 578, not on this branch) with `evidence/` files: e.g. `stop-time.md`, `renewal.md`,
`container-read-path.md` (or into disk-access.md §6), `first-run-2026-12-03.md`, `image-checks.md`.

### Other findings while mapping

* **§Names violations in a checked-in file:** 26 references to queue rows or ledger labels (row 92, 199, 208, 216, 231 ×5,
  250 ×2, 254, 262, 270 ×2, 277, BUILDCACHE ×4, DECODERBUILD, IMAGESLIM ×2, VIEWERLOCK ×2, WASMIMAGE, "decision D2" ×3,
  `claude/deploy-own-script`, `claude/work-ledger:docs/queue/UDP-PORT-REACH.md`).
* **The README names the registry account and repository in commands** (the `git clone` URL, the pulled image names, the
  agent's `git clone` URLs). Unavoidable in an operator README, but worth knowing for any copy into `docs/`.
* **Certificate key type unstated.** `docs/ARCHITECTURE.md` §What production adds: "**An RSA chain costs a round trip on every
  cold open and reconnect … issue the server an ECDSA certificate.**" The README's `certbot certonly --standalone -d "$DOMAIN"`
  does not pass `--key-type ecdsa`; certbot ≥ 2.0 defaults to ECDSA (from memory, not re-sourced here), and the README itself
  says Debian 12 ships 2.1.0, so it is likely fine there, but unstated.
* **A roll back has not run on a real host** (README line 49), and **the deploy agent has not been installed on one** (line 180,
  §Open row).

---

## Task 2: the need

Sources read: `docs/lines/release.md`; `docs/design/README.md`; `docs/ARCHITECTURE.md` §What production adds; `docs/defaults.md`;
`docs/transport/network-mode.md`; `docs/adr/telemetry-in-production.md`; `docs/cloud-queue.md` §Row 112; `deploy/README.md`;
on `origin/claude/work-ledger`: `docs/queue-deploy-2026-12-18.md`, `docs/queue-release-fixes-2026-12-18.md`,
`docs/queue-release-2026-12-16.md`, `docs/queue-2026-11-30.md` (Amendment 2, DEPLOY-STEPS, STABLE-V0-SWEEP rows),
`docs/lines/coordination.md` (Resumes 12-15 to 12-18), `docs/av1/queue.md` (row 92); on `claude/main-by-pr-design`:
`docs/deploy/design.md`. "Ledger" below = `origin/claude/work-ledger`.

Who-asked key: **Owner** = the owner's word, dated, as recorded; **Coord** = a coordinating session's brief (no owner quote);
**Review** = a review's finding; **Design** = a design/evidence doc's recommendation.

### A. For the reader (whoever opens the page)

| # | requirement | who asked | verbatim, with path |
| --- | --- | --- | --- |
| R1 | The page is served over HTTPS off loopback (secure context, needed for WebTransport and cross-origin isolation). | Coord, AV1 queue row 92 brief (internal row), 2026-10 | "**Why it matters:** a product is something an operator can deploy. Off loopback, a page served over plain HTTP is not a secure context, so it gets neither WebTransport nor cross-origin isolation." — ledger `docs/av1/queue.md` (row 92 brief) |
| R2 | No plain-HTTP copy of the page; HSTS on 443. | Review (DEPLOY-STEPS-REVIEW item 4, internal) → Coord (STABLE-V0-SWEEP §2 Deploy, internal, under the owner's Amendment 23) | "No HSTS (DEPLOY-STEPS-REVIEW item 4). Publish 8765 on loopback only when 443 is served, or redirect it to 443. Add `Strict-Transport-Security` on 443 (quote RFC 6797 for the value chosen)." — ledger `docs/queue-2026-11-30.md` §DEPLOY-PLAIN-HTTP |
| R3 | Only series under an attribution licence are shown, credited. | Owner, 2026-12-16 | "(appended by the coordinator, 12-16 14:45, the owner's word: the demo shows only series with an attribution licence, credited)" — ledger `docs/queue-release-2026-12-16.md` §DEMO-LICENCES-FIX |
| R4 | Several series served from one host, listed at `/`. | Coord, DEPLOY-STEPS brief (internal), 2026-12-03 | "One sequence from an empty Linux host to several series served over the internet, for someone who has not done it before" — ledger `docs/queue-2026-11-30.md` §DEPLOY-STEPS |
| R5 | The transport is not behind a userspace hop: the host's network. | Owner, 2026-12-01 | "**The deploy uses the host network.**" — ledger `docs/queue-2026-11-30.md` §Amendment 2; restated "the owner chose the host's network for the deploy on 2026-12-01" — `docs/transport/network-mode.md:130` |
| R6 | A reader on a network that drops UDP still gets the images (WebSocket fallback, reachable on 443). | Coord/transport line (UDP-PORT-REACH, internal row, nothing built by it); the owner's 12-01 answer made the WebSocket selectable | "the WebSocket transport is selectable from the URL for comparison, off by default" — ledger `docs/queue-2026-11-30.md` §Amendment 2; "The networks that drop UDP are the fallback's whole audience … (*derived*, `claude/work-ledger:docs/queue/UDP-PORT-REACH.md` §Correction)" — `deploy/README.md:284` |
| R7 | First visit fast: ECDSA certificate; HTTP/3 + dns-prefetch open. | Design | "**An RSA chain costs a round trip on every cold open and reconnect … issue the server an ECDSA certificate.**" — `docs/ARCHITECTURE.md` §What production adds; "Which opt-in rows to take is an owner decision (§Open)." — `docs/ARCHITECTURE.md:1442`. Warm list kept: "the warm list kept, its cellular cost documented" (Owner 12-15) — ledger `docs/lines/coordination.md` §Resume 2026-12-15 |
| R8 | After an update, readers may run old modules; accepted, no `no-cache` on modules. | Owner, 2026-12-18 | "No `no-cache` on the client's modules: a fresh deploy is checked in a private tab, and the build key (PR 502, dropped 12-15) is a question for the next release." — ledger `docs/lines/coordination.md` §Resume 2026-12-18 14:40 |
| R9 | A renewal drops no reader longer than the re-dial budget. | Coord (CERT-RENEWAL, internal, from STABLE-V0-SWEEP) | "Make a renewed certificate take effect without a restart, or with one restart that drops no reader for longer than the re-dial budget, and say which and why." — ledger `docs/queue-2026-11-30.md` §CERT-RENEWAL |
| R10 | Only a reader's own page may dial the server (origin check). | Review (V0-FRESH-REVIEW-SERVER, internal) → Coord (ENDPOINT-ORIGIN, from STABLE-V0-SWEEP §2 Security) | "routes a WebTransport session by its path and checks no `Origin`, so any page a visitor opens can make their browser read series from a public host." — ledger `docs/queue-2026-11-30.md` §ENDPOINT-ORIGIN |
| R11 | No other site may embed the page. | Owner, 2026-12-15 | "`frame-ancestors 'none'` lets no page embed this one … nothing in the deployment changes for that (the owner, 2026-12-15)." — `deploy/README.md:581` |
| R12 | Admission bounded: 256 sessions, 16 per address; a CPU limit per server container. | Owner, 2026-12-15 | "admission at a quarter (256 sessions, 16 per address) and a CPU limit on the container" — ledger `docs/lines/coordination.md` §Resume 2026-12-15; open for the owner: "whether the demo is shown to a group behind one address (16 sessions each; raising it needs a deploy setting, not queued)" — same file, §Resume 2026-12-18 18:10 |
| R13 | A user's telemetry yes is the only switch; their report is kept; a host keeping none offers none. | Owner, 2026-12-18 | "*Decided (the owner, 12-18):* a user's yes is the only switch the client's telemetry has. Whoever turns it on has their report kept, with no second setting to know about. A deployment or a release that does not want reports shows no option for them." — ledger `docs/queue-deploy-2026-12-18.md` §REPORTS-BY-CHOICE |

### B. For whoever runs the host

| # | requirement | who asked | verbatim, with path |
| --- | --- | --- | --- |
| H1 | `deploy/` must run unattended, from this tree. | Owner, 2026-10-03 | "Opened 2026-10-03 by the owner's ruling: keep `deploy/` and make it work." — `docs/cloud-queue.md` §Row 112; and "What does it take to run the product (the viewer, the decoder builds and the server) unattended on a host, from this tree alone?" — ledger `docs/av1/queue.md` row 92 brief (Coord) |
| H2 | One command a deploy. | Owner's yes, 2026-12-16 | "### DEPLOY-CMD (appended by the coordinator, 12-16 15:15, the owner's yes: one command a deploy)" — ledger `docs/queue-release-2026-12-16.md` |
| H3 | Roll back automatically on a failed start or check; check from outside. | Coord's decided design under H2 (the owner's yes covers the row; the roll back itself is the coordinator's text) | "*Decided:* (1) `deploy/deploy.sh <commit>` … on any failure restore `:previous`, start it, re-run the checks and exit non-zero naming the failed check." — ledger `docs/queue-release-2026-12-16.md` §DEPLOY-CMD. Earlier: "start, stop, update to another commit, roll back; the logs" — ledger `docs/queue-2026-11-30.md` §DEPLOY-STEPS (Coord). *Not* the owner's 12-01 "in case we need to do a rollback", which is about the viewer's code, not the deploy. |
| H4 | Set up once per host, idempotent (folders, firewall, hook, env). | Coord, DEPLOY-CMD (owner's yes) | "(2) `deploy/host-setup.sh`, once a host, idempotent, as root: docker and compose present, the series and certificate folders, the host firewall's rules … saved across reboots, whichever of ufw or iptables the host uses" — ledger `docs/queue-release-2026-12-16.md` §DEPLOY-CMD |
| H5 | Certificate renewal without hand work: ship the hook. | Coord (CERT-RENEWAL, from STABLE-V0-SWEEP §2 Deploy) | "Certificates are renewed by hand … Ship the renewal hook the README mentions. Test with two certificates swapped. A public authority's renewal stays the host's (local): write its commands." — ledger `docs/queue-2026-11-30.md` §CERT-RENEWAL; another lineage's renewal must not touch ours: Review CERT-RENEWAL-REVIEW B2, same file |
| H6 | Deploy only reviewed commits, and only from `main`. | Owner, 2026-12-16 21:20 | "**The demo deploys from `main` only** (the owner, 21:20; 16:00's "from `claude/release-v0`" was a misrecord, corrected there)." — ledger `docs/lines/coordination.md` §Resume 2026-12-16 21:20. `deploy.sh` today also accepts `claude/release-v0` commits. |
| H7 | The release reaches `main` by a reviewed PR; the deploy runs `main`'s commit; no rule bypassed. | Owner, 2026-12-20 | "*Goal (the owner, 12-20):* the release reaches `main` by an ordinary reviewed PR merge, waits for CI, and the deploy runs the commit that is on `main`, with no push to `main` from a laptop and no rule bypassed." — ledger `docs/queue-release-fixes-2026-12-18.md` §MAIN-BY-PR-DESIGN. Open: `docs/deploy/design.md` §Open on `claude/main-by-pr-design` |
| H8 | The host never builds; images are CI's, named by commit. | Design (`docs/deploy/design.md` §Rules, PR 578, unmerged) and DEPLOY-CMD (Coord) | "* What runs is named by a commit, and its images are the ones CI built for that commit's tree. * The host never builds." — `claude/main-by-pr-design:docs/deploy/design.md` §Rules |
| H9 | A session deploys without the host's address or keys; only a pushed request triggers. | Owner's yes, 2026-12-16 | "### DEPLOY-AGENT (appended by the coordinator, 12-16 15:15, the owner's yes; for 12-17) *Decided:* a session deploys a commit to a deploy host without the host's address or a key … a pushed request is the only trigger (no deploy on every merge)." — ledger `docs/queue-release-2026-12-16.md` |
| H10 | A commit is judged by its own checks (a fix to a check is not rolled back by the old check). | Deploy session "at the owner's word", 2026-12-18 | "*The defect:* the `deploy.sh` that runs is the host's clone's, from the deploy before, so a commit that corrects a check is judged by the uncorrected one and rolled back" — ledger `docs/queue-deploy-2026-12-18.md` §DEPLOY-OWN-SCRIPT; file head: "Opened 2026-12-18 by the deploy session, at the owner's word." |
| H11 | ARM64 hosts. | Owner's yes, 2026-12-16; then corrected 2026-12-17 (demo host is x86-64) | "### ARM-IMAGE (appended by the coordinator, 12-16 14:15, the owner's yes: the demo host is ARM64)" — ledger `docs/queue-release-2026-12-16.md`; "The owner is creating the host, x86-64 (corrected 12-17: not the ARM VM, which availability ruled out; the commit's images are amd64 and arm64 alike)" — ledger `docs/lines/coordination.md` §Resume 2026-12-17 23:45. ARM64 is now kept for "later the second deploy host" (§Resume 2026-12-16 16:00), not the current demo. |
| H12 | io_uring allowed by a narrow seccomp profile (security trade accepted). | Owner, 2026-10-14 | "**The owner took it on 2026-10-14** (queue row 231), on row 208's reading in a cloud container" — `deploy/README.md:750`. SELinux variant still the owner's: "the owner's call: `label=disable` or a policy module …; neither ships" — `deploy/README.md:876` |
| H13 | Non-root server, pinned base images, restart policy, healthcheck, ports on loopback by default. | Coord, row 92 brief (internal) | "10 fixes … 8. **Non-root.** … 9. **Every base image pinned by digest.** … 6. **`restart: unless-stopped`** … **Publishing.** 8765/TCP, 4433/UDP and 4433/TCP on `127.0.0.1` by default, with `PUBLISH_ADDR` to widen." — ledger `docs/av1/queue.md` row 92 brief |
| H14 | Rootless podman as a runtime. | Coord, row 92 brief (internal) — not the owner | "On a fresh clone, with rootless podman (and docker where the environment has it; say which ran): build both images" — ledger `docs/av1/queue.md` row 92 brief. `deploy.sh` / `host-setup.sh` do not support it. |
| H15 | A health probe that catches a hung server; say what restarts it. | Coord (HEALTH-PROBE, from STABLE-V0-SWEEP §2 Deploy) | "the healthcheck is `test -s …`, so a hung server reads healthy. Write the smallest probe that proves the server answers … Docker's restart on unhealthy needs a watcher, so say what restarts it." — ledger `docs/queue-2026-11-30.md` §HEALTH-PROBE. The watcher is not built. |
| H16 | Logs: where to read them. | Coord, DEPLOY-STEPS brief | "start, stop, update to another commit, roll back; the logs." — ledger `docs/queue-2026-11-30.md` §DEPLOY-STEPS. No rotation or retention asked for container logs. |
| H17 | Backups: users' reports kept, copied off the host; losing a host must not lose them. Nothing trimmed. | Owner, 2026-12-18 | "*Decided (the owner, 12-18):* every user's report is kept and used to improve the product; losing a host must not lose them; automated visits are not kept and the team's are marked" — ledger `docs/queue-release-fixes-2026-12-18.md` §REPORT-STORAGE-DESIGN; "Nothing here removes a report … build no trim, no rotation and no copy." — ledger `docs/queue-deploy-2026-12-18.md` §REPORTS-BY-CHOICE. Designed (PR 570), not built. **No requirement found for backing up the series or the host's config.** |
| H18 | Keep `main` deployment-ready. | Owner's standing goal (release line) | "Get finished, reviewed work from the lines into `main`, keep `main` deployment-ready" — `docs/lines/release.md` §Goal |
| H19 | The README is followable by someone new, one screen first; variables only, no real host. | Coord, DEPLOY-STEPS brief; Review DEPLOY-STEPS-REVIEW | "in `deploy/README.md`: a first section of at most one screen, then the checks, then what goes wrong. Variables only (`DOMAIN`, the certificate's two files, the folder of series): nothing about any real host." and "A session that did not write it follows the page literally, from an empty folder, as someone new would" — ledger `docs/queue-2026-11-30.md` §DEPLOY-STEPS / -REVIEW |
| H20 | Dev and prod images both kept. | Owner, 2026-12-15 | "Dev and prod images kept" — ledger `docs/lines/coordination.md` §Resume 2026-12-15 |

### C. Asked by nobody (no owner word, brief or review found), present anyway

* **Update without downtime.** Nobody asked; `deploy.sh` recreates containers (`up -d`), which drops every session and the
  page re-dials. Only the *renewal* has a stated budget (R9). Not a requirement anywhere.
* **Kubernetes notes** (`§Container settings`, "Kubernetes (not run here)…"): no one asked; no Kubernetes target.
* **A server compiled outside the image** (`Containerfile.prebuilt`, `build-arm64.sh`): a lab host need (pinning cores),
  not a deployment requirement.
* **The `pair` profile / `EXACT_SERIES` on 4434** in the deploy: a measurement shape; the AV1 view's exact series is served
  by the same server (`EVERY_SERIES`), so the demo does not use it.
* **`CLIENT=wasm` switchable in the deploy**: rests on the owner's "the native client stays off" and the WASM client as a
  product path; no deploy requirement found.
* **The registry push retry** (`push-image.sh`, 4 tries): a CI flake fix, no requirement.
* **The `--filter=blob:none` clone**: from DEPLOY-OWN-SCRIPT's brief "*Also*", a coordinator's addition, not the owner's.
* **iptables-persistent fallback** in `host-setup.sh`: part of DEPLOY-CMD's "whichever of ufw or iptables", so asked by
  the coordinator, not the owner.
* **The SELinux policy module** (`wtpacs_io_uring.te`, untried) shipped in `deploy/`: no one asked to ship it; the owner's
  call is open.
* **The deploy agent's output scrubbing** goes beyond H9 (parent domains, global addresses, token prefixes, key blocks):
  derived from the lab host's scrubber, consistent with H9's "no address, name, provider, key".
* **The dev-certificate 9-day restart timer**: for a host without a name; the demo has one. A rule of row 92's brief, not
  a demo requirement.

### D. Owner statements about deployment, in date order (for quoting)

* 2026-10-03: "keep `deploy/` and make it work" (`docs/cloud-queue.md` §Row 112, as recorded).
* 2026-10-14: took the io_uring seccomp profile (`deploy/README.md:750`).
* 2026-10-21: decision D2, decoders committed, "so the deploy host builds no decoder" (`deploy/README.md:317–318`; D2 is an internal label).
* 2026-12-01: "**The deploy uses the host network.**" (ledger `docs/queue-2026-11-30.md` §Amendment 2).
* 2026-12-15: dev and prod images kept; admission 256/16 and a CPU limit; telemetry in the release; "Order at the end: a lab-host check of `claude/release-v0`, then "merge #509", then the demo deploys from `main` only." (ledger `docs/lines/coordination.md` §Resume 2026-12-15); `frame-ancestors 'none'` (deploy/README.md:582).
* 2026-12-16: yes to ARM64 images ("the demo host is ARM64"), to one command a deploy, to the deploy agent; credited, attribution-licence series only; "the demo deploys from `main` only" (21:20).
* 2026-12-17: the demo host is x86-64, not the ARM VM.
* 2026-12-18: telemetry by the user's yes alone; every report kept and copied off the host, none trimmed; no `no-cache` on modules; the deploy-fix queue opened "at the owner's word".
* 2026-12-20: the release reaches `main` by a reviewed PR; the deploy runs `main`'s commit; no rule bypassed.
* Open for the owner: who may open a study (access) and the DNS-rebinding gap (`docs/lines/release.md` §V0 *Open, and whose*); a group behind one address; the SELinux path; the reports' storage (PR 570); the `main`-by-PR option (PR 578).
