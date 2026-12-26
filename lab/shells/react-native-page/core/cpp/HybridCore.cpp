#include "HybridCore.hpp"
#include "rn_page_core.h"

#include <cstdio>

namespace margelo::nitro::rnpagecore {

static std::string answer(char* s) {
  std::string out = s ? s : "";
  rp_free(s);
  return out;
}

std::string HybridCore::open(const std::string& url, const std::string& cert, const std::string& metadata, const std::string& mutant) {
  copyFrames_ = mutant == "copy";
  return answer(rp_open(url.c_str(), cert.c_str(), metadata.c_str(), mutant.c_str()));
}

std::string HybridCore::want(const std::string& order) {
  return answer(rp_want(order.c_str()));
}

std::string HybridCore::events(double waitMs) {
  return answer(rp_events(static_cast<uint32_t>(waitMs)));
}

std::optional<std::shared_ptr<ArrayBuffer>> HybridCore::frame(double index) {
  const uint8_t* data = nullptr;
  size_t len = 0;
  const void* handle = rp_frame(static_cast<uint32_t>(index), &data, &len);
  if (handle == nullptr) return std::nullopt;
  if (copyFrames_) {
    auto copied = ArrayBuffer::copy(data, len);
    rp_frame_free(handle);
    return copied;
  }
  {
    std::lock_guard<std::mutex> hold(lent_->mutex);
    lent_->addresses.insert(data);
  }
  // SAFETY: the samples stay alive while the handle is held, and the buffer gives the handle back once.
  return ArrayBuffer::wrap(const_cast<uint8_t*>(data), len, [handle, data, lent = lent_]() {
    {
      std::lock_guard<std::mutex> hold(lent->mutex);
      lent->addresses.erase(data);
    }
    rp_frame_free(handle);
  });
}

bool HybridCore::isLent(const std::shared_ptr<ArrayBuffer>& pixels) {
  std::lock_guard<std::mutex> hold(lent_->mutex);
  return lent_->addresses.count(pixels->data()) > 0;
}

std::string HybridCore::xxh3(const std::shared_ptr<ArrayBuffer>& pixels) {
  char hex[17];
  std::snprintf(hex, sizeof hex, "%016llx", static_cast<unsigned long long>(rp_xxh3(pixels->data(), pixels->size())));
  return hex;
}

std::string HybridCore::write(const std::string& name, const std::string& text) {
  return answer(rp_write(name.c_str(), text.c_str()));
}

} // namespace margelo::nitro::rnpagecore
