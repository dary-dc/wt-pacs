state: done
started: 2026-12-23 06:18 UTC
heartbeat: 2026-12-23 06:20 UTC
by: LaPfwFsh
outputs: claude/quic-part-levers, 17b5b91f4, PR 711

## Resume

2026-12-23 06:20 UTC: page fixed at 17b5b91f4 (N1: §1.5 option 3, §3, sources); next: merged-tree line-doc size check, PR 711 body, done
2026-12-23 06:18 UTC: claimed. Next: the brief.

## Result

N1 closed on `claude/quic-part-levers` at 17b5b91f4 (PR 711 updated). Nothing built or run; docs only.
§1.5 option 3 corrected in place (*was* given): at Linux v6.12 `bpf_sk_assign` marks the socket prefetched
(`filter.c:7495–7511`); `inet_steal_sock` returns an unconnected UDP socket only after `inet_lookup_reuseport`
(`inet_hashtables.h:460–475`), which runs `reuseport_select_sock` `if (sk->sk_reuseport)` (`inet_hashtables.c:351–367`),
on UDP's receive path (`udp.c:2425`). Source; the consequence (the TC choice replaced by the group's lottery) theory.
Two ways it works, theory, neither built: sockets outside a reuseport group (egress must restore the dialled port,
RFC 9000 §9 quoted), or a hand-off through a map the reuseport program reads (`sk_reuseport_md` carries only a 4-tuple
hash, `bpf.h`). Five v6.12 files added to the sources table, sha256 prefixes match the findings' three.
§3's plain-words clause moves with it. No verdict moved.
Merged onto `claude/release-v0` in a scratch tree: no conflict, `docs/lines/native.md` 9 510 bytes (inside 12 288),
`check_links.py` the base's 3 unresolved. Full gate not run (docs only; the earlier row's container lacked the wasm build).
For the owner: the routing by connection ID for one-thread-per-core needs more than one extra kernel program; it needs
the extra program to pass its answer along, or the server to stop sharing one port. Nothing to decide now.
