cmake_minimum_required(VERSION 3.15)
project(corral_test LANGUAGES CXX)

find_package(corral CONFIG REQUIRED)

set(CMAKE_CXX_STANDARD 20)

add_executable(example test_package.cc)
target_link_libraries(example PRIVATE corral::corral)
