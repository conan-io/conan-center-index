#include "deskline/deskline.hpp"

#include <iostream>
#include <string>

int main() {
  if (std::string(deskline::version()) != "0.1.0") {
    std::cerr << "Unexpected Deskline C++ SDK version: "
              << deskline::version() << "\n";
    return 1;
  }
  std::cout << "Deskline C++ SDK " << deskline::version() << "\n";
  return 0;
}
