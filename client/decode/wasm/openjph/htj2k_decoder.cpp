// OpenJPH behind a C ABI, called by client/decode/htj2k.js; built from source with the heap size a link-time
// parameter. docs/decode/README.md §A build of our own says what it is for and what it costs.
#include <emscripten/emscripten.h>

#include <cstdint>
#include <cstring>
#include <vector>

#include <openjph/ojph_codestream.h>
#include <openjph/ojph_file.h>
#include <openjph/ojph_mem.h>
#include <openjph/ojph_message.h>
#include <openjph/ojph_params.h>

namespace {

struct Range {
  int32_t min = 0, max = 0;
};

// Read by htj2k.js as six uint32 at the returned address: keep the order.
struct FrameInfo {
  uint32_t width = 0, height = 0, bitsPerSample = 0, componentCount = 0, isSigned = 0, isUsingColorTransform = 0;
};
static_assert(sizeof(FrameInfo) == 24, "htj2k.js reads six uint32");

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

  uint8_t* encodedBuffer(size_t n) {
    encoded_.resize(n);
    return encoded_.data();
  }

  // At resolution level `level`, each side halved `level` times, rounded up: a resolution preview.
  void decode(uint32_t level) {
    in_.close();
    in_.open(encoded_.data(), encoded_.size());
    cs_.restart();
    cs_.read_headers(&in_);
    cs_.set_planar(false);

    ojph::param_siz siz = cs_.access_siz();
    frame_.componentCount = siz.get_num_components();
    frame_.bitsPerSample = siz.get_bit_depth(0);
    frame_.isSigned = siz.is_signed(0);
    frame_.isUsingColorTransform = cs_.access_cod().is_using_color_transform();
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
  }

  const FrameInfo& frame() const { return frame_; }
  const std::vector<uint8_t>& decoded() const { return decoded_; }
  // The samples' own values, sign already in place; empty (min > max) for an unranged frame.
  const Range& range() const { return range_; }

 private:
  std::vector<uint8_t> encoded_, decoded_;
  ojph::mem_infile in_;
  ojph::codestream cs_;
  FrameInfo frame_;
  Range range_;
};

extern "C" {

EMSCRIPTEN_KEEPALIVE HTJ2KDecoder* htj2k_new() { return new HTJ2KDecoder(); }
EMSCRIPTEN_KEEPALIVE void htj2k_delete(HTJ2KDecoder* d) { delete d; }
// Where the caller writes the next codestream's `n` bytes; moves at every call.
EMSCRIPTEN_KEEPALIVE uint8_t* htj2k_encoded(HTJ2KDecoder* d, size_t n) { return d->encodedBuffer(n); }

// 0, or -1 when OpenJPH refused the codestream: docs/decode/README.md §A frame that did not decode.
EMSCRIPTEN_KEEPALIVE int htj2k_decode(HTJ2KDecoder* d, uint32_t level) {
  try {
    d->decode(level);
    return 0;
  } catch (...) {
    return -1;
  }
}

EMSCRIPTEN_KEEPALIVE const FrameInfo* htj2k_info(HTJ2KDecoder* d) { return &d->frame(); }
EMSCRIPTEN_KEEPALIVE const uint8_t* htj2k_decoded(HTJ2KDecoder* d) { return d->decoded().data(); }
EMSCRIPTEN_KEEPALIVE size_t htj2k_decoded_size(HTJ2KDecoder* d) { return d->decoded().size(); }
EMSCRIPTEN_KEEPALIVE const Range* htj2k_range(HTJ2KDecoder* d) { return &d->range(); }

}  // extern "C"
