#include <corral/corral.h>

corral::Task<int> answer() {
    co_return 42;
}

int main() {
    auto task = answer();
    return 0;
}
