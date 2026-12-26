#include "modlet/modlet.h"

#include <stdio.h>

int main(void) {
    uint8_t buf[8];
    size_t len = 0;

    modlet_read_registers_request_t req = {3, 0x0000u, 2};
    if (modlet_read_registers_request_encode(&req, buf, sizeof(buf), &len) != MODLET_OK) {
        return 1;
    }

    if (len != 5 || buf[0] != 3 || buf[1] != 0 || buf[2] != 0 || buf[3] != 0 || buf[4] != 2) {
        return 1;
    }

    printf("modlet test_package OK\n");
    return 0;
}
