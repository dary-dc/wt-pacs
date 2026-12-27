#pragma once
#include "HybridCoreSpec.hpp"

#include <mutex>
#include <unordered_set>

namespace margelo::nitro::rnpagecore {

/** The addresses of the frames lent to the JavaScript and not yet given back. */
struct Lent {
  std::mutex mutex;
  std::unordered_set<const uint8_t*> addresses;
};

class HybridCore : public HybridCoreSpec {
 public:
  HybridCore() : HybridObject(TAG) {}

  std::string open(const std::string& url, const std::string& cert, const std::string& metadata, const std::string& mutant) override;
  std::string want(const std::string& order) override;
  std::string events(double waitMs) override;
  std::optional<std::shared_ptr<ArrayBuffer>> frame(double index) override;
  bool isLent(const std::shared_ptr<ArrayBuffer>& pixels) override;
  std::string xxh3(const std::shared_ptr<ArrayBuffer>& pixels) override;
  std::string write(const std::string& name, const std::string& text) override;

 private:
  bool copyFrames_ = false;
  std::shared_ptr<Lent> lent_ = std::make_shared<Lent>();
};

} // namespace margelo::nitro::rnpagecore
