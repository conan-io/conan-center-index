cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES CXX)

find_package(WiseEnum REQUIRED CONFIG)

add_executable(${PROJECT_NAME} test_package.cpp)
target_link_libraries(${PROJECT_NAME} WiseEnum::wise_enum)
target_compile_features(${PROJECT_NAME} PRIVATE cxx_std_11)

if(LIMIT_TEST_SOURCE)
    add_library(test_limit OBJECT "${LIMIT_TEST_SOURCE}")
    target_link_libraries(test_limit PRIVATE WiseEnum::wise_enum)
    target_compile_features(test_limit PRIVATE cxx_std_11)
endif()
