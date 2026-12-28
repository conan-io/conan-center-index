#include <joblet/joblet_tree.h>

int main()
{
    joblet::joblet_tree_t<4> tree(1);
    return tree.is_valid() ? 0 : 1;
}
