#include <ptn/patternia.hpp>

#include <cstdio>
#include <cstring>

int main() {
  using namespace ptn::unqualified;

  const char *result = ptn::match(42)
                       | on(ptn::eq<0> >> "zero", _ >> "other");

  std::puts(result);
  return std::strcmp(result, "other") == 0 ? 0 : 1;
}
