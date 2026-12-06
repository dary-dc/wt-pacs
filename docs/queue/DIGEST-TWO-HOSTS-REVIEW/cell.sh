#!/usr/bin/env bash
# The review's cell: libaom built with CONFIG_EXCLUDE_SIMD_MISMATCH=1, run with libaom's dispatch at SSE2 and glibc's ifuncs
# without FMA/AVX/AVX2, numpy's dispatch without AVX/AVX2/FMA3/AVX-512.
set -euo pipefail
W=/tmp/claude-0/cell; cd $W/tree; B=$W/tree/ingest/.build; AOM=3.15.1
BUILD=$B ingest/tools.sh > $W/tools.log 2>&1
cmake -S $B/aom-$AOM-src -B $B/aom-$AOM-x -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$B/aom-$AOM \
  -DENABLE_TESTS=0 -DENABLE_DOCS=0 -DENABLE_TOOLS=0 -DCONFIG_EXCLUDE_SIMD_MISMATCH=1 > $W/aomx.log 2>&1
cmake --build $B/aom-$AOM-x -j4 >> $W/aomx.log 2>&1 && cmake --install $B/aom-$AOM-x >> $W/aomx.log 2>&1
grep -c EXCLUDE_SIMD_MISMATCH $B/aom-$AOM-x/config/aom_config.h >/dev/null; grep 'CONFIG_EXCLUDE_SIMD_MISMATCH' $B/aom-$AOM-x/config/aom_config.h > $W/config.txt
export AOM_SIMD_CAPS_MASK=0x07 GLIBC_TUNABLES=glibc.cpu.hwcaps=-FMA,-AVX2,-AVX,-FMA4
export NPY_DISABLE_CPU_FEATURES="AVX AVX2 FMA3 F16C AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR"
lab/av1/.venv/bin/python -c 'import numpy; from numpy._core._multiarray_umath import __cpu_features__ as f; print("numpy avx2", f["AVX2"], "fma3", f["FMA3"])' > $W/env.txt 2>&1 || true
$W/which >> $W/env.txt
t=$SECONDS; scripts/demo-series.sh $W/out dbts_b1 dbts_c1 dbts_a1 > $W/demo.log 2>&1; echo "seconds $((SECONDS-t))" >> $W/env.txt
(cd $W/out && find . -type f ! -name seconds | sort | xargs sha256sum) > $W/sha256.txt
cp $W/out/seconds $W/seconds.txt; echo done > $W/done
