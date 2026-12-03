// A decoder with the same surface as the prebuilt package's, so one can stand in for the
// other, built from OpenJPH source with the heap size a link-time parameter.
// docs/decode/README.md §A build of our own says what it is for and what it costs.
#include <emscripten/bind.h>
#include <emscripten/val.h>

#include <cstdint>
#include <cstring>
#include <string>
#include <vector>

#include <openjph/ojph_codestream.h>
#include <openjph/ojph_file.h>
#include <openjph/ojph_mem.h>
#include <openjph/ojph_message.h>
#include <openjph/ojph_params.h>
#include <openjph/ojph_version.h>

namespace {

struct Point {
  uint32_t x = 0, y = 0;
};
struct Size {
  uint32_t width = 0, height = 0;
};

struct Range {
  int32_t min = 0, max = 0;
};

struct FrameInfo {
  uint32_t width = 0, height = 0, bitsPerSample = 0, componentCount = 0;
  bool isSigned = false, isUsingColorTransform = false;
};

// Clamp, narrow and interleave one pulled line into the frame, widening `range` by it when
// `Ranged`. A single-component frame is contiguous and is the case -msimd128 can take;
// docs/decode/README.md §The wrapper's two passes, §The range in the pack.
template <typename T, bool Ranged>
void pack(const ojph::si32* src, uint8_t* dst, uint32_t w, uint32_t comps, int32_t lo,
          int32_t top, Range& range) {
  int32_t mn = range.min, mx = range.max;
  if (comps == 1) {
    T* out = reinterpret_cast<T*>(dst);
    for (uint32_t x = 0; x < w; ++x) {
      const int32_t v = src[x] < lo ? lo : (src[x] > top ? top : src[x]);
      out[x] = (T)v;
      if constexpr (Ranged) {
        mn = v < mn ? v : mn;
        mx = v > mx ? v : mx;
      }
    }
  } else {
    const size_t stride = (size_t)comps * sizeof(T);
    for (uint32_t x = 0; x < w; ++x, dst += stride) {
      const int32_t v = src[x] < lo ? lo : (src[x] > top ? top : src[x]);
      const T out = (T)v;
      std::memcpy(dst, &out, sizeof out);
      if constexpr (Ranged) {
        mn = v < mn ? v : mn;
        mx = v > mx ? v : mx;
      }
    }
  }
  range = {mn, mx};
}

}  // namespace

class HTJ2KDecoder {
 public:
  // A level series' prefix ends early by design, which OpenJPH reports as info on every level picture.
  HTJ2KDecoder() { ojph::set_info_stream(nullptr); }

  emscripten::val getEncodedBuffer(size_t n) {
    encoded_.resize(n);
    return emscripten::val(emscripten::typed_memory_view(n, encoded_.data()));
  }

  emscripten::val getDecodedBuffer() {
    return emscripten::val(emscripten::typed_memory_view(decoded_.size(), decoded_.data()));
  }

  void readHeader() {
    in_.close();
    in_.open(encoded_.data(), encoded_.size());
    cs_.restart();
    cs_.read_headers(&in_);
    cs_.set_planar(false);

    ojph::param_siz siz = cs_.access_siz();
    ojph::param_cod cod = cs_.access_cod();
    frame_.width = siz.get_recon_width(0);
    frame_.height = siz.get_recon_height(0);
    frame_.componentCount = siz.get_num_components();
    frame_.bitsPerSample = siz.get_bit_depth(0);
    frame_.isSigned = siz.is_signed(0);
    frame_.isUsingColorTransform = cod.is_using_color_transform();
    headerValid_ = true;
  }

  void decode() { decodeLevel(0); }

  // At resolution level `level`, each side halved `level` times, rounded up: a resolution preview.
  void decodeLevel(uint32_t level) {
    if (!headerValid_) readHeader();
    // Every call, level 0 too: a reused codestream must not keep the last frame's level.
    cs_.restrict_input_resolution(level, level);
    frame_.width = cs_.access_siz().get_recon_width(0);
    frame_.height = cs_.access_siz().get_recon_height(0);
    cs_.create();

    const uint32_t comps = frame_.componentCount, w = frame_.width, h = frame_.height;
    const uint32_t wide = frame_.bitsPerSample > 8 ? 2 : 1;
    // A signed component's range is centred on zero; the clamp must not saturate its negatives.
    const int32_t half = (int32_t)(1u << (frame_.bitsPerSample - 1));
    const int32_t lo = frame_.isSigned ? -half : 0;
    const int32_t top = frame_.isSigned ? half - 1 : 2 * half - 1;
    // Not assign(…, 0): pack() writes every byte, and the fill was a second full-frame pass.
    decoded_.resize((size_t)w * h * comps * wide);
    range_ = {top, lo};
    // Must match decoder.js's `unranged`, which gives this frame its sample type's range instead.
    const bool ranged = !(comps == 3 && frame_.bitsPerSample == 8 && !frame_.isSigned);

    for (uint32_t y = 0; y < h; ++y) {
      for (uint32_t c = 0; c < comps; ++c) {
        uint32_t got = 0;
        ojph::line_buf* line = cs_.pull(got);
        const ojph::si32* src = line->i32;
        uint8_t* dst = decoded_.data() + ((size_t)y * w * comps + got) * wide;
        if (wide == 2) pack<uint16_t, true>(src, dst, w, comps, lo, top, range_);
        else if (ranged) pack<uint8_t, true>(src, dst, w, comps, lo, top, range_);
        else pack<uint8_t, false>(src, dst, w, comps, lo, top, range_);
      }
    }
    cs_.close();
    headerValid_ = false;
  }

  FrameInfo getFrameInfo() const { return frame_; }
  // The samples' own values, sign already in place; empty (min > max) for an unranged frame.
  Range getRange() const { return range_; }
  bool getIsHeaderValid() const { return headerValid_; }
  uint32_t getNumDecompositions() { return cs_.access_cod().get_num_decompositions(); }
  bool getIsReversible() { return cs_.access_cod().is_reversible(); }
  int getProgressionOrder() { return cs_.access_cod().get_progression_order(); }
  int getNumLayers() { return cs_.access_cod().get_num_layers(); }

  Point getDownSample(uint32_t c) {
    ojph::point p = cs_.access_siz().get_downsampling(c);
    return {(uint32_t)p.x, (uint32_t)p.y};
  }
  Point getImageOffset() {
    ojph::point p = cs_.access_siz().get_image_offset();
    return {(uint32_t)p.x, (uint32_t)p.y};
  }
  Point getTileOffset() {
    ojph::point p = cs_.access_siz().get_tile_offset();
    return {(uint32_t)p.x, (uint32_t)p.y};
  }
  Size getTileSize() {
    ojph::size s = cs_.access_siz().get_tile_size();
    return {(uint32_t)s.w, (uint32_t)s.h};
  }
  Size getBlockDimensions() {
    ojph::size s = cs_.access_cod().get_block_dims();
    return {(uint32_t)s.w, (uint32_t)s.h};
  }
  Size getPrecinct(uint32_t level) {
    ojph::size s = cs_.access_cod().get_precinct_size(level);
    return {(uint32_t)s.w, (uint32_t)s.h};
  }

 private:
  std::vector<uint8_t> encoded_, decoded_;
  ojph::mem_infile in_;
  ojph::codestream cs_;
  FrameInfo frame_;
  Range range_;
  bool headerValid_ = false;
};

std::string getVersion() {
  return std::to_string(OPENJPH_VERSION_MAJOR) + "." + std::to_string(OPENJPH_VERSION_MINOR) +
         "." + std::to_string(OPENJPH_VERSION_PATCH);
}

// This wrapper's own -msimd128, not the library's: OpenJPH's CMake sets its SIMD flags itself.
int getSIMDLevel() {
#ifdef __wasm_simd128__
  return 1;
#else
  return 0;
#endif
}

EMSCRIPTEN_BINDINGS(htj2k_decoder) {
  emscripten::value_object<Point>("Point").field("x", &Point::x).field("y", &Point::y);
  emscripten::value_object<Range>("Range").field("min", &Range::min).field("max", &Range::max);
  emscripten::value_object<Size>("Size").field("width", &Size::width).field("height", &Size::height);
  emscripten::value_object<FrameInfo>("FrameInfo")
      .field("width", &FrameInfo::width)
      .field("height", &FrameInfo::height)
      .field("bitsPerSample", &FrameInfo::bitsPerSample)
      .field("componentCount", &FrameInfo::componentCount)
      .field("isSigned", &FrameInfo::isSigned)
      .field("isUsingColorTransform", &FrameInfo::isUsingColorTransform);

  emscripten::class_<HTJ2KDecoder>("HTJ2KDecoder")
      .constructor<>()
      .function("getEncodedBuffer", &HTJ2KDecoder::getEncodedBuffer)
      .function("getDecodedBuffer", &HTJ2KDecoder::getDecodedBuffer)
      .function("readHeader", &HTJ2KDecoder::readHeader)
      .function("decode", &HTJ2KDecoder::decode)
      .function("decodeLevel", &HTJ2KDecoder::decodeLevel)
      .function("getFrameInfo", &HTJ2KDecoder::getFrameInfo)
      .function("getRange", &HTJ2KDecoder::getRange)
      .function("getIsHeaderValid", &HTJ2KDecoder::getIsHeaderValid)
      .function("getNumDecompositions", &HTJ2KDecoder::getNumDecompositions)
      .function("getIsReversible", &HTJ2KDecoder::getIsReversible)
      .function("getProgressionOrder", &HTJ2KDecoder::getProgressionOrder)
      .function("getNumLayers", &HTJ2KDecoder::getNumLayers)
      .function("getDownSample", &HTJ2KDecoder::getDownSample)
      .function("getImageOffset", &HTJ2KDecoder::getImageOffset)
      .function("getTileOffset", &HTJ2KDecoder::getTileOffset)
      .function("getTileSize", &HTJ2KDecoder::getTileSize)
      .function("getBlockDimensions", &HTJ2KDecoder::getBlockDimensions)
      .function("getPrecinct", &HTJ2KDecoder::getPrecinct);

  emscripten::function("getVersion", &getVersion);
  emscripten::function("getSIMDLevel", &getSIMDLevel);
}
