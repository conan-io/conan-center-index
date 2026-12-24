#include <krabs.hpp>

#include <cstdlib>

int main() {
    // Constructing a provider does not touch ETW, so this runs without administrator rights
    krabs::guid id(L"{A0C1853B-5C40-4B15-8766-3CF1C58F985A}");
    krabs::provider<> provider(id);
    (void)provider;
    return EXIT_SUCCESS;
}
