#include <datadog/opentracing.h>

#include <iostream>

int main() {
  // makeTracer is the library's exported entry point. No spans are created, so
  // nothing is sent to an agent, and Close() (which flushes) is not called.
  datadog::opentracing::TracerOptions options;
  options.service = "test_package";
  auto tracer = datadog::opentracing::makeTracer(options);
  if (!tracer) {
    std::cerr << "makeTracer returned null" << std::endl;
    return 1;
  }
  return 0;
}
