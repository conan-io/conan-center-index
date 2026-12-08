#include "uni_algo/all.h"

#include <cassert>
#include <string>

int main() {
    // Lenient conversion (cannot fail): "\xD800" is an unpaired high surrogate in UTF-16
    {
        std::string str8 = una::utf16to8(u"Te\xD800st");
        // "\xEF\xBF\xBD" is the replacement character U+FFFD in UTF-8
        assert(str8 == "Te\xEF\xBF\xBDst");
    }

    // Strict conversion
    {
        una::error error;
        std::string str8 = una::strict::utf16to8(u"Te\xD800st", error);
        assert(str8.empty() && error && error.pos() == 2);
    }

    return 0;
}
