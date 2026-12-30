
#include <onnxruntime_cxx_api.h>
#include <algorithm>
#include <iostream>

#ifdef WITH_CUDA
#include <onnxruntime_c_api.h>
#endif

int main() {
  Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "test_package");
  std::cout << "Version: " << OrtGetApiBase()->GetVersionString() << std::endl;
  const auto providers = Ort::GetAvailableProviders();
  if (std::find(providers.begin(), providers.end(), "CPUExecutionProvider") == providers.end()) {
    return 1;
  }

#ifdef WITH_CUDA
  Ort::SessionOptions session_options;
  OrtSessionOptionsAppendExecutionProvider_CUDA(session_options, 1);
  std::cout << "with cuda!" << std::endl;
#endif

  return 0;
}
