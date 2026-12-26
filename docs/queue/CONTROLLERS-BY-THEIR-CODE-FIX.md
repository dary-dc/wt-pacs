state: done
started: 2026-12-26 02:33 UTC
heartbeat: 2026-12-26 02:36 UTC
by: sJA5FXRe
outputs: claude/controllers-by-code, 212c61e99, PR 939

## Resume

2026-12-26 02:36 UTC: page edits pushed 2623fd68a on claude/controllers-by-code; next: line doc, size check on merged tree, done
2026-12-26 02:35 UTC: lines checked in the 0.11.19 crate (sha matches) and PR 2481's page re-read 12-26; next: apply the edits to controllers-in-code.md, push
2026-12-26 02:33 UTC: claimed; editing docs/transport/controllers-in-code.md on claude/controllers-by-code for B1, B2, m1-m8; next: push the edits
2026-12-26 02:33 UTC: claimed. Next: the brief.

## Result

Done 12-26: B1, B2 and m1-m8 closed in place on `claude/controllers-by-code` at `212c61e99` (PR 939 updated, draft, not merged); no new section, no change to what §1 says the code does, no product change.
B1: §2.4, §3, §6.3 and §7 now give, beside each PR-page figure, what the same page says: on the policer all three at 95-100 % of the limit, the cost restated as about 2× bytes sent per byte needed; PR 2481's 11-20 live-video rows (old BBR p99 128-142 ms against BBRv3's 245-299 ms at 0.5 % loss); the 12-09 figures as an AI-assisted review a maintainer posted, the 2× pacer from a `poll_transmit` loop at MTU 1200, disputed the same day; and `stream-shape.md` §Adopted (18 of 30 helped, none cost; LOSS 14 of 30 losing 4.2-17.4 MB). PR 2481's page re-read 12-26 for these.
B2: Cubic's growth after idle capped at one MTU per ACK (`cubic.rs:160-163`, no burst); §2.4's derived paragraph: REFILL then UP, Startup across the first one to three images only, ProbeRTT runs when the stamp expires inside an image; §2.5's restart from idle names picoquic, ngtcp2, s2n-quic, mvfst's Bbr3.
m1-m8: line numbers checked in the 0.11.19 crate (checksum matches), `port-only-mapped` named in §1, quotes made verbatim, PR 2798 closed 11-22, draft-07 section and names, s2n HyStart++ off by default, QUICHE's 98 definitions, pacer test counts, +401/−95; one line differs from the findings: the path-validation check is `connection/mod.rs:1615`, not `:1617`.
Line docs within 12 288 bytes on the tree merged onto `claude/release-v0`. The gate stopped at its prerequisites here (no built WASM client in this container: `gate.log` beside this file); CI did not run. Doc-only change.
Next: CONTROLLERS-BY-THEIR-CODE-FIX-REVIEW.
