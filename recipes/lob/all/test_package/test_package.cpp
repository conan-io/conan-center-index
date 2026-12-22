#include <lob/lob.h>

#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <lob/lob.hpp>

namespace {

bool Check(bool condition, const char* message) {
  if (!condition) {
    std::cerr << "Conan test_package failed: " << message << "\n";
    return false;
  }
  return true;
}

}  // namespace

int main() {
  const char* version = LobVersion();
  if (!Check(version != nullptr && version[0] != '\0',
             "LobVersion() must return a non-empty string")) {
    return EXIT_FAILURE;
  }
  if (!Check(LobBuilderSize() > 0U, "LobBuilderSize() must be positive")) {
    return EXIT_FAILURE;
  }

  lob::Builder builder;
  const lob::Context ctx = builder.BallisticCoefficientPsi(0.425)
                               .InitialVelocityFps(2700)
                               .ZeroDistanceYds(100.0)
                               .Build();
  if (!Check(ctx.error == lob::ErrorT::kNone,
             "lob::Builder::Build() must succeed without error")) {
    return EXIT_FAILURE;
  }

  const std::array<uint32_t, 3> ranges = {0U, 300U, 600U};
  std::array<lob::Output, 3> outputs{};
  const size_t count = lob::Solve(ctx, ranges, &outputs);
  if (!Check(count == 3U, "lob::Solve() must produce 3 outputs")) {
    return EXIT_FAILURE;
  }
  if (!Check(std::isfinite(outputs[2].elevation) && outputs[2].elevation < 0.0,
             "Drop at 600 ft must be finite and negative")) {
    return EXIT_FAILURE;
  }

  return EXIT_SUCCESS;
}
