#include <iostream>
#include <paymos/paymos.hpp>

int main() {
    auto cfg = paymos::Config::make("pm_test_key", paymos::Environment::Sandbox);
    const std::string body = R"({"eventType":"invoice.paid"})";
    const int64_t ts = 1796590000;
    const std::string sig = paymos::WebhookVerifier::sign(ts, body, "whsec_test");
    if (!paymos::WebhookVerifier::verify(body, sig, "whsec_test", ts + 5)) {
        return 1;
    }
    std::cout << cfg.invoices_url() << "\n";
    return 0;
}
