#include <cstdlib>

#include <litert/cc/litert_environment.h>
#include <litert/cc/litert_environment_options.h>

litert::Expected<void> RunModel() {
  LITERT_ASSIGN_OR_RETURN(
      auto env, litert::Environment::Create(litert::EnvironmentOptions({})));

  return {};
}

int main() {
  auto expected = RunModel();
  return EXIT_SUCCESS;
}
