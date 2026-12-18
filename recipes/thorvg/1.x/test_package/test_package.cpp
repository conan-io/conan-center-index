#include <cstdlib>
#include <iostream>
#include "thorvg.h"


int main() {
    uint32_t version[3] = {0};
    std::cout << "ThorVG version: " << tvg::Initializer::version(&version[0], &version[1], &version[2]) << std::endl;
    return EXIT_SUCCESS;
}
