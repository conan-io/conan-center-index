#include <pffft/pffft.h>
#include <pffft/pffastconv.h>
#include <pffft/pf_carrier.h>

int main(void) {
    float dc[8];
    PFFFT_Setup *s = pffft_new_setup(64, PFFFT_REAL);
    pffft_destroy_setup(s);
    pffastconv_simd_size();
    generate_dc_f(dc, 4); /* pfdsp is C++: checks that a C program links it */
    return 0;
}
