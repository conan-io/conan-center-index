#include <autotouch/client.hpp>

#include <iostream>

int main() {
    auto mock_transport = [](const autotouch::HttpRequest&) {
        return autotouch::HttpResponse{200, R"({"ok":true})", {}};
    };
    autotouch::Client client("at_test_key", mock_transport);
    autotouch::JsonValue val(true);
    std::cout << "autotouch-cpp " << autotouch::kVersion
              << " json_bool=" << val.as_bool() << "\n";
    return 0;
}
