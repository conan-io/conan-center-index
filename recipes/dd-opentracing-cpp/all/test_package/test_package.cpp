#include <datadog/version.h>

#include <iostream>

int main() {
  // Defined in the library (not inline), so this checks that we link against it
  std::cout << "dd-opentracing-cpp version: " << datadog::version::tracer_version << std::endl;
  return datadog::version::tracer_version.empty() ? 1 : 0;
}
