#pragma once
#include "HybridCoreSpec.hpp"

namespace margelo::nitro::rnpagecore {

class HybridCore : public HybridCoreSpec {
 public:
  HybridCore() : HybridObject(TAG) {}

  std::string open(const std::string& url, const std::string& cert, const std::string& metadata, const std::string& mutant) override;
  std::string want(const std::string& order) override;
  std::string events(double waitMs) override;
  std::optional<std::shared_ptr<ArrayBuffer>> frame(double index) override;
  double address(const std::shared_ptr<ArrayBuffer>& pixels) override;
  double heldAddress(double index) override;
  std::string xxh3(const std::shared_ptr<ArrayBuffer>& pixels) override;
  std::string write(const std::string& name, const std::string& text) override;

 private:
  bool copyFrames_ = false;
};

} // namespace margelo::nitro::rnpagecore
