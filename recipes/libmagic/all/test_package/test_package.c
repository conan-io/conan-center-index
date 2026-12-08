#include <magic.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
    static const unsigned char gif[] = {
        'G', 'I', 'F', '8', '9', 'a', 1, 0, 1, 0, 0x80, 0, 0,
        0, 0, 0, 0xff, 0xff, 0xff, 0x2c, 0, 0, 0, 0, 1, 0, 1, 0,
        0, 2, 2, 0x44, 1, 0, 0x3b
    };
    magic_t cookie = magic_open(MAGIC_MIME_TYPE | MAGIC_ERROR);
    const char *mime;
    int ok;
    if (!cookie)
        return 1;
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
    mime = magic_buffer(cookie, gif, sizeof(gif));
    ok = mime && strcmp(mime, "image/gif") == 0;
    printf("libmagic %d: %s\n", magic_version(), mime ? mime : "(null)");
    magic_close(cookie);
    return ok ? 0 : 1;
}
