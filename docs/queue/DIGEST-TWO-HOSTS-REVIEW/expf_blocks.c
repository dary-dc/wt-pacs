#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
// argv[1] absent: one digest per block of 65536 float bit patterns; argv[1] = block list file: every result in those blocks.
static float f(uint32_t b){ float x; memcpy(&x,&b,4); return x; }
int main(int argc, char **argv) {
  if (argc == 1) {
    for (uint32_t k = 0; k < 65536; k++) {
      uint64_t h = 1469598103934665603ull;
      for (uint32_t i = 0; i < 65536; i++) {
        float x = f((k << 16) | i); if (!(x > -104.0f && x < 89.0f)) continue;
        float y = expf(x); uint32_t r; memcpy(&r,&y,4); h = (h ^ r) * 1099511628211ull;
      }
      printf("%u %016llx\n", k, (unsigned long long)h);
    }
  } else {
    FILE *fp = fopen(argv[1], "r"); unsigned k;
    while (fscanf(fp, "%u", &k) == 1)
      for (uint32_t i = 0; i < 65536; i++) {
        uint32_t b = (k << 16) | i; float x = f(b); if (!(x > -104.0f && x < 89.0f)) continue;
        float y = expf(x); uint32_t r; memcpy(&r,&y,4); printf("%08x %08x\n", b, r);
      }
  }
}
