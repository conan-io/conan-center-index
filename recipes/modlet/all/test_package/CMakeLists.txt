cmake_minimum_required(VERSION 3.20)
project(test_package LANGUAGES C)

find_package(modlet CONFIG REQUIRED)

add_executable(example example.c)
target_link_libraries(example PRIVATE modlet::modlet)
