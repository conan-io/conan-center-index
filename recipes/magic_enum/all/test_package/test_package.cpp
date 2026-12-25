#if MAGIC_ENUM_MODULE_IMPORT_STD
import std;
#else
#include <cstdlib>
#include <string>
#endif

#if MAGIC_ENUM_USE_MODULES
import magic_enum;
#else
#ifdef MAGIC_ENUM_TOP_LEVEL_HEADER
#include <magic_enum.hpp>
#else
#include <magic_enum/magic_enum.hpp>
#endif
#endif

enum Color { RED = 2, BLUE = 4, GREEN = 8 };

int main(){

    Color color = Color::RED;
    std::string color_name { magic_enum::enum_name(color) };
    return color_name == "RED" ? 0 : 1 ;

}
