#include <cstdlib>
#include <iostream>
#include "lvgl/lvgl.h"


int main(void) {
    std::cout << "LVGL version: " << lv_version_major() << std::endl;
    lv_init();
    lv_is_initialized();
    lv_deinit();
    return EXIT_SUCCESS;
}
