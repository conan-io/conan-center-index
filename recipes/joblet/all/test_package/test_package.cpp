#include <joblet/joblet_tree.h>
#include <joblet/joblet_version.h>

#include <cstdint>

struct test_job_t : joblet::joblet_t
{
    uint32_t value = 0;
};

int main()
{
    using tree_t = joblet::joblet_tree_t<4>;
    using context_t = tree_t::thread_context_t;

    tree_t tree(1);
    if (!tree.is_valid())
    {
        return 1;
    }

    context_t context;
    context.initialize(tree);

    test_job_t job;
    job.value = 42;

    tree.add(context, job, uint32_t(joblet::joblet_priority_t::normal));

    joblet::joblet_t* next = tree.try_remove(context);
    if (next == nullptr || static_cast<test_job_t*>(next)->value != 42)
    {
        context.flush();
        return 1;
    }

    context.flush();
    return 0;
}
