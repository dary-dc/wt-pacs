state: started
started: 2026-12-06 18:11 UTC
heartbeat: 2026-12-06 18:14 UTC
by: yCGqPRSW
outputs: findings in this file
## Resume
2026-12-06 18:13 UTC: counts re-derived (24/24, A/A 24/24, 21/24), masks checked against aom_ports/x86.h, the guard read in the pinned tarball. Found: glibc's expf is an IFUNC (FMA variant) untouched by AOM_SIMD_CAPS_MASK and called by libaom's C nn path (ml.c:88, :153); 2 of 2 239 889 408 inputs differ by 1 ULP (expf-fma.txt, expf_blocks.c here).
Next: a cell with the exclude-mismatch build under AOM_SIMD_CAPS_MASK=0x07 plus GLIBC_TUNABLES=glibc.cpu.hwcaps=-FMA,-AVX2,-AVX,-FMA4 (run.sh of DIGEST-TWO-HOSTS, BUILD of an exclude build), compare the G 8 digests to probes/; then write the findings.
