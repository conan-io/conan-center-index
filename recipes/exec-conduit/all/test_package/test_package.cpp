#include <exec_conduit/exec_conduit.hpp>

#include <cassert>
#include <string>
#include <thread>
#include <utility>
#include <vector>

namespace ec = exec_conduit;

int main() {
    // oneshot
    {
        auto [tx, rx] = ec::oneshot::channel<std::string>();
        std::jthread worker([tx = std::move(tx)]() mutable { tx.send("pong"); });
        auto res = ec::exec::sync_wait(std::move(rx));
        assert(res.has_value());
        assert(std::get<0>(*res).has_value());
        assert(*std::get<0>(*res) == "pong");
    }

    // mpsc bounded + stream pipeline
    {
        auto [tx, rx] = ec::mpsc::bounded<int>(2);
        std::jthread producer([tx]() mutable {
            for (int i = 1; i <= 3; ++i) {
                ec::exec::sync_wait(tx.send(i));
            }
            tx.close();
        });
        auto pipeline = std::move(rx) | ec::async_map([](int v) { return v * 2; });
        auto res = ec::exec::sync_wait(ec::collect(std::move(pipeline)));
        assert(res.has_value());
        assert((std::get<0>(*res) == std::vector<int>{2, 4, 6}));
    }

    // AnySender
    {
        ec::AnySender<int> erased =
            ec::exec::just(21) | ec::exec::then([](int v) { return v * 2; });
        auto res = ec::exec::sync_wait(std::move(erased));
        assert(res.has_value());
        assert(std::get<0>(*res) == 42);
    }

#if defined(EXEC_CONDUIT_ENABLE_BRIDGE) && EXEC_CONDUIT_ENABLE_BRIDGE
    {
        auto sender = ec::bridge_sender<int>([](auto complete) {
            complete(7);
            return ec::CallbackAbortFn{[]() noexcept {}};
        });
        auto res = ec::exec::sync_wait(std::move(sender));
        assert(res.has_value());
        assert(std::get<0>(*res) == 7);
    }
#endif

#if defined(EXEC_CONDUIT_ENABLE_CONCURRENTQUEUE) && EXEC_CONDUIT_ENABLE_CONCURRENTQUEUE
    {
        auto [tx, rx] = ec::mpsc::lockfree_unbounded<int>();
        tx.send(99);
        tx.close();
        auto res = ec::exec::sync_wait(ec::collect(std::move(rx)));
        assert(res.has_value());
        assert((std::get<0>(*res) == std::vector<int>{99}));
    }
#endif

    return 0;
}
