state: started
started: 2026-12-06 16:41 UTC
heartbeat: 2026-12-06 17:11 UTC
by: Gj5gnW2W
outputs: claude/work-ledger docs/queue/DIGEST-TWO-HOSTS/ (run.sh, host-a/, host-b/); host B pushed claude/digest-two-hosts 29ebfe619 (its raw files)
## Resume
Done: host A (this container) and host B (helper session, `claude/digest-two-hosts` 29ebfe619) ran `run.sh` at `ab2cc0fb0`:
24 of 24 files equal, A's A/A rerun 24 of 24; both hosts the same CPU model (family 6 model 173) and flags. Running: host C,
an emulated baseline host on A (OpenJPH built with `-DOJPH_DISABLE_SIMD=ON`, libaom with `AOM_SIMD_CAPS_MASK=0x07`, SSE2 only).
Next: C's digests against A's, then the result here. A resume reruns C: build OpenJPH as `ingest/tools.sh` does plus
`-DOJPH_DISABLE_SIMD=ON` into a copy of the build, `BUILD=copy ingest/coded-frames/build.sh`, then
`AOM_SIMD_CAPS_MASK=0x07 BUILD=copy scripts/demo-series.sh OUT dbts_b1 dbts_c1 dbts_a1` and diff the SHA-256 lists.
