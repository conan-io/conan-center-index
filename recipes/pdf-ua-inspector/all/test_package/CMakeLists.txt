cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES C)

find_package(pdf-ua-inspector REQUIRED CONFIG)

add_executable(${PROJECT_NAME} test_package.c)
target_link_libraries(${PROJECT_NAME} PRIVATE pdf-ua-inspector::pdf_ua_inspector)
