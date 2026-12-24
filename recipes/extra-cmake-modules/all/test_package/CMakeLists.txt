cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES CXX)


find_package(ECM ${ECM_TEST_VERSION} EXACT REQUIRED NO_MODULE)
if(NOT ECM_DIR STREQUAL "${ECM_TEST_PREFIX}/res/ECM/cmake")
    message(FATAL_ERROR "Found ECM outside the tested package: ${ECM_DIR}")
endif()
list(APPEND CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(ECMGenerateHeaders)

add_library(MyLib INTERFACE)
target_include_directories(MyLib INTERFACE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_BINARY_DIR}")
ecm_generate_headers(
    MyLib_FORWARDING_HEADERS
    HEADER_NAMES Foo
    REQUIRED_HEADERS MyLib_HEADERS
)

add_executable(${PROJECT_NAME} test_package.cpp)
target_link_libraries(${PROJECT_NAME} PRIVATE MyLib)
