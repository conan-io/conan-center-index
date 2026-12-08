#include <cassert>
#include <multichain/address_validator.hpp>

int main() {
    assert(multichain::is_valid_address("eth", "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"));
    assert(multichain::is_memo_required("xrp"));
    return 0;
}
