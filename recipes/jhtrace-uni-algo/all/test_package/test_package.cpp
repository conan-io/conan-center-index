#include "uni_algo/case.h"
#include <iostream>
#include <string>

int main() {
    const std::string upper = una::cases::to_uppercase_utf8("Stra\xC3\x9F" "e");
    std::cout << upper << std::endl;
    return upper == "STRASSE" ? 0 : 1;
}
