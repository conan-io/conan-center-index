#include <iostream>

#include <units.h>

int main()
{
    using namespace units::literals;
    const auto distance = 3.0_m + 4.0_m;
    std::cout << distance << std::endl; // prints: "7 m"
}
