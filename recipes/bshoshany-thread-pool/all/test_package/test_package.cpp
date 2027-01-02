#include "BS_thread_pool.hpp"

int main()
{
    BS::thread_pool pool;
    return (pool.submit_task([] { return 6 * 7; }).get() == 42) ? 0 : 1;
}