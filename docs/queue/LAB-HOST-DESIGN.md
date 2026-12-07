state: started
started: 2026-12-07 16:16 UTC
heartbeat: 2026-12-07 16:18 UTC
by: gonsZkmN
outputs: docs/design/lab-host.md on claude/lab-host (from claude/release-v0), to be pushed
## Resume
Claimed 2026-12-07 16:16 UTC. Plan: read deploy/ and its README on claude/release-v0, the health probe, the CI workflows; open and quote
the sources (GitHub on self-hosted runners in public repositories, Actions billing for public repositories, GHCR, fine-grained
tokens, branch protection, Docker on iptables and ufw); write the one-page design on claude/lab-host; nothing built or deployed.
2026-12-07 16:18 UTC: sources read (GitHub self-hosted runner hardening, Actions and Packages billing, fine-grained tokens, rulesets; Docker on ufw and DOCKER-USER); the repository's ruleset 'protect main' read as enforcement disabled; the deploy image builds in about 3 min on a GitHub runner (gate run of 2026-12-06). Next: write docs/design/lab-host.md on claude/lab-host and push.
