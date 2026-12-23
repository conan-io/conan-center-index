cmake_minimum_required(VERSION 3.15)
project(test_package C)

find_package(OpenSSL REQUIRED)

# Legacy FindOpenSSL variables, still read by many third-party CMake projects.
foreach(var OPENSSL_INCLUDE_DIR OPENSSL_SSL_LIBRARY OPENSSL_CRYPTO_LIBRARY)
  if(NOT ${var})
    message(FATAL_ERROR "${var} is not set")
  endif()
endforeach()

add_executable(${PROJECT_NAME} test_package.c)
target_link_libraries(${PROJECT_NAME} PRIVATE OpenSSL::SSL OpenSSL::Crypto)
