cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES C)

find_package(EditorConfig CONFIG REQUIRED)
add_executable(example src/example.c)
target_link_libraries(example PRIVATE EditorConfig::EditorConfig)
