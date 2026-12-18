#include <iostream>

#include "ini_file/ini_file.h"

int main() {
    ini_file::IniFile config;
    config.set_value("database", "host", "localhost");
    config.set_value("database", "port", 5432);

    ini_file::IniFile loaded;
    loaded.load_from_string(config.to_string());

    const auto host = loaded.get_value<std::string>("database", "host");
    const auto port = loaded.get_value<int>("database", "port");

    if (!host || !port || *host != "localhost" || *port != 5432) {
        std::cerr << "ini_file round trip failed\n";
        return 1;
    }
    std::cout << "ini_file works: " << *host << ':' << *port << '\n';
    return 0;
}