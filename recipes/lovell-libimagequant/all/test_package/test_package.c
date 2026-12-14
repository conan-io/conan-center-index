#include <stdio.h>
#include <stdlib.h>
#include <libimagequant.h>

int main(void) {
    liq_attr *attr = liq_attr_create();
    if (!attr) return EXIT_FAILURE;
    printf("libimagequant max colors: %d\n", liq_get_max_colors(attr));
    liq_attr_destroy(attr);
    return EXIT_SUCCESS;
}
