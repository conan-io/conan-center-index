#include <iostream>
#include <paymos/paymos.hpp>

int main() {
    auto cfg = paymos::Config::make("pk_test_key", "sk_test_secret");
    const auto auth = paymos::authorization_header(
        "pk_test_key", "sk_test_secret", "1700000000",
        "POST", "/v1/invoices", "", R"({"amount":"10.00"})");
    if (auth != "HMAC-SHA256 pk_test_key:AS+pbf8GlSGee9Oh5XhpasBpXB488AGEoqjDMx+dwak=") {
        return 1;
    }
    const std::string body = R"({"event_id":"evt_123","event_type":"invoice.paid"})";
    const int64_t ts = 1700000000;
    const std::string sig = paymos::WebhookVerifier::sign(ts, body, "whsec_test_secret");
    if (!paymos::WebhookVerifier::verify(body, sig, "whsec_test_secret", ts + 5)) {
        return 2;
    }
    std::cout << cfg.invoices_url() << "\n";
    return 0;
}
