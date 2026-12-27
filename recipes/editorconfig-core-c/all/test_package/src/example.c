#include <editorconfig/editorconfig.h>
#include <string.h>

int main(int argc, char **argv)
{
    editorconfig_handle handle = editorconfig_handle_init();
    int found = 0;
    if (!handle)
        return 1;

    if (argc == 2 && editorconfig_parse(argv[1], handle) == 0) {
        for (int i = 0; i < editorconfig_handle_get_name_value_count(handle); ++i) {
            const char *name, *value;
            editorconfig_handle_get_name_value(handle, i, &name, &value);
            if (strcmp(name, "indent_size") == 0 && strcmp(value, "3") == 0)
                found = 1;
        }
    }
    editorconfig_handle_destroy(handle);
    return !found;
}
