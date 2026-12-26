#include <cstdlib>
#include <string>

#include <result/macros.hpp>
#include <result/result.hpp>

static result::Result<int, std::string> twice(result::Result<int, std::string> r) {
    RESULT_TRY_ASSIGN(int value, r);
    return result::Ok(2 * value);
}

int main() {
    const bool ok = twice(result::Ok(21)) == result::Ok(42) && twice(result::Err(std::string("bad"))).is_err();
    return ok ? EXIT_SUCCESS : EXIT_FAILURE;
}
