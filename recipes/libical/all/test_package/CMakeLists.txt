cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES C)

find_package(LibIcal CONFIG REQUIRED)
add_executable(consumer consumer.c)
target_link_libraries(consumer PRIVATE LibIcal::LibIcal)
