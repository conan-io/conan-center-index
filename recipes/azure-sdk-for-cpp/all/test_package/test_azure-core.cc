#include <azure/core.hpp>

#include <vector>

int main()
{
  std::vector<uint8_t> data = {1, 2, 3, 4};
  Azure::Core::IO::MemoryBodyStream stream(data);

  // Links the crypto backend: bcrypt on Windows, OpenSSL elsewhere
  Azure::Core::Cryptography::Md5Hash md5;
  md5.Final(data.data(), data.size());

  return 0;
}
