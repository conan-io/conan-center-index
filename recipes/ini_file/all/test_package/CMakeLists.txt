cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES CXX)

find_package(ini_file CONFIG REQUIRED)

add_executable(example example.cpp)
target_link_libraries(example PRIVATE ini_file::ini_file)
target_compile_features(example PRIVATE cxx_std_20)