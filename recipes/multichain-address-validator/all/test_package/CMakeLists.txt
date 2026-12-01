cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES CXX)

find_package(multichain-address-validator REQUIRED CONFIG)

add_executable(${PROJECT_NAME} test_package.cpp)
target_link_libraries(${PROJECT_NAME} PRIVATE multichain-address-validator::multichain-address-validator)
target_compile_features(${PROJECT_NAME} PRIVATE cxx_std_17)
