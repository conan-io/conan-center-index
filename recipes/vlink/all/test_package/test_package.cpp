#include <vlink/version.h>
#include <vlink/vlink.h>

#include <iostream>

struct TestMessage {
  int value;
};

int main() {
  std::cout << "VLink version: " << VLINK_VERSION << std::endl;

  auto payload = vlink::Bytes::create(16);
  if (payload.size() != 16) {
    return 1;
  }

#ifdef VLINK_SUPPORT_INTRA
  int received = 0;
  vlink::Subscriber<TestMessage> sub("intra://conan/test_package#direct");
  sub.listen([&received](const TestMessage& msg) { received = msg.value; });

  vlink::Publisher<TestMessage> pub("intra://conan/test_package#direct");
  pub.publish(TestMessage{42});
  if (received != 42) {
    return 2;
  }
#endif

  return 0;
}
