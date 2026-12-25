// bench PASSES DUMP FILE... — each codestream through the app's htj2k_decode (ingest/coded-frames/decode.cpp),
// PASSES times; one "pass<TAB>index<TAB>microseconds" line a decode; the last pass's samples to DUMP/<index>.raw,
// packed as decodeFrame hands them on (docs/FIXTURES.md §Frame digests).
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

struct Shape {
  int32_t w, h, planes, bits, is_signed;
};
extern "C" int htj2k_decode(const uint8_t* bytes, size_t len, int32_t* out, size_t cap, Shape* shape);

static std::vector<uint8_t> packed(const std::vector<int32_t>& s, const Shape& sh) {
  const size_t n = (size_t)sh.w * sh.h * sh.planes;
  const size_t width = sh.bits > 8 ? 2 : 1;
  std::vector<uint8_t> out(n * width);
  for (size_t i = 0; i < n; ++i) {
    const uint32_t v = (uint32_t)s[i];
    out[i * width] = (uint8_t)v;
    if (width == 2) out[i * width + 1] = (uint8_t)(v >> 8);
  }
  return out;
}

int main(int argc, char** argv) {
  if (argc < 4) {
    std::fprintf(stderr, "bench PASSES DUMP FILE...\n");
    return 2;
  }
  const int passes = std::atoi(argv[1]);
  const std::string dump = argv[2];
  std::vector<std::vector<uint8_t>> frames;
  for (int i = 3; i < argc; ++i) {
    std::ifstream f(argv[i], std::ios::binary);
    frames.emplace_back(std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>());
  }
  std::vector<int32_t> samples(4096 * 4096 * 3);
  for (int p = 0; p < passes; ++p) {
    for (size_t i = 0; i < frames.size(); ++i) {
      Shape sh{};
      const auto t0 = std::chrono::steady_clock::now();
      const int r = htj2k_decode(frames[i].data(), frames[i].size(), samples.data(), samples.size(), &sh);
      const auto t1 = std::chrono::steady_clock::now();
      if (r) {
        std::fprintf(stderr, "frame %zu: htj2k_decode %d\n", i, r);
        return 1;
      }
      std::printf("%d\t%zu\t%.1f\n", p, i, std::chrono::duration<double, std::micro>(t1 - t0).count());
      if (p == passes - 1) {
        const auto bytes = packed(samples, sh);
        std::ofstream(dump + "/" + std::to_string(i) + ".raw", std::ios::binary)
            .write((const char*)bytes.data(), (std::streamsize)bytes.size());
      }
    }
  }
  return 0;
}
