#include <assuan.h>
#include <stdio.h>

int main(void)
{
    assuan_context_t context;
    const char *version = assuan_check_version(ASSUAN_VERSION);
    if (!version || assuan_new(&context))
        return 1;
    printf("libassuan %s\n", version);
    assuan_release(context);
    return 0;
}
