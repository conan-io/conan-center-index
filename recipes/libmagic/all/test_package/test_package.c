#include <magic.h>
#include <stdio.h>
#include <string.h>

static int check_mime(magic_t cookie, const void *buffer, size_t size, const char *expected)
{
    const char *mime = magic_buffer(cookie, buffer, size);
    if (!mime || strcmp(mime, expected) != 0) {
        fprintf(stderr, "Expected %s, got %s\n", expected, mime ? mime : "(null)");
        return 0;
    }
    printf("libmagic %d: %s\n", magic_version(), mime);
    return 1;
}

int main(int argc, char **argv)
{
    static const unsigned char gif[] = {
        'G', 'I', 'F', '8', '9', 'a', 1, 0, 1, 0, 0x80, 0, 0,
        0, 0, 0, 0xff, 0xff, 0xff, 0x2c, 0, 0, 0, 0, 1, 0, 1, 0,
        0, 2, 2, 0x44, 1, 0, 0x3b
    };
    static const char svg[] = "<?xml version=\"1.0\"?>\n<svg xmlns=\"http://www.w3.org/2000/svg\"></svg>\n";
    magic_t cookie = magic_open(MAGIC_MIME_TYPE | MAGIC_ERROR);
    int ok;
    if (!cookie)
        return 1;
#if MAGIC_VERSION >= 548
    /* Exercise the signed public return type even when the consumer includes only magic.h. */
    {
        ssize_t (*get_max)(int) = magic_getmaxparam;
        if (get_max(MAGIC_PARAM_BYTES_MAX) <= 0 || get_max(-1) != -1) {
            fprintf(stderr, "Invalid magic_getmaxparam result\n");
            magic_close(cookie);
            return 1;
        }
    }
#endif
    if (magic_version() != MAGIC_VERSION) {
        fprintf(stderr, "libmagic header and library versions differ\n");
        magic_close(cookie);
        return 1;
    }
    if (magic_load(cookie, NULL) != 0) {
        fprintf(stderr, "Could not load packaged rules: %s\n", magic_error(cookie));
        magic_close(cookie);
        return 1;
    }
    if (argc < 1 || magic_file(cookie, argv[0]) == NULL) {
        fprintf(stderr, "Could not identify the test executable\n");
        magic_close(cookie);
        return 1;
    }
    ok = check_mime(cookie, gif, sizeof(gif), "image/gif") &&
         check_mime(cookie, svg, sizeof(svg) - 1, "image/svg+xml");
    magic_close(cookie);
    return ok ? 0 : 1;
}
