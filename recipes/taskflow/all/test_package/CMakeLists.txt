cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES CXX)

find_package(Taskflow REQUIRED CONFIG)

set(_CXX_STANDARD cxx_std_17)
if (Taskflow_VERSION VERSION_GREATER_EQUAL "4.0.0")
    set(_CXX_STANDARD cxx_std_20)
endif()

add_executable(${PROJECT_NAME} test_package.cpp)
target_compile_features(${PROJECT_NAME} PRIVATE ${_CXX_STANDARD})
target_link_libraries(${PROJECT_NAME} PRIVATE Taskflow::Taskflow)
