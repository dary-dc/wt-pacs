# TRANSPORT-HOST-PROGRAM-FIX

state: done
started: 2026-12-09 05:40 UTC
heartbeat: 2026-12-09 05:41 UTC
by: UUgYjXoP
outputs: claude/work-ledger: docs/queue/TRANSPORT-HOST-PROGRAM.md corrected in place (8ed8a6918 and the commit with this file), HOST-ARMS's output in docs/queue-2026-12-09.md (900689de2). No product branch, no PR, nothing merged, nothing run against the host.
## Resume
2026-12-09 05:40 UTC: claimed (d123ef75e). HOST-ARMS had no status file, so B1 went into its output (900689de2).
2026-12-09 05:41 UTC: done. B1 (frame bullet, rank 2's needs), M1 (one paragraph after the table), m1 and m2 (rank 1), m3 (rank 3), m4 (rank 4), each a dated
"Corrected ... (TRANSPORT-HOST-PROGRAM-FIX, <finding>)" line beside the old text, which is kept. n1 and n2 left as they are: the brief names
M1 and m1-m4 and the re-review checks that nothing else changed. Next: TRANSPORT-HOST-PROGRAM-FIX-REVIEW (a session that wrote neither).
## Result
1. **B1 closed in the plan**: R (`--stream-mode per-frame-asks-first`) and W (`--send-window-follows-cwnd`) are `lab-levers`-only (*read*,
   stream_mode.rs, lab_levers.rs, server/Cargo.toml on claude/release-v0; Containerfile and image.yml on claude/host-server-stats); HOST-ARMS now
   builds the lab-only `-stats` tag with `telemetry lab-levers`, the product's tag unchanged, with a mutated test that it parses R; W still needs
   HOST-ARMS's `--root` answer. Rank 2 keeps its rank.
2. **M1**: every difference rule counts only if its paired 95 % bootstrap interval excludes 0 and it exceeds an A/A block's spread run first in
   the same row; otherwise a tie, and a tie keeps the incumbent; rank 4's absolute deadline needs neither.
3. **m1**: the withdrawn +22 % marked, the standing +12 to +25 % shallow-queue cost named as a possible outcome. **m2**: RFC 9002 §7.3.1 quoted
   (checked verbatim on rfc-editor.org, 12-09). **m3**: rank 3's LTE-profile form labelled a reading. **m4**: the outage on the product's ports
   if the profile job can match them, else results pushed only after the profile's removal.
4. **Fixtures and limits**: an edit of the plan only; no build, no run, nothing against the host; sources read at 12-09 05:36-05:45 UTC.

**For the owner, in plain words**: the plan for the lab host's tests is corrected. The host's lab server will be built with the two
experimental switches the second test compares, so that test can run as planned; your product's server image is not touched. Every
deciding rule now first measures how much the numbers wobble when nothing changes, and a difference smaller than that wobble counts as a
tie, which keeps today's setting. Smaller fixes: a withdrawn number is marked as withdrawn, the right standard is quoted for QUIC, and the
outage test no longer cuts the host off from its own reporting. Nothing to decide.
