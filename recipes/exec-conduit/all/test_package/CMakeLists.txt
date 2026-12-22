cmake_minimum_required(VERSION 3.25)
project(test_package LANGUAGES CXX)

find_package(exec-conduit CONFIG REQUIRED)

add_executable(${PROJECT_NAME} test_package.cpp)
target_link_libraries(${PROJECT_NAME} PRIVATE exec_conduit::exec_conduit)
if(MSVC AND NOT CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    target_compile_options(${PROJECT_NAME} PRIVATE /utf-8 /Zc:preprocessor)
endif()
