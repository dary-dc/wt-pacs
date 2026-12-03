state: started
started: 2026-12-03 19:46 UTC
heartbeat: 2026-12-03 19:48 UTC
by: 8cNrEoQq
outputs: findings in this file; not merged (the owner's word)
## Resume
Read d67b257dc (diff from 90bc545fb). Probed the template rendered with TLS + h2 on nginx 1.24 (scratch probe; h2 keeps bodies, 413 over 4 KiB, 403 foreign).
Found so far: a single trailing LF passes the keep rule (PCRE `$`); a junk body shaped `{"schema":1,...}` is kept and stops the README's jq read (exit 5).
Next: a sustained 150 s many-address run against the host rate; the author's check.mjs (cargo build running); then the verdict here.
## Result
