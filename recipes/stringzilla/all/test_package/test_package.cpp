#include <cstdlib>

#include <stringzilla/stringzilla.hpp>

int main() {
    namespace sz = ashvardanian::stringzilla;
    sz::string_view view("hello");
    return view.size() == 5 ? EXIT_SUCCESS : EXIT_FAILURE;
}
